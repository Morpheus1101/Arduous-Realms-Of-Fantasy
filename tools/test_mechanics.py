"""Verify all biome path assets, compatibility tags and native recycling/fire definitions."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'src/main/resources'; A=R/'assets/arduousfantasy'; D=R/'data/arduousfantasy'
def read(p): return json.loads(p.read_text(encoding='utf8'))
def ids(p): return set(read(p)['values'])
ns='arduousfantasy:'
c=read(ROOT/'docs/catalog.json')
v=next(l.split('=',1)[1].strip() for l in (ROOT/'gradle.properties').read_text().splitlines() if l.startswith('minecraft_version='))
paths=c['dirt_paths']; assert len(paths)==35 and len(c['native_flammability'])==722 and len(c['native_composting'])==250
for biome,p in paths.items():
    soil=c['surface_blocks'][biome]['dirt']
    for f in [A/'blockstates'/f'{p}.json',A/'models/block'/f'{p}.json',A/'models/item'/f'{p}.json',A/'textures/block'/f'{p}.png',D/'loot_table/blocks'/f'{p}.json']: assert f.is_file(),f
    assert read(D/'loot_table/blocks'/f'{p}.json')==read(D/'loot_table/blocks'/f'{soil}.json')
    assert ns+p in ids(R/'data/minecraft/tags/block/mineable/shovel.json')
    for tag in ['animals_spawnable_on','foxes_spawnable_on','frogs_spawnable_on','parrots_spawnable_on','rabbits_spawnable_on','wolves_spawnable_on','valid_spawn','sniffer_diggable_block']:
        assert ns+c['surface_blocks'][biome]['grass'] in ids(R/'data/minecraft/tags/block'/f'{tag}.json'),tag
    assert ns+soil in ids(R/'data/minecraft/tags/block'/('convertible_to_mud.json' if v=='26.3' else 'convertable_to_mud.json'))
    assert ns+c['farmland_blocks'][biome] in ids(R/'data/c/tags/block/villager_farmlands.json')
if v=='26.3':
    vals=read(R/'data/neoforge/data_maps/block/flammable.json')['values']
    assert vals=={ns+k:{'ignite_odds':a,'burn_odds':b} for k,(a,b) in c['native_flammability'].items()}
    transforms=read(R/'data/neoforge/data_maps/block/transformables.json')['values']
    for biome,p in paths.items():
        for source in c['surface_blocks'][biome]['grass'],c['surface_blocks'][biome]['dirt']:
            assert set(transforms[ns+source]['transformers'])=={'minecraft:hoe','minecraft:shovel'}
        assert transforms[ns+p]['transformer']=='minecraft:hoe'
else:
    assert read(R/'data/neoforge/data_maps/item/compostables.json')['values']=={ns+k:v for k,v in c['native_composting'].items()}
assert len(c['native_decorative_fuels'])==120
if v!='26.3':
    assert read(R/'data/neoforge/data_maps/item/furnace_fuels.json')['values']=={ns+k:{'burn_time':ticks} for k,ticks in c['native_decorative_fuels'].items()}
print('PASS: all 35 native path families, spawn/soil tags, 722 flammability and 250 compost definitions.')
