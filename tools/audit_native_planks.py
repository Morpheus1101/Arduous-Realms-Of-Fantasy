#!/usr/bin/env python3
"""Data-level vanilla recipe-matching audit using local Minecraft/NeoForge development jars.
Usage: python audit_native_planks.py VERSION_SOURCE_DIR NATIVE_JAR [NATIVE_RESOURCE_JAR ...]
No network, no game assets are copied. Native GameTests separately test live recipes.
"""
from pathlib import Path
import itertools,json,sys,zipfile
from collections import Counter
from functools import lru_cache

ROOT=Path(sys.argv[1])
RES=ROOT/'src/main/resources'
NS='arduousfantasy:'
catalog=json.loads((ROOT/'docs/catalog.json').read_text())
woods=[w['id'] for w in catalog['woods']]
assert len(woods)==30
recipes={}; tag_defs={}
def ingest(name,obj,mod=False):
    parts=name.split('/')
    if len(parts)<4 or parts[0]!='data' or not name.endswith('.json'):return
    ns=parts[1]
    if parts[2:4]==['tags','item']:
        id=ns+':'+('/'.join(parts[4:])[:-5])
        vals=tag_defs.setdefault(id,[])
        if obj.get('replace'):vals.clear()
        vals.extend(obj.get('values',[]))
    elif parts[2]=='recipe':
        recipes[ns+':'+('/'.join(parts[3:])[:-5])]=obj
for j in sys.argv[2:]:
    with zipfile.ZipFile(j) as z:
        for name in z.namelist():
            if name.startswith('data/') and ('/recipe/' in name or '/tags/item/' in name) and name.endswith('.json'):
                ingest(name,json.loads(z.read(name)))
# Some older development jars hold vanilla recipes in their separate client-extra resource JAR.
# Read project tags and recipes last, simulating resource reload.
for f in RES.glob('data/**/*.json'):
    rel=f.relative_to(RES).as_posix()
    if '/recipe/' in rel or '/tags/item/' in rel: ingest(rel,json.loads(f.read_text()),True)
@lru_cache(None)
def expand(tag):
    result=set()
    for v in tag_defs.get(tag,[]):
        if isinstance(v,dict):v=v['id']
        if v.startswith('#'): result |= expand(v[1:])
        else: result.add(v if ':' in v else 'minecraft:'+v)
    return result
def accepted(ingredient):
    if ingredient is None:return {None}
    if isinstance(ingredient,list):return set().union(*(accepted(i) for i in ingredient))
    if isinstance(ingredient,dict):
        if 'tag' in ingredient:return expand(ingredient['tag'])
        if 'item' in ingredient:return {ingredient['item']}
        return set()
    if ingredient.startswith('#'):return expand(ingredient[1:])
    return {ingredient}
def ingredients(recipe):
    if recipe.get('type')=='minecraft:crafting_shaped':
        return [[accepted(recipe['key'][c]) if c!=' ' else {None} for c in row] for row in recipe['pattern']]
    if recipe.get('type')=='minecraft:crafting_shapeless': return [[accepted(i) for i in recipe['ingredients']]]
    return []
def trim(grid):
    if not grid:return []
    cols=[i for i in range(len(grid[0])) if any(r[i] is not None for r in grid)]
    rows=[i for i,r in enumerate(grid) if any(x is not None for x in r)]
    if not cols or not rows:return []
    return [row[min(cols):max(cols)+1] for row in grid[min(rows):max(rows)+1]]
def matches(recipe,grid):
    kind=recipe.get('type')
    expected=ingredients(recipe)
    if not expected:return False
    if kind=='minecraft:crafting_shaped':
        if len(expected)!=len(grid) or len(expected[0])!=len(grid[0]):return False
        return any(all(g in allowed for grow,arow in zip(grid,e) for g,allowed in zip(grow,arow)) for e in [expected,[list(reversed(r)) for r in expected]])
    items=[x for r in grid for x in r if x]
    options=expected[0]
    if len(items)!=len(options):return False
    def search(i,remaining):
        if i==len(items):return True
        return any(items[i] in options[k] and search(i+1,remaining-{k}) for k in remaining)
    return search(0,set(range(len(options))))
def generic(opts): return {'minecraft:oak_planks','minecraft:spruce_planks'}<=opts
def choose(opts,wood):
    if generic(opts):return NS+wood+'_planks'
    if {'minecraft:oak_slab','minecraft:spruce_slab'}<=opts:return NS+wood+'_slab'
    if None in opts:return None
    if not opts:raise ValueError('unresolved native tag')
    return sorted(opts)[0]
def output(recipe):
    out=recipe['result'];return out.get('id',out.get('item')),out.get('count',1)
native={k:r for k,r in recipes.items() if k.startswith('minecraft:')}
assert len(native)>1000, f'incomplete native recipe data ({len(native)})'
candidates={k:r for k,r in recipes.items() if r.get('type') in ['minecraft:crafting_shaped','minecraft:crafting_shapeless']}
# Index by exact occupied cell count to keep all 30 x N matches efficient.
index={}
for k,r in candidates.items():
    n=sum(1 for row in ingredients(r) for slot in row if slot!={None})
    index.setdefault(n,[]).append((k,r))
errors=[];checks=0;affected=[];unresolved=[]
for key,r in sorted(native.items()):
    slots=ingredients(r)
    if not slots or not any(generic(opts) for row in slots for opts in row):continue
    affected.append(key)
    for wood in woods:
        try:
            if r['type']=='minecraft:crafting_shapeless':
                stacks=[choose(i,wood) for i in slots[0]]
                while len(stacks)%3:stacks.append(None)
                grid=[stacks[i:i+3] for i in range(0,len(stacks),3)]
            else:grid=[[choose(i,wood) for i in row] for row in slots]
        except ValueError:
            unresolved.append(key);break
        grid=trim(grid); n=sum(x is not None for row in grid for x in row)
        actual=[(k,output(other)) for k,other in index[n] if matches(other,grid)]
        checks+=1
        if not any(k==key for k,_ in actual) or any(o!=output(r) for _,o in actual):
            errors.append((key,wood,actual))
# Audit every matching-specific wood recipe and the oak sign fallback for conflicts.
for wood in woods:
    for name in [wood+'_'+suffix for suffix in ('boat','chest_boat','carved','button','pressure_plate','slab','stairs','fence','fence_gate','door','trapdoor','mosaic')]:
        key=NS+name;r=recipes[key];slots=ingredients(r)
        grid=trim([[next(iter(s)) for s in row] for row in slots])
        n=sum(x is not None for row in grid for x in row)
        actual=[(k,output(other)) for k,other in index[n] if matches(other,grid)]
        checks+=1
        if not any(k==key for k,_ in actual) or any(o!=output(r) for _,o in actual):errors.append((key,wood,actual))
    p=NS+wood+'_planks';grid=[[p,p,p],[p,p,p],[None,'minecraft:stick',None]]
    actual=[(k,output(other)) for k,other in index[7] if matches(other,grid)];checks+=1
    if actual!=[(NS+'oak_sign_from_fantasy_planks',('minecraft:oak_sign',3))]:errors.append(('sign',wood,actual))
print(json.dumps({'version':ROOT.name,'native_recipes_loaded':len(native),'generic_plank_recipes':len(affected),'generic_recipe_ids':affected,'recipe_grid_checks':checks,'unresolved':sorted(set(unresolved)),'errors':errors},indent=2))
sys.exit(bool(errors or unresolved))
