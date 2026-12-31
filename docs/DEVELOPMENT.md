# Development, automated tests and releases

This compatibility beta targets Minecraft 26.3, NeoForge 26.3.0.119, FML 12.0.17, ModDevGradle 2.0.152, Gradle 9.3.1 and Java 25. The production build and both eight-test native GameTest suites passed; see PORT_26.3.md for the detailed results. Registry IDs, recipes, textures, canopy geometry, licence and custom terrain overlay are retained; the vanilla terrain baseline matches 26.3. The mod is a hidden combined pack in NeoForge (description-only pack metadata); separate resource and data packs declare exact 97.1 and 121.0 ranges. The Gradle distribution checksum is pinned to the official 9.3.1 binary archive checksum.

## Build and version

Run commands from the Minecraft 26.3 Git source root, `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy\26.3` (`git rev-parse --show-toplevel`), not the Minecraft server/modpack instance directory or the outer 1.21.1 checkout.

On Windows, if Java 27 is the system default, choose a supported build JVM for the *current Git Bash session*. Install a 64-bit full JDK 25 and set JAVA_HOME to its actual installation directory for the current Git Bash session. Java 22 and 21 cannot compile this Minecraft version.

```bash
export JAVA_HOME="/c/Program Files/Java/jdk-25.0.5.1"
export PATH="$JAVA_HOME/bin:$PATH"
./gradlew clean build
```

Linux: run `./gradlew clean build` with a JDK 25 available.

To change version, edit just `mod_version` in `gradle.properties`, e.g. `mod_version=1.0.0-mc26.3`. No edit to the resource TOML is required: Gradle expands the placeholders in the packaged copy. Do not change the mod ID. The output is `build/libs/arduousfantasy-<version>.jar`.

Minecraft 26.1 and later use official unobfuscated names. The obsolete optional Parchment setting was removed; automatic JDK provisioning, Maven publishing and remote update notifications remain disabled.

## Repeatable offline validation

Requires Python 3.11 or later, a JDK 25, and Pillow. From the source root:

```bash
python -m pip install Pillow==13.0.0
python tools/validate.py
python tools/generate_recipe_viewer_hints.py --check
python tools/test_canopy_support.py
python tools/test_verify_release.py
python tools/test_world_options.py
```

After the normal production build, run:

```bash
python tools/verify_release.py
```

This checks JAR identity, dependency ranges, the exact root licence, runtime classes, all packaged assets byte-for-byte, and the absence of GameTest-only files. It writes a SHA-256 checksum beside the verified mod. For a tagged release, pass `--tag v1.0.0-mc26.3` (replace the value with the actual tag). A mismatch is an error rather than silently changing the version.

## Native Minecraft GameTests

Eight required tests run in a dedicated Minecraft server process:
- Every wood family: single-log/wood/root/branch plank outputs and horizontal/vertical branch/root recipes, using the real loaded recipe manager. Also checks cooking-fuel components, all 60 axis-preserving axe transforms, double-slab/door drops and sheared leaf drops.
- All 37 normal and giant native feature entries, wood and foliage species, and registered canopy-support decorators.
- Single Ivorywood sapling growth.
- Four matching Luminwood saplings forming a giant tree, with natural, supported foliage.
- Natural leaf decay after its supporting log is removed, and persistence of player-placed leaves.
- All 810 item model components, translated names, and expected biome-source / giant-sapling tooltips via the native item tooltip path.
- Reactive spiral/sporepod activation and reset using the current entity-inside callback.
- All 40 registered biomes, all three world presets, real feature ordering, atmosphere and particle environment attributes, and exact base/optional biome ambience references.

```bash
./gradlew -PgameTests=true runGameTestServer
```

Linux: `./gradlew -PgameTests=true runGameTestServer`. The game runs in the ignored `run-gametest/` directory; do not copy a production world into it. NeoForge's development GameTest server runs the eight registry-backed test instances selected by `arduousfantasy:*`, writes `run-gametest/test-results.xml`, and exits. Check `run-gametest/logs/latest.log` for `All 8 required tests passed :)`. A nonzero exit or missing completion message is a failure. A regular build excludes the test Java files, NBT structure, and test-instance JSON registrations; the JAR also explicitly excludes them even if the test flag is enabled.

For the optional ambience regression pass, point at the standalone datapack directory or ZIP (the client resource pack is not a server datapack):

```bash
./gradlew -PgameTests=true -PgameTestPack=addons/realistic-ambience/datapack runGameTestServer
```

The test-only pack finder ensures the optional pack is loaded after mod_data, because the native GameTest launcher otherwise enumerates file packs before that built-in pack. The separate `run-gametest-ambience/` run must pass all eight tests and report 40 optional ambience overrides. The ordinary run explicitly expects zero optional overrides. GitHub Actions runs both suites and retains their logs only.

This covers representative growth and deterministic gameplay. It does not replace visual, long-duration worldgen, multiplayer, JEI/REI or other mod compatibility tests.

## Optional local Blockpilot and Burnt tests

Blockpilot and Burnt are not required dependencies. If matching Minecraft 26.3 NeoForge versions exist, install them in a **separate WolfPack testing client** (and Burnt on that isolated server if testing multiplayer), start Minecraft and join a disposable world. From the Git source root:

```powershell
.\tools\blockpilot_smoke.ps1 -InstanceDir "D:\Path\To\WolfPack Testing"
```

Use your actual CurseForge instance folder, not its mods folder. This read-only connection probe saves status, surroundings and inventory output under `build/test-reports/blockpilot-smoke.txt`; it does not create fires or claim gameplay tests have passed. For subsequent Burnt tests, compare behaviour with Burnt disabled and enabled: ordinary and giant crowns, leaf decay after support loss, wet/dry biome effects, decorative wood blocks, rebuilt textures, and server tick performance. Use a sacrificial world; never run destructive automation on a production world.

## GitHub Actions and release control

The checked-in `.github/workflows/build.yml` runs resource and Java planner tests, builds and verifies the production JAR in the temporary runner workspace, and runs eight native GameTests on pushes, pull requests, version tags and manual workflow runs. GameTest logs alone are retained for debugging. The workflow does not upload the mod JAR or checksum, create GitHub releases, or publish to any external service.

Once validated on GitHub and in-game, change the version in `gradle.properties` and commit it. To prepare an official 1.0.0-mc26.3 release (example only):

```powershell
git add gradle.properties
git commit -m "Release 1.0.0 for Minecraft 26.3"
git push origin main
git tag -a v1.0.0-mc26.3 -m "Minecraft 26.3 release"
git push origin v1.0.0-mc26.3
```

The version tag must exactly match `mod_version`, including any beta suffix. Tags record verified source checkpoints only. Once GitHub Actions passes, build the JAR locally at the matching version, run `python tools/verify_release.py --tag v1.0.0-mc26.3` (using the correct tag), and manually upload the verified JAR to **CurseForge only**. Do not create or publish GitHub releases containing compiled mods. Delete any previous draft releases and compiled-mod workflow artifacts after keeping a local copy, and retain the existing Git tags and test logs. A public Git repository still permits access to source code and its history; restricting source access separately requires a private repository.

Original project infrastructure was independently adapted after assessing the MMD template's development practices; the template's project IDs, source, upload secrets, licence and toolchain upgrades were not imported.
