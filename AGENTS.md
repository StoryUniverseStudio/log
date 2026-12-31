# Log: notes for AI agents

An adjustable log: twigs, branches, firewood, poles and trunks. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Log.blend` | The adjustable model. The node group is called `Log` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Log.blend", link=False) as (src, dst):
    dst.node_groups = ["Log"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Log", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.6, "Thickness": 0.09, "Split": "Half", "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Position:** the log lies along X, centred on its origin. The thick end is at -X, and burning starts from +X.
- **Length is a maximum.** Chopped and broken ends lose some of it, so the finished piece is a little shorter.
- **Split pieces** keep the origin at the middle of the whole log. Halves are the lower half, with the flat face up. Quarters have flat faces on +Y and +Z.
- **Materials:** four slots, set through the sockets **Bark**, **Wood**, **End grain** and **Charred wood**. Broken ends use Wood.
- **Attributes:** `cavity`, `wear`, `soot` and `burnt`, all on points, 0 to 1.
- **Embers** are a material, not a setting. Put Glowing embers in the **Charred wood** socket.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `log/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
