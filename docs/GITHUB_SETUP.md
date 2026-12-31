# Minecraft 26.3 Git setup

The original source/tag `v1.0.0` targets Minecraft 1.21.1. Keep that tag intact. The current development branch is `main` on the existing Arduous-Realms-Of-Fantasy repository. Publish compiled mods only on CurseForge.

Clone into the updated Windows working directory (destination must be empty or absent):

```bash
cd "/d/Minecraft Mod Dev/Arduous Realms Of Fantasy"
git clone --branch main https://github.com/Morpheus1101/Arduous-Realms-Of-Fantasy.git "26.3"
cd "/d/Minecraft Mod Dev/Arduous Realms Of Fantasy/26.3"
git rev-parse --show-toplevel
git status
```

After the compatibility port is committed, use this directory for all 26.3 source updates. Do not apply the port patch again after main contains it.

```bash
cd "/d/Minecraft Mod Dev/Arduous Realms Of Fantasy/26.3"
git pull --ff-only origin main
export JAVA_HOME="/c/Program Files/Java/jdk-25.0.5.1"
export PATH="$JAVA_HOME/bin:$PATH"
./gradlew clean check build
python tools/verify_release.py
./gradlew -PgameTests=true runGameTestServer
```

Java 25 must be installed as a full JDK and detectable by Gradle. These shell-local variables leave the system default Java unchanged. See DEVELOPMENT.md for additional checks. Commit only source, not JARs, build outputs, test data, credentials or patch downloads. Push commits to `origin main`; no GitHub release or compiled artifact upload is required.

The other 1.21.1, 1.21.3, 1.21.4, 1.21.8, 1.21.10 and 26.1.2 and 26.2 checkouts are historical: do not independently develop or pull main into those checkouts if you want to preserve their version-specific source.
