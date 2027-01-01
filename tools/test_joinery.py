#!/usr/bin/env python3
"""Regression checks for native door/trapdoor geometry, texture stitching and inventory art."""
from pathlib import Path
from PIL import Image
import itertools, json
from generate_joinery import STYLE_OF, STYLES, catalog_woods, door_art, trapdoor_art

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/"src/main/resources/assets/arduousfantasy"
NS="arduousfantasy:"
def load(path):
    return json.loads((A/path).read_text(encoding="utf8"))
def texture(path):
    with Image.open(A/path) as im:
        assert im.mode=="RGBA" and im.size==(16,16),path
        assert {a for _,a in im.getchannel("A").getcolors(maxcolors=256)}<={0,255},path
        return im.copy()
def check_solid_edge(im):
    assert all(im.getpixel((x,y))[3]==255 for x,y in itertools.product(range(16),repeat=2)
               if x in (0,1,14,15) or y in (0,15))
def bits(state):
    return dict(part.split("=") for part in state.split(","))

woods=catalog_woods(ROOT)
assert len(woods)==30 and set(STYLE_OF)=={w[0] for w in woods} and len(STYLES)==6
assert all(len(ids)==5 for ids in STYLES.values())
unique=set()
nmodels=0; nstates=0
for wood,bark,board,*_ in woods:
    sty=STYLE_OF[wood]
    n=wood+"_door"; t=wood+"_trapdoor"
    top=texture(f"textures/block/{n}_top.png")
    bottom=texture(f"textures/block/{n}_bottom.png")
    trap=texture(f"textures/block/{t}.png")
    icon=texture(f"textures/item/{n}.png")
    full,expected_icon=door_art(wood,bark,board)
    assert top.tobytes()==full.crop((0,0,16,16)).tobytes(),wood
    assert bottom.tobytes()==full.crop((0,16,16,32)).tobytes(),wood
    assert icon.tobytes()==expected_icon.tobytes(),wood
    assert trap.tobytes()==trapdoor_art(wood,bark,board).tobytes(),wood
    assert top.tobytes()!=bottom.tobytes(),wood
    assert bottom.getchannel("A").getextrema()==(255,255),wood
    assert (top.getchannel("A").getextrema()[0]==0)==(sty!="panelled"),wood
    assert (trap.getchannel("A").getextrema()[0]==0)==(sty not in ("panelled","fortified")),wood
    for im in (top,bottom,trap):check_solid_edge(im)
    assert icon.getbbox()==(4,0,12,16),wood
    assert icon.getchannel("A").getextrema()==(0,255),wood
    assert full.tobytes() not in unique,wood
    unique.add(full.tobytes())
    door=load(f"blockstates/{n}.json")["variants"]
    trapstates=load(f"blockstates/{t}.json")["variants"]
    assert len(door)==32 and len(trapstates)==16,wood
    for variant,entry in door.items():
        s=bits(variant)
        assert s["facing"] in ("north","east","south","west")
        assert s["half"] in ("lower","upper") and s["hinge"] in ("left","right") and s["open"] in ("true","false")
        end=("bottom" if s["half"]=="lower" else "top")+"_"+s["hinge"]+("_open" if s["open"]=="true" else "")
        assert entry["model"]==NS+"block/"+n+"_"+end,(wood,variant)
        base={"east":0,"south":90,"west":180,"north":270}[s["facing"]]
        offset={("left","true"):90,("right","true"):270}.get((s["hinge"],s["open"]),0)
        assert entry.get("x",0)==0 and entry.get("y",0)==(base+offset)%360,(wood,variant,entry)
        model=load(f"models/block/{n}_{end}.json")
        assert model["parent"]=="minecraft:block/door_"+end
        assert model["textures"]=={"bottom":NS+"block/"+n+"_bottom","top":NS+"block/"+n+"_top"}
        assert model["render_type"]=="minecraft:cutout"
    for variant,entry in trapstates.items():
        s=bits(variant)
        assert s["facing"] in ("north","east","south","west") and s["half"] in ("top","bottom") and s["open"] in ("false","true")
        end="open" if s["open"]=="true" else s["half"]
        assert entry["model"]==NS+"block/"+t+"_"+end
        base={"north":0,"east":90,"south":180,"west":270}[s["facing"]]
        flip=s["half"]=="top" and s["open"]=="true"
        assert entry.get("x",0)==(180 if flip else 0) and entry.get("y",0)==(base+(180 if flip else 0))%360,(wood,variant,entry)
        model=load(f"models/block/{t}_{end}.json")
        assert model["parent"]=="minecraft:block/template_orientable_trapdoor_"+end
        assert model["textures"]=={"texture":NS+"block/"+t}
        assert model["render_type"]=="minecraft:cutout"
    assert load(f"models/item/{n}.json")=={"parent":"minecraft:item/generated","textures":{"layer0":NS+"item/"+n}}
    assert load(f"models/item/{t}.json")=={"parent":NS+"block/"+t+"_bottom"}
    if (A/"items").is_dir():
        for name in (n,t):
            assert load(f"items/{name}.json")=={"model":{"type":"minecraft:model","model":NS+"item/"+name}}
    nmodels+=11;nstates+=48
print(f"PASS: {len(woods)} complete wood families, 120 deterministic RGBA textures, {nmodels} native models, {nstates} open/closed/hinge/facing variants, and 60 item models.")
