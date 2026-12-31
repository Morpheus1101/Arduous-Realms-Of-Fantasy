import zlib,gzip,struct,io,collections,pathlib,json
class NBT:
 def __init__(self,b):self.r=io.BytesIO(b)
 def read(self,n):return self.r.read(n)
 def num(self,f):return struct.unpack('>'+f,self.read(struct.calcsize('>'+f)))[0]
 def st(self):return self.read(self.num('H')).decode('utf8','replace')
 def value(self,t):
  if t in (1,2,3,4,5,6):return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.read(self.num('i'))
  if t==8:return self.st()
  if t==9:
   k=self.num('B');return [self.value(k) for _ in range(self.num('i'))]
  if t==10:
   d={}
   while True:
    k=self.num('B')
    if k==0:return d
    name=self.st();d[name]=self.value(k)
  if t in (11,12):return self.read(self.num('i')*(4 if t==11 else 8))
  raise ValueError(t)
 def parse(self):k=self.num('B');self.st();return self.value(k)
def loadlevel(p):return NBT(gzip.decompress(p.read_bytes())).parse()
def scan(root):
 data=loadlevel(root/'level.dat')['Data']
 # 26.1 stores generator settings separately and dimension regions under dimensions/.
 new_settings=root/'data/minecraft/world_gen_settings.dat'
 if new_settings.is_file():
  world=loadlevel(new_settings)['data'];regions=root/'dimensions/minecraft/overworld/region'
 else:
  world=data['WorldGenSettings'];regions=root/'region'
 src=world['dimensions']['minecraft:overworld']['generator'].get('biome_source',{})
 preset={x['biome'] for x in src.get('biomes',[])}
 block=collections.Counter();biome=collections.Counter();statuses=collections.Counter();chunks=0;errors=0
 for r in regions.glob('*.mca'):
  raw=r.read_bytes()
  if len(raw)<8192:continue
  for pos in range(0,4096,4):
   loc=int.from_bytes(raw[pos:pos+3],'big')*4096
   if not loc or loc+5>=len(raw):continue
   try:
    l=int.from_bytes(raw[loc:loc+4],'big');typ=raw[loc+4];b=raw[loc+5:loc+4+l]
    if typ==2:b=zlib.decompress(b)
    elif typ==1:b=gzip.decompress(b)
    elif typ!=3:continue
    chunk=NBT(b).parse();chunks+=1;statuses[chunk.get('Status','unknown')]+=1
    for section in chunk.get('sections',[]):
     for x in section.get('block_states',{}).get('palette',[]):
      name=x if isinstance(x,str) else x.get('id',x.get('Name',''))
      if name.startswith('arduousfantasy:'):block[name]+=1
     for x in section.get('biomes',{}).get('palette',[]):
      if x.startswith('arduousfantasy:'):biome[x]+=1
   except Exception:errors+=1
 return {'preset_biome_count':len(preset),'fantasy_preset_biomes':sum(x.startswith('arduousfantasy:') for x in preset),'ambient_data_pack_enabled':any('Realistic_Ambience' in x or x=='arduousfantasy_test_ambience' for x in data.get('DataPacks',{}).get('Enabled',[])),'saved_chunks_read':chunks,'chunk_statuses':dict(statuses),'chunk_parse_errors':errors,'sample_custom_block_palette_entries':len(block),'sample_custom_biome_palette_entries':len(biome),'sample_blocks':block.most_common(8),'sample_biomes':biome.most_common(8)}
if __name__=='__main__':
 import sys
 for arg in sys.argv[1:]:
  p=pathlib.Path(arg)
  print(str(p),json.dumps(scan(p)))
