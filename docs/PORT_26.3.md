# Arduous: Realms of Fantasy — Minecraft 26.3 beta.1 verification
Date: 31 December 2026 (Australia/Brisbane)

## Scope and toolchain

- Ported from the verified Minecraft 26.2 beta.1 source ZIP; this is a native migration, not a metadata-only retarget.
- Intended Windows Git source root: `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\26.3`. Git branch: **main**. The separate Linux workspace does not modify the Windows checkout; no Git commits, pushes, new version branches or tags were made.
- Minecraft 26.3, NeoForge 26.3.0.119, FML 12.0.17, NeoForm 26.3-1, ModDevGradle 2.0.152, Gradle 9.3.1, Temurin JDK 25.0.5.1+2. The exact NeoForge libraries resolved from its official userdev metadata; JDK and the previously supplied Gradle binary archives passed checksum verification.
- Release: `1.0.0-mc26.3-beta.1`. Dependency ranges exclusively Minecraft 26.3 and NeoForge 26.3.0.119 through (but not including) 26.3.1; FML 12 or newer. No external mods required.
- Resource pack 97.1, data pack 121.0. Combined NeoForge mod pack retains description-only metadata; optional standalone packs have exact format ranges.
- Official references: https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3 ; https://docs.neoforged.net/primer/docs/26.3/ ; https://maven.neoforged.net/releases/net/neoforged/neoforge/26.3.0.119/ ; https://github.com/NeoForgeMDKs/MDK-26.3-ModDevGradle . Vanilla development server JAR was independently matched to Mojang's SHA-1.

## Native migration

- Renamed configured feature data registry to `worldgen/feature`, flattened configurations and migrated block-state/provider formats. 247 original feature identifiers retained: 160 simple block features, 50 formations, 37 trees. Reworked the custom formation feature as the native Feature interface plus a registered MapCodec; unchanged shape, size and placement algorithms.
- Migrated the new weighted native TreeGrower constructor for ordinary and giant saplings, and changed native tree-registry tests accordingly. Removed obsolete block-type codec override only (all behaviors retained).
- Migrated all 40 biome spawn profiles to the natural-mob-spawns environment attribute with NeoForge-compatible overlay modifier. All original entities, weights, group-size ranges, feature lists and effects match baseline. Updated 40 optional ambience biome overrides identically.
- Converted scatter offsets from random_offset to the native offset type with exactly the same X/Y/Z distributions. Preserved plant patches and tree geometry.
- Migrated terrain to the official 26.3 noise-settings and material-rule registries; custom surface overlay is inserted ahead of vanilla surface fallback, after bedrock and vanilla ore-vein rules. Since vanilla algorithms changed, fresh 26.3 terrain can differ from 26.2 even with the same seed. The three exact climate grids and vanilla structure-compatibility tags are unchanged.
- Migrated all 810 loot tables to the new condition/modifier codec, including matched lower door/double slab states and sheared/silk-touch leaves.
- Replaced removed AXE_STRIP event ability with 60 native NeoForge per-block transformables, using copy_properties, vanilla strip sound and one durability per use. Added native cooking-fuel components corresponding to existing wood/log/plank and wooden-item fuel tags.
- Updated generators, validators, world options, native tests, docs, changelog, and optional packs. The dry-world option disables the new aquifers field and formation height changes now write the flat feature registry.
- Compared every source asset to 26.2: 4,935 core asset files, 41 optional audio resource files, 60 vanilla tag files, all 630 recipes, and all 3 world presets byte-identical. No new assets or melodies added. No deletions of content (only relocated feature JSONs).

## Actual automated results

| Check | Result |
|---|---|
| Production `./gradlew clean check build --no-daemon` | PASS (final clean build 19s; 5 tasks) |
| Offline resource validation | PASS: 6,207 JSON resources; 18,914 assertions; 0 errors |
| Recipe viewer hint validation | PASS: 630 unique native recipes, 810 item models/names, 296 natural source hints |
| JDK 25 canopy planner regression | PASS: compact, wide, giant, deterministic ordering, bridged, blocked, no-trunk, bounded growth; giant example 2,835 foliage cells and 351 connected support logs |
| Release verifier test fixtures | PASS: 7/7 |
| World-options tests | PASS: 4/4, including new flat formation-height test |
| Regeneration parity | PASS: 532 worldgen files, 810 loot tables, 1 transform data map; no missing, added or semantically changed files |
| Vanilla model parent compatibility | PASS: all 34 unique parents verified in the actual 26.3 client development JAR |
| Feature-order check | PASS for mixed (53 biomes), fantasy (40), alien (19), including vanilla entries |
| Native GameTests (base) | PASS: 8/8; 0 failures or errors |
| Native GameTests (ambience) | PASS: 8/8; 0 failures or errors; exactly 40 overrides |
| Release verifier | PASS: 6,969 byte-matched resources; exact metadata/licence; no test-only files |

