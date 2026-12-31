# Minecraft 1.21.10 compatibility port

Base: Minecraft 1.21.8 beta.2, commit `3924edf8bbf98137995313844447cd84c223fe02e1288f222fea18eecf084772` on main.
Target: Minecraft 1.21.10, NeoForge 21.10.64, FML 10.0.32, JDK 21,
ModDevGradle 2.0.152, Gradle 8.12.1.
Compatibility beta: `1.0.0-mc1.21.10-beta.1`.

## Changes
- Updated block registration to the NeoForge supplier overload and renamed the five collision-property calls to `noCollision()`. The existing plant collision behavior, block properties and IDs are preserved.
- Migrated the reactive-plant entity-inside callback to the new signature. Added an eighth test covering the existing activation and reset of the luminescent spiral and sporepod. The cached standard NeoForge tooltip event from 1.21.8 beta.2 remains unchanged.
- Migrated the terrain noise router and vanilla surface fallback to Minecraft 1.21.10, retaining the exact custom Arduous surface overlay and all other world-generation definitions. Existing seeds may generate different terrain in new chunks.
- Updated the hidden NeoForge mod pack metadata and optional standalone pack formats (data 88.0, resources 69.0), including the default generator, custom dry-world options and validators.
- Preserved 40 original fantasy biomes, 30 wood families, all 810 block/item pairs, 630 native recipes, 296 natural-source hints, all three world presets, the giant-tree canopy support and existing art/audio. The optional ambience add-on keeps all 40 original biome sound mixes. The All Rights Reserved licence is unchanged.
- Updated the documentation, dependency ranges, optional Parchment mappings (2025.10.12) and CI test-count gate. Release distribution remains CurseForge-only; GitHub Actions keeps test logs, not mod binaries.

## Verified locally
- Offline JSON/content validation: 6,205 JSON resources and 18,113 integrity assertions, 0 errors. All 630 recipes, 810 item models/names and 296 source hints passed. Canopy planner and seven release-verifier unit tests passed.
- Clean Gradle check/build: PASS. No Java compiler warnings. Production JAR verified: 6,967 byte-matched resources, correct metadata and licence, no duplicate entries or development-test files. SHA-256: `426f0c913c7dd0591c9757785c69c291fe6f5f30a191552cc3137357352dd5e6`. The checksum was revalidated after running tests.
- Eight native Minecraft GameTests passed: all wood recipes, tree registry, single-sapling growth, 2x2 giant-sapling growth, supported canopy/normal leaf decay, item models/names/tooltips, reactive plant activation/reset and world presets. XML results report eight cases and no failures.
- Confirmed all non-noise world-generation data, the custom surface overlay, original art, licence and optional ambience content remain unchanged from the baseline. Both nested optional ambience archives pass ZIP integrity checks and carry the exact standalone format ranges.
- Fresh local dedicated server, Complete Fantasy preset and seed 1234567: reached Done in 3.085 seconds. All 40 custom biome IDs were present in the saved preset; the optional ambience datapack was enabled after mod_data. Inspected 529 readable saved chunks with eight distinct Arduous biome IDs and 17 distinct custom block IDs in palettes. Stopped the isolated development server after checking its saved files.

## Remaining checks and limitations

The isolated localhost server ran without player authentication and could not reach Mojang's public-key endpoint or LAN discovery network. Runtime logs also contained standard vanilla command-ambiguity and headless terminal warnings. These did not prevent the build, GameTests or world creation. No client rendering, audio playback, authenticated multiplayer, actual JEI/REI, WolfPack, Burnt/Blockpilot, existing-world migration or performance stress test was performed. Use a new test world, keep backups, and leave the release marked beta until in-game testing passes.

This port was built from a separate checkout. The Windows target directory is `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\1.21.10`. No remote branches, tags or GitHub releases were changed. Push source changes only to main. Earlier version checkouts and the original 1.21.1 release tag should remain untouched.
