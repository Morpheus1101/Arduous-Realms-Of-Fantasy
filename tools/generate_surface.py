#!/usr/bin/env python3
"""Generate biome grass/soil assets and the shallow geology overlay from the mod's own palette."""
import ast, hashlib, json, random
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'src/main/resources'; A=R/'assets/arduousfantasy'; D=R/'data/arduousfantasy'; NS='arduousfantasy:'
def read(p): return json.loads(p.read_text(encoding='utf8'))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
def condition(c,t):return {'type':'minecraft:condition','if_true':c,'then_run':t}
def sequence(*rules):return {'type':'minecraft:sequence','sequence':list(rules)}
def depth(n):return {'type':'minecraft:stone_depth','surface_type':'floor','offset':n-1,'add_surface_depth':False,'secondary_depth_range':0}
def above(y):return {'type':'minecraft:y_above','anchor':{'absolute':y+1},'surface_depth_multiplier':0,'add_stone_depth':True}
def rock(n):
 state={'id':NS+n} if (D/'worldgen/material_rule/fantasy.json').is_file() else {'Name':NS+n}
 return {'type':'minecraft:block','result_state':state}
def dry():return {'type':'minecraft:water','add_stone_depth':False,'offset':0,'surface_depth_multiplier':0}
def palette(b):
 bg=tuple(bytes.fromhex(b[5])); fg=tuple(bytes.fromhex(b[6]))
 top=tuple(round(a*.78+c*.22) for a,c in zip(bg,fg))
 soil=tuple(round(a*.46+c*.54) for a,c in zip(bg,(82,57,41)))
 return top,soil,fg
def texture(name,top,soil,accent,kind):
 p=A/'textures/block'/f'{name}.png'; p.parent.mkdir(parents=True,exist_ok=True)
 rng=random.Random(int(hashlib.sha256(name.encode()).hexdigest()[:16],16)); im=Image.new('RGB',(16,16))
 edge=[4+rng.randrange(3) for _ in range(16)]
 for y in range(16):
  for x in range(16):
   grassy=kind=='top' or kind=='side' and y<edge[x]
   base=top if grassy else soil
   delta=rng.randint(-20,20)
   if grassy and rng.random()<.09: base=tuple(round(.66*a+.34*b) for a,b in zip(base,accent))
   if grassy and kind=='side' and y==edge[x]-1:delta-=20
   if not grassy and rng.random()<.13:delta-=18
   im.putpixel((x,y),tuple(max(0,min(255,c+delta)) for c in base))
 im.save(p)
def assets(b,modern,lang):
 name=b[0]; grass=name+'_grass_block'; dirt=name+'_dirt'; top,soil,accent=palette(b)
 texture(grass+'_top',top,soil,accent,'top');texture(grass+'_side',top,soil,accent,'side');texture(dirt,top,soil,accent,'soil')
 for n,model in [(grass,{'parent':'minecraft:block/cube_bottom_top','textures':{'top':NS+'block/'+grass+'_top','side':NS+'block/'+grass+'_side','bottom':NS+'block/'+dirt}}),(dirt,{'parent':'minecraft:block/cube_all','textures':{'all':NS+'block/'+dirt}})]:
  write(A/'models/block'/f'{n}.json',model)
  write(A/'blockstates'/f'{n}.json',{'variants':{'':{'model':NS+'block/'+n}}})
  write(A/'models/item'/f'{n}.json',{'parent':NS+'block/'+n})
  if (A/'items').is_dir():write(A/'items'/f'{n}.json',{'model':{'type':'minecraft:model','model':NS+'item/'+n}})
  lang['block.arduousfantasy.'+n]=n.replace('_',' ').title()
  entry={'type':'minecraft:item','name':NS+n if n==dirt else NS+dirt}
  if n==grass:
   # Silk Touch keeps grass, ordinary harvesting drops matching soil.
   silk={'condition':'minecraft:match_tool','predicate':{'predicates':{'minecraft:enchantments':[{'enchantments':'minecraft:silk_touch','levels':{'min':1}}]}}}
   entry={'type':'minecraft:alternatives','children':[{'type':'minecraft:item','name':NS+grass,'conditions':[silk]},entry]}
  loot={'type':'minecraft:block','pools':[{'rolls':1,'entries':[entry],'conditions':[{'condition':'minecraft:survives_explosion'}]}]}
  if modern:
   def migrate(x):
    if isinstance(x,list):return [migrate(y) for y in x]
    if not isinstance(x,dict):return x
    out={}
    for k,v in x.items():
     if k=='conditions':
      terms=migrate(v)
      if terms:out['condition']=terms[0] if len(terms)==1 else {'type':'minecraft:all_of','terms':terms}
     elif k=='condition':out['type']=v
     else:out[k]=migrate(v)
    return out
   loot=migrate(loot)
  write(D/'loot_table/blocks'/f'{n}.json',loot)
 return [grass,dirt]
