#!/usr/bin/env python3
"""Create a world/server datapack overriding the existing Arduous registries."""
import argparse,json,zipfile,random,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'src/main/resources/data/arduousfantasy'
ID='arduousfantasy:'
P=argparse.ArgumentParser(description=__doc__)
P.add_argument('--output',required=True,type=Path)
P.add_argument('--preset',choices=['mixed','fantasy','alien'],default='fantasy')
P.add_argument('--disable',action='append',default=[],help='Fantasy biome ID without namespace; repeat as needed')
P.add_argument('--tree-density',type=float,default=1)
P.add_argument('--plant-density',type=float,default=1)
P.add_argument('--formation-density',type=float,default=1)
P.add_argument('--formation-height',type=float,default=1)
P.add_argument('--dry-world',action='store_true',help='Experimental: remove overworld ocean biomes AND default water; disables aquifers')
P.add_argument('--replace-biome',action='append',default=[],metavar='OLD=NEW',help='Replace a preset biome with any installed biome ID (e.g. arduousfantasy:emerald_basin=biomesoplenty:lavender_field)')
a=P.parse_args()
for n in ['tree_density','plant_density','formation_density','formation_height']:
 if not 0<=getattr(a,n)<=3: P.error(n+' must be from 0 to 3')
if a.formation_height<.25:P.error('formation-height must be 0.25–3')
cat=json.loads((ROOT/'docs/catalog.json').read_text())
types={ID+b['id']:b['type'] for b in cat['biomes']}
exclude={n if ':' in n else ID+n for n in a.disable}
if exclude-set(types):P.error('Unknown fantasy biome(s): '+str(exclude-set(types)))
mapping={}
for x in a.replace_biome:
 old,sep,new=x.partition('=')
 if not sep or ':' not in old or ':' not in new:P.error('Expected namespaced OLD=NEW')
 mapping[old]=new
def read(p):return json.loads((D/(p+'.json')).read_text())
preset=read('worldgen/world_preset/'+a.preset)
gen=preset['dimensions']['minecraft:overworld']['generator']
rows=gen['biome_source']['biomes']
def ocean(b):return types.get(b)=='ocean' or b in ('minecraft:ocean','minecraft:deep_ocean','minecraft:warm_ocean','minecraft:lukewarm_ocean','minecraft:cold_ocean','minecraft:frozen_ocean')
allowed=sorted({q['biome'] for q in rows if q['biome'] not in exclude and not(a.dry_world and ocean(q['biome']))})
if not allowed:P.error('At least one biome must remain enabled')
for i,r in enumerate(rows):
 b=r['biome']
 if b in exclude or (a.dry_world and ocean(b)):
  pool=[x for x in allowed if types.get(x)==types.get(b)] or [x for x in allowed if types.get(x) not in ('cave','coast','ocean')] or allowed
  r['biome']=pool[i%len(pool)]
 r['biome']=mapping.get(r['biome'],r['biome'])
 if a.dry_world and ocean(r['biome']):P.error('Dry world cannot map to an ocean biome')
def payload(z,path,data):z.writestr(path,json.dumps(data,indent=2)+'\n')
a.output.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(a.output,'w',zipfile.ZIP_DEFLATED) as z:
 payload(z,'pack.mcmeta',{'pack':{'min_format':[101,1],'max_format':[101,1],'description':'Arduous MC 26.1.2 custom world options'}})
 payload(z,'data/arduousfantasy/worldgen/world_preset/'+a.preset+'.json',preset)
 for p in (D/'worldgen/placed_feature').glob('*.json'):
  obj=json.loads(p.read_text());mult=a.tree_density if p.stem.endswith('_trees') else a.formation_density if p.stem.endswith(('_formation','_cluster')) else a.plant_density
  if mult==1:continue
  if mult==0:obj['placement'].insert(0,{'type':'minecraft:count','count':0})
  else:
   for mod in obj['placement']:
    # Only scale anchor frequency; preserve the 15 per-patch plant attempts.
    if mod['type']=='minecraft:biome':break
    if mod['type']=='minecraft:count':mod['count']=max(1,min(12,round(mod['count']*mult)))
    if mod['type']=='minecraft:rarity_filter':mod['chance']=max(1,round(mod['chance']/mult))
  payload(z,'data/arduousfantasy/worldgen/placed_feature/'+p.name,obj)
 if a.formation_height!=1:
  for p in (p for p in (D/'worldgen/configured_feature').glob('*.json') if p.stem.endswith(('_formation','_cluster'))):
   obj=json.loads(p.read_text());obj['config']['size']=max(1,min(110,round(obj['config']['size']*a.formation_height)));payload(z,'data/arduousfantasy/worldgen/configured_feature/'+p.name,obj)
 if a.dry_world:
  obj=read('worldgen/noise_settings/fantasy');obj['sea_level']=-64;obj['default_fluid']={'Name':'minecraft:air'};obj['aquifers_enabled']=False
  payload(z,'data/arduousfantasy/worldgen/noise_settings/fantasy.json',obj)
print(a.output)
