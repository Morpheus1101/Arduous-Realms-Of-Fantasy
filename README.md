# Arduous: Realms of Fantasy
**v1.1.3 Stable Full Release | Minecraft 26.3 | NeoForge 26.3.0.119 | Java 25**

The 1.1.0 terrain update for Minecraft 26.3 preserves existing registry IDs and content. It introduces 35 grass/soil pairs, 110 native terrain slabs and optional Sky terrain mappings. Manual client gameplay and rendering checks remain necessary before public release. Use a new world or new chunks to see the changes.

An original world-generation expansion for Minecraft. Explore magical, alien, aquatic, subterranean and extreme fantasy biomes. This is a standalone mod, not a redistribution or fork of Biomes O' Plenty. No Avatar assets, names, or models are included.

## Install the stable release
1. Create a Minecraft **26.3** instance with **NeoForge 26.3.0.119** (Java 25).
2. Place the compiled `arduousfantasy-1.1.3-26.3.jar` in `mods/`. If only the source archive is supplied, build it using the steps below; never place the source ZIP in `mods/`.
3. Install the same JAR on every multiplayer client and the server.
4. Create a **new** world. In the world creation screen choose a world type starting with **Arduous**.
   - **Mixed World:** fantasy ecosystems plus selected vanilla biomes.
   - **Complete Fantasy:** exactly the 40 mod biomes in the Overworld.
   - **Alien World:** 19 original, alien-inspired biomes in the Overworld.
5. The default vanilla world type stays unchanged. Existing chunks never regenerate automatically. Back up saves.

### Dedicated server
Use a clean Minecraft 26.3 / NeoForge 26.3.0.119 server and Java 25. Set the requested world type in `server.properties` **before first startup**:
```properties
level-type=arduousfantasy:fantasy
level-name=arduous-world
```
Alternatives: `arduousfantasy:mixed`, `arduousfantasy:alien`. The Nether and End stay vanilla. To change presets after generation, make a backup and create a fresh world directory instead of editing the live world.

### Build from source
Install a full **JDK** 25 (not just a JRE) and allow Gradle to download NeoForge and Minecraft build dependencies. From this project:
```sh
./gradlew build
```
Windows:
```bat
gradlew.bat build
```
Output: `build/libs/arduousfantasy-1.1.3-26.3.jar`.
For development use `./gradlew runClient` or `./gradlew runServer`. A first server launch requires acceptance of Minecraft's EULA in the server working directory.

## What is included
- 40 biome definitions, each with distinct palette, foliage, four native plants and natural formation.
- 30 wood families, each with log, bark, stripped forms, planks, stairs, slabs, fences, gates, doors, trapdoors, buttons, pressure plates, leaves, saplings, roots, branches, mosaics, carved blocks and hanging/climbable tendrils.
- 160 biome-specific plants (including aquatic plants, spores, responsive spirals and day/night flowers), 30 additional tendrils, 50 stone/crystal blocks, 1,060 total block/item pairs.
- 50 custom formation configurations (40 primary and 10 secondary) using spires, arches, giant trees with hollow trunks and hanging vegetation, mushroom towers, reefs, cavern spires and floating islands.
- Custom biome surface layers, sky/fog/grass/foliage/water colours, glow particles and nine original non-musical environmental sound loops.
- Native Minecraft datapack registries, recipes, loot, tags and world presets. No third-party mod is required.
- Survival-compatible vanilla ore generation, saplings, tagged wooden blocks, and crafting recipes. A single creative tab contains the mod blocks.

### Giant sapling growth
All 30 woods support one-sapling growth. Titanwood, Luminwood, Spiritwood,
Emeraldwood, Verdantwood and Azurewood also support four matching saplings in
a 2×2 square, using the same normal Minecraft bone meal and random-tick
growth mechanism. Their giant forms have a 2×2 trunk and wider canopies
(and branching jungle-style crowns where appropriate), while keeping the
existing configured trunk-height ranges. Titanwood retains its tall wild
form and grows a narrower single-sapling tree. Existing biome placements,
natural tree height/density, rare formations and all wood recipes are
unchanged. Giant saplings show their planting pattern and trunk-height
range in native inventory/JEI/REI tooltips; no separate recipe-viewer plugin
is required. Leave ample lateral clearance and headroom for growth.
All 37 ordinary/giant configured trees reinforce wide crowns with connected
matching logs only where foliage would otherwise exceed vanilla's six-block
support distance. This runs once during generation or sapling growth, not
as a tick or ongoing scan. Leaves still decay when supporting wood is
removed. Existing trees are not regenerated and rare titan formations
retain their pre-existing custom generation behavior.

