#!/usr/bin/env python3
"""Generate original fantasy resources from the catalog. Requires Python/Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw
import json, random, hashlib, math, copy
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'src/main/resources'
A=R/'assets/arduousfantasy'; D=R/'data/arduousfantasy'; ID='arduousfantasy:'
def dump(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
def loot_schema(v):
 if isinstance(v,list):return [loot_schema(x) for x in v]
 if not isinstance(v,dict):return v
 if v.get('condition')=='minecraft:block_state_property':
  return {'type':'minecraft:match_block','blocks':v['block'],'state':v['properties']}
 out={}
 for k,x in v.items():
  if k=='conditions':
   terms=loot_schema(x)
   if terms:out['condition']=terms[0] if len(terms)==1 else {'type':'minecraft:all_of','terms':terms}
  elif k=='functions':out['modifier']=loot_schema(x)
  elif k in ('condition','function'):out['type']=x
  else:out[k]=loot_schema(x)
 return out
def data(path,obj):dump(D/(path+'.json'),loot_schema(obj) if path.startswith('loot_table/') else obj)
def asset(path,obj):dump(A/(path+'.json'),obj)
def ref(n):return json.loads((ROOT/'tools/templates'/f'{n}.json').read_text())
def cap(n):return n.replace('_',' ').title()
def rgb(h):return tuple(bytes.fromhex(h))
def tint(h,delta):return tuple(max(0,min(255,c+delta)) for c in rgb(h))
def color(h):return int(h,16)
def rng(n):return random.Random(int(hashlib.sha256(n.encode()).hexdigest()[:16],16))
# id, bark, boards, leaves, light, tree silhouette
woods=[
('luminwood','294c61','39a9b5','34e7de',8,'jungle_tree'),('spiritwood','86658c','d49fc7','f688f0',7,'cherry'),
('titanwood','534136','9c8060','528574',0,'mega_spruce'),('crystalwood','604d91','a896dc','bb84f0',4,'spruce'),
('shadowthorn','241b35','523148','9e294e',2,'acacia'),('frostwood','7fabc2','c0e7ed','78d6ff',4,'pine'),
('emberwood','502a2a','b15b39','fd9b36',7,'acacia'),('moonwood','9aafbf','c9d9e3','71bfe0',3,'cherry'),
('prismwood','776689','c3a8d1','8bdede',5,'fancy_oak'),('dreamwood','745389','f6a7b3','eb6eb7',4,'cherry'),
('astralwood','33466e','6b91c0','749bf7',5,'fancy_oak'),('mirewood','37454e','74658c','974fb8',1,'oak'),
('obsidianwood','262437','625c7c','49497c',3,'spruce'),('emeraldwood','294b3f','5b9b62','43c976',0,'jungle_tree'),
('sapphirewood','2c4f7e','71a3d7','51a4dc',2,'acacia'),('whisperwood','5b6a79','b7c0b5','92b6ad',0,'cherry'),
('bloodroot','62343c','ad4c64','e44e5f',2,'fancy_oak'),('glasswood','648e9b','a6d0d8','7bd6bc',5,'spruce'),
('stormwood','3c4b70','8991be','8b8de5',2,'pine'),('azurewood','3c6474','86bdca','57cad4',4,'jungle_tree'),
('oasiswood','936c44','c7a66d','7edb81',0,'acacia'),('twilightwood','302e5d','7769a9','a168e5',4,'fancy_oak'),
('sunwood','754630','df994b','f9ca5d',1,'acacia'),('ivorywood','ad9d8c','e3d5b9','d0e2c0',0,'oak'),
('arcanewood','513b7d','a385cc','d694e4',5,'cherry'),('cloudwood','7c9db6','dee9eb','a9dbe4',3,'fancy_oak'),
('opalwood','7c8494','c9bedc','e89ac8',6,'oak'),('verdantwood','455e39','8dbe67','7bc34b',0,'jungle_tree'),
('phantomwood','555575','b3a5c7','c3bde2',4,'cherry'),('fungalwood','7c4b71','d591b7','df88c3',5,'oak')]
W={w[0]:w for w in woods}
# Six species opt into Minecraft's native four-matching-sapling mechanic.
# Width changes only: preserve the configured trunk-height ranges for all trees.
mega_woods={
 'titanwood':('pine',2), 'luminwood':('jungle',4),
 'spiritwood':('cherry',6), 'emeraldwood':('jungle',4),
 'verdantwood':('jungle',4), 'azurewood':('jungle',4),
}
wood_growth={}
def sapling_feature_ids(w):
 return (w+'_sapling_tree' if w=='titanwood' else w+'_tree',
         w+'_mega_tree' if w in mega_woods else None)

# biome id, trees (primary, secondary), type, formation, ambient palette, temperature, rainfall, alien eligible
biomes=[
('luminescent_wilds','luminwood','prismwood','forest','titan','28abae','0ce8cb',.9,.95,1),
('celestial_highlands','cloudwood','astralwood','mountain','island','9fc7df','87d9eb',.35,.6,1),
('spiritwood_sanctuary','spiritwood','dreamwood','forest','titan','b080db','f5a9f5',.7,.8,1),
('primordial_expanse','titanwood','emeraldwood','forest','titan','317f6f','61d4a8',1.0,.95,1),
('luminous_reefs','luminwood','sapphirewood','ocean','spire','166f91','4ce3cd',.8,1,1),
('amethyst_woodlands','crystalwood','arcanewood','forest','spire','9c6fc8','bc8be8',.6,.7,0),
('ancient_titanwood_forest','titanwood','verdantwood','forest','titan','617a54','95c073',.6,.8,0),
('moonveil_forest','moonwood','whisperwood','forest','arch','739fbf','b2e0f3',.4,.6,0),
('shadowthorn_woods','shadowthorn','bloodroot','forest','arch','3e304f','b14669',.6,.5,0),
('golden_evergrove','sunwood','ivorywood','forest','spire','c99c4b','f6d16d',.8,.55,0),
('crystalline_wastes','crystalwood','glasswood','dry','spire','6f82b0','9ddce6',1.25,0,1),
('emberfall_badlands','emberwood','obsidianwood','dry','spire','56383e','ed754a',1.8,0,0),
('frostfire_glades','frostwood','moonwood','cold','spire','92c6e5','b6eeff',-.35,.5,0),
('mycelial_kingdom','fungalwood','dreamwood','forest','fungus','bb6ba6','faacdf',.7,.9,1),
('subterranean_eden','luminwood','verdantwood','cave','cave','327f73','6de9b9',.7,.9,1),
('dreamweaver_forest','dreamwood','spiritwood','forest','arch','bd91cf','ffaccc',.65,.8,0),
('astral_meadows','astralwood','cloudwood','meadow','spire','777dbb','b5a7ff',.4,.5,1),
('violet_marshlands','mirewood','dreamwood','wetland','fungus','7865a1','bc79d9',.8,.95,1),
('obsidian_grove','obsidianwood','shadowthorn','forest','spire','45435f','8176c7',.9,.4,0),
('emerald_basin','emeraldwood','verdantwood','forest','arch','247b54','83e49e',.85,.95,0),
('sapphire_coast','sapphirewood','azurewood','coast','spire','6299be','84d7ed',.65,.75,1),
('whispering_fen','whisperwood','mirewood','wetland','arch','7f9a9b','baccc4',.4,.9,0),
('bloodroot_forest','bloodroot','shadowthorn','forest','titan','9c485e','f77b85',.8,.65,0),
('rainbow_canopy','prismwood','dreamwood','forest','titan','8ab7bd','ed9fe8',.8,.95,1),
('celestial_plains','astralwood','ivorywood','meadow','arch','9c9bd0','e0c9ff',.5,.5,0),
('forgotten_grove','ivorywood','titanwood','forest','arch','9d9b79','d1caa1',.5,.7,0),
('glasswood_forest','glasswood','crystalwood','forest','spire','7eb6ba','b0eddf',.55,.75,1),
('thunderpeak_mountains','stormwood','frostwood','mountain','spire','7583ac','adbbff',.1,.6,0),
('azure_mangroves','azurewood','luminwood','coast','arch','4388a5','62d8da',.9,.95,1),
('enchanted_oasis','oasiswood','emeraldwood','dry','arch','d3a961','a7ed99',1.4,.25,0),
('eternal_twilight','twilightwood','phantomwood','forest','titan','66528e','aa85f2',.4,.55,1),
('shimmering_savannah','sunwood','oasiswood','meadow','spire','b6ad57','f9de8c',1.25,.2,0),
('ivory_highlands','ivorywood','moonwood','mountain','arch','c0bda5','e8e7c9',.2,.55,0),
('arcane_wetlands','arcanewood','mirewood','wetland','fungus','826aab','ca9dec',.7,.9,0),
('sunfire_forest','emberwood','sunwood','forest','spire','c38245','ffbb63',1.05,.4,0),
('cloudwood_isles','cloudwood','glasswood','mountain','island','b2d5e7','c8f4ef',.3,.7,1),
('abyssal_gardens','phantomwood','luminwood','ocean','spire','283b70','747bed',.35,1,1),
('opal_caverns','opalwood','crystalwood','cave','cave','a28bae','e9bff4',.5,.6,1),
('verdant_hollows','verdantwood','emeraldwood','cave','cave','4e875b','a1e28c',.65,.8,0),
('phantom_marsh','phantomwood','twilightwood','wetland','arch','877f9e','d5c9ef',.35,.85,1)]
plants=[]; stones=[]
for b in biomes:
 n,w,w2,k,shape,bg,fg,temp,rain,alien=b
 for i,suffix in enumerate(('bloom','frond','sporepod','spiral')):
  mode='aquatic' if k=='ocean' else ['flower','fern','spore','reactive'][i]
  plants.append((n+'_'+suffix,mode,fg,bg,6 if i in (0,2) and (alien or k=='cave') else 0))
 stones.append((n+'_stone',0,bg,fg,'stone'))
# 10 extra blocks, including terrain, crystals and reef material
for n,h,fg,light in [('starshard','444f81','9acaff',7),('soulcrystal','684785','f2a9ff',10),('aurora_crystal','355f83','72ebdf',9),('ember_crystal','6d3932','ffb064',10),('frost_crystal','6593b5','e0fcff',5),('opal_crystal','8a6eaa','edd2f9',7),('reefstone','236875','6ddec5',3),('skyshale','829eac','d9ebf0',0),('fungal_capstone','a86b97','ff9cc9',5),('ancient_runestone','626576','c2c6e5',4)]:stones.append((n,light,h,fg,'crystal'))
lang={'itemGroup.arduousfantasy':'Arduous: Realms of Fantasy', 'tooltip.arduousfantasy.default_sources':'Default biome sources:', 'tooltip.arduousfantasy.leaf_sources':'Default biome sources (chance from leaves):', 'tooltip.arduousfantasy.mega_sapling':'Plant 4 matching saplings in a 2x2 for a broad giant tree (%s-%s block trunk).'}
blocks=set(); items=set()
def png(n,kind,base,accent=None):
 p=A/'textures/block'/f'{n}.png';p.parent.mkdir(parents=True,exist_ok=True)
 r=rng(n); im=Image.new('RGBA',(16,16)); draw=ImageDraw.Draw(im)
 if kind=='tendril':
  for i in range(3):
   for y in range(16):
    x=5+i*2+int(math.sin(y*.7+i)*1.2);draw.point((x,y),fill=tint(base,10 if y%5 else 55)+(255,))
    if y%5==0:draw.line((x-1,y,x+1,y),fill=tint(accent or base,30)+(255,))
 elif kind in ('plant','aquatic','sapling'):
  for y in range(4,16):
   x=7+int(math.sin(y*1.5)*1.3);draw.point((x,y),fill=tint(base,r.randint(-18,15))+(255,))
  for i in range(5):
   x=r.randint(2,13);y=r.randint(2,13);c=tint(accent or base,r.randint(-20,25))+(255,)
   draw.line((7,14,x,y),fill=tint(base,-20)+(255,),width=1)
   draw.ellipse((x-2,y-1,x+2,y+1),fill=c)
  if kind!='sapling':
   if 'spiral' in n:
    for step in range(36):
     a=step*.28;r0=step/7;xx=round(8+math.cos(a)*r0);yy=round(6+math.sin(a)*r0);draw.point((xx,yy),fill=tint(accent or base,30)+(255,))
   elif 'sporepod' in n:
    draw.ellipse((4,0,11,7),fill=tint(accent or base,10)+(255,));draw.rectangle((6,2,9,5),fill=tint(accent or base,45)+(255,))
   elif 'frond' in n:
    for i in range(5):draw.line((8,14-i*2,2+i,10-i*2),fill=tint(accent or base,20)+(255,));draw.line((8,14-i*2,13-i,10-i*2),fill=tint(accent or base,5)+(255,))
   else:
    for xx,yy in [(5,3),(10,3),(5,7),(10,7),(8,2),(8,8)]:draw.ellipse((xx-2,yy-2,xx+2,yy+2),fill=tint(accent or base,20)+(255,))
    draw.ellipse((7,4,9,6),fill=(245,248,220,255))
  if n.endswith('_folded'):
   folded=Image.new('RGBA',(16,16));folded.alpha_composite(im.resize((8,8),Image.Resampling.NEAREST),(4,8));im=folded
 elif kind=='door':
  draw.rectangle((0,0,15,15),fill=rgb(base)+(255,))
  draw.rectangle((1,1,14,14),outline=tint(base,-28)+(255,));draw.rectangle((3,2,12,12),outline=tint(base,25)+(255,))
  draw.rectangle((5,3,10,8),fill=(0,0,0,0));draw.point((12,11),fill=(248,211,140,255))
 else:
  for y in range(16):
   for x in range(16):
    d=r.randint(-12,12)
    if kind=='planks':d+=-23 if y%4==0 or (x+(y//4)*5)%16==0 else 7 if y%4==1 else 0
    if kind=='bark':d+=(-35 if (x+int(1.7*math.sin(y/3+x)))%5==0 else 9)
    if kind=='end':d+=-28 if int(math.hypot(x-7.5,y-7.5))%3==0 else 7
    if kind=='mosaic':d+=-23 if (x+y)%7==0 or (x-y)%7==0 else 10
    if kind=='carved':d+=-30 if x in (1,7,8,14) or y in (1,7,8,14) else 6
    if kind=='stone' or kind=='crystal':d+=-25 if (x+2*y)%11==0 else r.randint(-10,10)
    if kind=='crystal' and (x+y*2)%9 in (1,2):im.putpixel((x,y),tint(accent or base,d)+(255,));continue
    if kind=='leaves':
     if (x+y)%3==0 and r.random()<.37:continue
     d+=18 if (x//3+y//3)%2 else -14
     if r.random()<.08:im.putpixel((x,y),tint(accent or base,70)+(255,));continue
    im.putpixel((x,y),tint(base,d)+(255,))
 im.save(p)
def model(n,parent,tex):
 asset('models/block/'+n,{'parent':'minecraft:block/'+parent,'textures':{k:ID+'block/'+v for k,v in tex.items()},**({'render_type':'minecraft:cutout_mipped'} if parent=='leaves' else {'render_type':'minecraft:cutout'} if parent=='cross' or 'door' in parent else {})})
def bstate(n,obj):asset('blockstates/'+n,obj)
def var(n,m=None):bstate(n,{'variants':{'':{'model':ID+'block/'+(m or n)}}})
def item(n,m=None,flat=False):
 asset('models/item/'+n,{'parent':'minecraft:item/generated','textures':{'layer0':ID+'block/'+(m or n)}} if flat else {'parent':ID+'block/'+(m or n)})
 asset('items/'+n,{'model':{'type':'minecraft:model','model':ID+'item/'+n}})
def state(n,props=None):
 return dict(id=n if ':' in n else ID+n,**({'properties':props} if props else {}))
def loot(n,itemid=None,conditions=None):
 data('loot_table/blocks/'+n,{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':ID+(itemid or n)}],'conditions':conditions or [{'condition':'minecraft:survives_explosion'}]}]})
def register(n):
 blocks.add(n);items.add(n);lang['block.arduousfantasy.'+n]=cap(n)
def cube(n,kind,h,fg=None):
 register(n);png(n,kind,h,fg);model(n,'cube_all',{'all':n});var(n);item(n);loot(n)
def axis(n,side,end):
 register(n);model(n,'cube_column',{'side':side,'end':end});model(n+'_horizontal','cube_column_horizontal',{'side':side,'end':end})
 bstate(n,{'variants':{'axis=y':{'model':ID+'block/'+n},'axis=x':{'model':ID+'block/'+n+'_horizontal','x':90,'y':90},'axis=z':{'model':ID+'block/'+n+'_horizontal','x':90}}});item(n);loot(n)
def recipe(n,pattern,key,result,count=1):
 data('recipe/'+n,{'type':'minecraft:crafting_shaped','category':'building','pattern':pattern,'key':dict(key),'result':{'id':ID+result,'count':count}})
def shapeless(n,ing,result,count=1):
 data('recipe/'+n,{'type':'minecraft:crafting_shapeless','category':'building','ingredients':list(ing),'result':{'id':ID+result,'count':count}})
def tag(kind,n,values,ns='minecraft'):
 dump(R/'data'/ns/'tags'/kind/(n+'.json'),{'replace':False,'values':values})
tags={}
def addtag(kind,n,v):tags.setdefault((kind,n),[]).append(ID+v)
def variant(m,x=None,y=None,uvlock=False):
 return {'model':ID+'block/'+m,**({'x':x} if x else {}),**({'y':y} if y else {}),**({'uvlock':True} if uvlock else {})}
for w,bark,board,leaf,glow,tree in woods:
 log=w+'_log'; stripped='stripped_'+log; pl=w+'_planks'; lf=w+'_leaves'; sap=w+'_sapling'
 png(log,'bark',bark);png(log+'_top','end',board);png(stripped,'bark',board);png(stripped+'_top','end',board)
 for n,side,end in [(log,log,log+'_top'),(w+'_wood',log,log),(stripped,stripped,stripped+'_top'),('stripped_'+w+'_wood',stripped,stripped),(w+'_root',log,log+'_top'),(w+'_branch',log,log+'_top')]:
  axis(n,side,end);addtag('block','logs',n);addtag('item','logs',n);addtag('block','logs_that_burn',n);addtag('item','logs_that_burn',n);addtag('block','mineable/axe',n)
 for n,k in [(pl,'planks'),(w+'_mosaic','mosaic'),(w+'_carved','carved')]:cube(n,k,board);addtag('block','mineable/axe',n)
 addtag('block','planks',pl);addtag('item','planks',pl)
 shapeless(pl,[ID+log],pl,4)
 for n in [w+'_wood',stripped,'stripped_'+w+'_wood',w+'_root',w+'_branch']:shapeless(pl+'_from_'+n,[ID+n],pl,4)
 recipe(w+'_wood',['LL','LL'],{'L':ID+log},w+'_wood',3)
 recipe('stripped_'+w+'_wood',['LL','LL'],{'L':ID+stripped},'stripped_'+w+'_wood',3)
 recipe(w+'_mosaic',['S','S'],{'S':ID+w+'_slab'},w+'_mosaic',1)
 recipe(w+'_carved',['PP ',' PP'],{'P':ID+pl},w+'_carved',4)
 # Keep one-log crafting exclusive to planks. Two horizontal logs make two
 # branches; two vertical logs still make two roots, with no extra plank yield.
 recipe(w+'_root',['L','L'],{'L':ID+log},w+'_root',2)
 recipe(w+'_branch',['LL'],{'L':ID+log},w+'_branch',2)
 register(lf);png(lf,'leaves',leaf,board);model(lf,'leaves',{'all':lf});var(lf);item(lf)
 data('loot_table/blocks/'+lf,{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:alternatives','children':[{'type':'minecraft:item','name':ID+lf,'conditions':[{'condition':'minecraft:any_of','terms':[{'condition':'minecraft:match_tool','predicate':{'items':'minecraft:shears'}},{'condition':'minecraft:match_tool','predicate':{'predicates':{'minecraft:enchantments':[{'enchantments':'minecraft:silk_touch','levels':{'min':1}}]}}}]}]},{'type':'minecraft:item','name':ID+sap,'conditions':[{'condition':'minecraft:random_chance','chance':.08}]}]}],'conditions':[{'condition':'minecraft:survives_explosion'}]}]})
 for kind in ['block','item']:addtag(kind,'leaves',lf);addtag(kind,'saplings',sap)
 register(sap);png(sap,'sapling',bark,leaf);model(sap,'cross',{'cross':sap});var(sap);item(sap,flat=True);loot(sap)
 vine=w+'_tendril';register(vine);png(vine,'tendril',leaf,board);model(vine,'cross',{'cross':vine});var(vine);item(vine,flat=True);loot(vine);addtag('block','climbable',vine);recipe(vine,['L','S'],{'L':ID+lf,'S':'minecraft:string'},vine,4)
 # Block models and state coverage for functional building sets.
 for suffix in ['stairs','slab','fence','fence_gate','door','trapdoor','button','pressure_plate']:
  n=w+'_'+suffix;register(n);loot(n);addtag('block','mineable/axe',n)
  if suffix=='stairs':
   for m,par in [(n,'stairs'),(n+'_inner','inner_stairs'),(n+'_outer','outer_stairs')]:model(m,par,{'bottom':pl,'top':pl,'side':pl})
   variants={}
   for face,rot in [('east',0),('south',90),('west',180),('north',270)]:
    for half in ['bottom','top']:
     for sh in ['straight','inner_left','inner_right','outer_left','outer_right']:
      m=n+('_inner' if sh.startswith('inner') else '_outer' if sh.startswith('outer') else '')
      y=rot+(270 if sh.endswith('left') else 0)+(90 if half=='top' and sh!='straight' else 0)
      variants[f'facing={face},half={half},shape={sh}']=variant(m,180 if half=='top' else 0,y%360,True)
   bstate(n,{'variants':variants});item(n);recipe(n,['P  ','PP ','PPP'],{'P':ID+pl},n,4)
  elif suffix=='slab':
   model(n,'slab',{'bottom':pl,'top':pl,'side':pl});model(n+'_top','slab_top',{'bottom':pl,'top':pl,'side':pl})
   bstate(n,{'variants':{'type=bottom':variant(n),'type=top':variant(n+'_top'),'type=double':variant(pl)}});item(n);recipe(n,['PPP'],{'P':ID+pl},n,6)
   data('loot_table/blocks/'+n,{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':ID+n,'functions':[{'function':'minecraft:set_count','count':2,'conditions':[{'condition':'minecraft:block_state_property','block':ID+n,'properties':{'type':'double'}}]},{'function':'minecraft:explosion_decay'}]}]}]})
  elif suffix=='fence':
   model(n+'_post','fence_post',{'texture':pl});model(n+'_side','fence_side',{'texture':pl});model(n+'_inventory','fence_inventory',{'texture':pl})
   bstate(n,{'multipart':[{'apply':variant(n+'_post') }]+[{'when':{face:'true'},'apply':variant(n+'_side',y=rot,uvlock=True)} for face,rot in [('north',0),('east',90),('south',180),('west',270)]]});item(n,n+'_inventory');recipe(n,['PSP','PSP'],{'P':ID+pl,'S':'minecraft:stick'},n,3)
  elif suffix=='fence_gate':
   for a in ['','_open','_wall','_wall_open']:model(n+a,'template_fence_gate'+a,{'texture':pl})
   bstate(n,{'variants':{f'facing={f},in_wall={str(wall).lower()},open={str(op).lower()}':variant(n+('_wall' if wall else '')+('_open' if op else ''),y=rot,uvlock=True) for f,rot in [('south',0),('west',90),('north',180),('east',270)] for wall in [False,True] for op in [False,True]}});item(n);recipe(n,['SPS','SPS'],{'P':ID+pl,'S':'minecraft:stick'},n)
  elif suffix=='door':
   png(n+'_bottom','door',board);png(n+'_top','door',board)
   for half in ['bottom','top']:
    for hinge in ['left','right']:
     for op in ['','_open']:model(n+'_'+half+'_'+hinge+op,'door_'+half+'_'+hinge+op,{'bottom':n+'_bottom','top':n+'_top'})
   bstate(n,{'variants':{f'facing={f},half={half},hinge={hinge},open={str(op).lower()}':variant(n+'_'+('bottom' if half=='lower' else 'top')+'_'+hinge+('_open' if op else ''),y=rot) for f,rot in [('east',0),('south',90),('west',180),('north',270)] for half in ['lower','upper'] for hinge in ['left','right'] for op in [False,True]}});item(n,n+'_bottom',True);recipe(n,['PP','PP','PP'],{'P':ID+pl},n,3)
   data('loot_table/blocks/'+n,{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':ID+n}],'conditions':[{'condition':'minecraft:block_state_property','block':ID+n,'properties':{'half':'lower'}},{'condition':'minecraft:survives_explosion'}]}]})
  elif suffix=='trapdoor':
   png(n,'door',board)
   for a in ['bottom','top','open']:model(n+'_'+a,'template_orientable_trapdoor_'+a,{'texture':n})
   bstate(n,{'variants':{f'facing={f},half={h},open={str(op).lower()}':variant(n+('_open' if op else '_'+h),180 if h=='top' and op else 0,rot) for f,rot in [('north',0),('east',90),('south',180),('west',270)] for h in ['bottom','top'] for op in [False,True]}});item(n,n+'_bottom');recipe(n,['PPP','PPP'],{'P':ID+pl},n,2)
  elif suffix=='button':
   for a in ['','_pressed','_inventory']:model(n+a,'button'+a,{'texture':pl})
   bstate(n,{'variants':{f'face={face},facing={f},powered={str(p).lower()}':variant(n+('_pressed' if p else ''),{'floor':0,'wall':90,'ceiling':180}[face],rot,True) for face in ['floor','wall','ceiling'] for f,rot in [('north',0),('east',90),('south',180),('west',270)] for p in [False,True]}});item(n,n+'_inventory');shapeless(n,[ID+pl],n)
  elif suffix=='pressure_plate':
   model(n,'pressure_plate_up',{'texture':pl});model(n+'_down','pressure_plate_down',{'texture':pl});bstate(n,{'variants':{'powered=false':variant(n),'powered=true':variant(n+'_down')}});item(n);recipe(n,['PP'],{'P':ID+pl},n)
  for kind in ['block','item']:
   addtag(kind,'wooden_'+{'stairs':'stairs','slab':'slabs','fence':'fences','fence_gate':'fence_gates','door':'doors','trapdoor':'trapdoors','button':'buttons','pressure_plate':'pressure_plates'}[suffix],n)
   if suffix in ['stairs','slab','fence','fence_gate','door','trapdoor','button','pressure_plate']:addtag(kind,{'stairs':'stairs','slab':'slabs','fence':'fences','fence_gate':'fence_gates','door':'doors','trapdoor':'trapdoors','button':'buttons','pressure_plate':'pressure_plates'}[suffix],n)
 # Tree placers based on vanilla feature types; geometry and all blocks are mod-specific.
 cfg=ref(tree);c=cfg;c['decorators']=[{'type':ID+'canopy_support','log':state(log,{'axis':'y'})}];c['trunk_provider']=state(log,{'axis':'y'});c['foliage_provider']=state(lf,{'distance':'7','persistent':'false','waterlogged':'false'})
 c['trunk_placer']['base_height']=min(20,c['trunk_placer']['base_height']+3)
 data('worldgen/feature/'+w+'_tree',cfg)
 normal_id,mega_id=sapling_feature_ids(w)
 trunk=c['trunk_placer']
 height_min=trunk['base_height']
 height_max=height_min+trunk['height_rand_a']+trunk['height_rand_b']
 wood_growth[w]={'sapling_tree':normal_id}
 if w=='titanwood':
  # Preserve the existing tall wild Titanwood; a lone sapling uses a narrow
  # spruce-like canopy and a single-column trunk with the same height range.
  normal=ref('spruce')
  nc=normal
  nc['decorators']=copy.deepcopy(c['decorators'])
  nc['trunk_provider']=copy.deepcopy(c['trunk_provider'])
  nc['foliage_provider']=copy.deepcopy(c['foliage_provider'])
  nc['trunk_placer']={**trunk,'type':'minecraft:straight_trunk_placer'}
  data('worldgen/feature/'+normal_id,normal)
 if mega_id:
  # This is a configured feature for sapling growth only. Existing placed
  # features and natural tree heights/densities stay unchanged.
  mega=copy.deepcopy(cfg);mc=mega;shape,radius=mega_woods[w]
  mc['minimum_size']={'type':'minecraft:two_layers_feature_size','limit':1,'lower_size':1,'upper_size':3}
  if shape=='pine':
   mc['foliage_placer']['radius']=radius
  elif shape=='cherry':
   mc['trunk_placer']['type']='minecraft:giant_trunk_placer'
   mc['foliage_placer']['radius']=radius
  else:
   mc['trunk_placer']['type']='minecraft:mega_jungle_trunk_placer'
   mc['foliage_placer']={'type':'minecraft:jungle_foliage_placer','height':3,'offset':0,'radius':radius}
  data('worldgen/feature/'+mega_id,mega)
  wood_growth[w].update(mega_tree=mega_id,mega_trunk_height=[height_min,height_max])
 data('worldgen/placed_feature/'+w+'_trees',{'feature':ID+w+'_tree','placement':[{'type':'minecraft:count','count':2},{'type':'minecraft:in_square'},{'type':'minecraft:surface_water_depth_filter','max_water_depth':0},{'type':'minecraft:heightmap','heightmap':'OCEAN_FLOOR'},{'type':'minecraft:block_predicate_filter','predicate':{'type':'minecraft:would_survive','state':state(sap,{'stage':'0'})}},{'type':'minecraft:biome'}]})
# Vanilla 26.1 moved random-patch scattering to placement modifiers.
def plant_patch_placement(pred):
 def triangle(n):return {'type':'minecraft:trapezoid','min':-n,'max':n,'plateau':0}
 return [{'type':'minecraft:count','count':15},
         {'type':'minecraft:offset','x':triangle(4),'y':triangle(2),'z':triangle(4)},
         {'type':'minecraft:block_predicate_filter','predicate':pred}]
for n,kind,fg,bg,glow in plants:
 register(n);png(n,'aquatic' if kind=='aquatic' else 'plant',bg,fg);model(n,'cross',{'cross':n})
 if kind=='aquatic':bstate(n,{'variants':{'waterlogged=true':variant(n),'waterlogged=false':variant(n)}})
 else:
  # A folded visual variant with its own geometry.
  png(n+'_folded','plant',bg,bg);model(n+'_folded','cross',{'cross':n+'_folded'})
  bstate(n,{'variants':{'active=false':variant(n),'active=true':variant(n+'_folded')}})
 item(n,flat=True);loot(n);addtag('block','flowers',n);addtag('item','flowers',n)
 # Each species naturally generates in its home biome.
 props={'waterlogged':'true'} if kind=='aquatic' else {'active':'false'}
 pred={'type':'minecraft:matching_blocks','blocks':'minecraft:water' if kind=='aquatic' else 'minecraft:air'}
 cfg={'type':'minecraft:simple_block','to_place':state(n,props)}
 data('worldgen/feature/'+n,cfg)
 data('worldgen/placed_feature/'+n,{'feature':ID+n,'placement':[{'type':'minecraft:count','count':2},{'type':'minecraft:in_square'},{'type':'minecraft:heightmap','heightmap':'OCEAN_FLOOR'},{'type':'minecraft:biome'}]+plant_patch_placement(pred)})
for n,glow,h,fg,kind in stones:
 cube(n,kind,h,fg);addtag('block','mineable/pickaxe',n);addtag('block','needs_stone_tool',n)
transforms={}
for w,*_ in woods:
 for suffix in ('_log','_wood'):
  n=ID+w+suffix
  transforms[n]={'transformer':'minecraft:axe','transform_data':{
      'block_state_provider':{'type':'minecraft:rule_based','rules':[{
          'if_true':{'type':'minecraft:matching_blocks','blocks':n},
          'then':{'type':'minecraft:copy_properties','source':state('stripped_'+w+suffix,{'axis':'y'})}
      }]},'item_damage_per_use':1,'sound':'minecraft:item.axe.strip'}}
dump(R/'data/neoforge/data_maps/block/transformables.json',{'values':transforms})
for (kind,n),v in tags.items():tag(kind,n,sorted(set(v)))
tag('block','dirt',[ID+b[0]+'_stone' for b in biomes if b[3]!='ocean' and b[3]!='cave'])
# Standard common ore, spawn and carver patterns preserve vanilla materials and mod compatibility.
base=ref('forest')
# Keep feature order consistent across all custom biomes and avoid shared vanilla order cycles.
feature_order=sorted([w[0]+'_trees' for w in woods])
cave=ref('lush_caves');ocean=ref('warm_ocean')
extras=['starshard','soulcrystal','aurora_crystal','ember_crystal','frost_crystal','opal_crystal','reefstone','skyshale','fungal_capstone','ancient_runestone']
for i,b in enumerate(biomes):
 n,w,w2,k,shape,bg,fg,temp,rain,alien=b
 lang['biome.arduousfantasy.'+n]=cap(n)
 biome=copy.deepcopy(base if k not in ('cave','ocean') else cave if k=='cave' else ocean)
 biome['temperature']=temp;biome['downfall']=rain;biome['has_precipitation']=rain>0
 # 26.3: environment attributes hold atmospheric colours, particles and audio.
 biome['effects']={'water_color':'#'+fg,'grass_color':'#'+fg,'foliage_color':'#'+fg}
 attrs={'minecraft:visual/fog_color':'#'+bg,
        'minecraft:visual/sky_color':'#'+('9fc6e8' if k not in ['cave','ocean'] else bg),
        'minecraft:visual/water_fog_color':'#'+bg,
        'minecraft:audio/ambient_sounds':{'loop':ID+'ambient.'+k,'mood':{'block_search_extent':8,'offset':2.0,'sound':'minecraft:ambient.cave','tick_delay':6000}}}
 if k in ['cave','forest','wetland','ocean']:
  attrs['minecraft:visual/ambient_particles']=[{'particle':{'type':'minecraft:glow'},'probability':0.0025 if alien else .0007}]
 biome['attributes']={**{k:v for k,v in biome['attributes'].items() if k.startswith('minecraft:gameplay/')},**attrs}
 f=copy.deepcopy(base['features'])
 f[9]=['minecraft:glow_lichen']
 if k not in ('ocean','cave'):
  f[9]+=[ID+i for i in feature_order if i in (w+'_trees',w2+'_trees')] if k not in ('dry','meadow','mountain') else [ID+w+'_trees']
  f[9]+=['minecraft:patch_grass_forest','minecraft:patch_pumpkin','minecraft:patch_sugar_cane']
 if k=='ocean':f[9]+=['minecraft:seagrass_warm']
 # surface plants in caves need dedicated underground formations; plants have cave floor placement via a scan.
 for suffix in ('bloom','frond','sporepod','spiral'):
  plant=n+'_'+suffix
  if k=='cave':
   pp=D/'worldgen/placed_feature'/f'{plant}.json';v=json.loads(pp.read_text());patch=v['placement'][-3:]
   v['placement']=[{'type':'minecraft:count','count':4},{'type':'minecraft:in_square'},{'type':'minecraft:height_range','height':{'type':'minecraft:uniform','min_inclusive':{'absolute':-48},'max_inclusive':{'absolute':45}}},{'type':'minecraft:environment_scan','direction_of_search':'down','max_steps':12,'target_condition':{'type':'minecraft:solid'},'allowed_search_condition':{'type':'minecraft:matching_blocks','blocks':'minecraft:air'}},{'type':'minecraft:offset','x':0,'y':1,'z':0},{'type':'minecraft:biome'}]+patch
   dump(pp,v)
  f[9].append(ID+plant)
 # formations in local modification step, rare and bounded
 formation=n+'_formation'; body=n+'_stone'; accent=extras[i%len(extras)]; size=8+(i%6)
 if shape=='titan':body=w+'_log';accent=w+'_leaves';size=62 if w!='titanwood' else 90
 if shape=='island':body='skyshale';accent=n+'_stone';size=7
 if shape=='fungus':body='fungalwood_log';accent='fungal_capstone';size=12
 if shape=='arch':size=6
 if shape=='cave':size=5
 conf={'shape':shape,'body':state(body),'accent':state(accent,{'persistent':'true','distance':'1','waterlogged':'false'}) if accent.endswith('_leaves') else state(accent),'size':size}
 data('worldgen/feature/'+formation,{'type':ID+'formation',**conf})
 placement=[{'type':'minecraft:rarity_filter','chance':11 if shape in ('titan','island') else 5},{'type':'minecraft:in_square'}]
 if k=='cave':placement += [{'type':'minecraft:height_range','height':{'type':'minecraft:uniform','min_inclusive':{'absolute':-48},'max_inclusive':{'absolute':45}}}]
 else:placement += [{'type':'minecraft:heightmap','heightmap':'OCEAN_FLOOR'}]
 placement += [{'type':'minecraft:biome'}]
 data('worldgen/placed_feature/'+formation,{'feature':ID+formation,'placement':placement})
 f[4].append(ID+formation)
 biome['features']=f
 data('worldgen/biome/'+n,biome)
# Ten secondary formations: individually registered decorative crystal and ancient rock clusters.
for j,accent in enumerate(extras):
    home=[0,2,1,11,12,37,4,35,13,24][j]
    b=biomes[home];n=accent+'_cluster';shape='reef' if b[3]=='ocean' else 'cave' if b[3]=='cave' else 'spire'
    data('worldgen/feature/'+n,{'type':ID+'formation','shape':shape,'body':state(b[0]+'_stone'),'accent':state(accent),'size':4+j%3})
    pl=[{'type':'minecraft:rarity_filter','chance':8},{'type':'minecraft:in_square'}]
    if shape=='cave':pl.append({'type':'minecraft:height_range','height':{'type':'minecraft:uniform','min_inclusive':{'absolute':-48},'max_inclusive':{'absolute':45}}})
    else:pl.append({'type':'minecraft:heightmap','heightmap':'OCEAN_FLOOR'})
    pl.append({'type':'minecraft:biome'})
    data('worldgen/placed_feature/'+n,{'feature':ID+n,'placement':pl})
    bp=D/'worldgen/biome'/f'{b[0]}.json';bj=json.loads(bp.read_text());bj['features'][4].append(ID+n);dump(bp,bj)
# biome tags for vanilla structure compatibility, no vanilla structure density changes.
for typ,vals in [('is_overworld',biomes),('is_ocean',[b for b in biomes if b[3]=='ocean']),('is_forest',[b for b in biomes if b[3]=='forest']),('is_mountain',[b for b in biomes if b[3]=='mountain']),('is_beach',[b for b in biomes if b[3]=='coast'])]:
 tag('worldgen/biome',typ,[ID+b[0] for b in vals])
for n,types in [('has_structure/village_plains',['meadow']),('has_structure/shipwreck',['ocean','coast']),('has_structure/ocean_ruin_warm',['ocean']),('has_structure/mineshaft',['forest','mountain','meadow','cave','dry','wetland']),('has_structure/stronghold',['forest','mountain','meadow','dry','wetland','coast'])]:
 tag('worldgen/biome',n,[ID+b[0] for b in biomes if b[3] in types])
# Custom surface rules overlay only the top solid layer of custom biomes; retain vanilla terrain router and bedrock.
noise=ref('overworld')
def condition(c,t):return {'type':'minecraft:condition','if_true':c,'then_run':t}
def rock(n):return {'type':'minecraft:block','result_state':state(n)}
rules=[]
for b in biomes:
 n,w,w2,k,*_=b
 if k=='cave':continue
 top=condition({'type':'minecraft:stone_depth','surface_type':'floor','offset':0,'add_surface_depth':False,'secondary_depth_range':0},rock(n+'_stone'))
 rules.append(condition({'type':'minecraft:biome','biome_is':[ID+n]},top))
material_rule=ref('overworld_material_rule')
material_rule['sequence'].insert(3,condition({'type':'minecraft:above_preliminary_surface'},{'type':'minecraft:sequence','sequence':rules}))
data('worldgen/material_rule/fantasy',material_rule)
noise['material_rule']=ID+'fantasy'
data('worldgen/noise_settings/fantasy',noise)
# Explicit climate grid covers surface, coast, ocean and caves. Mixed adds vanilla biomes without overwriting normal preset.
def climate(t,h,c,e,d,w):return {'temperature':t,'humidity':h,'continentalness':c,'erosion':e,'depth':d,'weirdness':w,'offset':0.0}
def preset(mode):
 subset=[b for b in biomes if mode!='alien' or b[-1]]
 land=[b for b in subset if b[3] not in ('ocean','coast','cave')]
 ocean=[b for b in subset if b[3]=='ocean'];coast=[b for b in subset if b[3]=='coast'];caves=[b for b in subset if b[3]=='cave']
 grid=[]
 def add(name,t,h,c,e,d,w):grid.append({'biome':name,'parameters':climate(t,h,c,e,d,w)})
 bins=[[-1,-.55],[-.55,-.15],[-.15,.2],[.2,.55],[.55,1]]
 for ti,t in enumerate(bins):
  for hi,h in enumerate(bins):
   # Temperature and rainfall sort, then climate weirdness rotates between choices.
   pool=sorted(land,key=lambda b:abs(b[7]-(ti*.43-.15))+.65*abs(b[8]-hi/4))
   for ei,e in enumerate(([-1,-.35],[-.35,.35],[.35,1])):
    for wi,wr in enumerate(([-1,-.05],[-.05,.05],[.05,1])):
     idx=(ti*11+hi*7+ei*3+wi)%len(land)
     chosen=land[idx] if wi!=1 else pool[(ti+hi+ei)%min(5,len(pool))]
     if ei==0 and wi==0:
      mountains=[b for b in land if b[3]=='mountain'];chosen=mountains[(ti+hi)%len(mountains)] if mountains else chosen
     name=ID+chosen[0]
     if mode=='mixed' and (ti+hi+ei+wi)%4==0:
      name='minecraft:'+(['snowy_plains','taiga','forest','plains','savanna'][ti] if wi!=2 else ['grove','old_growth_pine_taiga','birch_forest','jungle','desert'][ti])
     add(name,t,h,[-.19,1],e,0,wr)
   add(ID+coast[(ti+hi)%len(coast)][0] if mode!='mixed' or hi%2 else 'minecraft:beach',t,h,[-.45,-.19],[-1,1],0,[-1,1])
   add(ID+ocean[(ti+hi)%len(ocean)][0] if mode!='mixed' or hi%2 else 'minecraft:ocean',t,h,[-1.2,-.45],[-1,1],0,[-1,1])
   add(ID+caves[(ti+hi)%len(caves)][0] if mode!='mixed' or hi%2 else 'minecraft:lush_caves',t,h,[-.19,1],[-1,1],[.5,1.5],[-1,1])
 # A vanilla Nether and End remain unchanged.
 dims={'minecraft:overworld':{'type':'minecraft:overworld','generator':{'type':'minecraft:noise','settings':ID+'fantasy','biome_source':{'type':'minecraft:multi_noise','biomes':grid}}},'minecraft:the_nether':{'type':'minecraft:the_nether','generator':{'type':'minecraft:noise','settings':'minecraft:nether','biome_source':{'type':'minecraft:multi_noise','preset':'minecraft:nether'}}},'minecraft:the_end':{'type':'minecraft:the_end','generator':{'type':'minecraft:noise','settings':'minecraft:end','biome_source':{'type':'minecraft:the_end'}}}}
 data('worldgen/world_preset/'+mode,{'dimensions':dims})
 lang['generator.arduousfantasy.'+mode]={'mixed':'Arduous: Mixed World','fantasy':'Arduous: Complete Fantasy','alien':'Arduous: Alien World'}[mode]
for mode in ['mixed','fantasy','alien']:preset(mode)
tag('worldgen/world_preset','normal',[ID+m for m in ['mixed','fantasy','alien']])
asset('lang/en_us',lang)
asset('sounds',{f'ambient.{k}':{'sounds':[{'name':ID+'ambient/'+k,'stream':True,'volume':0.55}]} for k in ['forest','mountain','meadow','wetland','dry','cold','ocean','cave','coast']})
# Java catalog generated from same source as assets.
def wood_java(w):
 growth=wood_growth[w[0]]
 if 'mega_tree' not in growth:
  return f'new Wood("{w[0]}",{w[4]})'
 low,high=growth['mega_trunk_height']
 return f'new Wood("{w[0]}",{w[4]},"{growth["sapling_tree"]}","{growth["mega_tree"]}",{low},{high})'
p=ROOT/'src/main/java/com/arduous/fantasy/Catalog.java'
p.write_text('package com.arduous.fantasy;\npublic final class Catalog {\n public record Wood(String id,int glow,String saplingTree,String megaTree,int megaMinHeight,int megaMaxHeight){\n  public Wood(String id,int glow){this(id,glow,id+"_tree",null,0,0);}\n }\n public record Plant(String id,String kind,int glow){}\n public record Stone(String id,int glow){}\n public static final Wood[] WOODS={\n'+',\n'.join(wood_java(w) for w in woods)+'};\n public static Wood megaSapling(String itemId){\n  if(!itemId.endsWith("_sapling")) return null;\n  for(Wood wood: WOODS) if(wood.megaTree()!=null && itemId.equals(wood.id()+"_sapling")) return wood;\n  return null;\n }\n public static final Plant[] PLANTS={\n'+',\n'.join(f'new Plant("{p[0]}","{p[1]}",{p[4]})' for p in plants)+'};\n public static final Stone[] STONES={\n'+',\n'.join(f'new Stone("{s[0]}",{s[1]})' for s in stones)+'};\n}\n')
dump(ROOT/'docs/catalog.json',{'woods':[dict(id=w[0],tree=w[5],leaf_light=w[4],**wood_growth[w[0]]) for w in woods],'biomes':[dict(id=b[0],wood=b[1],secondary=b[2],type=b[3],formation=b[4],temperature=b[7],rainfall=b[8],alien=bool(b[9])) for b in biomes],'plants':[dict(id=p[0],kind=p[1],light=p[4]) for p in plants],'stone':[dict(id=s[0],light=s[1]) for s in stones],'registered_blocks':sorted(blocks)})
print(f'{len(biomes)} biomes, {len(woods)} woods, {len(plants)} plants, {len(stones)} stones, {len(blocks)} blocks')

# Keep shared vanilla/JEI/REI tooltips in sync with generated default worldgen.
from generate_surface import generate as generate_surface
generate_surface(biomes)
from generate_boats import generate as generate_boats
generate_boats()
import generate_sky_compat
generate_sky_compat.generate()
from generate_recipe_viewer_hints import generate as generate_recipe_viewer_hints
generate_recipe_viewer_hints()