First native compile initially failed at removed AXE_STRIP; fixed. First GameTest run failed two tree-growth tests because the new normal/giant weighted list parameters were reversed; fixed and reran both full suites successfully. Final base and optional runs used the actual native 26.3 server and test registry. The 8 tests each cover wood recipes (all species plus fuel/stripping/drop checks), all item models/tooltips, 37 registered trees, all presets/biomes/spawns/ambience, single and giant sapling growth, natural/persistent leaf behavior, and reactive plants.

## Dedicated server and client status

**PASS — native dedicated server startup and real world generation, including the exact compiled release JAR.**

- Local, disposable world only: Minecraft 26.3 / NeoForge 26.3.0.119, bound to loopback, whitelist enabled, offline authentication only in that temporary test. Used the user's previously approved isolated-server EULA permission. No production server or Windows installation changed.
- Clean vanilla + mod_data + optional ambience datapack using the Complete Fantasy preset, seed 1234567. Development server started in 2.523s, selected world spawn, saved all dimensions. Gradle did not forward console input, so the initial run was interrupted only after the completed save.
- Separate direct JVM run using the resolved native runtime classpath and the exact production JAR in `mods/` (not development mod classes) reopened the world, reached Done in 0.329s, force-loaded 25 new chunks, ran save-all flush and stop, and exited 0. An initial direct launch omitted the Gradle-resolved runtime classpath; corrected and reran successfully.
- Region data inspection: 1,490 saved chunk records; 82 full, 48 initialize_light, 64 terrain, 80 biomes, 1,216 structure_starts. Zero parse errors. 14 distinct custom biome palette IDs and 44 distinct custom block palette IDs observed. Generator contains all 40 fantasy biomes; optional ambience was enabled. The records include partially generated chunks, not 1,490 fully generated playable chunks. Actual saved blocks include custom stones, logs, foliage and plants. The parser was updated for the 26.3 string-or-object block state palette format.
- No mod registry, codec, data map, loot table, feature-order or world-generation errors observed in successful runs. Dedicated logs include vanilla command ambiguity warnings, expected offline/unavailable auth-service and LAN network warnings in this isolated environment, and occasional short tick-lag warnings during generation. No performance benchmark or authenticated connection was attempted.

**Client compatibility partially verified, not complete.** The shared code compiled with the native joined Minecraft/NeoForge development environment, all 34 vanilla model parents exist, all 810 item model/tooltip registrations and resources passed the relevant automated checks, and assets matched the baseline. Native GameTests and dedicated startup are server-side. Full graphical client startup/rendering, SDL3/Vulkan hardware compatibility, audio playback, JEI/REI integrations, survival gameplay, multiplayer login, world-option gameplay, frame/tick performance and the upgrade of existing 26.2 saves require manual testing. Client assets were not downloaded for the headless runs. Start fresh 26.3 worlds first and back up any previous saves. No claim is made that old chunks will regenerate, that all 40 biomes were physically visited, or that all possible structures/vegetation were observed on disk.

## Deliverables

- Release JAR: `build/libs/arduousfantasy-1.0.0-mc26.3-beta.1.jar` (3,199,961 bytes). Expected Windows location: `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\26.3\build\libs\arduousfantasy-1.0.0-mc26.3-beta.1.jar`.
- SHA-256: `535b896a5ba3918ba61a5267abeab333c1938b93cf3c965214b6e26c78f33e34`. Verified identical to JAR loaded by the native dedicated server.
- Complete source ZIP, binary-capable Git patch against the verified exact 26.2 beta.1 baseline, this report, verification logs, checksum, and separately packaged optional ambience data and resource packs.
- The release is a **beta ready for manual in-game testing**. Not yet published or pushed. Only main is used. Do not apply the 26.3 patch to 26.1.2 or over a different unverified baseline.
