#!/usr/bin/env python3
"""Generate the 35 biome-specific farmland resources from the existing dirt palette."""
import hashlib, json, random
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'src/main/resources'; A=R/'assets/arduousfantasy'; D=R/'data/arduousfantasy'; NS='arduousfantasy:'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
def tag(path,ids):
    data=read(path) if path.exists() else {'replace':False,'values':[]}
    data['values']=sorted(set(data['values'])|{NS+x for x in ids});write(path,data)
def version():
    return next(x.split('=',1)[1].strip() for x in (ROOT/'gradle.properties').read_text().splitlines() if x.startswith('minecraft_version='))
def generate():
    v=version(); newest=v=='26.3'; modern=v.startswith('26.')
    catalog=read(ROOT/'docs/catalog.json'); lang=read(A/'lang/en_us.json'); farmlands={}
    for biome,terrain in catalog['surface_blocks'].items():
        name=biome+'_farmland'; dirt=terrain['dirt']; farmlands[biome]=name
        # Derive dry furrows and saturated dark furrows from our exact soil texture.
        soil=Image.open(A/'textures/block'/f'{dirt}.png').convert('RGB')
        dry=Image.new('RGB',(16,16)); wet=Image.new('RGB',(16,16))
        rng=random.Random(int(hashlib.sha256(name.encode()).hexdigest()[:16],16))
        for y in range(16):
            for x in range(16):
                ridges=(0.70,0.92,1.05,0.93)
                factor=ridges[x%4]; noise=rng.randint(-4,4)
                pixel=soil.getpixel((x,y))
                shade=tuple(max(0,min(255,round(c*factor+noise))) for c in pixel)
                dry.putpixel((x,y),shade)
                wet.putpixel((x,y),tuple(round(c*0.69) for c in shade))
        for suffix,im in [('',dry),('_moist',wet)]:
            n=name+suffix;im.save(A/'textures/block'/f'{n}.png')
            textures={'bottom':NS+'block/'+dirt,'side':NS+'block/'+dirt,'top':NS+'block/'+n} if newest else {'dirt':NS+'block/'+dirt,'top':NS+'block/'+n}
            write(A/'models/block'/f'{n}.json',{'parent':'minecraft:block/template_cube_bottom_top_indented' if newest else 'minecraft:block/template_farmland','textures':textures})
        write(A/'blockstates'/f'{name}.json',{'variants':{f'moisture={i}':{'model':NS+'block/'+name+('_moist' if i==7 else '')} for i in range(8)}})
        write(A/'models/item'/f'{name}.json',{'parent':NS+'block/'+name})
        if (A/'items').exists():write(A/'items'/f'{name}.json',{'model':{'type':'minecraft:model','model':NS+'item/'+name}})
        lang['block.arduousfantasy.'+name]=name.replace('_',' ').title()
        # Like vanilla farmland, breaking always yields dirt, even with Silk Touch.
        write(D/'loot_table/blocks'/f'{name}.json',read(D/'loot_table/blocks'/f'{dirt}.json'))
    ids=list(farmlands.values())
    write(A/'lang/en_us.json',lang)
    tag(R/'data/minecraft/tags/block/mineable/shovel.json',ids)
    tag(D/'tags/block/farmland.json',ids)
    tag(D/'tags/item/farmland.json',ids)
    tag(D/'tags/block/surface_terrain.json',ids)
    if modern:
        for t in ['supports_crops','grows_crops','supports_vegetation']:
            tag(R/f'data/minecraft/tags/block/{t}.json',ids)
    if newest:
        path=R/'data/neoforge/data_maps/block/transformables.json'; data=read(path)
        for biome,name in farmlands.items():
            for source in (catalog['surface_blocks'][biome]['grass'],catalog['surface_blocks'][biome]['dirt']):
                data['values'][NS+source]={'transformer':'minecraft:hoe','transform_data':{'block_state_provider':{'type':'minecraft:rule_based','rules':[{'if_true':{'type':'minecraft:all_of','predicates':[{'type':'minecraft:matching_blocks','blocks':NS+source},{'type':'minecraft:matching_block_tag','offset':[0,1,0],'tag':'minecraft:air'}]},'then':{'id':NS+name,'properties':{'moisture':'0'}}}]},'disallowed_faces':['down'],'item_damage_per_use':1,'sound':'minecraft:item.hoe.till'}}
        write(path,data)
    catalog['registered_blocks']=sorted(set(catalog['registered_blocks'])|set(ids));catalog['farmland_blocks']=farmlands
    write(ROOT/'docs/catalog.json',catalog)
    print(f'Generated {len(ids)} biome-specific farmland blocks, dry/wet textures and native tilling resources.')
if __name__=='__main__':generate()
