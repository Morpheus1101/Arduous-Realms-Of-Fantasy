# Minecraft 1.21.3 compatibility port

Base: official v1.0.0 source, commit `9f0bad5` (Minecraft 1.21.1).
Target: Minecraft 1.21.3, NeoForge 21.3.100, FML 5.0.8, JDK 21,
ModDevGradle 2.0.152, Gradle 8.12.1. Suggested release:
`1.0.0-mc1.21.3-beta.1`. No registry ID, texture, sound clip, wood output,
tree height, preset climate mapping or licence changes.

## Changes

- Registry-aware block and item construction sets required resource keys, retaining the translated block description prefix.
- Updated neighbor-shape scheduling, inclusive build-height bounds and registry/recipe access to Minecraft 1.21.3 APIs.
- All 630 native recipes use the new direct ingredient ID syntax; existing results, counts, layouts and recipe IDs are unchanged.
- The 40 core biomes and 40 ambience overrides use flat carver lists. Updated generators, validation, and pack versions (resource 42, data 57).
- Parchment mappings remain optional; pinned to the published Minecraft 1.21.3 version 2024.12.07.
- GitHub Actions retains offline validation, production build verification, and six GameTests; only test logs are uploaded, not JARs or GitHub releases.

## Verified in the development environment

- Clean Gradle check/build: PASS.
- All 6,157 production resources byte-matched; metadata, proprietary licence, JAR integrity and test exclusion: PASS.
- 5,395 JSON resources, 15,644 integrity assertions, zero errors; includes 40 optional biome overlays, all audio references, and pack formats.
- 630 unique native crafting recipes and 810 item models/translations, 296 source hints: PASS.
- Offline canopy geometry and six release-verifier unit tests: PASS.
- Native Minecraft 1.21.3 NeoForge 21.3.100: all six GameTests passed, including actual crafting, configured trees, two growth modes, normal decay, and actual feature-order validation for three world presets.
- Fresh dedicated development server, Complete Fantasy preset, seed 1234567: reached Done; saved 49 readable chunks containing 8 distinct custom biome IDs and 40 distinct custom block palette IDs. The persisted preset contains exactly all 40 Arduous biomes. The optional ambience datapack was enabled after mod_data in the saved pack list. The isolated test server was stopped after checking its saved files.
- The flat GameTest runner enables all packs in its own order; an extra attempt with the ambience ZIP present still tested base sound IDs (not proof of optional override precedence). The normal dedicated server was explicitly started with the correct pack order and verified the pack was active without registry load errors.

The development server was run on localhost only without authenticated players; the sandbox could not reach Mojang's public-key endpoint and reported the expected network warning. No authentication service, client rendering, client sound playback, JEI/REI installation, Burnt/Blockpilot or WolfPack 1.21.3 compatibility has been established. Multi-hour performance, existing-world upgrades and every biome's actual terrain have not been tested. Treat this as a compatibility beta until local client and modpack testing passes.

Use a clean world for first testing, preserve the 1.21.1 v1.0.0 tag and use `main` for ongoing 1.21.3 development from the dedicated 1.21.3 checkout. Build and upload to CurseForge manually; do not publish compiled mods to GitHub.
