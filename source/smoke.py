"""Builds the Smoke node group: a volume of rising smoke, calculated for each frame. Nothing is simulated or saved. Imported by build.py."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


class Flow(Nodes):
    """Adds noise that rises with time, and repeats exactly if Loop is above 0."""
    def clock(self):
        gi = self.gi; t = self.add(self.mul(self.N('GeometryNodeInputSceneTime').outputs['Seconds'], gi['Speed']), gi['Start time']); L = self.mx(gi['Loop'], .001); on = self.on = self.gt(gi['Loop'], .001)
        r = self.m('FLOORED_MODULO', t, L); self.t1 = self.sw(on, t, r); self.t2 = self.sw(on, t, self.sub(r, L)); w = self.mul(on, self.div(r, L)); k = self.m('SQRT', self.add(self.mul(w, w), self.mul(self.sub(1., w), self.sub(1., w)))); self.w1, self.w2 = self.div(self.sub(1., w), k), self.div(w, k)
    def rise(self, p, f, v, det=2., o=0.):   # noise that travels up at v metres a second
        a, b = (self.noise((p[0], p[1], self.sub(p[2], self.mul(t, v))), f, det, o) for t in (self.t1, self.t2)); n = self.N('GeometryNodeSwitch', input_type='FLOAT'); self.L(self.on, n.inputs[0]); self.L(a, n.inputs[1]); self.L(self.add(self.mul(a, self.w1), self.mul(b, self.w2)), n.inputs[2]); return n.outputs[0]   # the second copy costs nothing unless it loops
    def fill(self, val, lo, hi, vox, material):
        """Turns the field into a volume. A rough pass finds the parts that aren't empty, and only those get full detail."""
        def topology(size):
            t = self.N('GeometryNodeCubeGridTopology'); self.L(self.xyz(*lo), t.inputs['Bounds Min']); self.L(self.xyz(*hi), t.inputs['Bounds Max'])
            for k, a, b in zip('XYZ', lo, hi): self.L(self.cl(self.div(self.sub(b, a), size), 8., 900.), t.inputs['Resolution ' + k])
            return t.outputs[0]
        def grid(top, v): n = self.N('GeometryNodeFieldToGrid', data_type='BOOLEAN'); n.grid_items.new('FLOAT', 'Value'); self.L(top, n.inputs[0]); self.L(v, n.inputs[1]); return n.outputs[0]
        rough = self.N('GeometryNodeGridMean', data_type='FLOAT'); self.L(grid(topology(self.mul(vox, 4.)), val), rough.inputs['Grid']); rough.inputs['Width'].default_value = 1; rough.inputs['Iterations'].default_value = 2
        near = self.N('GeometryNodeSampleGrid', data_type='FLOAT'); self.L(rough.outputs[0], near.inputs['Grid']); off = self.N('GeometryNodeGridDeactivateVoxels', data_type='BOOLEAN'); self.L(topology(vox), off.inputs['Grid']); self.L(self.lt(near.outputs[0], 1e-6), off.inputs['Selection'])
        s = self.N('GeometryNodeStoreNamedGrid', data_type='FLOAT'); s.inputs['Name'].default_value = 'density'; self.L(grid(off.outputs[0], val), s.inputs['Grid']); e = self.N('GeometryNodeSetMaterial'); self.L(s.outputs[0], e.inputs[0]); self.L(material, e.inputs['Material']); self.L(e.outputs[0], self.N('NodeGroupOutput').inputs[0])


