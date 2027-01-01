#!/usr/bin/env python3
"""Offline integrity checks; not a replacement for a Minecraft registry boot."""
from pathlib import Path
from collections import defaultdict
import json,re,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'src/main/resources';A=R/'assets/arduousfantasy';D=R/'data/arduousfantasy'
catalog=json.loads((ROOT/'docs/catalog.json').read_text());blocks=set(catalog['registered_blocks']);boat_items=set(catalog['registered_boat_items']);walls=set(catalog["registered_wall_blocks"]);all_items=(blocks-walls)|boat_items;errors=[];checks=0
def require(cond,msg):
 global checks
 checks+=1
 if not cond:errors.append(msg)
docs={}
for p in R.rglob('*.json'):
 try:docs[p]=json.loads(p.read_text())
 except Exception as e:errors.append(str(p)+': '+str(e))
def has(p):return p in docs
def walk(x):
 if isinstance(x,dict):
  for k,v in x.items():
   yield k,v;yield from walk(v)
 elif isinstance(x,list):
  for v in x:yield from walk(v)
def modname(x):return isinstance(x,str) and x.startswith('arduousfantasy:')
def suffix(x):return x.split(':',1)[1]
lang=docs[A/'lang/en_us.json']
for item in sorted(boat_items):
 require('item.arduousfantasy.'+item in lang,'Missing boat language '+item)
 require((A/'models/item'/f'{item}.json').is_file(),'Missing boat model '+item)
 require((A/'textures/item'/f'{item}.png').is_file(),'Missing boat icon '+item)
for b in sorted(blocks-walls):
 for p in [A/'blockstates'/f'{b}.json',A/'models/item'/f'{b}.json',A/'items'/f'{b}.json',D/'loot_table/blocks'/f'{b}.json']:
  require(has(p),'Missing '+str(p.relative_to(R)))
 require('block.arduousfantasy.'+b in lang,'Missing lang '+b)
 require(docs.get(A/'items'/f'{b}.json')=={'model':{'type':'minecraft:model','model':'arduousfantasy:item/'+b}},f'{b}: invalid 26.3 item definition')
require({p.stem for p in docs if p.parent==A/'items'}==all_items,'Item definition registry coverage mismatch')
for b in sorted(walls):
 require(has(A/'blockstates'/f'{b}.json') and has(D/'loot_table/blocks'/f'{b}.json'),'Missing wall sign resources '+b)
 require('block.arduousfantasy.'+b in lang,'Missing wall sign lang '+b)
for p,v in docs.items():
 for k,x in walk(v):
  if not modname(x):continue
  n=suffix(x)
  if k=='model' or k=='parent':require(has(A/'models'/(n+'.json')),f'{p.name}: missing model {n}')
  if k=='Name' or k=='id' and ('feature' in p.parts or 'material_rule' in p.parts or 'placed_feature' in p.parts) or k in ('item','id','block','blocks') and ('recipe' in p.parts or 'loot_table' in p.parts):require(n in all_items,f'{p.name}: missing block/item {n}')
  if n.startswith('block/') and k not in ('model','parent'):require((A/'textures'/(n+'.png')).exists(),f'{p.name}: missing texture {n}')
for p in (A/'textures/block').glob('*.png'):
 try:
  with Image.open(p) as im:require(im.size==((32,32) if p.stem.endswith('_sign') else (16,16)),'Wrong image dimensions '+p.name);im.verify()
 except Exception as e:errors.append(str(e))
