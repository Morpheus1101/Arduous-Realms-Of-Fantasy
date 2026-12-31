# Minecraft 1.21.4 compatibility port

Base: Minecraft 1.21.3, commit `cde38674a597265d329845f0162f126d9919f5f889916ce5987c33766715f209` on main.
Target: Minecraft 1.21.4, NeoForge 21.4.161, FML 6.0.18, JDK 21,
ModDevGradle 2.0.152, Gradle 8.12.1.
Compatibility beta: `1.0.0-mc1.21.4-beta.1`.

## Changes
- Added all 810 required new item-model definitions in assets/arduousfantasy/items, pointing to the existing item models. The original sprites, models and translations are unchanged. All 34 distinct referenced vanilla model parents exist in the Minecraft 1.21.4 client archive.
- Updated generators, resource validators, release-verifier test fixtures and Minecraft/NeoForge dependency ranges; optional Parchment mappings use 2025.03.23.
- Resource pack format 46 and data pack format 61; the optional 40-biome ambience bundle and custom world options generator now target these formats.
- Preserved registry IDs, tree generation and canopy support, all 630 native recipes and 296 natural-source hints, all 40 fantasy biomes and three world presets, original textures, ambience clips, and All Rights Reserved licence.
- Added a native GameTest for every item's ITEM_MODEL and translated ITEM_NAME components. CI requires seven passing tests and continues to upload only test logs, not compiled mods or GitHub releases.
- Previous versions remain in Git history. Use the dedicated Windows checkout at `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\1.21.4` and push source changes to main. CurseForge remains the exclusive compiled-mod publication channel.

## Verified
- Clean Gradle check/build: PASS.
- Release JAR: 6,967 production resources byte-matched, metadata, licence, JAR integrity and absence of dev test files: PASS. SHA-256: `7ac087652d90031a30d8cbf166a2b762fca2f842b1505fd6addaa5228156768d`.
- Offline validation: 6,205 JSON resources, 18,075 integrity assertions, zero errors.
- All 630 unique native crafting recipes, 810 item models/names, 296 translated source hints, canopy graph regression and six Python release-verifier unit tests: PASS.
- Actual Minecraft 1.21.4 / NeoForge 21.4.161 / FML 6.0.18 GameTest server: all seven required tests passed; Gradle exited successfully and the production JAR checksum was unchanged. Tests cover wood crafting, every item's registry model/name components, configured trees, single sapling growth, giant 2x2 sapling growth, natural vs persistent leaf decay, and all three world presets.
- Optional ambience archive: both nested ZIPs have root pack.mcmeta, correct 1.21.4 formats, and intact assets; the 40 original ambience sound mixes were not regenerated.
- Fresh local dedicated server, Complete Fantasy preset and seed 1234567: reached Done in 7.175 seconds. All 40 custom biome IDs are present in the persisted preset, with the optional ambience datapack enabled after mod_data. Inspected 49 saved, readable chunks with 8 distinct Arduous biome IDs and 40 distinct Arduous block IDs in palettes. The test server was stopped after inspecting its files.

## Remaining checks
The local test process could not reach Mojang's public-key endpoint and logged the expected network warning. NeoForge also logs its development warning about legacy forge tags; these existing tags have not been removed because compatibility tags are part of the mod's prior integration behavior. No authenticated multiplayer test, in-client rendering/sound playback, live JEI/REI, WolfPack or Burnt/Blockpilot compatibility, performance stress test or existing-world migration was performed. Use a new world for the first client test, and retain backups. Treat this build as beta until your local testing passes.

This port was built from a separate checkout. No remote branch or tag was modified; no compiled mod was published to GitHub.
