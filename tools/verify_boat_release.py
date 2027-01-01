#!/usr/bin/env python3
"""Check compiled boat release, resources, and test-only exclusion."""
import json,sys,tomllib
from zipfile import ZipFile
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
jar=Path(sys.argv[1])
res=ROOT/'src/main/resources'
cat=json.loads((ROOT/'docs/catalog.json').read_text())
boats=cat['registered_boat_items']
assert len(boats)==60 and len(cat['woods'])==30
with ZipFile(jar) as z:
    assert not z.testzip()
    names=set(z.namelist())
    assert not any('PlankRecipeTests' in f or 'ArduousGameTests' in f or 'TerrainTests' in f or '/test_instance/' in f or f.endswith('/test_arena.nbt') for f in names)
    assert 'com/arduous/fantasy/FantasyBoats.class' in names
    assert ('com/arduous/fantasy/FantasyBoatClient.class' in names or 'META-INF/enumextensions.json' in names)
    for item in boats:
        for file in [f'data/arduousfantasy/recipe/{item}.json',f'assets/arduousfantasy/models/item/{item}.json',f'assets/arduousfantasy/textures/item/{item}.png',f'data/arduousfantasy/advancement/recipes/transportation/{item}.json']:
            assert file in names and z.read(file)==(res/file).read_bytes(),file
    assert 'data/arduousfantasy/recipe/oak_sign_from_fantasy_planks.json' in names
    for w in cat['woods']:
        for kind in ['boat','chest_boat']:
            file=f'assets/arduousfantasy/textures/entity/{kind}/{w["id"]}.png'
            assert file in names and z.read(file)==(res/file).read_bytes(),file
    assert z.read('LICENSE')==(ROOT/'LICENSE').read_bytes()
    meta=tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode('utf-8'))
    assert meta['mods'][0]['modId']=='arduousfantasy'
    minecraft_version = next(line.split('=',1)[1].strip() for line in (ROOT/'gradle.properties').read_text().splitlines() if line.startswith('minecraft_version='))
    assert jar.name == 'arduousfantasy-'+meta['mods'][0]['version']+'-'+minecraft_version+'.jar'
    assert meta['license']=='All Rights Reserved'
    deps={d['modId']:d for d in meta['dependencies']['arduousfantasy']}
    assert set(deps)=={'minecraft','neoforge','skysgrassslabs','skysterrainsmoother'}
    assert all(deps[n]['type']=='required' and deps[n]['side']=='BOTH' for n in ('minecraft','neoforge'))
    assert all(deps[n]['type']=='optional' and deps[n]['side']=='BOTH' and deps[n]['ordering']=='AFTER' and deps[n]['versionRange']=='[0,)' for n in ('skysgrassslabs','skysterrainsmoother'))
    source_metadata=res/'META-INF/neoforge.mods.toml'
    if '${mod_version}' not in source_metadata.read_text():
        assert z.read('META-INF/neoforge.mods.toml')==source_metadata.read_bytes()
    for source in res.rglob('*'):
        if source.is_file() and source!=source_metadata:
            name=source.relative_to(res).as_posix()
            assert name in names and z.read(name)==source.read_bytes(), name
print(f'PASS: {jar.name}: 60 boats, all models/textures/recipes/unlocks, license and no development tests; SHA256 {sha256(jar.read_bytes()).hexdigest()}')