for p,v in docs.items():
 if p.parent.name=='placed_feature':
  require(has(D/'worldgen/feature'/(suffix(v['feature'])+'.json')),f'{p.name}: missing feature')
 if p.parent.name=='biome' and 'tags' not in p.parts:
  require(isinstance(v.get('carvers'), list),f'{p.name}: expected flat carver list')
  require(len(v['features'])==11 if 'features' in v else False,f'{p.name}: incorrect feature stages')
  # Minecraft 1.21.8+ places pumpkins before sugar cane in vanilla surface biomes.
  # Reversed shared feature edges cause Mixed World to fail feature sorting.
  vegetation=v['features'][9]
  if 'minecraft:patch_pumpkin' in vegetation and 'minecraft:patch_sugar_cane' in vegetation:
   require(vegetation.index('minecraft:patch_pumpkin')<vegetation.index('minecraft:patch_sugar_cane'),
           f'{p.name}: vanilla vegetation order cycle (pumpkin / sugar cane)')
  for step in v.get('features',[]):
   for feat in step:
    if modname(feat):require(has(D/'worldgen/placed_feature'/(suffix(feat)+'.json')),f'{p.name}: missing placement {feat}')
  if 'effects' in v:
   attrs=v.get('attributes',{})
   require(set(('minecraft:visual/fog_color','minecraft:visual/sky_color','minecraft:visual/water_fog_color','minecraft:audio/ambient_sounds'))<=attrs.keys(),f'{p.name}: missing environment attributes')
   require(set(v['effects'])=={'water_color','grass_color','foliage_color'},f'{p.name}: legacy visual fields')
   for color in list(v['effects'].values())+[attrs[k] for k in ('minecraft:visual/fog_color','minecraft:visual/sky_color','minecraft:visual/water_fog_color')]:
    require(bool(re.fullmatch(r'#[0-9a-f]{6}',color)),f'{p.name}: invalid RGB colour')
   name=suffix(attrs['minecraft:audio/ambient_sounds']['loop']).split('.')[1];require((A/'sounds/ambient'/(name+'.ogg')).exists(),f'Missing sound {name}')
for mode in ('mixed','fantasy','alien'):
 p=D/'worldgen/world_preset'/f'{mode}.json';rows=docs[p]['dimensions']['minecraft:overworld']['generator']['biome_source']['biomes'];found={r['biome'] for r in rows}
 expected={'arduousfantasy:'+b['id'] for b in catalog['biomes'] if mode!='alien' or b['alien']}
 require(expected<=found,f'{mode}: missing biomes {expected-found}')
 if mode!='mixed':require(found==expected,f'{mode}: unexpected biome')
 for r in rows:
  if modname(r['biome']):require(has(D/'worldgen/biome'/(suffix(r['biome'])+'.json')),f'{mode}: missing biome definition')
# Minecraft 26.3 uses the new vanilla preliminary surface router.
noise=docs[D/'worldgen/noise_settings/fantasy.json']
base=json.loads((ROOT/'tools/templates/overworld.json').read_text())
require(noise['material_rule']=='arduousfantasy:fantasy','Wrong fantasy material rule')
require({**noise,'material_rule':'minecraft:overworld'}==base,'Fantasy router differs from current vanilla template')
material=docs[D/'worldgen/material_rule/fantasy.json']
vanilla_material=json.loads((ROOT/'tools/templates/overworld_material_rule.json').read_text())
require(material['sequence'][:3]+material['sequence'][4:]==vanilla_material['sequence'],
        'Vanilla material fallback differs from current template')
require(all('spawners' not in v and 'spawn_costs' not in v and v['attributes'].get('minecraft:gameplay/natural_mob_spawns',{}).get('modifier')=='overlay'
            for p,v in docs.items() if p.parent==D/'worldgen/biome'),'Obsolete or missing biome spawn schema')
# Feature ordering across the custom biome collection: topological cycle detection.
for stage in range(11):
 edges=defaultdict(set)
 for b in catalog['biomes']:
  fs=docs[D/'worldgen/biome'/f'{b["id"]}.json']['features'][stage]
  for x,y in zip(fs,fs[1:]):edges[x].add(y);edges.setdefault(y,set())
 seen=set();active=set()
 def dfs(n):
  if n in active:return False
  if n in seen:return True
  active.add(n)
  if not all(dfs(k) for k in edges[n]):return False
  active.remove(n);seen.add(n);return True
 require(all(dfs(n) for n in list(edges)),f'Feature ordering cycle at stage {stage}')