def tag(path,values):
 j=read(path) if path.exists() else {'replace':False,'values':[]}
 j['values']=sorted(set(j['values'])|{NS+n for n in values});write(path,j)
def generate(biomes):
 modern=(D/'worldgen/material_rule/fantasy.json').is_file()
 land=[b for b in biomes if b[3] not in ('ocean','cave')]
 lang=read(A/'lang/en_us.json'); names=[]
 for b in land:names+=assets(b,modern,lang)
 write(A/'lang/en_us.json',lang)
 for path in [R/'data/minecraft/tags/block/dirt.json',R/'data/minecraft/tags/item/dirt.json',R/'data/minecraft/tags/block/mineable/shovel.json']:tag(path,names)
 # Ore features may replace the new shallow rock band just as they replace ordinary stone.
 tag(R/'data/minecraft/tags/block/stone_ore_replaceables.json',[b[0]+'_stone' for b in biomes if b[3]!='cave'])
 tag(D/'tags/block/surface_terrain.json',names+[b[0]+'_stone' for b in biomes if b[3]!='cave'])
 tag(D/'tags/block/biome_stone.json',[b[0]+'_stone' for b in biomes])
 catalog=read(ROOT/'docs/catalog.json')
 catalog['registered_blocks']=sorted(set(catalog['registered_blocks'])|set(names))
 catalog['surface_blocks']={b[0]:{'grass':b[0]+'_grass_block','dirt':b[0]+'_dirt','stone':b[0]+'_stone','mountain':b[3]=='mountain'} for b in land}
 write(ROOT/'docs/catalog.json',catalog)
 all_ids=',\n        '.join('"'+b[0]+'"' for b in biomes)
 ids=',\n        '.join('"'+b[0]+'"' for b in land)
 (ROOT/'src/main/java/com/arduous/fantasy/TerrainCatalog.java').write_text('package com.arduous.fantasy;\n\n/** Generated by tools/generate_surface.py. */\nfinal class TerrainCatalog {\n    static final String[] BIOMES = {\n        '+ids+'\n    };\n    static final String[] ALL_BIOMES = {\n        '+all_ids+'\n    };\n    private TerrainCatalog() {}\n}\n',encoding='utf8')
 # Retain bedrock, ore veins and the full existing vanilla fallback; replace only the mod overlay.
 p=D/'worldgen/material_rule/fantasy.json' if modern else D/'worldgen/noise_settings/fantasy.json'
 j=read(p); rules=j['sequence'] if modern else j['surface_rule']['sequence']; index=3 if modern else 1
 assert rules[index]['if_true']['type']=='minecraft:above_preliminary_surface'
 biome_rules=[]
 for b in biomes:
  n,w,w2,k,*_=b
  if k=='cave':continue
  stone=rock(n+'_stone')
  if k=='ocean':
   # Seafloor geology, not grass.
   inner=condition(depth(16),stone)
  else:
   layers=[]
   # Mountain peaks and steep mountain faces expose their own stone. Other
   # terrain only exposes steep, high rock faces, not flat high meadows.
   if k=='mountain':
    layers += [condition(above(112),condition(depth(16),stone)),condition({'type':'minecraft:steep'},condition(depth(16),stone))]
   else:
    layers += [condition(above(144),condition({'type':'minecraft:steep'},condition(depth(16),stone)))]
   layers += [condition(depth(1),condition(dry(),rock(n+'_grass_block'))),condition(depth(4),rock(n+'_dirt')),condition(depth(16),stone)]
   inner=sequence(*layers)
  biome_rules.append(condition({'type':'minecraft:biome','biome_is':[NS+n]},inner))
 rules[index]=condition({'type':'minecraft:above_preliminary_surface'},sequence(*biome_rules))
 write(p,j)
 print(f'Generated {len(land)} grass/soil pairs, shallow rock bands and mountain exposures.')
def biome_catalog():
 tree=ast.parse((ROOT/'tools/generate.py').read_text(encoding='utf8'))
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='biomes' for t in node.targets):return ast.literal_eval(node.value)
 raise RuntimeError('Biome catalog missing')
if __name__=='__main__':generate(biome_catalog())
