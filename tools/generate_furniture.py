#!/usr/bin/env python3
"""Generate original, colour matched furniture artwork and conditional recipes."""
from pathlib import Path
from PIL import Image, ImageDraw
import json, sys
ROOT=Path(__file__).resolve().parents[1]
NS='arduousfantasy:'
CATS=('wood','root','branch','tendril','fence','fence_gate','door','trapdoor','button','pressure_plate','mosaic','carved','sign','hanging_sign','chest','ladder')
def read(p): return json.loads(p.read_text())
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n')
def save(p,im):
 p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
def tinted(c,delta): return tuple(max(0,min(255,x+delta)) for x in c[:3])+(255,)
def generate(root=ROOT):
 r=root/'src/main/resources';a=r/'assets/arduousfantasy'; d=r/'data/arduousfantasy'; rp=d/'recipe'; cat=read(root/'docs/catalog.json')
 v=next(l.split('=',1)[1] for l in (root/'gradle.properties').read_text().splitlines() if l.startswith('minecraft_version='))
 old=v in ('1.21.1','1.21.3'); baked=v in ('26.2','26.3'); items=(a/'items').exists()
 sample=read(rp/'luminwood_fence.json'); obj=isinstance(sample['key']['P'],dict)
 # Tag "chains" was renamed to iron_chain in modern versions.
 chain='minecraft:iron_chain' if v in ('1.21.10','26.1.2','26.2','26.3') else 'minecraft:chain'
 ing=lambda i: {'item':i} if obj else i
 variants={}; walls=[]; products=[]; priorities={}; lang=read(a/'lang/en_us.json')
 def texture(id): return NS+'block/'+id
 def model(id): return NS+'block/'+id
 def item_model(id):return NS+'item/'+id
 def states(id,data):write(a/'blockstates'/f'{id}.json',{'variants':data})
 def blockmodel(id,data):write(a/'models/block'/f'{id}.json',data)
 def tag(kind,name,ids):
  p=r/'data/minecraft/tags'/kind/(name+'.json'); t=read(p) if p.exists() else {'replace':False,'values':[]}; t['values']=sorted(set(t['values'])|{NS+x for x in ids});write(p,t)
 def loot(id,drop,wood):
  t=read(d/'loot_table/blocks'/f'{wood}_fence.json');t['pools'][0]['entries'][0]['name']=NS+drop;write(d/'loot_table/blocks'/f'{id}.json',t)
 def shaped(name,output,pattern,key,count,cat='misc'):
  write(rp/(name+'.json'),{'type':'minecraft:crafting_shaped','category':cat,'pattern':pattern,'key':{k:ing(x) for k,x in key.items()},'result':{'id':NS+output,'count':count}})
 def turn(m,y): return {'model':model(m),**({'y':y} if y else {})}
 for row in cat['woods']:
  n=row['id']; plank=Image.open(a/'textures/block'/f'{n}_planks.png').convert('RGBA'); woodcolor=tuple(sum(p[k] for p in plank.getdata())//256 for k in range(3))+(255,)
  base=woodcolor; light=tinted(base,35); dark=tinted(base,-48); mid=tinted(base,-20); metal=(187,157,96,255); metal_dark=(87,69,45,255)
  def grain(size):
   im=Image.new('RGBA',size,base)
   for y in range(size[1]):
    for x in range(size[0]): im.putpixel((x,y),plank.getpixel((x%16,y%16)))
   return im
  def box(im,xy,col):ImageDraw.Draw(im).rectangle(xy,fill=col)
  def frame(im,xy):
   x,y,x2,y2=xy;draw=ImageDraw.Draw(im)
   draw.rectangle(xy,outline=dark);draw.line((x+1,y+1,x2-1,y+1),fill=light);draw.line((x+1,y2-1,x2-1,y2-1),fill=mid)
  sign=n+'_sign'; wall=n+'_wall_sign'; hanging=n+'_hanging_sign'; wh=n+'_wall_hanging_sign'; chest=n+'_chest'; ladder=n+'_ladder'
  products += [sign,hanging,chest,ladder]; walls += [wall,wh]
  # Native particle-only entity models for early versions. Newer versions use native baked geometry.
  for id in [sign,wall,hanging,wh,chest]:
   blockmodel(id,{'textures':{'particle':texture(n+'_planks')}});states(id,{'':{'model':model(id)}})
  if baked:
   for id in [sign,wall,hanging,wh]:
    tex=sign if id in (sign,wall) else hanging
    def data(template):return {'parent':'minecraft:block/'+template,'textures':{'all':texture(tex),'particle':texture(n+'_planks')}}
    if id in (wall,wh):
     blockmodel(id,data('template_wall_sign' if id==wall else 'template_wall_hanging_sign'))
     states(id,{'facing='+f:turn(id,y) for f,y in [('south',0),('west',90),('north',180),('east',270)]})
    else:
     state={}
     for attached in ([False,True] if id==hanging else [False]):
      for i in range(4):
       m=id+('_attached' if attached else '')+'_rot_'+str(i)
       template='template_'+('attached_' if attached else '')+('hanging_sign' if id==hanging else 'sign')+'_rot_'+str(i)
       blockmodel(m,data(template))
      for rot in range(16):
       key=('attached='+str(attached).lower()+',' if id==hanging else '')+'rotation='+str(rot);state[key]=turn(id+('_attached' if attached else '')+'_rot_'+str(rot%4),(rot//4)*90)
     states(id,state)
   for id in [sign,hanging]:
    im=grain((32,32))
    if id==sign:
     frame(im,(0,2,23,13));frame(im,(0,16,23,27))
    else:
     frame(im,(2,16,15,25));frame(im,(18,16,31,25))
     # Chain areas use metal and precise transparency for their intersecting planes.
     box(im,(22,7,24,12),(0,0,0,0));box(im,(23,7,23,12),metal_dark);box(im,(28,8,30,11),metal)
    save(a/'textures/block'/f'{id}.png',im)
  else:
   im=grain((64,32)); frame(im,(2,2,25,13));frame(im,(28,2,51,13));save(a/'textures/entity/signs'/f'{n}.png',im)
   im=grain((64,32)); frame(im,(2,14,15,23));frame(im,(18,14,31,23))
   for x1,x2 in [(0,5),(6,11),(14,37)]:
    box(im,(x1,6,x2,11),(0,0,0,0))
    for x in range(x1+1,x2+1,3):box(im,(x,6,x,11),metal_dark)
   save(a/'textures/entity/signs/hanging'/f'{n}.png',im)
  # Three chest atlas parts, shaded timber with native animated lid/lock.
  for suffix,width in [('',14),('_left',15),('_right',15)]:
   im=grain((64,64))
   for y,h in [(0,5),(19,10)]:
    z=14
    # UV unwrap: top/bottom then left/front/right/back
    for x,w in [(0,z),(z,width),(z+width,z),(z+width+z,width)]:
     frame(im,(x,y+z,x+w-1,y+z+h-1))
    frame(im,(z,y,z+width-1,y+z-1));frame(im,(z+width,y,z+width*2-1,y+z-1))
   box(im,(0,0,5,4),metal_dark);box(im,(1,1,4,3),metal);box(im,(1,1,4,1),(231,211,160,255))
   save(a/'textures/entity/chest'/f'{n}{suffix}.png',im)
  # Item sprites: transparent, readable silhouettes in Creative.
  for id in [sign,hanging,ladder,chest]:
   im=Image.new('RGBA',(16,16)); dr=ImageDraw.Draw(im)
   if id==sign:
    box(im,(7,8,8,15),dark);box(im,(7,9,7,14),light)
    box(im,(1,2,14,9),base);frame(im,(1,2,14,9))
   elif id==hanging:
    for x in (3,12):box(im,(x,0,x,5),metal_dark);box(im,(x,1,x,3),metal)
    box(im,(1,5,14,14),base);frame(im,(1,5,14,14))
   elif id==ladder:
    for x in (2,11):box(im,(x,0,x+2,15),mid);box(im,(x,0,x,15),light)
    for y in (1,5,9,13):box(im,(4,y,11,y+1),base);box(im,(4,y+1,11,y+1),dark)
    save(a/'textures/block'/f'{id}.png',im)
   else:
    dr.polygon([(1,5),(6,1),(15,4),(10,8)],fill=light,outline=dark);dr.polygon([(1,5),(10,8),(10,15),(1,12)],fill=base,outline=dark);dr.polygon([(10,8),(15,4),(15,11),(10,15)],fill=mid,outline=dark)
    dr.line((1,8,10,11,15,7),fill=dark);box(im,(5,8,7,10),metal)
   save(a/'textures/item'/f'{id}.png',im)
   write(a/'models/item'/f'{id}.json',{'parent':'minecraft:item/generated','textures':{'layer0':item_model(id)}})
   if items:write(a/'items'/f'{id}.json',{'model':{'type':'minecraft:model','model':item_model(id)}})
   lang['block.'+NS.replace(':','.')+id]=n.replace('_',' ').title()+' '+id[len(n)+1:].replace('_',' ').title()
   loot(id,id,n)
  for id,drop in [(wall,sign),(wh,hanging)]:
   lang['block.arduousfantasy.'+id]=lang['block.arduousfantasy.'+drop];loot(id,drop,n)
  blockmodel(ladder,{'parent':'minecraft:block/ladder','textures':{'particle':texture(ladder),'texture':texture(ladder)},'render_type':'minecraft:cutout'})
  states(ladder,{'facing='+f:turn(ladder,y) for f,y in [('north',0),('east',90),('south',180),('west',270)]})
  p=NS+n+'_planks'; log=NS+'stripped_'+n+'_log'
  sign_recipe='0_furniture_sign_'+n if old else sign
  shaped(sign_recipe,sign,['PPP','PPP',' S '],{'P':p,'S':'minecraft:stick'},3); priorities[NS+sign_recipe]=100
  shaped(hanging,hanging,['C C','LLL','LLL'],{'C':chain,'L':log},6)
  chest_recipe='0_furniture_chest_'+n if old else chest
  shaped(chest_recipe,chest,['PPP','P P','PPP'],{'P':p},1); priorities[NS+chest_recipe]=100
  shaped(ladder,ladder,['P P','SSS','P P'],{'P':p,'S':'minecraft:stick'},3)
  # Conversion gives all existing vanilla and third-party chest consumers a route,
  # without changing their recipes or the boat, slab and stair categories.
  write(rp/(chest+'_to_chest.json'),{'type':'minecraft:crafting_shapeless','category':'misc','ingredients':[ing(NS+chest)],'result':{'id':'minecraft:chest','count':1}})
 for name in ('signs','standing_signs','wall_signs','ceiling_hanging_signs','wall_hanging_signs','all_hanging_signs'):
  ids={'signs':[i for i in products if i.endswith('_sign') and not i.endswith('_hanging_sign')]+[i for i in walls if not i.endswith('_hanging_sign')], 'standing_signs':[i for i in products if i.endswith('_sign') and not i.endswith('_hanging_sign')], 'wall_signs':[i for i in walls if not i.endswith('_hanging_sign')], 'ceiling_hanging_signs':[i for i in products if i.endswith('_hanging_sign')], 'wall_hanging_signs':[i for i in walls if i.endswith('_hanging_sign')], 'all_hanging_signs':[i for i in products+walls if i.endswith('_hanging_sign')]}[name]
  tag('block',name,ids)
 tag('block','mineable/axe',products+walls);tag('block','climbable',[i for i in products if i.endswith('_ladder')])
 tag('item','signs',[i for i in products if i.endswith('_sign') and not i.endswith('_hanging_sign')]);tag('item','hanging_signs',[i for i in products if i.endswith('_hanging_sign')])
 for t in ['chests','chests/wooden']:
  q=r/'data/c/tags/item'/ (t+'.json');write(q,{'replace':False,'values':[NS+i for i in products if i.endswith('_chest')]})
 # Existing generic sign recipe is retained as a lower-priority mixed-plank fallback.
 # The generic mixed-plank fallback remains, with exact matches prioritized.
 if not old: write(r/'data/neoforge/recipe_priorities.json',{'entries':dict(sorted(priorities.items(),key=lambda pair: not pair[0].endswith('_chest')))})
 for path in rp.glob('*.json'):
  t=read(path); out=t['result'].get('id',t['result'].get('item',''))
  if not out.startswith(NS):continue
  for wood in cat['woods']:
   n=wood['id']
   if out.startswith(NS+n+'_') and out[len(NS+n+'_'):] in CATS:
    category=out[len(NS+n+'_'):]
    cond={'type':NS+'wood_piece_enabled','category':category,'item':out}
    current=t.get('neoforge:conditions',[])
    t['neoforge:conditions']=[c for c in current if c.get('type')!=NS+'wood_piece_enabled']+[cond];write(path,t);break
 # Extra native wooden fuel entries for chests and ladders.
 if 'native_decorative_fuels' in cat:
  fuels=cat['native_decorative_fuels']
  fuels.update({w['id']+'_'+suffix:300 for w in cat['woods'] for suffix in ('chest','ladder')})
  fuel_path=r/'data/neoforge/data_maps/item/furnace_fuels.json'
  if fuel_path.exists():write(fuel_path,{'values':{NS+k:{'burn_time':ticks} for k,ticks in sorted(fuels.items())}})
 cat['registered_blocks']=sorted(set(cat['registered_blocks'])|set(products)|set(walls));cat['registered_wall_blocks']=sorted(walls)
 write(root/'docs/catalog.json',cat);write(a/'lang/en_us.json',lang)
if __name__=='__main__':generate(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