# 26.3 plant patches use a simple-block feature plus the same triangular scatter as old random_patch.
for plant in catalog['plants']:
 n=plant['id']
 c=docs[D/'worldgen/feature'/f'{n}.json']
 p=docs[D/'worldgen/placed_feature'/f'{n}.json']['placement']
 require(c['type']=='minecraft:simple_block' and c['to_place']['id']=='arduousfantasy:'+n,
         f'{n}: invalid plant block feature')
 require(p[-4]=={'type':'minecraft:biome'} and p[-3:]==[
  {'type':'minecraft:count','count':15},
  {'type':'minecraft:offset','x':{'type':'minecraft:trapezoid','min':-4,'max':4,'plateau':0},
   'y':{'type':'minecraft:trapezoid','min':-2,'max':2,'plateau':0},'z':{'type':'minecraft:trapezoid','min':-4,'max':4,'plateau':0}},
  {'type':'minecraft:block_predicate_filter','predicate':{'type':'minecraft:matching_blocks',
      'blocks':'minecraft:water' if plant['kind']=='aquatic' else 'minecraft:air'}}],
         f'{n}: plant patch placement changed')
# Sapling-only configured features must resolve to the matching existing wood,
# preserve trunk height, and never be accidentally inserted into world generation.
expected_mega={'titanwood','luminwood','spiritwood','emeraldwood','verdantwood','azurewood'}
giant_placers={'minecraft:giant_trunk_placer','minecraft:mega_jungle_trunk_placer','minecraft:dark_oak_trunk_placer'}
placed_refs={v['feature'] for p,v in docs.items() if p.parent.name=='placed_feature'}
def feature_config(feature_id):
 return docs[D/'worldgen/feature'/f'{feature_id}.json']
def heights(config):
 t=config['trunk_placer']
 return [t['base_height'],t['base_height']+t['height_rand_a']+t['height_rand_b']]
require(len(catalog['woods'])==30,'Unexpected wood family total')
require({w['id'] for w in catalog['woods'] if 'mega_tree' in w}==expected_mega,'Wrong giant sapling eligibility')
require('tooltip.arduousfantasy.mega_sapling' in lang,'Missing giant sapling tooltip')
for w in catalog['woods']:
 name=w['id'];wild=feature_config(name+'_tree');normal=feature_config(w['sapling_tree'])
 require(normal['trunk_placer']['type'] not in giant_placers,f'{name}: normal sapling cannot use a 2x2 trunk')
 require(heights(normal)==heights(wild),f'{name}: normal trunk height changed')
 require(normal['trunk_provider']['id']=='arduousfantasy:'+name+'_log',f'{name}: wrong normal log')
 require(normal['foliage_provider']['id']=='arduousfantasy:'+name+'_leaves',f'{name}: wrong normal leaves')
 if 'mega_tree' in w:
  giant=feature_config(w['mega_tree'])
  require(giant['trunk_placer']['type'] in giant_placers,f'{name}: giant sapling needs a 2x2 trunk placer')
  require(heights(giant)==heights(wild)==w['mega_trunk_height'],f'{name}: giant trunk height changed')
  require(giant['trunk_provider']['id']=='arduousfantasy:'+name+'_log',f'{name}: wrong giant log')
  require(giant['foliage_provider']['id']=='arduousfantasy:'+name+'_leaves',f'{name}: wrong giant leaves')
  require(giant['foliage_placer']['radius']>=2,f'{name}: giant canopy not widened')
  require('arduousfantasy:'+w['mega_tree'] not in placed_refs,f'{name}: giant sapling feature added to natural placement')
