#!/usr/bin/env python3
"""Generate fantasy boat assets and compatibility data from our own timber textures."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageStat
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'src/main/resources'
A=R/'assets/arduousfantasy'
D=R/'data/arduousfantasy'
NS='arduousfantasy:'
LEGACY=False
ITEM_DEFINITIONS=False
def put(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def ingredient(name):
    return ({'tag':name[1:]} if name.startswith('#') else {'item':name}) if LEGACY else name
def tag(path,values): put(path,{'replace':False,'values':sorted(values)})
def texture(path,im):
    path.parent.mkdir(parents=True,exist_ok=True); im.save(path)
def unlock(name, ingredient_id):
    put(D/'advancement/recipes/transportation'/f'{name}.json', {
        'parent':'minecraft:recipes/root',
        'criteria':{'has_material':{'trigger':'minecraft:inventory_changed',
                                   'conditions':{'items':[{'items':ingredient_id}]}}},
        'requirements':[['has_material']],
        'rewards':{'recipes':[NS+name]}})
def generate():
    catalog=json.loads((ROOT/'docs/catalog.json').read_text())
    woods=[w['id'] for w in catalog['woods']]
    lang=json.loads((A/'lang/en_us.json').read_text())
    for wood in woods:
        plank=Image.open(A/'textures/block'/f'{wood}_planks.png').convert('RGB')
        avg=tuple(round(c) for c in ImageStat.Stat(plank).mean)
        def shade(f): return tuple(max(0,min(255,round(c*f))) for c in avg)
        for chest in (False,True):
            kind='chest_boat' if chest else 'boat'
            name=f'{wood}_{kind}'
            display=lang['block.arduousfantasy.'+wood+'_planks'].removesuffix(' Planks') + (' Chest Boat' if chest else ' Boat')
            lang['item.'+NS.replace(':','.')+name]=display
            lang['entity.'+NS.replace(':','.')+name]=display
            recipe={'type':'minecraft:crafting_shapeless','category':'misc','group':'chest_boat',
                    'ingredients':[ingredient(NS+wood+'_boat'),ingredient('minecraft:chest')],
                    'result':{'id':NS+name,'count':1}} if chest else {
                    'type':'minecraft:crafting_shaped','category':'misc','group':'boat','pattern':['P P','PPP'],
                    'key':{'P':ingredient(NS+wood+'_planks')},'result':{'id':NS+name,'count':1}}
            put(D/'recipe'/f'{name}.json',recipe)
            unlock(name, NS+wood+('_boat' if chest else '_planks'))
            put(A/'models/item'/f'{name}.json',{'parent':'minecraft:item/generated','textures':{'layer0':NS+'item/'+name}})
            if ITEM_DEFINITIONS: put(A/'items'/f'{name}.json',{'model':{'type':'minecraft:model','model':NS+'item/'+name}})
            # Original pixel-art inventory silhouette; no vanilla texture copied.
            icon=Image.new('RGBA',(16,16)); canvas=ImageDraw.Draw(icon)
            outline=shade(.37); mid=shade(.79); top=shade(1.24); light=shade(1.5)
            canvas.polygon([(1,6),(3,5),(12,5),(14,4),(15,5),(14,10),(11,13),(5,13),(2,10)],fill=outline)
            canvas.polygon([(2,6),(5,7),(12,7),(14,5),(13,9),(10,11),(5,11),(3,9)],fill=mid)
            canvas.line([(3,6),(5,8),(11,8),(14,6)],fill=top,width=1)
            canvas.line([(4,11),(10,12),(13,9)],fill=shade(.58),width=1)
            canvas.line([(2,3),(7,9),(10,12)],fill=outline,width=2)
            canvas.line([(2,3),(7,9)],fill=top,width=1)
            canvas.point((2,3),fill=light)
            if chest:
                canvas.rectangle((7,3,12,8),fill=(66,40,22),outline=(36,26,20))
                canvas.rectangle((8,4,11,6),fill=(171,115,53))
                canvas.line((8,6,11,6),fill=(94,58,26))
                canvas.point((9,6),fill=(235,200,100))
            texture(A/'textures/item'/f'{name}.png',icon)
            # BoatModel's native UV atlas: tile the matching plank image, shade paddles and
            # provide a separately coloured chest region (128x64 / 128x128).
            atlas=Image.new('RGB',(128,128 if chest else 64))
            for y in range(atlas.height):
                for x in range(atlas.width):
                    rgb=plank.getpixel((x%16,y%16))
                    if x>=62 and y<40: rgb=tuple(int(c*.77) for c in rgb)
                    if chest and 59<=y<100 and x<48:
                        intensity=sum(rgb)/(3*255)
                        rgb=tuple(int(c*(.65+.4*intensity)) for c in (174,115,61))
                    atlas.putpixel((x,y),rgb)
            if chest:
                draw=ImageDraw.Draw(atlas)
                draw.rectangle((0,60,5,64),fill=(205,175,84))
            texture(A/'textures/entity'/kind/f'{wood}.png',atlas)
    put(A/'lang/en_us.json',lang)
    tag(D/'tags/item/planks.json',[NS+w+'_planks' for w in woods])
    tag(R/'data/minecraft/tags/item/boats.json',[NS+w+'_boat' for w in woods])
    tag(R/'data/minecraft/tags/item/chest_boats.json',[NS+w+'_chest_boat' for w in woods])
    if not LEGACY:
        tag(R/'data/minecraft/tags/entity_type/boat.json',[NS+w+'_boat' for w in woods])
        tag(R/'data/c/tags/entity_type/boats.json',[NS+w+'_chest_boat' for w in woods]+['#minecraft:boat'])
    unlock('oak_sign_from_fantasy_planks','#'+NS+'planks')
    # A sign is the one ordinary plank recipe without a matching fantasy sign block.
    # Explicit mod-only input avoids changing vanilla recipes or creating an oak boat conflict.
    put(D/'recipe/oak_sign_from_fantasy_planks.json',{'type':'minecraft:crafting_shaped','category':'misc','group':'wooden_sign',
        'pattern':['PPP','PPP',' S '],'key':{'P':ingredient('#'+NS+'planks'),'S':ingredient('minecraft:stick')},
        'result':{'id':'minecraft:oak_sign','count':3}})
    catalog['registered_boat_items']=sorted(w+s for w in woods for s in ('_boat','_chest_boat'))
    put(ROOT/'docs/catalog.json',catalog)
if __name__=='__main__': generate()