def build():
    g, I, S = group('Smoke'); LV = ('Hero', 'Standard', 'Background')
    p = I.new_panel('Shape'); S(p, 'Height', 'Float', 3., .1, 40., 'DISTANCE', 'Where the smoke has faded away'); S(p, 'Width', 'Float', .30, .01, 10., 'DISTANCE', 'Across the bottom'); S(p, 'Spread', 'Float', .30, 0., 2., None, 'Extra width for each metre of height'); S(p, 'Wisps', 'Float', .6, 0., 1., 'FACTOR', 'From soft billows to thin, separate strands')
    p = I.new_panel('Movement'); S(p, 'Speed', 'Float', 1., 0., 5., None, '1 is natural. Lower is slow motion'); S(p, 'Turbulence', 'Float', .5, 0., 1., 'FACTOR', 'How much the smoke curls'); S(p, 'Drift', 'Float', .4, 0., 2., None, 'How far the whole column wanders from side to side'); S(p, 'Wind', 'Float', 0., 0., 4., None, 'Leans the smoke towards +X. 1 is about 45 degrees'); S(p, 'Loop', 'Float', 0., 0., 600., None, 'Repeats exactly after this many seconds, divided by Speed. 0 never repeats'); S(p, 'Start time', 'Float', 0., -1000., 1000., None, 'Seconds. Shows a different moment'); S(p, 'Seed', 'Int', 0, 0, 100000, None, 'Different smoke for each number')
    p = I.new_panel('Look'); S(p, 'Thickness', 'Float', 1., 0., 20., None, 'How dense the smoke is'); S(p, 'Smoke', 'Material', tip='The smoke material'); det = S(p, 'Detail', 'Menu', tip='Size of the smallest details')
    q = Flow(g); q.clock(); gi, add, sub, mul, div, mn, mx, m, cl = q.gi, q.add, q.sub, q.mul, q.div, q.mn, q.mx, q.m, q.cl
    lv = q.choose('Detail', LV); det.default_value = 'Standard'
    H, tb, a = gi['Height'], gi['Turbulence'], mx(gi['Spread'], .01); R = mul(gi['Width'], .5)
    x, y, z = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); h = cl(div(z, H), 0., 1.); lean = mul(gi['Wind'], H); wide = add(R, mul(a, z, .5))
    # everything is measured in a scale that grows with the plume, so the curls grow too
    a2 = mul(a, .5); k = m('POWER', R, .4); scale = mul(k, m('POWER', wide, .6)); s = div(sub(m('POWER', wide, .4), k), mul(k, a2, .4)); v = div(.55, m('POWER', mx(R, .02), .6)); up = q.ease(s, 0., 3.)
    X = sub(x, mul(lean, q.pw(h, 1.25))); far = mul(gi['Drift'], q.ease(z, 0., mul(H, .7)), wide, 1.1)
    X = add(X, mul(q.rise((0., 0., s), .22, v, 1., 5.), far)); Y = add(y, mul(q.rise((0., 0., s), .22, v, 1., 7.), far)); u, w = div(X, scale), div(Y, scale); r = div(m('SQRT', add(mul(X, X), mul(Y, Y))), wide)
    # carry each point back along a swirling flow, a few steps, so the smoke folds over itself
    amp = mul(up, add(.2, mul(tb, 1.7)))
    for i, (f, e) in enumerate(((.5, .8), (1.05, .5), (2.1, .26))):
        P = (u, w, s); d = [mul(q.rise(P, f, v, 1., 11. + 6 * i + 2 * j), amp, e) for j in range(3)]; u, w, s = add(u, d[0]), add(w, d[1]), add(s, d[2])
    P = (u, w, s); n = q.rise(P, (.95, .95, .5), v, 3., 41.); n2 = q.rise(P, (1.25, 1.25, .45), v, 2., 47.); r2 = div(m('SQRT', add(mul(u, u), mul(w, w))), div(wide, scale))
    strand = q.pw(sub(1., cl(mul(q.ab(n2), 3.6))), 2.6); edge = add(mul(n, 1.9), .42, mul(q.pw(r2, 2.), -.85)); puff = mul(q.ease(edge, 0., .75), add(.35, mul(.65, q.ease(n2, -.4, .5)))); body = q.sw(gi['Wisps'], mul(puff, 1.3), add(mul(strand, q.ease(edge, -.25, .35), 1.9), mul(puff, .10)))
    env = mul(sub(1., q.ease(r2, .75, 1.35)), sub(1., q.ease(r, 1., 1.7))); thin = m('POWER', div(R, wide), .95)
    val = mul(body, env, thin, q.ease(z, 0., mul(R, .9)), sub(1., q.ease(h, .45, 1.)), gi['Thickness'])
    vox = mul(q.pick(lv, .010, .022, .055), m('POWER', div(mx(H, .1), 3.), .85)); end = add(R, mul(a, H, .5)); side = mul(end, add(1.6, mul(gi['Drift'], .8))); lo = (mul(side, -1.), mul(side, -1.), 0.); hi = (add(side, lean), side, H)
    # nothing may touch the box, or it would be cut off flat
    for v0, b0, b1 in ((x, lo[0], hi[0]), (y, lo[1], hi[1])): gap = mul(sub(b1, b0), .06); val = mul(val, q.ease(sub(v0, b0), 0., gap), q.ease(sub(b1, v0), 0., gap))
    q.fill(val, lo, hi, vox, gi['Smoke']); return g


def material():
    """Pale blue-grey wood smoke that scatters light forwards a little."""
    m = bpy.data.materials.new('Smoke'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new; x = 0
    def N(kind, label='', **k):
        nonlocal x; n = t.nodes.new('ShaderNode' + kind); n.location = (x, 0); x += 200
        if label: n.label = n.name = label
        [setattr(n, a, b) for a, b in k.items()]; return n
    d = N('Attribute', attribute_name='density').outputs['Fac']; k = N('Value', 'Smoke density'); k.outputs[0].default_value = 6.; s = N('Math', operation='MULTIPLY'); L(d, s.inputs[0]); L(k.outputs[0], s.inputs[1])
    c = N('RGB', 'Smoke colour'); c.outputs[0].default_value = (.62, .66, .72, 1); p = N('VolumePrincipled'); p.inputs['Density Attribute'].default_value = ''; p.inputs['Anisotropy'].default_value = .35
    L(s.outputs[0], p.inputs['Density']); L(c.outputs[0], p.inputs['Color']); L(p.outputs[0], N('OutputMaterial').inputs['Volume']); return m


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