See `docs/catalog.json` for every ID, `docs/TESTING.md` for testing, and `docs/ROADMAP.md` for the development checkpoint.

## JEI and REI compatibility
Either recipe viewer is optional. All 801 recipes use native Minecraft crafting serializers, and all 1,060 block items have Minecraft 26.3-compatible item definitions, standard item models and translated names. This keeps recipe discovery, usage lookup and crafting-table transfer on each viewer's existing path; no custom recipe categories, duplicate recipe registrations, viewer API dependency or server-side viewer plugin are added.

Natural resources also have concise translated biome-source tooltips in the inventory and viewers' normal item hover displays. The hints are generated from the built-in biome/feature definitions and leaf loot tables (including the giant-tree tendrils). They are cached in immutable lists once at item registration and do not scan registries, allocate recipe displays, or read world data on hover. They describe **default** biome sources, not a promise of availability in a particular preset or custom datapack.

Run `python tools/generate_recipe_viewer_hints.py --check` to verify that the hints, native recipes and item models/names are in sync. Asset regeneration through `tools/generate.py` updates the hints automatically. See the independent viewer compatibility checks in `docs/TESTING.md`. Actual JEI and REI client behavior and performance still require live testing; the viewers need not be installed together.

## Pack-maker world options (new worlds)
Use the bundled Python 3 generator. It creates a **datapack ZIP** overriding the selected world preset and placed features, without modifying the source or JAR:
```sh
python tools/world_options.py --output custom-fantasy.zip --preset fantasy --disable phantom_marsh --tree-density 0.5 --plant-density 0.75 --formation-density 0.5 --formation-height 1.15
```
Put the output in the new world's datapack selection before world creation (singleplayer) or the new server world's `datapacks/` folder before starting the server. Density ranges 0–3, height 0.25–3 (hard maximum 110 for formation config; some shapes have smaller internal caps). Zero density disables the associated placed features. The `--dry-world` flag is experimental: it replaces the preset's ocean cells with land biomes, disables the default water sea and aquifers. Vanilla spring features and rivers may still contain water; this is not a guarantee of an entirely water-free map.

Biome distribution is defined by explicit climate parameters in the three world preset files. Edit via datapack for additional control. `--replace-biome old:id=new:id` supports installed biome IDs from other mods, but registry IDs and feature-order compatibility must be tested independently. Native automatic TerraBlender injection and biome-size control are not part of v0.15.

## Asset regeneration
All generated resources are checked in, so building needs no Python. The generator uses Python 3 and Pillow; ambience generation additionally uses NumPy and ffmpeg:
```sh
python tools/generate.py
python tools/ambience.py
python tools/validate.py
```
Original texture art is deterministic from palette and per-block seed. The worldgen templates use vanilla schema/config values to preserve baseline terrain and feature behavior; no original game's artwork is bundled. The art preview is a texture atlas, not an in-game screenshot.

## Compatibility testing and limitations
- Custom signs, hanging signs, boats/chest boats, large continuous floating-mountain terrain, waterfalls, custom weather, new wildlife, and full individual third-party integrations remain outside this checkpoint. Floating islands are bounded local formations; normal terrain follows the standard overworld noise router with custom surface rules.
- Very large trees are bounded to avoid uncontrolled worldgen writes; the largest rare titan formations target roughly 90–101 blocks when terrain/build height allows (not 150).
- Reef and cave ecosystems use existing Minecraft terrain topology; no dedicated ocean/cave terrain generator.
- The Alien preset is an **original** landscape, not a recreation of a particular film world.
- Mod compatibility is based on standard tags and data; no claim of verified compatibility with Productive Trees, Bees, Create, Mekanism, etc. until tested in the pack.
- A beta is not a stable release. Keep backups and use a throwaway testing world.

## Optional realistic ambience add-on
Install the separately supplied optional add-on bundle by following its README. It contains a data pack and a client resource pack; both are required for the forty biome-specific sound mixes. The base mod's nine environmental loops remain available when the add-on is not enabled. The add-on does not change world-generation behavior beyond replacing biome ambient sound IDs.

## Repository
The Git working branch is main; this compatibility source targets Minecraft 26.3 and has not been committed or pushed from the temporary development workspace. The original Minecraft 1.21.1 release remains preserved at tag `v1.0.0`; distribution of compiled mods is through CurseForge only. It includes the Gradle wrapper and generated resources. The optional add-on's unpacked, ready-to-zip data and resource packs are in `addons/realistic-ambience/`; keep each pack's `pack.mcmeta` at the root when zipping. Generated core assets are tracked so Java builds do not depend on Python/audio-generation tooling. World saves, Gradle caches, test-server files, credentials and compiled outputs are excluded.

