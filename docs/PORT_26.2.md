# Minecraft 26.2 native port — beta.1 — 2026-12-31

**Status: native build, both GameTest suites and isolated dedicated-server
world generation passed. Ready for manual client/pack testing; not a stable release.**

Base: user-supplied Minecraft 26.1.2 source archive (1.0.0-mc26.1.2-beta.1).
Target: Minecraft 26.2, NeoForge 26.2.0.95, mod version
1.0.0-mc26.2-beta.1. Git working branch: main exclusively.
No source commits, pushes, tags, or public releases have been made.

## Validated platform

| Component | Version |
|---|---|
| Minecraft | 26.2 |
| NeoForge | 26.2.0.95 |
| FancyModLoader | 11.0.16 |
| NeoForm | 26.2-2 |
| ModDevGradle | 2.0.152 |
| Gradle | 9.3.1 |
| Java | Eclipse Temurin 25.0.5.1+2 |
| Resource pack | 88.0 |
| Data pack | 107.1 |

The official [26.2 NeoForge MDK](https://github.com/NeoForgeMDKs/MDK-26.2-ModDevGradle/blob/main/gradle.properties),
[NeoForge artifact index](https://maven.neoforged.net/releases/net/neoforged/neoforge/26.2.0.95/),
[Gradle plugin portal](https://plugins.gradle.org/plugin/net.neoforged.moddev),
[Minecraft 26.2 release notes](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-2)
and [migration primer](https://docs.neoforged.net/primer/docs/26.2/) informed the port.
The actual downloaded development artifacts, runtime log and server version.json
confirmed the versions, formats, and Java requirement.

## Migration changes

- Updated Minecraft and NeoForge dependency ranges, mod version, separate
  optional data/resource pack metadata, world-options ZIP generation,
  release-verifier fixtures and current documentation. The combined
  NeoForge mod pack remains description-only.
- Migrated tooltip colours to Style.withColor using the exact previous
  RGBs (green, dark aqua, grey); extended the existing native item-model
  GameTest to verify all three colour paths.
- Fixed a compile error in the native reactive-plant test: 26.2 vanilla
  now registers the pig under EntityTypes.PIG rather than EntityType.PIG.
  The actual mod's production Java compiled with the Style change.
- Updated the vanilla overworld noise-settings template from the actual
  26.2 development server JAR: current final-density function and fallback
  surface-rule encoding/logic. Preserved the original Arduous biome-specific
  surface overlay exactly at the same sequence position; all preset climate
  parameters, placed/configured features, vegetation, trees, recipes,
  structure tags, and biome definitions remain unchanged. All 37 tree
  definitions already supply the now-required below_trunk_provider.
- Kept the previous selected-biome and spawn behaviour (e.g. no new
  explicit Sulfur Caves climate cells or nautilus spawn injection).
  The new vanilla runtime and terrain router may change future chunks
  relative to existing saves.
- Added three world-options tests to CI (all three preset ZIPs, data pack
  format, dry-world/exclusion handling, density and fixed per-patch scatter).
  Preserved the two eight-test native suites and production JAR exclusions.
- Fixed obsolete Java 21 README instruction and updated active docs to
  the user's Windows directory/JDK; historical port reports are retained.

## Environment recovery

The workspace initially had only Java 21 and no Gradle distribution.
Installed user-level Eclipse Temurin JDK 25.0.5.1, with official archive
SHA-256 verified. The uploaded Gradle 9.3.1 binary ZIP exactly matched the
project's pinned SHA-256 checksum. Installed it in the wrapper cache.
Configured the permitted workspace network proxy and both of its trusted
certificates for Java/Gradle. Plugin, NeoForge and NeoForm dependencies then
resolved normally. The first native build downloaded and prepared the
Minecraft/NeoForge development classes (7,055 Java source files).
The standard proxy configuration lives outside project source and is not
included in the deliverable.

## Actual local results

| Check | Result |
|---|---|
| Baseline resource checks | PASS |
| Offline 26.2 resource validation | PASS: 6,205 JSON resources, 18,790 integrity assertions, zero errors |
| Recipe/model/hint checks | PASS: 630 native recipes, 810 item models/names, 296 source hints |
| Release verifier unit tests | PASS: 7/7 synthetic fixture tests |
| World-options generator tests | PASS: 3/3, including all 3 presets |
| Worldgen regeneration | PASS: 531 JSON definitions semantically identical to checked-in output |
| Dependency-free canopy test with real JDK 25 | PASS |
| 26.2 vanilla feature ID and order graph | PASS: no missing vanilla placed-feature IDs; mixed 53, fantasy 40, alien 19 biomes, no cycles |
| Native clean check build | PASS (first 3m 41s, final cached build 20s) |
| Actual production JAR verification | PASS: 6,967 byte-matched resources, correct identity/version/ranges, exact licence, no test files |
| Native Minecraft GameTests — base | PASS: 8/8, zero optional ambience overrides |
| Native Minecraft GameTests — optional ambience | PASS: 8/8, 40 optional ambience overrides |
| Isolated dedicated development server | PASS: reached Done in 2.852s, fresh Complete Fantasy seed 1234567 |
| Saved world inspection | PASS: 40/40 fantasy preset biomes, optional pack enabled, 529 chunks, 8 observed fantasy biome IDs, 17 observed custom block IDs |
| Production JAR checksum after tests | PASS |
| Client rendering, audio and JEI/REI | Pending manual testing |
| Authenticated multiplayer and extended performance | Pending manual testing |

Both GameTest XML reports contain eight cases and zero failures/errors.
The headless GameTest and dedicated-server runs excluded the unnecessary
client-only asset download task, using the already obtained asset-index
metadata for Gradle run preparation. No claim is made that the full client
asset collection is installed or that client rendering has been tested.

The separate server ran offline on 127.0.0.1 only, with the user's explicit
permission for EULA acceptance in a disposable workspace. It saved all
dimensions before the session was interrupted (the Gradle console did not
forward the stop command). Saved NBT was inspected successfully. The
authentication public-key fetch and LAN pinger logged network warnings,
as expected for this restricted local-only test, and ordinary command
ambiguity/terminal warnings appeared. No such warnings prevented the
server reaching Done or generating and saving chunks. Do not disable
online-mode for production servers.

## Content retention

All 40 custom biome definitions, 30 wood families, 37 configured trees,
810 block/item pairs, 630 recipes, 296 natural-resource hints, 3 world
presets, custom formations, ore references and original environmental
sound assets remain. Compared against the untouched baseline archive:
4,935 base assets, 2,030 of 2,031 data resources (the intentionally refreshed
noise settings), 9 GameTest resources, 11 of 12 worldgen templates (the
intentionally refreshed overworld template), 40 optional biome overrides,
41 optional resource-pack assets, and the original licence are byte-identical.
There are no removed source files.

## Release candidate

Expected local Windows path after building in the user's main checkout:

`D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\26.2\build\libs\arduousfantasy-1.0.0-mc26.2-beta.1.jar`

Verified JAR SHA-256:
`8993b8c44ab14f93db49f503c6816620d9b14293ecd1e94d3f64fa22bffbcfa9`

Use the patch only against the matching clean 26.1.2 source on main.
The source ZIP can also be used independently. Do not put source ZIPs in
mods/. Keep existing-version backups, use a clean 26.2/NeoForge 26.2.0.95
test client with JDK 25, and complete docs/TESTING.md. If another build
changes the JAR, verify its checksum again. No public upload or Git push
has been performed.
