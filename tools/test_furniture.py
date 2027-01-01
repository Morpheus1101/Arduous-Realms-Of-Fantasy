#!/usr/bin/env python3
from pathlib import Path
from PIL import Image
import json
from generate_furniture import CATS
R=Path(__file__).resolve().parents[1]
cat=json.loads((R/'docs/catalog.json').read_text())
res=R/'src/main/resources'
d=res/'data/arduousfantasy/recipe'
a=res/'assets/arduousfantasy'
recipes=[json.loads(p.read_text()) for p in d.glob('*.json')]
for w in cat['woods']:
 n=w['id']
 for suffix in CATS:
  id='arduousfantasy:'+n+'_'+suffix
  hits=[x for x in recipes if x['result']['id']==id]
  assert len(hits)==1,(id,len(hits))
  assert {'type':'arduousfantasy:wood_piece_enabled','item':id,'category':suffix} in hits[0]['neoforge:conditions']
 for suffix in ('planks','boat','chest_boat','slab','stairs'):
  hits=[x for x in recipes if x['result']['id']=='arduousfantasy:'+n+'_'+suffix]
  assert hits and all(not any(c.get('type')=='arduousfantasy:wood_piece_enabled' for c in x.get('neoforge:conditions',[])) for x in hits)
 for suffix in ('sign','hanging_sign','chest','ladder'):
  with Image.open(a/'textures/item'/f'{n}_{suffix}.png') as im: assert im.size==(16,16) and im.mode=='RGBA'
 for suffix in ('wall_sign','wall_hanging_sign'):
  assert n+'_'+suffix in cat['registered_wall_blocks']
  assert not (a/'models/item'/f'{n}_{suffix}.json').exists()
 assert all((a/'textures/entity/chest'/f'{n}{suffix}.png').is_file() for suffix in ('','_left','_right'))
print('PASS: 480 guarded wood recipes; 150 excluded recipes; 120 furniture icons and 60 wall-only blocks.')
