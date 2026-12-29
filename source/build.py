"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

Edit the shape in smoke.py, or the ready-made sizes below. Don't edit the ready-made files by hand.
"""
import bpy, os, sys, tempfile
import numpy as np, openvdb
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE)
import smoke as model

NAME = 'Smoke'
TOP, REACH = 1., 1.   # the box: how many times Height it is tall, and how far Wind stretches it. Same as in smoke.py
LEVELS = ('Hero', 'Standard', 'Background')
READY_MADE = [   # name, settings
    ('Campfire smoke', dict()),
    ('Thin smoke', dict(Height=1.8, Width=.12, Spread=.22, Wisps=1., Thickness=1.3)),
    ('Thick smoke', dict(Height=4., Width=.40, Spread=.35, Wisps=.1, Thickness=2.5)),
    ('Windy smoke', dict(Wind=.8, Turbulence=.7)),
    ('Chimney smoke', dict(Height=7., Width=.30, Spread=.28, Wisps=.35, Thickness=1.6, Wind=.35)),
]
FRAMES = {'Hero': (30, 170), 'Standard': (1, 14, 37, 60, 95, 130, 222), 'Background': (1, 60, 222)}   # moments to check


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; return s, model.build(), model.material()


def save(suffix=''): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'{NAME}{suffix}.blend'), compress=True, relative_remap=True)


def voxels(o, frame):   # the whole volume at one frame, as numbers
    bpy.context.scene.frame_set(frame); geo = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).evaluated_geometry(); v = geo.volume   # geo has to stay, or the volume is freed
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'v.vdb'); v.grids.save(filepath=f); g = openvdb.read(f, 'density')
    lo, hi = g.evalActiveVoxelBoundingBox(); a = np.zeros([hi[i] - lo[i] + 1 for i in range(3)], 'f'); g.copyToArray(a, ijk=lo); w = g.transform.indexToWorld; return a, g.transform.voxelSize(), w(lo), w(hi), w((0, 0, 0))


def height(o):   # height and wind, from the modifier
    md = o.modifiers[0]; ids = {t.name: t.identifier for t in md.node_group.interface.items_tree if t.item_type == 'SOCKET' and t.in_out == 'INPUT'}; return [getattr(md.properties.inputs, ids[n]).value for n in ('Height', 'Wind')]


def check(o, level):
    peaks = []
    for f in FRAMES[level]:
        a, size, lo, hi, start = voxels(o, f); top = float(a.max()); peaks.append(top); H, wind = height(o)
        box = ((start[0], H * wind * REACH - start[0]), (start[1], -start[1]), (None, H * TOP)); cut = 0.   # the fire starts at the bottom, so that side is left out
        for x, (b0, b1) in enumerate(box):
            for i, near in ((0, b0 is not None and lo[x] < b0 + 1.5 * size[x]), (-1, hi[x] > b1 - 1.5 * size[x])): cut = max(cut, float(a.take(i, axis=x).max())) if near else cut
        if not np.isfinite(a).all() or a.min() < 0 or top < .05: sys.exit(f'{o.name} is empty or broken at frame {f}, {level}')
        if cut > .03 * top: sys.exit(f'{o.name} is cut off at the edge of its box at frame {f}, {level}: {cut:.3f} of {top:.3f}')
    print('CHECKED', level, o.name, a.shape, f'{a.size / 1e6:.2f} million voxels of {size[0] * 1000:.1f} mm, peak {min(peaks):.2f} to {max(peaks):.2f}', flush=True)


s, g, mat = fresh(); g.asset_mark(); k = {NAME: mat}
o = model.new(NAME, g, s.collection, Detail='Background', Loop=2., **k); a, b, c = (voxels(o, f)[0] for f in (5, 5 + 2 * s.render.fps, 17))
if a.shape != b.shape or abs(a - b).max() > .02: sys.exit('Loop does not repeat')
if a.shape == c.shape and abs(a - c).max() < .05: sys.exit('Nothing moves')
print('LOOP repeats, largest difference', float(abs(a - b).max()))
bpy.data.objects.remove(o); s.frame_set(1); o = model.new(NAME, g, s.collection, Detail='Standard', **k); o.asset_mark(); save()
for level in LEVELS:
    s, g, mat = fresh(); col = bpy.data.collections.new(NAME + ' set'); s.collection.children.link(col); x = 0
    for i, (n, settings) in enumerate(READY_MADE):
        o = model.new(n, g, col, Detail=level, **{NAME: mat, 'Seed': i + 1, **settings}); check(o, level); o.location.x = x; x += 1.5; o.asset_mark()
    s.frame_set(1); save(f' - {level}')
