# Minecraft 26.1.2 compatibility port

Base: Minecraft 1.21.10 beta.1, commit `84166f0b3889c7bdcf7309693debc06d21342c33e223cdbb820038a535ea9855` on main.
Target: Minecraft 26.1.2, NeoForge 26.1.2.130, FML 11.0.15, JDK 25,
ModDevGradle 2.0.152, Gradle 9.3.1.
Compatibility beta: `1.0.0-mc26.1.2-beta.1`.

## Changes

- Minecraft now requires JDK 25. Updated the Gradle distribution, wrapper JAR and scripts, dependency ranges, Java toolchain and CI Java setup. Verified both wrapper and Gradle archive SHA-256 against official Gradle checksums. Removed obsolete optional Parchment configuration because Minecraft 26.1 provides official unobfuscated names.
- Migrated ResourceLocation to Identifier and adjusted GameTests to the current crafting, block-state provider, registry key and environment attribute APIs. Existing cached NeoForge item-tooltip event remains unchanged.
- Migrated all 40 biome definitions and all 40 optional ambience overrides to environment attributes. Preserved exact RGB values, ambient loops, mood settings and original 27 ambient-particle configurations. The optional datapack changes only each biome's loop; actual sound files were not regenerated.
- Replaced legacy tree dirt_provider/force_dirt with the equivalent current below_trunk_provider rule. All 37 configured tree heights, trunk and foliage placers, species and canopy-support decorators are identical.
- The initial native registry load exposed removal of minecraft:random_patch. Migrated all 160 plant features to simple_block plus count, triangular random_offset and original block-predicate filters after the biome anchor. The existing attempts (15), horizontal spread (+/-4), vertical spread (+/-2), cave scans and anchor frequencies remain. The world-options generator scales the anchor frequency rather than the number of scatter attempts. Exact vegetation placement can differ because vanilla changed its generation code and random sampling order.
- The actual 26.1.2 vanilla noise settings are identical to the previous port's vanilla template; kept the entire mod noise file unchanged. All 40 biomes, 30 wood families, 810 block/item pairs, 630 native recipes, 296 natural resource hints, all three world presets, existing assets, original audio and All Rights Reserved licence are retained.
- Separate pack metadata uses data format 101.1 and resource format 84.0. NeoForge's hidden combined mod pack continues to use description-only metadata. The custom world-options generator and optional add-on packaging were updated.
- Eight native tests now also validate atmosphere and particle attributes. Added a second CI test pass using the optional ambience datapack with an exact 40-override assertion; the base pass expects zero overrides.
- Working directory: `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\26.1.2`. GitHub main remains the source branch; compiled mod distribution remains CurseForge-only. No remote branches, tags or releases changed.

## Verified locally

- Official Minecraft version metadata: 26.1.2, Java 25, resource 84.0, data 101.1. NeoForge and FML artifact metadata: 26.1.2.130 / 11.0.15.
- Offline validation: 6,205 JSON resources, 18,790 integrity assertions, zero errors; all 630 recipes, 810 item names/models and 296 hints passed. All three vanilla-plus-custom feature graphs (40/19/53 distinct biomes) passed. Canopy geometry planner and seven release-verifier unit tests passed.
- Regenerated the biome, configured/placed feature, world preset and noise settings definitions in a disposable copy; every resulting JSON object matched the checked-in definitions. All previous textures, audio, models, licence, custom noise settings and non-migrated biome/tree fields byte-match or semantically match the baseline.
- Generated and validated the dry-world options and a double-plant-density pack (4 anchor attempts instead of 2, unchanged 15 scatter attempts). Verified both nested ambience ZIPs and format ranges.
- Clean Gradle check/build passed without mod-source compiler warnings. All 6,967 packaged resources byte-matched; metadata, exact licence and absence of development tests passed. Java class version 69 (Java 25). SHA-256: `82f2e67cef4d3ed8e21563e6a97ed8b04a3b43a46c8ab476bd56fb4db535d3bb`.
- Native GameTest base pass: eight of eight required tests passed. Optional ambience pass: eight of eight required tests passed, with 40 real biome loop overrides loaded from the delivered datapack ZIP. The initial direct `--packs` test loaded file packs before mod_data, masking the overrides. The final test-only pack finder supplies the same ZIP after mod_data; production code and normal pack load order are unchanged. Both XML reports have eight cases, zero failures and zero errors. Rechecked the production JAR checksum after the test suites.
- Fresh localhost dedicated development server, Complete Fantasy preset and seed 1234567: reached Done in 2.811 seconds. Persisted all 40 custom biome IDs, with packs enabled in order vanilla, mod_data, file/Arduous_Realistic_Ambience_MC26.1.2_DataPack.zip. Updated the world inspector for 26.1's separate world generation settings and dimension storage; inspected 529 saved chunks with eight distinct Arduous biomes and 17 distinct custom block IDs, including generated trees and fantasy plants. Stopped the isolated server after inspection.

## Remaining checks

The isolated localhost test used offline mode (not a recommended production setting). Its network restrictions prevented the Mojang public-key fetch and LAN announcement, and logs contained ordinary command ambiguity and headless-terminal warnings. NeoForm's initial artifact preparation also logged LWJGL artifact-manifest warnings but resolved the artifacts and compiled Minecraft successfully. These did not block compilation, registry loading, the test suites or world creation. Actual client rendering, audio playback, JEI/REI, authenticated multiplayer, WolfPack, Burnt/Blockpilot, long-duration performance and existing-world migration are not verified. Start with a new testing world and retain backups; the compatibility build stays beta pending local gameplay testing. GitHub CI changes are prepared, not remotely executed.
