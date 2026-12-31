# Smoke

Adjustable smoke for Blender that rises, curls and drifts, with no simulation.

![Smoke rising from a campfire by day](images/preview.jpg)

![A short loop of it moving](images/motion.gif)

- **Moves by itself:** press play. There is nothing to simulate, bake or cache
- **Natural curls:** the smoke folds over itself, and the curls grow as it rises
- **Loops:** set a length, and it repeats exactly
- **Small files:** about 200 KB each, because every frame is calculated when it's needed
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. Append the **Smoke** object from `Smoke.blend`.
2. Press play.
3. Change the settings in its Geometry Nodes modifier. [Common sizes](#common-sizes) has some to start from.

Made and tested in Blender 5.3. **Older versions won't work,** because it uses new volume nodes.

## Settings

| Setting | What it does |
|---|---|
| Height | Where the smoke has faded away |
| Width | Across the bottom |
| Spread | Extra width for each metre of height |
| Wisps | From soft billows to thin, separate strands |
| Speed | 1 is natural. Lower is slow motion |
| Turbulence | How much the smoke curls |
| Drift | How far the whole column wanders from side to side |
| Wind | Leans the smoke towards +X. 1 is about 45 degrees |
| Loop | Repeats exactly after this many seconds, divided by Speed. 0 never repeats |
| Start time | Seconds. Shows a different moment |
| Seed | Different smoke for each number |
| Thickness | How dense the smoke is |
| Smoke | The smoke material |
| Detail | Size of the smallest details |

- **Wind always blows towards +X.** Turn the object to change its direction.
- **To move or resize it,** use the settings and not the object's scale.
- **Don't animate Speed.** It changes the whole timeline, so the movement would jump.
- **To make two look different,** change **Seed**.

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "campfire-smoke:Hero"
```

![Five kinds of smoke, from a thin wisp to a chimney](images/kinds.jpg)

| Piece | Height | For |
|---|---|---|
| Thin smoke | 1.8 m | Embers, or a fire that has just gone out |
| Campfire smoke | 3 m | A campfire |
| Thick smoke | 4 m | Damp wood or green leaves |
| Windy smoke | 3 m | A campfire in a strong breeze |
| Chimney smoke | 7 m | A house in a light breeze |

The names and origins match at every level, so you can swap one level for another. The shape stays the same too.

## Over a fire

These fit [Campfire](https://github.com/StoryUniverseStudio/campfire). Put **Campfire smoke** in the middle: 10 cm above the ground over embers, or 34 cm above it with [Flame](https://github.com/StoryUniverseStudio/flame) underneath. Neither is needed, and nothing is linked.

![Smoke above flames at dusk](images/with-flames.jpg)

![Thin smoke from a burnt-out fire](images/close-up.jpg)

## Colour and light

The material is called **Smoke**. Two of its nodes are labelled:

- **Smoke colour:** pale blue-grey for wood. Make it darker for oil or coal
- **Smoke density:** changes every smoke that uses the material. **Thickness** in the modifier changes just one

**If thick smoke looks black inside,** raise **Volume** under Light Paths, Max Bounces, in Cycles. The pictures use 2.

**If smoke above flames looks speckled,** it needs many more samples, because it's lit only by the flames. The picture above uses 1,500. A point light inside the fire is much quicker: use it with **Light on surroundings** set to 1 in the Flame material.

Smoke shows up best with light behind it, or against something dark.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Smallest detail | Time to calculate a frame |
||---|---|---|
| Hero | 10 mm | Under 1 second |
| Standard | 22 mm | 0.1 seconds |
| Background | 55 mm | Too fast to notice |

Those are for **Campfire smoke**, on the computer they were made on, and don't include rendering. Bigger pieces have bigger details.

## What it can't do

- **It doesn't react to anything.** Smoke passes through branches and roofs instead of going round them.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. The shape and the material are both calculated. The campfire in the pictures is [Campfire](https://github.com/StoryUniverseStudio/campfire), which credits its own textures.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
