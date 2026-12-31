# Log

One adjustable piece of wood for Blender: twigs, branches, firewood, poles and tree trunks, with bark, split faces and burnt ends.

![Logs, split wood and branches made from the same model](images/shapes.jpg)

- **Any size:** from a twig a few millimetres thick to a trunk
- **Real ends:** sawn, chopped with an axe, or broken with splinters
- **Split and burnt:** halves and quarters, and charcoal that cracks into blocks along the grain
- **Real geometry:** furrows in the bark, knots and splinters are modelled, not painted on
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Log.blend`, or append the **Log** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
3. **For a common size,** use the settings under [Common sizes](#common-sizes).
4. Replace the four placeholder materials with your own. The pictures here show [Oak bark](https://github.com/StoryUniverseStudio/bark-oak), [Oak and Oak end grain](https://github.com/StoryUniverseStudio/wood-oak), and [Charred wood or Glowing embers](https://github.com/StoryUniverseStudio/wood-charred).

The log lies along X, with its origin in the middle.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Thickness | The whole piece, and the distance across it including the bark |
| Taper | How much thinner the +X end is |
| Seed | A different log for each number |
| Bend, Crookedness | A steady curve, and wandering from side to side |
| Unevenness, Knots | Out of round, and swollen stubs where branches were |
| Split | Whole, Half or Quarter |
| Bark thickness, Bark depth | A share of the thickness, and how deep the furrows are. 0 thickness gives bare wood |
| Bark missing | Patches where bare wood shows |
| Bark picture | The width of your bark texture in metres, so it wraps round without a seam |
| Thick end, Thin end | Sawn, Chopped or Broken |
| Burnt | How much of the log is charred, starting from the thin end |
| Burnt away | How much thinner the charred part gets |
| Bark, Wood, End grain, Charred wood | The materials |
| Detail | Hero, Standard or Background |

## Starting points

| For | Try |
|---|---|
| Fresh firewood | The defaults, with Split on Half or Quarter |
| A fallen branch | Thickness 0.03, Taper 0.4, Crookedness 1, both ends Broken |
| A tent pole | Length 2.4, Thickness 0.06, Taper 0.3, both ends Chopped |
| A log pulled from a fire | Burnt 0.5, Burnt away 0.6 |
| A lump of charcoal | Length 0.07, Thickness 0.045, Burnt 1, both ends Broken |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "firewood-log-450:Hero"
```

| Piece | Length | Shape |
|---|---|---|
| Firewood log 450 | 45 cm | Whole |
| Firewood half 450 | 45 cm | Split in half |
| Firewood quarter 400 | 40 cm | Split in quarters |
| Kindling 300 | 30 cm | Thin and split |
| Branch 700 | 70 cm | Crooked, both ends broken |
| Twig 250 | 25 cm | 9 mm thick |
| Burnt log 400 | 40 cm | Charred at one end |
| Burnt branch 350 | 35 cm | Mostly charred |
| Charcoal lump 70 | 7 cm | Charred all through |
| Pole 2400 | 2.4 m | Chopped at both ends |
| Sawn log 2000 | 2 m | 36 cm thick, sawn at both ends |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Firewood log 450 |
||---|---|
| Hero | About 238,800 |
| Standard | 644 |
| Background | 40 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- The UV map is called `UVMap`. One UV unit is 1 metre. The grain runs along U.
- Whole bark is fitted to repeat exactly around the log. Set **Bark picture** to your texture's width.
- Sawn and chopped ends have the middle of the log at 0.225, 0.225 in the UV map, to suit a picture of a whole log end.
- Four point attributes, from 0 to 1, are there for your materials to use: `cavity` in furrows and cracks, `wear` near the ends, `soot` where smoke has blackened it, and `burnt` where it's charred.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Bark, in the pictures | Bark 012 | [ambientCG](https://ambientcg.com/a/Bark012) | [CC0 Textures](https://cc0-textures.com/t/cc0t-bark-012) | [8K JPG](https://ambientcg.com/get?file=Bark012_8K-JPG.zip) |
| Wood, in the pictures | Wood 049 | [ambientCG](https://ambientcg.com/a/Wood049) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-049) | [8K JPG](https://ambientcg.com/get?file=Wood049_8K-JPG.zip) |
| End grain, in the pictures | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
