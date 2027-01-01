#!/usr/bin/env python3
"""Verify palette assets, loot, identities, tool targets and native crop tags."""
from pathlib import Path
import json
from PIL import Image
root=Path(__file__).resolve().parents[1]
r=root/'src/main/resources';a=r/'assets/arduousfantasy';d=r/'data/arduousfantasy'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
ns='arduousfantasy:'
v=next(l.split('=',1)[1].strip() for l in (root/'gradle.properties').read_text().splitlines() if l.startswith('minecraft_version='))
catalog=read(root/'docs/catalog.json')
farms=catalog['farmland_blocks']; assert len(farms)==35 and set(farms)==set(catalog['surface_blocks'])
ids={ns+x for x in farms.values()}
for path in [d/'tags/block/farmland.json',d/'tags/item/farmland.json',d/'tags/block/surface_terrain.json',r/'data/minecraft/tags/block/mineable/shovel.json']:
    assert ids <= set(read(path)['values']), path
for t in ['dirt','stone_ore_replaceables','slabs']:
    assert not ids.intersection(read(r/f'data/minecraft/tags/block/{t}.json')['values']), t
if v.startswith('26.'):
    for t in ['supports_crops','grows_crops','supports_vegetation']:
        assert ids <= set(read(r/f'data/minecraft/tags/block/{t}.json')['values'])
for biome,f in farms.items():
    data=catalog['surface_blocks'][biome]
    assert f==biome+'_farmland' and f in catalog['registered_blocks']
    state=read(a/'blockstates'/f'{f}.json')['variants']
    assert set(state)=={f'moisture={i}' for i in range(8)}
    for i in range(8):assert state[f'moisture={i}']['model']==ns+'block/'+f+('_moist' if i==7 else '')
    for s in ['', '_moist']:
        assert Image.open(a/'textures/block'/f'{f+s}.png').size==(16,16)
        model=read(a/'models/block'/f'{f+s}.json')
        assert model['textures']['top']==ns+'block/'+f+s
        assert all(x.startswith(ns+'block/'+data['dirt']) for k,x in model['textures'].items() if k!='top')
    assert Image.open(a/'textures/block'/f'{f}.png').tobytes()!=Image.open(a/'textures/block'/f'{f}_moist.png').tobytes()
    assert read(d/'loot_table/blocks'/f'{f}.json')==read(d/'loot_table/blocks'/f'{data["dirt"]}.json')
    assert 'block.arduousfantasy.'+f in read(a/'lang/en_us.json')
    assert read(a/'models/item'/f'{f}.json')['parent']==ns+'block/'+f
if v=='26.3':
    transforms=read(r/'data/neoforge/data_maps/block/transformables.json')['values']
    hoes={src:e['transformers']['minecraft:hoe'] for src,e in transforms.items() if 'minecraft:hoe' in e.get('transformers',{})}
    assert len(hoes)==70
    assert len([e for e in transforms.values() if e.get('transformer')=='minecraft:axe'])==60
    for biome,f in farms.items():
        for k in ['grass','dirt']:
            source=ns+catalog['surface_blocks'][biome][k]; e=hoes[source]
            rule=e['block_state_provider']['rules'][0]
            assert rule['then']=={'id':ns+f,'properties':{'moisture':'0'}}
            assert {'type':'minecraft:matching_blocks','blocks':source} in rule['if_true']['predicates']
            assert {'type':'minecraft:matching_block_tag','offset':[0,1,0],'tag':'minecraft:air'} in rule['if_true']['predicates']
            assert e['disallowed_faces']==['down'] and e['item_damage_per_use']==1
print('PASS: all 35 farmland palettes, 280 moisture model states, matching loot, shovel/crop tags and native hoe mappings.')
