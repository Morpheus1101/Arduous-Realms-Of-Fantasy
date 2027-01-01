#!/usr/bin/env python3
"""Regression test against the generated surface overlay, registries and native fallback."""
import json
from pathlib import Path
from generate_surface import biome_catalog
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'src/main/resources'; D=R/'data/arduousfantasy'; A=R/'assets/arduousfantasy'
def read(path):return json.loads(path.read_text(encoding='utf8'))
def evaluate(rule, c):
 t=rule['type'].split(':')[-1]
 if t=='sequence':
  for r in rule['sequence']:
   result=evaluate(r,c)
   if result is not None:return result
  return None
 if t=='condition':
  test=rule['if_true']; kind=test['type'].split(':')[-1]
  if kind=='above_preliminary_surface': ok=c['preliminary']
  elif kind=='biome':ok='arduousfantasy:'+c['biome'] in test['biome_is']
  elif kind=='stone_depth':ok=c['depth']<=1+test['offset']
  elif kind=='water':ok=c['dry']
  elif kind=='steep':ok=c['steep']
  elif kind=='y_above':ok=c['y']+(c['depth'] if test['add_stone_depth'] else 0)>=test['anchor']['absolute']
  else:raise AssertionError(kind)
  return evaluate(rule['then_run'],c) if ok else None
 if t=='block':return rule['result_state'].get('Name',rule['result_state'].get('id'))
 raise AssertionError(t)
def main():
 modern=(D/'worldgen/material_rule/fantasy.json').is_file()
 rules=read(D/'worldgen/material_rule/fantasy.json')['sequence'] if modern else read(D/'worldgen/noise_settings/fantasy.json')['surface_rule']['sequence']
 overlay=rules[3 if modern else 1]; count=0
 for b in [*biome_catalog(),('plains','','','vanilla')]:
  n,_,_,kind,*_=b
  for top in (80,111,112,113,143,144,160):
   for steep in (False,True):
    for dry in (False,True):
     for preliminary in (False,True):
      for dep in (1,2,4,5,8,16,17,40):
       expect=None
       if preliminary and dep<=16 and kind not in ('cave','vanilla'):
        suffix='stone'
        if kind!='ocean' and not (kind=='mountain' and (top>=112 or steep)) and not (kind!='mountain' and steep and top>=144):
         suffix='grass_block' if dep==1 and dry else 'dirt' if dep<=4 else 'stone'
        expect='arduousfantasy:'+n+'_'+suffix
       actual=evaluate(overlay,dict(biome=n,depth=dep,y=top-dep+1,dry=dry,steep=steep,preliminary=preliminary))
       assert actual==expect,(n,top,steep,dry,preliminary,dep,actual,expect)
       count+=1
  if kind not in ('cave','vanilla','ocean'):
   for suffix in ('grass_block','dirt'):
    name=n+'_'+suffix
    for p in [A/'blockstates'/f'{name}.json',A/'models/block'/f'{name}.json',D/'loot_table/blocks'/f'{name}.json']:
     assert p.exists(),p
    for tag in ('block/dirt','item/dirt','block/mineable/shovel'):
     assert 'arduousfantasy:'+name in read(R/'data/minecraft/tags'/f'{tag}.json')['values']
 catalog=read(ROOT/'docs/catalog.json')
 assert len(catalog['terrain_slabs'])==110
 for full,slab in catalog['terrain_slabs'].items():
  assert full in catalog['registered_blocks'] and slab in catalog['registered_blocks']
  recipe=read(D/'recipe'/f'{slab}.json')
  assert recipe['result']=={'id':'arduousfantasy:'+slab,'count':6}
  assert recipe['pattern']==['PPP']
  ingredient=recipe['key']['P']
  assert ingredient in ('arduousfantasy:'+full,{'item':'arduousfantasy:'+full})
  for path in [A/'blockstates'/f'{slab}.json',A/'models/block'/f'{slab}.json',A/'models/block'/f'{slab}_top.json',D/'loot_table/blocks'/f'{slab}.json']:
   assert path.is_file(),path
  assert 'arduousfantasy:'+slab in read(R/'data/minecraft/tags/block/slabs.json')['values']
 for preset in ('fantasy','mixed','alien'):
  generator=read(D/'worldgen/world_preset'/f'{preset}.json')['dimensions']['minecraft:overworld']['generator']
  assert generator['settings']=='arduousfantasy:fantasy'
 assert read(D/'worldgen/noise_settings/fantasy.json')['default_block'] in ({'Name':'minecraft:stone'},{'id':'minecraft:stone'},'minecraft:stone'), 'Deep host changed'
 print(f'PASS: {count:,} surface-layer cases; all terrain assets/tags, presets, and native stone deep host.')
if __name__=='__main__':main()
