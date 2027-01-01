#!/usr/bin/env python3
"""Verify a built release against the checked-in resources and version settings."""
import argparse
import hashlib
from pathlib import Path
import re
import tomllib
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION_PATTERN = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_properties(path):
    properties = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "!")):
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        require(key not in properties, f"Duplicate property: {key}")
        properties[key] = value
    return properties


def verify(root, tag=None, write_checksum=True):
    properties = read_properties(root / "gradle.properties")
    version = properties["mod_version"]
    require(VERSION_PATTERN.fullmatch(version), f"Invalid mod version: {version}")
    if tag is not None:
        require(tag == "v" + version, f"Tag {tag!r} does not match gradle.properties: v{version}")
    jar = root / "build/libs" / f"arduousfantasy-{version}-{properties['minecraft_version']}.jar"
    require(jar.is_file(), f"Missing expected JAR: {jar}")
    resources = root / "src/main/resources"
    with ZipFile(jar) as archive:
        require(archive.testzip() is None, "Corrupt entries in JAR")
        entries = archive.namelist()
        names = set(entries)
        require(len(entries) == len(names), "Duplicate JAR entries")
        wrong = [n for n in names if n.startswith(("com/arduous/fantasy/ArduousGameTests", "com/arduous/fantasy/PlankRecipeTests", "com/arduous/fantasy/TerrainTests", "com/arduous/fantasy/FurnitureConfigTests")) or
                 n.startswith("com/arduous/fantasy/PlankRecipeTests") or
                 n == "data/arduousfantasy/structure/test_arena.nbt" or
                 n.startswith("data/arduousfantasy/test_instance/")]
        require(not wrong, f"Development-only tests leaked into runtime JAR: {wrong}")
        for cls in ("ArduousFantasy", "Catalog", "CanopySupportDecorator", "RecipeViewerHints"):
            require(f"com/arduous/fantasy/{cls}.class" in names, f"Missing class {cls}")
        require(archive.read("LICENSE") == (root / "LICENSE").read_bytes(), "JAR licence does not match root LICENSE")
        metadata = tomllib.loads(archive.read("META-INF/neoforge.mods.toml").decode("utf-8"))
        require(metadata["modLoader"] == "javafml" and metadata["loaderVersion"] == properties["loader_version_range"],
                "Incorrect mod loader metadata")
        require(metadata["license"] == "All Rights Reserved", "Incorrect mod licence")
        require(len(metadata["mods"]) == 1, "Unexpected mod registrations")
        mod = metadata["mods"][0]
        require(mod["modId"] == "arduousfantasy" and mod["version"] == version, "Wrong mod ID/version")
        expected = {
            "minecraft": properties["minecraft_version_range"],
            "neoforge": properties["neoforge_version_range"],
        }
        dependencies = [d for d in metadata["dependencies"]["arduousfantasy"] if d["type"] == "required"]
        require(len(dependencies) == len(expected) and
                {d["modId"]: d["versionRange"] for d in dependencies} == expected and
                all(d["type"] == "required" and d["side"] == "BOTH" for d in dependencies),
                "Unexpected mod dependencies or version ranges")
        checked = 0
        for source in sorted(resources.rglob("*")):
            if not source.is_file():
                continue
            name = source.relative_to(resources).as_posix()
            if name == "META-INF/neoforge.mods.toml":
                continue
            require(name in names and archive.read(name) == source.read_bytes(), f"Missing/modified packaged asset: {name}")
            checked += 1
        require(checked > 0, "No resources verified")
    digest = hashlib.sha256(jar.read_bytes()).hexdigest()
    if write_checksum:
        jar.with_suffix(".jar.sha256").write_text(f"{digest}  {jar.name}\n", encoding="ascii")
    print(f"PASS: {jar.name}; {checked:,} byte-matched resources, release metadata, licence, no dev tests.")
    print(f"SHA-256: {digest}")
    return jar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Require a matching Git tag, e.g. v1.0.0")
    args = parser.parse_args()
    try:
        verify(ROOT, args.tag)
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"Release verification failed: {exc}\n")


if __name__ == "__main__":
    main()