require(len([p for p in docs if p.parent==D/'worldgen/feature'])==247,'Wrong native feature count')
require(not (D/'worldgen/configured_feature').exists(),'Obsolete configured_feature registry')
transforms=docs[R/'data/neoforge/data_maps/block/transformables.json']['values']
require(len(transforms)==165,'Wrong combined axe/hoe/shovel transform count')
axe_transforms={source:entry for source,entry in transforms.items() if entry.get('transformer')=='minecraft:axe'}
require(len(axe_transforms)==60,'Wrong axe transform count')
for source, entry in axe_transforms.items():
 require(source.removeprefix('arduousfantasy:') in blocks and entry['transformer']=='minecraft:axe','Invalid axe transform '+source)
 require(entry['transform_data']['block_state_provider']['rules'][0]['then']['source']['id']=='arduousfantasy:stripped_'+source.removeprefix('arduousfantasy:'),'Incorrect stripped counterpart '+source)
require('arduousfantasy:titanwood_sapling_tree' not in placed_refs,'Narrow Titanwood replaced original natural placement')
# Every ordinary/giant sapling tree has support logs of its own wood species,
# with vanilla leaf decay still enabled.
tree_configs=[v for p,v in docs.items() if p.parent.name=='feature'
              and v.get('type')=='minecraft:tree']
require(len(tree_configs)==37,'Wrong configured tree total')
for c in tree_configs:
 require('below_trunk_provider' in c and 'dirt_provider' not in c and 'force_dirt' not in c,
         'Obsolete tree ground preparation')
 log=c['trunk_provider']
 require(c['decorators']==[{'type':'arduousfantasy:canopy_support','log':log}],
         'Tree missing matching canopy support decorator: '+log['id'])
 require(log['id'] in docs[R/'data/minecraft/tags/block/logs.json']['values'],
         'Canopy support block is not a log: '+log['id'])
 leaf=c['foliage_provider']['properties']
 require(leaf['persistent']=='false' and leaf['distance']=='7',
         'Tree should use ordinary decay, not persistent leaves: '+log['id'])
# The separate client/server ambience packs must use the correct versions and
# replace no biome property except the intended ambient sound.
pack=json.loads((R/'pack.mcmeta').read_text())['pack']
# Hidden NeoForge mod packs use current pack type when format fields are omitted.
require('description' in pack and not ({'pack_format','supported_formats','min_format','max_format'} & pack.keys()),
        'Incorrect 26.3 combined mod pack metadata')
ambient=ROOT/'addons/realistic-ambience'
dp=ambient/'datapack';rp=ambient/'resourcepack'
def pack_range(path,version):
 pack=json.loads(path.read_text())['pack']
 return pack.get('min_format')==version and pack.get('max_format')==version and not ({'pack_format','supported_formats'} & pack.keys())
require(pack_range(dp/'pack.mcmeta',[121,0]),'Incorrect ambience datapack format')
require(pack_range(rp/'pack.mcmeta',[97,1]),'Incorrect ambience resource pack format')
sounds=json.loads((rp/'assets/arduousambient/sounds.json').read_text())
overrides={p.stem:p for p in (dp/'data/arduousfantasy/worldgen/biome').glob('*.json')}
require(set(overrides)=={b['id'] for b in catalog['biomes']},'Incorrect ambience biome coverage')
for name,p in overrides.items():
 overlay=json.loads(p.read_text())
 expected=json.loads((D/'worldgen/biome'/f'{name}.json').read_text())
 sound=overlay['attributes']['minecraft:audio/ambient_sounds'].pop('loop')
 expected['attributes']['minecraft:audio/ambient_sounds'].pop('loop')
 require(overlay==expected,f'{name}: ambience pack changes non-audio biome fields')
 require(sound=={'sound_id':'arduousambient:biome.'+name},f'{name}: wrong ambience sound event')
 require('biome.'+name in sounds and (rp/'assets/arduousambient/sounds/biome'/f'{name}.ogg').is_file(),
         f'{name}: missing ambience resource')
require(len(blocks)==1240 and len(walls)==60,'Unexpected registered block total')
print(f'{len(docs):,} JSON resources; {checks:,} integrity assertions; {len(errors)} errors.')
if errors:print('\n'.join(errors[:100]));sys.exit(1)
print('PASS: asset references, block loot, biome features, world presets, textures, custom feature graph.')
