#!/usr/bin/env python3
"""Generate native mechanical compatibility assets and tags for existing terrain and vegetation."""
import json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'src/main/resources'; A=R/'assets/arduousfantasy'; D=R/'data/arduousfantasy'; NS='arduousfantasy:'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
def tag(path,ids):
    j=read(path) if path.exists() else {'replace':False,'values':[]}
    j['values']=sorted(set(j['values'])|{NS+x for x in ids});write(path,j)
def generate():
    v=next(l.split('=',1)[1].strip() for l in (ROOT/'gradle.properties').read_text().splitlines() if l.startswith('minecraft_version='))
    newest=v=='26.3';modern=v.startswith('26.')
    cat=read(ROOT/'docs/catalog.json');lang=read(A/'lang/en_us.json');farms=list(cat['farmland_blocks'].values());paths={}
    grass=[x['grass'] for x in cat['surface_blocks'].values()];dirt=[x['dirt'] for x in cat['surface_blocks'].values()]
    tags=R/'data/minecraft/tags/block'
    # Copy vanilla full-grass/dirt/farmland equivalences, not vanilla transformation tags:
    # the latter would discard custom material identity.
    for t in ['animals_spawnable_on','foxes_spawnable_on','frogs_spawnable_on','parrots_spawnable_on','rabbits_spawnable_on','wolves_spawnable_on','valid_spawn']:
        tag(tags/f'{t}.json',grass)
    tag(tags/'sniffer_diggable_block.json',grass if modern else grass+dirt)
    tag(tags/('convertible_to_mud.json' if newest else 'convertable_to_mud.json'),dirt)
    tag(tags/('supports_big_dripleaf.json' if modern else 'big_dripleaf_placeable.json'),farms+(grass+dirt if modern or v in ('1.21.8','1.21.10') else []))
    if modern:
        tag(tags/'grass_blocks.json',grass)
        tag(tags/'support_override_cactus_flower.json',farms)
    elif v in ('1.21.8','1.21.10'):
        tag(tags/'dry_vegetation_may_place_on.json',farms)
    tag(R/'data/c/tags/block/villager_farmlands.json',farms)
    for biome,material in cat['surface_blocks'].items():
        n=biome+'_dirt_path'; soil=material['dirt'];paths[biome]=n
        im=Image.open(A/'textures/block'/f'{soil}.png').convert('RGB')
        top=im.point(lambda x: max(0,min(255,round(x*.85+13))))
        top.save(A/'textures/block'/f'{n}.png')
        # The path's native shape and vanilla model match farmland's 15/16 height.
        textures={'bottom':NS+'block/'+soil,'side':NS+'block/'+soil,'top':NS+'block/'+n} if newest else {'dirt':NS+'block/'+soil,'top':NS+'block/'+n}
        write(A/'models/block'/f'{n}.json',{'parent':'minecraft:block/template_cube_bottom_top_indented' if newest else 'minecraft:block/template_farmland','textures':textures})
        write(A/'blockstates'/f'{n}.json',{'variants':{'':{'model':NS+'block/'+n}}})
        write(A/'models/item'/f'{n}.json',{'parent':NS+'block/'+n})
        if (A/'items').exists():write(A/'items'/f'{n}.json',{'model':{'type':'minecraft:model','model':NS+'item/'+n}})
        write(D/'loot_table/blocks'/f'{n}.json',read(D/'loot_table/blocks'/f'{soil}.json'))
        lang['block.arduousfantasy.'+n]=n.replace('_',' ').title()
    ids=list(paths.values());tag(tags/'mineable/shovel.json',ids);tag(D/'tags/block/surface_terrain.json',ids);tag(D/'tags/block/dirt_paths.json',ids)
    if newest:
        tag(tags/'blocks_motion_no_leaves.json',farms+ids)
        t=R/'data/neoforge/data_maps/block/transformables.json';data=read(t)
        def transform(source,target,tool,moisture=False):
            out={'id':NS+target}
            if moisture:out['properties']={'moisture':'0'}
            return {'block_state_provider':{'type':'minecraft:rule_based','rules':[{'if_true':{'type':'minecraft:all_of','predicates':[{'type':'minecraft:matching_blocks','blocks':NS+source},{'type':'minecraft:matching_block_tag','offset':[0,1,0],'tag':'minecraft:air'}]},'then':out}]},'disallowed_faces':['down'],'item_damage_per_use':1,'sound':'minecraft:item.hoe.till' if tool=='hoe' else 'minecraft:item.shovel.flatten'}
        for biome,n in paths.items():
            for source in [cat['surface_blocks'][biome]['grass'],cat['surface_blocks'][biome]['dirt']]:
                data['values'][NS+source]={'transformers':{'minecraft:hoe':transform(source,cat['farmland_blocks'][biome],'hoe',True),'minecraft:shovel':transform(source,n,'shovel')}}
            data['values'][NS+n]={'transformer':'minecraft:hoe','transform_data':transform(n,cat['farmland_blocks'][biome],'hoe',True)}
        write(t,data)
    # Native wood and foliage flammability matching comparable vanilla wood/leaves/vines.
    flame={};compost={}
    for w in cat['woods']:
        n=w['id']
        for p in [n+'_log',n+'_wood','stripped_'+n+'_log','stripped_'+n+'_wood',n+'_root',n+'_branch']:flame[p]=(5,5)
        for suffix in ['planks','stairs','slab','fence','fence_gate','door','trapdoor','button','pressure_plate','mosaic','carved']:flame[n+'_'+suffix]=(5,20)
        flame[n+'_leaves']=(30,60);flame[n+'_tendril']=(15,100)
        compost[n+'_leaves']=.30;compost[n+'_sapling']=.30;compost[n+'_tendril']=.50
    # Catalog contains one bloom, frond, sporepod and spiral per biome. Aquatic plants are not flammable.
    for biome in cat['biomes']:
        n=biome['id']
        for suffix in ['bloom','frond','sporepod','spiral']:
            key=n+'_'+suffix;compost[key]=.30 if biome.get('kind')=='ocean' or n not in cat['surface_blocks'] and n in ['luminous_reefs','abyssal_gardens'] else .65
            if n not in ['luminous_reefs','abyssal_gardens']:flame[key]=(60,100)
    assert set(flame)<=set(cat['registered_blocks']) and set(compost)<=set(cat['registered_blocks'])
    if newest:
        write(R/'data/neoforge/data_maps/block/flammable.json',{'values':{NS+n:{'ignite_odds':a,'burn_odds':b} for n,(a,b) in sorted(flame.items())}})
    else:
        write(R/'data/neoforge/data_maps/item/compostables.json',{'values':{NS+n:chance for n,chance in sorted(compost.items())}})
    fuel={w['id']+'_'+suffix:300 for w in cat['woods'] for suffix in ('mosaic','carved')}
    if not newest:
        write(R/'data/neoforge/data_maps/item/furnace_fuels.json',{'values':{NS+n:{'burn_time':ticks} for n,ticks in sorted(fuel.items())}})
    cat['native_decorative_fuels']=fuel
    cat['registered_blocks']=sorted(set(cat['registered_blocks'])|set(ids))
    cat['dirt_paths']=paths;cat['native_flammability']={n:list(pair) for n,pair in flame.items()};cat['native_composting']=compost
    write(ROOT/'docs/catalog.json',cat);write(A/'lang/en_us.json',lang)
    print(f'Generated {len(ids)} paths, vanilla soil/spawn tags, {len(flame)} flammable blocks and {len(compost)} compostable items.')
if __name__=='__main__':generate()
