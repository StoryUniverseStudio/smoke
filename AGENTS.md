# Smoke: notes for AI agents

Adjustable smoke for Blender that rises, curls and drifts, with no simulation. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Smoke.blend` | One adjustable piece. The node group is called `Smoke` |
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
- **A preset keeps its modifier.** Blender can't store a finished volume that moves.

## Known traps

- **`evaluated_geometry()` owns the volume.** Keep a reference to it while you read the grid, or Blender frees it.
- **Hero is slow in the viewport.** Work at Standard, and switch **Detail** for the final render.
- **A rough pass finds where there is something to draw,** then only those parts get full detail. A feature smaller than four voxels, far from anything else, could be missed.
- **The box is fixed by the settings,** and everything fades out near its sides. If you change how far something can reach, change the box in `make.py`.

## Change it

The script is `smoke/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render several frames, not just one. Look at the whole thing moving, at all three detail levels.
