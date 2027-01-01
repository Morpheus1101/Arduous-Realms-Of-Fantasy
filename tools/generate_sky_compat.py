#!/usr/bin/env python3
"""Generate palette-preserving terrain slabs for the optional Sky APIs."""
from generate_surface import ROOT,R,A,D,NS,read,write,tag,biome_catalog
from PIL import Image
import json

def generate():
    catalog=read(ROOT/'docs/catalog.json')
    lang=read(A/'lang/en_us.json')
    recipe=read(D/'recipe/azurewood_slab.json')
    loot=read(D/'loot_table/blocks/azurewood_slab.json')
    materials=[]
    for b in biome_catalog():
        n=b[0]
        materials.append((n+'_stone',n+'_stone_slab','stone'))
        if b[3] not in ('cave','ocean'):
            materials.extend([(n+'_grass_block',n+'_grass_slab','grass'),(n+'_dirt',n+'_dirt_slab','dirt')])
    soil=[]; rock=[]; slabs=[]
    for full,slab,kind in materials:
        slabs.append(slab); (rock if kind=='stone' else soil).append(slab)
        model=read(A/'models/block'/f'{full}.json')
        tx=model['textures']
        tex={k:tx.get(k,tx.get('all')) for k in ('top','bottom','side')}
        assert all(tex.values()),full
        if kind=='grass':
            # Slab parents sample opposite halves of their side texture.
            im=Image.open(A/'textures/block'/f'{full}_side.png')
            out=Image.new('RGB',(16,16))
            strip=im.resize((16,8),Image.Resampling.NEAREST)
            out.paste(strip,(0,0));out.paste(strip,(0,8))
            out.save(A/'textures/block'/f'{slab}_side.png')
            tex['side']=NS+'block/'+slab+'_side'
        for suffix,parent in [('', 'minecraft:block/slab'),('_top','minecraft:block/slab_top')]:
            write(A/'models/block'/f'{slab}{suffix}.json',{'parent':parent,'textures':tex})
        write(A/'models/item'/f'{slab}.json',{'parent':NS+'block/'+slab})
        if (A/'items').is_dir():
            write(A/'items'/f'{slab}.json',{'model':{'type':'minecraft:model','model':NS+'item/'+slab}})
        write(A/'blockstates'/f'{slab}.json',{'variants':{f'type={k}':{'model':NS+'block/'+v} for k,v in [('bottom',slab),('top',slab+'_top'),('double',full)]}})
        write(D/'recipe'/f'{slab}.json',json.loads(json.dumps(recipe).replace('azurewood_planks',full).replace('azurewood_slab',slab)))
        write(D/'loot_table/blocks'/f'{slab}.json',json.loads(json.dumps(loot).replace('azurewood_slab',slab)))
        lang['block.arduousfantasy.'+slab]=slab.replace('_',' ').title()
    write(A/'lang/en_us.json',lang)
    for path,values in [('mineable/shovel',soil),('mineable/pickaxe',rock),('slabs',slabs)]:
        tag(R/'data/minecraft/tags/block'/f'{path}.json',values)
    tag(R/'data/minecraft/tags/item/slabs.json',slabs)
    tag(D/'tags/block/surface_terrain.json',slabs)
    catalog['registered_blocks']=sorted(set(catalog['registered_blocks'])|set(slabs))
    catalog['terrain_slabs']={full:slab for full,slab,kind in materials}
    write(ROOT/'docs/catalog.json',catalog)
    print(f'Generated {len(slabs)} native terrain slabs for optional smoothing.')
if __name__=='__main__':generate()
