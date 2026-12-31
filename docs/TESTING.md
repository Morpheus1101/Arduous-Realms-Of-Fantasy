# Minecraft 1.21.10 port testing checklist
Use a clean 1.21.10 NeoForge 21.10.64 instance with Java 21 and no other mods except Arduous for the initial pass. Test each with fresh world and fixed seed, then repeat with a second seed.

## Registry / generation
- [ ] All 810 inventory items render correctly (including the existing item definitions).
- [ ] Game main menu without crash; no RegistryDataLoader, model, loot, recipe or feature-order errors in latest.log.
- [ ] Mixed World, Complete Fantasy and Alien World appear in world presets; create a fresh Survival world in each.
- [ ] In Complete Fantasy, locate all 40 biomes with `/locate biome arduousfantasy:<id>`; verify each appears and only mod biomes generate in Overworld.
- [ ] In Alien World, locate alien catalog entries; vanilla Overworld biomes should not be listed as present.
- [ ] In Mixed World, locate both `minecraft:plains` and `arduousfantasy:luminescent_wilds`.
- [ ] Locate Celestial Highlands and Cloudwood Isles and identify local floating islands.
- [ ] Find Ancient Titanwood Forest, Spiritwood Sanctuary and Luminescent Wilds; inspect giant formations, hollow trunks, canopy and hanging tendrils.
- [ ] Find Luminous Reefs and Abyssal Gardens; verify waterlogged plants and reefs form under water.
- [ ] Locate Subterranean Eden / Opal Caverns / Verdant Hollows; inspect actual exposed cave layers.
- [ ] Validate surface blocks and ordinary ore generation; Nether and End generation still works.
- [ ] Check seed determinism: generate same chunks twice using identical seed and settings.

## Survival and construction
- [ ] Chop each of the 30 log types; use axe for both bark and log stripping.
- [ ] For all 30 wood families, place one log in either a 2×2 or 3×3 crafting grid: exactly 4 matching planks, never branches. Repeat with stripped logs and wood variants.
- [ ] Two matching logs horizontally craft 2 branches; vertically craft 2 roots. Each branch or root converts to 4 matching planks, so both paths conserve the normal plank yield.
- [ ] Craft stairs, slabs, fences/gates, doors, trapdoors, pressure plates, buttons, decorative mosaics and tendrils.
- [ ] Verify doors drop once, double slabs drop twice, leaves drop saplings and shears/silk touch collect leaves.
- [ ] Plant one sapling of each species on grass and native terrain; bonemeal it; verify normal single-column growth, including Titanwood.
- [ ] Plant four matching Titanwood, Luminwood, Spiritwood, Emeraldwood, Verdantwood and Azurewood saplings in a 2×2. Grow from each corner; all four saplings should be consumed on success and the trunk base should be 2×2 with a wider canopy. Check heights against their ordinary tree trunk ranges.
- [ ] Nonmatching or incomplete 2×2 groups must not activate giant growth. Test a non-giant species in a 2×2; verify no giant variant is selected.
- [ ] Test blocked growth on a 2×2 (solid obstruction in the trunk path); confirm all saplings survive failed placement. Repeat with sufficient clearance and confirm success.
- [ ] Hover each of the six eligible saplings in the inventory and JEI/REI; confirm the planting pattern and height hint is displayed, and single-only species do not show it.
- [ ] Verify biome placements/density and all tree trunk heights remain unchanged; wild Titanwood retains its original giant trunk shape and all wood crafting recipes remain unchanged.
- [ ] Grow all six giant variants (and wide ordinary trees such as Spiritwood). Inspect the outer canopy after several minutes of normal random ticks; leaves should remain if attached to supporting logs. Branches should match the species, connect back to the trunk and not replace nearby solid builds.
- [ ] Harvest all trunk and branch logs from a grown tree, then verify ordinary leaf decay and sapling drops resume. Player-placed persistent leaves must not be affected.
- [ ] Run the dependency-free canopy graph regression tests using `python tools/test_canopy_support.py`; this exercises the exact Java planner without a world or mod dependencies.
- [ ] Connect fences and stairs, test gates, buttons/plates and door redstone.
- [ ] Interact with spirals/sporepods, verify folded state and recovery. Observe luminous blooms at dawn and dusk.
- [ ] Test hanging tendril climbing and support removal.
- [ ] Check aquatic plant waterlogging and correct support break behavior.
- [ ] Inspect all texture classes in inventory and in world; verify the nine ambient loops play in respective biome categories.

## Server and performance
- [ ] Boot a clean dedicated Linux server with new world; connect a matching client.
- [ ] Observe logs, server MSPT, memory use and chunk generation. Record baseline versus fantasy preset at same seed, view and simulation distance.
- [ ] Use Chunky in a separate modpack trial to pre-generate at least a 512-block radius. Record throughput and errors.
- [ ] Add JEI then each intended mod integration in small batches; test tags, wood recipe automation, maps and pack scripts.
- [ ] Test custom options datapack density 0, 0.5 and 2, excluded biome, and experimental dry setting on separate new worlds.
- [ ] Check backups and save/reload behavior; do not upgrade production worlds until tested.

Report a reproducible issue with mod version, seed, preset, dimension, coordinates, mod list, and latest.log or crash-report.


## JEI and REI — independent client passes (Minecraft 1.21.10 / NeoForge; use matching viewer releases if available)
- [ ] No-viewer baseline: launch a matching client and dedicated server with Arduous only; the game must not require either viewer.
- [ ] WolfPack JEI pass: use a separate 1.21.10-compatible mod list and matching JEI version; do not reuse an earlier Minecraft instance. Start with shaders off and the same heap, seed and settings as the baseline. Search `@arduous` (or `@arduousfantasy`) and check all 810 registered block items remain discoverable subject to the pack's intentional visibility overrides.
- [ ] Inspect and transfer a luminwood planks, stairs, door and fence recipe; check usage lookup for a luminwood log. Native recipe transfer should obey actual ingredients, crafting-grid rules and server authoritative recipe changes. Do not add a second set of viewer recipes.
- [ ] Hover luminwood log/sapling, luminescent wilds bloom and starshard; verify the default biome hints match actual built-in sources and the sapling hint describes a chance from leaves. Ordinary craftable planks should not show a false natural-source hint.
- [ ] Check tagged ingredient searches and scripted recipe overrides in WolfPack; reload data and verify displayed recipes update through each viewer's native reload handling.
- [ ] REI pass: use a separate test client with a compatible NeoForge REI release and its required dependencies; do not leave JEI active in the REI pass. Repeat search, hover, recipe, usage and transfer checks.
- [ ] For each viewer record startup/indexing duration, peak heap and repeated search responsiveness (same JVM, allocations and mod list per comparison). Compare identical profiles with/without the Arduous JAR and note the cost of the 810 items and 630 recipes. No measured performance gains are claimed until these tests are run.
- [ ] Run `python tools/generate_recipe_viewer_hints.py --check` after changing generated assets/recipes. This verifies the recipe format, duplicates, item references, model/name coverage and the checked-in generated hints; it does not replace runtime client testing.
