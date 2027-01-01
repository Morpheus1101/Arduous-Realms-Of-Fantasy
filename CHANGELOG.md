## 1.1.3 — Stable Full Release

- Added wood-specific standing/wall signs, hanging signs, coloured storage chests and ladders for all 30 timber families.
- Added master, category, and exact-item crafting switches, with Creative and existing world blocks preserved.
- Boats, chest boats, slabs, stairs and planks are excluded from all crafting switches.
- Matching chests take precedence over vanilla chests; retain mixed-plank fallback and vanilla-chest conversion.
- Added native furnace fuel behavior, single/double chest automation capabilities, recipe conditions and furniture regression checks.

## 1.1.2 — Stable Full Release

- Redesigned all 30 wooden doors and 30 matching trapdoors in six original architectural styles, retaining their existing wood palettes.
- Continuous door upper/lower artwork with realistic stiles, recessed panels, cutout windows, hinges and one latch. Dedicated trapdoor artwork with matching frames, hinges and pull rings.
- Added 30 full-door inventory sprites. Corrected open-door hinge rotations and upper-mounted open trapdoor model rotations; preserved native geometry, registry IDs, recipes, loot, redstone and opening logic.
- No changes to existing worlds or terrain generation. Added deterministic joinery generator and regression checks.

## 1.1.1 — Stable Full Release

- All 35 custom terrestrial grass and dirt families can now be hoed into matching biome-specific farmland.
- Native moisture, crop planting/growth, drying, trampling and covering behaviour; farmland returns or drops its original biome dirt.
- Added 35 farmland blocks/items with distinct dry and wet textures and native crop/mining support.
- Minecraft 26.3 uses native block-transformer data maps; older targets use the NeoForge hoe ability. No vanilla recipe or terrain generation overrides.
- Added 35 matching shovel dirt paths, hoe-to-farmland paths, native passive animal and player spawn tags, sniffer/mud/dripleaf support, custom grass bone meal, and sheep grazing with wool regrowth.
- Added native composting for 250 vegetation items and vanilla-equivalent flammability for 722 wood/plant blocks, and furnace fuel for all 60 carved/mosaic wood blocks.
- No change to existing terrain registry IDs, world generation or optional Sky/Mineralogy integrations.

## 1.1.0 — Stable

- Restore biome-specific grass and soil across all terrestrial biomes.
- Added 110 palette-matched terrain slabs and optional Sky Grass Slabs / Terrain Smoother API v1 integration.
- Use biome-specific stone below soil and on elevated mountain terrain; retain vanilla deep geology and ore generation.
- Preserve fantasy boats, chest boats, plank recipes and all prior features.
- Match all supported Minecraft versions to mod version 1.1.0. Existing chunks are not rewritten.

# 1.0.0-mc26.3-beta.2 — Boat and plank compatibility update

- Add 30 matching boats, 30 chest boats, crafting recipes, inventory icons, entity textures and dispenser integration.
- Resolve the four-plank carved-wood / crafting-table collision without changing cost or yield.
- Preserve generic vanilla plank recipes; add an oak-sign fallback for fantasy planks without changing vanilla recipes.
- Add comprehensive plank and boat regression checks.

# Changelog

## 1.0.0-mc26.3-beta.1 — Minecraft 26.3

- Native target: NeoForge 26.3.0.119, FML 12.0.17, NeoForm 26.3-1, Java 25; retained verified ModDevGradle 2.0.152 / Gradle 9.3.1.
- Migrated all 247 configured features to the 26.3 feature registry; updated state providers, placement offsets, normal and giant sapling growers, and formation codecs.
- Preserved 40 biomes and their original mob species, weights, spawn group ranges, effects, particles, and feature placement lists using the new spawn environment attribute.
- Migrated terrain material rules to the current vanilla noise settings and retained the original custom surface overlay. The three world preset climate grids and structure tags are unchanged.
- Replaced legacy loot predicates/modifiers and axe stripping with native 26.3 loot codecs and NeoForge block transform data maps. Restored tag-equivalent wooden cooking fuel through the new item components.
- Updated optional ambience/world-options packs to data format 121.0 and resource format 97.1; audio, textures, models and recipes unchanged.
- All 810 block/item IDs, 630 recipes, 37 tree definitions and 50 formations retained.
- Offline and both eight-test native GameTest suites passed, including new regression coverage for log stripping, fuel, loot and spawns. Manual client rendering, gameplay and upgrades of existing saves are still pending.

Earlier version-specific history is retained in `docs/PORT_26.2.md`, `docs/PORT_26.1.2.md` and other port reports.
