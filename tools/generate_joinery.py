#!/usr/bin/env python3
"""Original, palette-matched 16px joinery textures. No external art or dependencies beyond Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw
import ast, hashlib, json, random

ROOT = Path(__file__).resolve().parents[1]
STYLES = {
    "panelled": ("titanwood", "ivorywood", "moonwood", "whisperwood", "oasiswood"),
    "gothic": ("spiritwood", "dreamwood", "twilightwood", "phantomwood", "arcanewood"),
    "lattice": ("luminwood", "verdantwood", "emeraldwood", "azurewood", "fungalwood"),
    "diamond": ("crystalwood", "frostwood", "prismwood", "opalwood", "glasswood"),
    "fortified": ("shadowthorn", "emberwood", "obsidianwood", "bloodroot", "mirewood"),
    "doublelight": ("astralwood", "sapphirewood", "stormwood", "sunwood", "cloudwood"),
}
STYLE_OF = {wood: style for style, woods in STYLES.items() for wood in woods}

def catalog_woods(root=ROOT):
    # Read the authoritative palette literal without running the full generator.
    tree = ast.parse((root / "tools/generate.py").read_text(encoding="utf8"))
    return next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "woods" for t in node.targets))

def rgba(hexcolor):
    return (*bytes.fromhex(hexcolor), 255)

def blend(a, b, t):
    return tuple(round(x * (1-t) + y*t) for x,y in zip(a[:3],b[:3])) + (255,)

def shade(c, amount):
    return blend(c, (250,244,232) if amount >= 0 else (9,8,16), abs(amount))

class Joinery:
    def __init__(self, wood, bark, board, kind, height):
        self.wood = wood
        self.kind = kind
        self.style = STYLE_OF[wood]
        self.base = rgba(board)
        self.bark = rgba(bark)
        self.frame = blend(self.base,self.bark,.27)
        self.edge = shade(self.frame,-.42)
        self.light = shade(self.frame,.29)
        self.mid = shade(self.frame,-.15)
        self.recess = blend(self.base,self.bark,.16)
        # Antique brass for warm woods; brushed steel for cool woods. No neon metal.
        warm = self.base[0] > self.base[2] * 1.04 or self.wood in ("emeraldwood","verdantwood")
        self.metal = (181,144,82,255) if warm else (151,165,177,255)
        self.metal_dark = (64,49,39,255) if warm else (46,54,70,255)
        self.metal_light = (247,217,149,255) if warm else (223,238,239,255)
        self.im = Image.new("RGBA",(16,height),self.base)
        self.draw = ImageDraw.Draw(self.im)
        self.rng = random.Random(int(hashlib.sha256((wood+kind).encode()).hexdigest()[:16],16))
        self.height = height
        # Deliberately sparse directional grain, not random speckles.
        self.grain((0,0,15,height-1), self.base, vertical=kind=="door")

    def rect(self, box, fill): self.draw.rectangle(box,fill=fill)
    def line(self, coords, fill): self.draw.line(coords,fill=fill)
    def p(self,xy,c): self.draw.point(xy,fill=c)

    def grain(self,box,color,vertical=True):
        x0,y0,x1,y1=box
        self.rect(box,color)
        primary=(x1-x0+1) if vertical else (y1-y0+1)
        secondary=(y1-y0+1) if vertical else (x1-x0+1)
        for i in range(primary):
            d=self.rng.choice([-.075,-.035,0,.035,.065])
            col=shade(color,d)
            xx=x0+i; yy=y0+i
            if vertical:self.line((xx,y0,xx,y1),col)
            else:self.line((x0,yy,x1,yy),col)
        for _ in range(max(2,(primary*secondary)//15)):
            a=self.rng.randrange(primary)
            b=self.rng.randrange(secondary)
            length=min(self.rng.randint(2,5), secondary-b)
            c=shade(color,self.rng.choice([-.12,-.085,.09,.12]))
            if vertical:self.line((x0+a,y0+b,x0+a,y0+b+length-1),c)
            else:self.line((x0+b,y0+a,x0+b+length-1,y0+a),c)

    def bevel(self,box,inner=None):
        x0,y0,x1,y1=box
        self.rect(box,self.edge)
        if x1-x0>=2 and y1-y0>=2:
            # Lit upper/left outer edge and darker lower/right edge.
            self.line((x0,y0,x1-1,y0),self.light)
            self.line((x0,y0,x0,y1-1),self.light)
            self.grain((x0+1,y0+1,x1-1,y1-1),inner or self.recess,vertical=self.kind=="door")

    def frame_edges(self):
        h=self.height
        self.grain((0,0,2,h-1),self.frame,True)
        self.grain((13,0,15,h-1),self.frame,True)
        self.grain((0,0,15,2),self.frame,False)
        self.grain((0,h-3,15,h-1),self.frame,False)
        # Outer bevel is kept solid so native model edge UVs never become holes.
        self.line((0,0,15,0), self.light)
        self.line((0,0,0,h-1),self.light)
        self.line((2,3,2,h-4),self.edge)
        self.line((13,3,13,h-4),self.light)
        self.line((15,0,15,h-1),self.edge)
        self.line((0,h-1,15,h-1),self.edge)

    def rail(self,y,thick=2):
        self.grain((3,y,12,y+thick-1),self.frame,False)
        self.line((3,y,12,y),self.light)
        self.line((3,y+thick-1,12,y+thick-1),self.edge)

    def window(self,box):
        x0,y0,x1,y1=box
        self.rect(box,self.edge)
        self.line((x0,y0,x1-1,y0),self.light)
        self.line((x0,y0,x0,y1-1),self.light)
        self.rect((x0+1,y0+1,x1-1,y1-1),(0,0,0,0))

    def shaped_window(self, rows):
        # Stepped arch/diamond with thick, readable wooden edge, true cutout interior.
        points={(x,y) for y,left,right in rows for x in range(left,right+1)}
        outer={(x+dx,y+dy) for x,y in points for dx,dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1))}
        for x,y in sorted(outer-points):
            self.p((x,y), self.light if (x+1,y) in points or (x,y+1) in points else self.edge)
        for xy in points:self.p(xy,(0,0,0,0))

    def diamond_inlay(self,cx,cy,rx,ry):
        pts=[(cx,cy-ry),(cx+rx,cy),(cx,cy+ry),(cx-rx,cy),(cx,cy-ry)]
        self.line(pts,self.edge)
        self.line([(cx-rx,cy),(cx,cy-ry),(cx+rx,cy)],self.light)
        self.p((cx,cy),self.light)
        self.p((cx,cy+1),self.mid)

    def hinge(self,y):
        self.rect((0,y,2,y+2),self.metal_dark)
        self.line((0,y,2,y),self.metal)
        self.p((1,y+1),self.metal_light)

    def handle(self):
        # Single latch and strike plate spanning the rail, never repeated at the seam.
        self.rect((12,17,14,20),self.metal_dark)
        self.rect((12,17,13,19),self.metal)
        self.p((12,17),self.metal_light)
        self.line((10,18,13,18),self.metal_dark)
        self.line((10,17,12,17),self.metal_light)

    def pull(self):
        # Recessed ring pull near free edge. Hinge pair is on the opposite side.
        self.rect((6,12,9,14),self.metal_dark)
        self.line((6,12,9,12),self.metal_light)
        self.p((6,13),self.metal);self.p((9,13),self.metal)
        self.line((7,14,8,14),self.metal)
        self.p((7,13),self.frame);self.p((8,13),self.frame)
        for x in (2,12):
            self.rect((x,0,x+1,2),self.metal_dark)
            self.p((x,1),self.metal_light)

    def strap(self,y):
        self.rect((2,y,13,y+2),self.metal_dark)
        self.line((2,y,13,y),self.metal)
        for x in (3,12):
            self.p((x,y+1),self.metal_light)

    def render_door(self):
        self.frame_edges()
        self.rail(14,3)
        self.bevel((3,20,12,28),self.recess)
        if self.style=="panelled":
            self.bevel((3,4,7,12),self.recess)
            self.bevel((8,4,12,12),self.recess)
            self.line((7,4,7,12),self.edge)
            self.line((8,4,8,12),self.light)
        elif self.style=="gothic":
            self.shaped_window([(3,7,8),(4,6,9),(5,5,10)]+[(y,4,11) for y in range(6,13)])
            self.line((7,6,7,12),self.frame);self.line((8,6,8,12),self.mid)
            self.diamond_inlay(7,24,3,3)
        elif self.style=="lattice":
            for x in (3,8):
                for y in (3,9):self.window((x,y,x+4,y+4))
            self.line((7,4,7,12),self.light)
        elif self.style=="diamond":
            self.shaped_window([(3,7,8),(4,6,9),(5,5,10),(6,4,11),(7,4,11),(8,4,11),(9,5,10),(10,6,9),(11,7,8)])
            self.diamond_inlay(7,24,3,3)
        elif self.style=="fortified":
            self.window((4,4,11,8))
            self.line((7,5,7,7),self.metal_dark);self.line((8,5,8,7),self.metal)
            # Solid vertically boarded lower half and forged straps.
            self.grain((3,20,12,28),self.base,True)
            for x in (6,10):self.line((x,20,x,28),self.edge)
            self.strap(11);self.strap(25)
        elif self.style=="doublelight":
            self.window((3,3,7,13))
            self.window((8,3,12,13))
            self.bevel((3,20,7,28),self.recess)
            self.bevel((8,20,12,28),self.recess)
        self.hinge(5);self.hinge(25)
        self.handle()
        return self.im

    def render_trapdoor(self):
        self.frame_edges()
        if self.style=="panelled":
            self.bevel((3,3,12,11),self.recess)
            self.bevel((4,4,11,10),self.frame)
        elif self.style=="gothic":
            self.shaped_window([(3,7,8),(4,6,9),(5,5,10)]+[(y,4,11) for y in range(6,11)])
            self.line((7,6,7,10),self.frame);self.line((8,6,8,10),self.mid)
        elif self.style=="lattice":
            for x in (3,8):
                for y in (3,8):self.window((x,y,x+4,y+4))
        elif self.style=="diamond":
            self.shaped_window([(3,7,8),(4,6,9),(5,5,10),(6,4,11),(7,4,11),(8,5,10),(9,6,9),(10,7,8)])
        elif self.style=="fortified":
            self.grain((3,3,12,12),self.base,True)
            for x in (6,10):self.line((x,3,x,12),self.edge)
            self.strap(4);self.strap(9)
        elif self.style=="doublelight":
            self.window((3,3,7,11));self.window((8,3,12,11))
        self.pull()
        return self.im

def door_art(wood,bark,board):
    painter=Joinery(wood,bark,board,"door",32)
    full=painter.render_door()
    # Vanilla's generated item model displays a full, narrow door silhouette, not a half block.
    icon=Image.new("RGBA",(16,16),(0,0,0,0))
    icon.alpha_composite(full.resize((8,16),Image.Resampling.NEAREST),(4,0))
    draw=ImageDraw.Draw(icon)
    draw.point((10,8),fill=painter.metal_light)
    draw.point((10,9),fill=painter.metal)
    return full,icon

def trapdoor_art(wood,bark,board):
    return Joinery(wood,bark,board,"trapdoor",16).render_trapdoor()

def write_door(assets,wood,bark,board):
    full,icon=door_art(wood,bark,board)
    base=assets/"textures/block"
    base.mkdir(parents=True,exist_ok=True)
    full.crop((0,0,16,16)).save(base/f"{wood}_door_top.png")
    full.crop((0,16,16,32)).save(base/f"{wood}_door_bottom.png")
    items=assets/"textures/item";items.mkdir(parents=True,exist_ok=True)
    icon.save(items/f"{wood}_door.png")

def write_trapdoor(assets,wood,bark,board):
    base=assets/"textures/block";base.mkdir(parents=True,exist_ok=True)
    trapdoor_art(wood,bark,board).save(base/f"{wood}_trapdoor.png")

def variant(model, x=0, y=0):
    result={"model": "arduousfantasy:block/"+model}
    if x:result["x"]=x
    if y:result["y"]=y
    return result

def door_states(name):
    variants={}
    # The native open geometry rotates +/-90 degrees according to the hinge.
    for facing,rot in (("east",0),("south",90),("west",180),("north",270)):
        for half in ("lower","upper"):
            for hinge in ("left","right"):
                for opened in (False,True):
                    part="bottom" if half=="lower" else "top"
                    model=name+"_"+part+"_"+hinge+("_open" if opened else "")
                    angle=(rot+(90 if hinge=="left" else -90))%360 if opened else rot
                    variants[f"facing={facing},half={half},hinge={hinge},open={str(opened).lower()}"]=variant(model,y=angle)
    return {"variants":variants}

def trapdoor_states(name):
    variants={}
    for facing,rot in (("north",0),("east",90),("south",180),("west",270)):
        for half in ("bottom","top"):
            for opened in (False,True):
                flip=half=="top" and opened
                # The orientable upper-open native model must also turn 180 degrees in Y.
                variants[f"facing={facing},half={half},open={str(opened).lower()}"]=variant(
                    name+("_open" if opened else "_"+half),x=180 if flip else 0,
                    y=(rot+180)%360 if flip else rot)
    return {"variants":variants}

def generate(root=ROOT):
    assets=root/"src/main/resources/assets/arduousfantasy"
    woods=catalog_woods(root)
    assert {w[0] for w in woods}==STYLE_OF.keys()
    for wood,bark,board,*_ in woods:
        write_door(assets,wood,bark,board)
        write_trapdoor(assets,wood,bark,board)
        for name,states in ((wood+"_door",door_states(wood+"_door")),(wood+"_trapdoor",trapdoor_states(wood+"_trapdoor"))):
            (assets/"blockstates"/f"{name}.json").write_text(json.dumps(states,indent=2)+"\n",encoding="utf8")
        model=assets/"models/item"/f"{wood}_door.json"
        model.write_text(json.dumps({"parent":"minecraft:item/generated","textures":{"layer0":f"arduousfantasy:item/{wood}_door"}},indent=2)+"\n",encoding="utf8")
    print(f"Generated {len(woods)} complete doors, matching trapdoors and full inventory icons in {len(STYLES)} styles.")

if __name__=="__main__":generate()
