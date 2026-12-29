# Smoke: notes for AI agents

Adjustable smoke for Blender that rises, curls and drifts, with no simulation. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Smoke.blend` | One adjustable piece. The node group is called `Smoke` |
| `Smoke - *.blend` | Ready-made pieces. They keep their modifiers, because they have to move |
| `source/smoke.py` | Builds the node group and the material. **This is the master** |
| `source/build.py` | Rebuilds every `.blend` here, and lists the ready-made settings |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Smoke.blend", link=False) as (src, dst):
    dst.objects = ["Smoke"]
obj = dst.objects[0]
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers[0]
ids = {s.name: s.identifier for s in mod.node_group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Height": 2.0, "Wind": 0.5, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres and seconds.

## What to rely on

- **Origin:** in the middle of the bottom. It rises along Z, and wind leans it towards +X.
- **Output:** a volume, not a mesh. It has no faces, UVs or attributes. The volume grid is called `density`, and is about 0 to 1.3 at a Thickness of 1.
- **Time** comes from the scene's clock, so the frame rate doesn't change the speed.
- **Loop** repeats after that many seconds divided by Speed. At 24 frames a second, a Loop of 2 repeats every 48 frames.
- **Materials:** one, set through the **Smoke** socket. It's included in every file.
- **Names:** the ready-made pieces have the same names in all three files.

## Known traps

- **`evaluated_geometry()` owns the volume.** Keep a reference to it while you read the grid, or Blender frees it.
- **Hero is slow in the viewport.** Work at Standard, and switch **Detail** for the final render.
- **A rough pass finds where there is something to draw,** then only those parts get full detail. A feature smaller than four voxels, far from anything else, could be missed.
- **The box is fixed by the settings,** and everything fades out near its sides. If you change how far something can reach, change the box in `smoke.py`, and `TOP` and `REACH` in `build.py`.

## Change it

1. Edit `source/smoke.py`, or the settings in `source/build.py`. Don't edit the ready-made files by hand.
2. Run this from the repository folder. It stops if a frame is empty, if anything is cut off by the box, or if the loop doesn't repeat:
   ```
   blender -b --factory-startup --python-exit-code 1 -P source/build.py
   ```
3. Render several frames, not just one. Look at the whole thing moving.
4. Keep setting names, piece names and origins the same, because other scenes depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
