# Minecraft 1.21.8 compatibility port

Base: Minecraft 1.21.4, commit `3f10e30197faaa5207db806e70321f077a2a821e8aed41df9f964b4b1a82fb07` on main.
Target: Minecraft 1.21.8, NeoForge 21.8.57, FML 9.0.18, JDK 21,
ModDevGradle 2.0.152, Gradle 8.12.1.
Compatibility beta: `1.0.0-mc1.21.8-beta.1`.

## Changes
- Migrated the plant, leaf and standard item-hover APIs. Leaves use vanilla's current TintedParticleLeavesBlock with a zero falling-particle chance, maintaining the original absence of extra falling leaf particles and normal vanilla decay. Reactive plants retain their original behavior; source hints remain cached, delivered through Minecraft's standard tooltip consumer.
- Replaced the old GameTest annotation-based registrations with the 1.21.8 test-function registry and seven development-only test-instance JSON files. The test server explicitly selects arduousfantasy:* and writes an XML report. Extended the item test to verify the actual standard tooltip lines, and the release validator to reject test-instance files in a production JAR.
- Updated dependency ranges, optional Parchment mappings (2025.09.14), resource pack format 64 and data pack format 81, including the optional 40-biome ambience bundle and custom world options generator.
- The first native run caught a Mixed World feature-order cycle caused by Minecraft 1.21.8's changed order of shared vanilla vegetation. Put pumpkin before sugar cane in 35 surface custom biomes, their ambience overlays and the generator. No features, biomes, or placements were removed. The relative order can affect exact vegetation positions compared to earlier versions. Added an offline regression assertion for this order.
- The 40 fantasy biomes, 30 wood families, 810 block/item pairs, all 630 native recipes, 296 natural-source hints, all three presets, existing original textures, original audio and All Rights Reserved licence are retained.
- Previous versions remain in Git history. Use the dedicated Windows checkout at `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\1.21.8`; push source changes to main. CurseForge remains the exclusive compiled-mod publication channel.

## Verified
- Clean Gradle check/build: PASS. Release JAR: 6,967 production resources byte-matched, metadata, licence, JAR integrity and absence of dev test files: PASS. SHA-256: `9ec676b370aef1a779adfb966eedb658d2d4d3ca65d2f9cbea96e3570d6cf61e`.
- Offline validation: 6,205 JSON resources, 18,110 integrity assertions, zero errors; all 34 referenced vanilla model parents and all referenced vanilla placed features exist in the official Minecraft 1.21.8 client archive. Actual vanilla plus custom biome topological feature-order graphs passed for Mixed (53 biomes), Complete Fantasy (40), and Alien (19).
- All 630 unique native crafting recipes, 810 item models/names, 296 translated source hints, canopy graph regression and seven Python release-verifier unit tests: PASS.
- Actual Minecraft 1.21.8 / NeoForge 21.8.57 / FML 9.0.18 GameTest server after feature-order correction: all seven required tests passed; Gradle exited successfully, XML reports seven cases without failures, production JAR checksum unchanged. Tests cover wood crafting, every item model/name component and expected biome/giant sapling tooltip, configured trees, single sapling growth, giant 2x2 sapling growth, natural versus persistent leaf decay, and all three world presets.
- Optional ambience archive: both nested ZIPs have root pack.mcmeta, correct 1.21.8 formats, and intact assets. All 40 original ambience sound mixes are unchanged.
- Fresh local dedicated server, Complete Fantasy preset and seed 1234567: reached Done in 5.868 seconds. All 40 custom biome IDs are present in the persisted preset, with the optional ambience datapack enabled after mod_data. Inspected 49 saved, readable chunks with 8 distinct custom biome IDs and 40 distinct custom block IDs in palettes. Stopped the isolated server after checking its saved files.

## Remaining checks
The test server was isolated on localhost without player authentication and could not reach Mojang's public-key endpoint. The development launcher logged its pack URL schema and command ambiguity warnings; the build emitted a deprecation notice for the supported native item-tooltip override. These did not prevent the build, GameTests, or world boot. No authenticated multiplayer test, in-client rendering or sound playback, live JEI/REI, WolfPack or Burnt/Blockpilot compatibility, performance stress test or existing-world migration was performed. Use a new test world and retain backups. Treat this build as beta until local client testing passes.

This port was built from a separate checkout. No remote branches, tags, or GitHub releases were changed.

## Beta 2 follow-up: tooltip deprecation cleanup

The Windows Gradle problems report from beta 1 contained two ADVICE-level notes: the old tooltip override is deprecated, and javac recommends recompiling with -Xlint:deprecation. Neither was a build error. Beta 2 replaces the override with NeoForge's ItemTooltipEvent. It appends the same immutable, cached source/giant sapling components only to FantasyBlockItem instances, including null-player search indexing; unrelated items return immediately. No content, recipes, textures, data or ambience changes. Tooltip lines now append through the standard NeoForge event (their ordering relative to other mods' tooltip lines may differ).

Clean build: PASS with no compiler deprecation notes and no Gradle problems-report.html generated. 6,967 resources byte-matched. Offline validation and recipe viewer hint coverage: PASS. All seven native GameTests: PASS, including every item's model/name/tooltip, duplicate detection, unrelated vanilla item isolation, crafting, trees, decay and world preset validation. Beta 2 SHA-256: `de0dbfee6407ba01ad85edd7f077801da1ac48b761092097cdc2ca5b7b4aff6b`. Actual JEI/REI client testing remains outstanding.