## License
Arduous: Realms of Fantasy is proprietary software — **All Rights Reserved**.
See the [LICENSE](LICENSE) for allowed gameplay, configuration and modpack
dependency use, redistribution restrictions, and third-party license
exceptions. Availability of source code does not make the Mod open source.

## Boat and plank compatibility update

All 30 fantasy woods now have native boats and 27-slot chest boats. Craft a boat with five matching planks, then combine it with a chest. Generic vanilla plank recipes continue to use Minecraft tags, including wooden tools and shields. Six fantasy planks and a stick craft three vanilla oak signs (no fantasy-coloured sign block has been added). Bamboo rafts remain bamboo-specific.
Carved wood retains its four-plank cost and four-block yield, with a staggered two-row pattern so it no longer competes with the vanilla crafting table.

## 1.1.0 — biome terrain

35 terrestrial biomes now have individually coloured grass blocks and matching soil. Normal dry ground has grass over three layers of dirt, then a shallow band of biome stone; submerged land has dirt instead of grass. Mountain peaks above Y=112 and steep mountain faces expose their biome stone. High steep cliffs elsewhere also expose stone. Ocean floors retain biome stone; cave geology, deeper vanilla geology and native ore generation are preserved. Existing generated chunks are not rewritten. Grass drops matching dirt unless Silk Touch is used, and spreads only to its matching dirt.

### Optional Minecraft Mineralogy integration

See [compatibility and terrain host settings](docs/MINERALOGY_COMPATIBILITY.md).

See [optional Sky terrain compatibility](docs/SKY_TERRAIN_COMPATIBILITY.md).

## 1.1.1 — biome farmland

Use any supported hoe on the top or exposed side of a full biome grass or dirt block with air above it. Each of the 35 soil families becomes its own 15/16-height farmland. It works with native crop seeds, has the normal 0–7 moisture levels and water/rain hydration, and decays or tramples back to its matching dirt. Breaking it drops matching dirt. Farmland is player-created, not generated in terrain; existing blocks in existing worlds are tillable after upgrading. Slabs remain building pieces, not tillable full soil. Run `python tools/generate_farmland.py` after the surface and slab generators if regenerating resources.

The 1.1.1 mechanics audit also adds biome-matched dirt paths (shovel to flatten, hoe to farm), bone-meal growth of the matching biome plants, sheep wool regrowth and soil-preserving grazing, native full-grass passive-mob/player spawn and sniffer tags, vanilla water-bottle mud conversion, dripleaf soil support, 250 compostable foliage/plant items and 722 flammable wood/plant blocks, and correct furnace fuel for 60 carved/mosaic blocks. Run `python tools/generate_mechanics.py` after generating farmland.

Native animal-spawn tags allow existing biome spawn lists to use the custom grass; no new mobs were added. Mud uses vanilla mud while paths, farmland and sheep grazing preserve the matching biome soil. Wood and foliage now burn under normal Minecraft fire-spread rules.

## 1.1.2 — Door and trapdoor redesign

All 30 wood families now use original, palette-matched joinery in six styles: panelled, gothic, lattice, diamond, fortified and doublelight. Door upper/lower textures form a continuous full-height door with a single latch, matching hinges and defined wooden panels. Trapdoors have their own hatch artwork and pull rings; doors use dedicated full-height inventory sprites. Native block and item IDs, state properties, model parents, recipes, drops, placement and world compatibility are unchanged. Corrected open-door hinge rotations and upper-mounted open trapdoor rotations so their rendered geometry corresponds to the native block shapes. Wooden frames are solid with true cutout apertures on the windowed variants. Regenerate just these resources with `python tools/generate_joinery.py`; the full generator also invokes the joinery renderer. Run `python tools/test_joinery.py` to validate texture dimensions, deterministic artwork and native model bindings.


## Wood furnishings and recipe configuration
All 30 timber families have standing and wall signs, hanging signs, chests, and ladders. Signs are editable, chests use native 27-slot inventories, and ladders use native climbing. Matching planks produce matching chests; mixed planks still produce vanilla chests. Convert a coloured chest to a vanilla chest in a crafting grid for recipes requiring an exact vanilla chest. Boats, chest boats, slabs, stairs and planks remain outside the crafting configuration.

Configure `config/arduousfantasy-woodcrafting.toml` after a first launch. Set `woodCrafting.enabled = false` to disable all configurable crafting recipes, or individual category keys (e.g. `door = false`). `disabledVariants` accepts exact item IDs such as `"arduousfantasy:luminwood_door"`. Defaults are enabled. Restart after editing. This removes recipes only; every item remains registered and in Creative, and existing placed blocks and inventory items remain functional.
