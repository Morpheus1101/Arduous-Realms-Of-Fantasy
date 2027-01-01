#!/usr/bin/env python3
"""Unit tests of the release verifier using temporary synthetic archives."""
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from verify_release import verify

META = """
modLoader="javafml"
loaderVersion="[10,)"
license="All Rights Reserved"
[[mods]]
modId="arduousfantasy"
version="1.0.0"
[[dependencies.arduousfantasy]]
modId="neoforge"
versionRange="[21.10.64,21.11)"
type="required"
side="BOTH"
[[dependencies.arduousfantasy]]
modId="minecraft"
versionRange="[1.21.10,1.21.11)"
type="required"
side="BOTH"
"""


class VerifyReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "build/libs").mkdir(parents=True)
        (self.root / "src/main/resources/assets").mkdir(parents=True)
        (self.root / "src/main/resources/assets/test.txt").write_bytes(b"art")
        (self.root / "LICENSE").write_bytes(b"All Rights Reserved")
        (self.root / "gradle.properties").write_text(
            "mod_version=1.0.0\nminecraft_version=1.21.10\n"
            "loader_version_range=[10,)\n"
            "neoforge_version_range=[21.10.64,21.11)\n"
            "minecraft_version_range=[1.21.10,1.21.11)\n", encoding="utf-8")
        self.jar = self.root / "build/libs/arduousfantasy-1.0.0-1.21.10.jar"
        self.entries = {
            "LICENSE": b"All Rights Reserved",
            "META-INF/neoforge.mods.toml": META.encode(),
            "assets/test.txt": b"art",
        }
        for name in ("ArduousFantasy", "Catalog", "CanopySupportDecorator", "RecipeViewerHints"):
            self.entries[f"com/arduous/fantasy/{name}.class"] = b"synthetic fixture"

    def write(self):
        with ZipFile(self.jar, "w") as archive:
            for name, data in self.entries.items():
                archive.writestr(name, data)

    def test_valid_fixture_and_checksum(self):
        self.write()
        self.assertEqual(verify(self.root, "v1.0.0"), self.jar)
        self.assertTrue(self.jar.with_suffix(".jar.sha256").is_file())

    def test_reject_version_mismatch(self):
        self.write()
        with self.assertRaisesRegex(ValueError, "does not match"):
            verify(self.root, "v1.0.1", False)

    def test_reject_modified_texture(self):
        self.entries["assets/test.txt"] = b"different"
        self.write()
        with self.assertRaisesRegex(ValueError, "modified packaged asset"):
            verify(self.root, write_checksum=False)

    def test_reject_game_test_leak(self):
        self.entries["com/arduous/fantasy/ArduousGameTests.class"] = b"test"
        self.write()
        with self.assertRaisesRegex(ValueError, "Development-only"):
            verify(self.root, write_checksum=False)

    def test_reject_game_test_instance_leak(self):
        self.entries["data/arduousfantasy/test_instance/wood_recipes.json"] = b"{}"
        self.write()
        with self.assertRaisesRegex(ValueError, "Development-only"):
            verify(self.root, write_checksum=False)

    def test_reject_incorrect_metadata(self):
        self.entries["META-INF/neoforge.mods.toml"] = META.replace('version="1.0.0"', 'version="0.0.0"').encode()
        self.write()
        with self.assertRaisesRegex(ValueError, "Wrong mod ID/version"):
            verify(self.root, write_checksum=False)

    def test_reject_licence_change(self):
        self.entries["LICENSE"] = b"other"
        self.write()
        with self.assertRaisesRegex(ValueError, "licence does not match"):
            verify(self.root, write_checksum=False)


if __name__ == "__main__":
    unittest.main()
