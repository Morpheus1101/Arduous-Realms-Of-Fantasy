#!/usr/bin/env python3
"""Regression checks for generated 26.3 world-options datapacks (no Minecraft)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'src/main/resources/data/arduousfantasy'
WORLD_OPTIONS = ROOT / 'tools/world_options.py'

class WorldOptionsTests(unittest.TestCase):
    def generate(self, path, *args):
        subprocess.run([sys.executable, str(WORLD_OPTIONS), '--output', str(path), *args],
                       capture_output=True, check=True)
        with ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            return {name: json.loads(archive.read(name)) for name in archive.namelist()}

    def test_three_presets_and_format(self):
        with tempfile.TemporaryDirectory() as directory:
            for preset in ('mixed', 'fantasy', 'alien'):
                with self.subTest(preset=preset):
                    payload = self.generate(Path(directory) / f'{preset}.zip', '--preset', preset)
                    pack = payload['pack.mcmeta']['pack']
                    self.assertEqual(pack['min_format'], [121, 0])
                    self.assertEqual(pack['max_format'], [121, 0])
                    self.assertNotIn('pack_format', pack)
                    path = f'worldgen/world_preset/{preset}.json'
                    self.assertEqual(payload['data/arduousfantasy/' + path],
                                     json.loads((DATA / path).read_text()))
                    self.assertEqual(len(payload), 2)

    def test_dry_world_preserves_biomes_and_router(self):
        with tempfile.TemporaryDirectory() as directory:
            payload = self.generate(Path(directory) / 'dry.zip', '--preset', 'fantasy',
                                    '--dry-world', '--disable', 'phantom_marsh')
            prefix = 'data/arduousfantasy/worldgen/'
            preset = payload[prefix + 'world_preset/fantasy.json']
            rows = preset['dimensions']['minecraft:overworld']['generator']['biome_source']['biomes']
            catalog = json.loads((ROOT / 'docs/catalog.json').read_text())
            forbidden = {'arduousfantasy:' + b['id'] for b in catalog['biomes'] if b['type'] == 'ocean'}
            forbidden.add('arduousfantasy:phantom_marsh')
            self.assertTrue(rows)
            self.assertFalse({row['biome'] for row in rows} & forbidden)
            original = json.loads((DATA / 'worldgen/noise_settings/fantasy.json').read_text())
            original.update(sea_level=-64, default_fluid='minecraft:air')
            original.pop('aquifers',None)
            self.assertEqual(payload[prefix + 'noise_settings/fantasy.json'], original)

    def test_density_preserves_plant_scatter(self):
        with tempfile.TemporaryDirectory() as directory:
            payload = self.generate(Path(directory) / 'dense.zip', '--plant-density', '2')
            path = 'worldgen/placed_feature/luminescent_wilds_bloom.json'
            base = json.loads((DATA / path).read_text())
            changed = payload['data/arduousfantasy/' + path]
            base['placement'][0]['count'] *= 2
            self.assertEqual(changed, base)
            payload = self.generate(Path(directory) / 'zero.zip', '--plant-density', '0')
            disabled = payload['data/arduousfantasy/' + path]
            self.assertEqual(disabled['placement'][0], {'type': 'minecraft:count', 'count': 0})
            self.assertEqual(disabled['placement'][1:], json.loads((DATA / path).read_text())['placement'])

    def test_formation_height_uses_flat_feature_registry(self):
        with tempfile.TemporaryDirectory() as directory:
            payload=self.generate(Path(directory)/'tall.zip','--formation-height','2')
            path='worldgen/feature/luminescent_wilds_formation.json'
            original=json.loads((DATA/path).read_text())
            original['size']=min(110,original['size']*2)
            self.assertEqual(payload['data/arduousfantasy/'+path],original)
            self.assertFalse(any('/configured_feature/' in p for p in payload))

if __name__ == '__main__':
    unittest.main()
