# v0.15 beta testing checklist
Use a clean 1.21.1 NeoForge 21.1.268 instance with Java 21 and no other mods except Arduous for the initial pass. Test each with fresh world and fixed seed, then repeat with a second seed.

## Registry / generation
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
- [ ] Craft 4 planks from each log, wood variants, stairs, slabs, fences/gates, doors, trapdoors, pressure plates, buttons, decorative mosaics and tendrils.
- [ ] Verify doors drop once, double slabs drop twice, leaves drop saplings and shears/silk touch collect leaves.
- [ ] Plant a sapling on grass and native terrain; bonemeal it; for large tree types give ample room.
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
