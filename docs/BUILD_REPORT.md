> Historical report for the 1.21.1 development build; not evidence of tests of the Minecraft 26.3 port. See PORT_26.3.md for the current checkpoint and PORT_26.1.2.md and PORT_26.2.md for prior results. PORT_1.21.3.md remains the historical 1.21.3 test report.

# Arduous: Realms of Fantasy v0.15.0-beta — build and verification
Date: 30 December 2026 (Australia/Brisbane)

## Release artifact
- Minecraft 1.21.1, NeoForge 21.1.268, Java 21.
- Java Gradle ModDev build: **PASS**, `BUILD SUCCESSFUL`; generated JAR validated against every source resource (0 mismatches).
- JAR SHA-256: `ad22cd60971329fc37d7b4e5e99d059d1d13d11464e76ef5765b2e0282f8b08e`.
- 40 biome registries, 30 wood species, 160 biome plants plus 30 hanging tendrils, 50 stone/crystal blocks, 810 block/item pairs, 50 configured natural formations and 3 world presets.
- 5,388 JSON files inspected and **15,787 integrity assertions: zero errors**.
- Verified 33 unique vanilla block-model parents exist in the actual 1.21.1 resource archive.
- Checked feature dependency order across 40 fantasy + 13 vanilla biomes: no cycle.
- Options datapack test: generated a valid ZIP, excluded selected fantasy/ocean biomes, set tree density to 0, adjusted plants/formation density and wrote dry-world noise override. Settings verified statically, not tested in a running dry world.

## Dedicated Linux server generation results
Seed 1234567. Clean temporary worlds using NeoForge 21.1.268 and Java 21. Offline localhost only for testing; production servers should use normal authenticated configuration.

| Preset | Startup | Saved biome-source entries | Native biome IDs | Ambient override |
|---|---|---:|---:|---|
| Complete Fantasy | PASS, Done (9.609s) | 40 | 40 | Base ambience |
| Mixed World | PASS, Done (11.021s), clean stop | 53 | 40 | Optional datapack accepted |
| Alien World | PASS, Done (7.352s), clean stop | 19 | 19 | Optional datapack accepted |

Complete Fantasy was launched via the mod development runtime using equivalent compiled classes/resources. Mixed and Alien were launched with the actual built mod JAR in mods/. The server loaded 1,920 recipes. No mod registry reload, worldgen, loot or recipe parsing error appeared in the logs. The isolated environment could not reach Mojang's public key service; the explicit offline smoke test continued. An initial custom test-launch command was missing the Minecraft classpath; correcting the test harness resolved it.

### Saved region inspection
These numbers count distinct biome/block IDs in successfully parsed chunk section palettes, not block quantities or exhaustive biome coverage. All 3 presets' saved level.dat files matched the expected source biome sets.
- Complete Fantasy: 49 saved chunks sampled, 40 custom block IDs and 8 custom biome IDs identified; examples include Spiritwood logs, leaves and tendrils, native terrain, reactive plants, Dreamwood and Opal Caverns.
- Mixed World: 841 saved chunks read, 33 custom block IDs and 7 custom biome IDs identified; the optional ambience datapack was enabled.
- Alien World: 841 saved chunks read, 40 custom block IDs and 9 custom biome IDs identified; the optional ambience datapack was enabled.
- Distinct biome sample counts are not proof all biomes were visited; complete biome discovery is in the user testing checklist.

## Optional ambience pack
- **PASS**: 40 biome overrides and 40 matching looped 14-second OGG files. All archive members verified; all clips decoded by FFprobe; duration checked. Datapack accepted on two fresh server worlds. Resource pack uses 1.21.1 format 34; datapack uses format 48.
- Four environmental source sections were generated successfully from a requested original non-musical ambient bed. One separate ambience generation was unavailable, so 40 unique profiles combine the successful take with the existing original procedural environment beds. These are mixed soundscapes, not 40 individually recorded nature soundtracks.
- Audio subjective realism and playback in the Minecraft client have not been verified; the generation returned a quiet ending and the segments were leveled/crossfaded. No replacement generation was attempted.
- Resource pack required on the client. The normal mod audio still works when both optional packs are absent.

## Not verified / beta risks
No graphical Minecraft client or live player testing was possible. Verify block model orientations, cutout textures, all recipe crafts, stripping, sapling growth, loot, reactive plants, light changes, audio playback, structures, new chunk performance and third-party mod compatibilities in a normal client. Native signs and boats, weather and wildlife and TerraBlender injection were not implemented. This is the v0.15 development checkpoint, not a complete v1.00 stable feature parity release.
