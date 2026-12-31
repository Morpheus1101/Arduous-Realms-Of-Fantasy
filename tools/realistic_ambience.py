#!/usr/bin/env python3
"""Build the optional biome ambience datapack + resource pack from original eight environmental soundbeds.
Usage: python tools/realistic_ambience.py take1.wav take2.wav output-directory
Use "-" for take1 to reuse the already shipped mod environmental beds.
Soundbeds: take1: 0-20 alien rainforest,20-40 woodland,40-60 dark forest/marsh,60-80 mountain
take2: 0-20 dry desert,20-40 snow,40-60 underwater,60-80 cave.
"""
import sys, json, zipfile, subprocess, tempfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];CAT=json.loads((ROOT/'docs/catalog.json').read_text())['biomes']
if len(sys.argv)!=4:raise SystemExit(__doc__)
rate=24000
sources=[]
for take,file in enumerate(sys.argv[1:3]):
 if file=="-" and take==0:
  for kind in ['forest','meadow','wetland','mountain']:
   path=ROOT/'src/main/resources/assets/arduousfantasy/sounds/ambient'/f'{kind}.ogg'
   result=subprocess.run(['ffmpeg','-v','error','-i',str(path),'-f','f32le','-ac','1','-ar',str(rate),'-'],capture_output=True,check=True)
   pcm=np.frombuffer(result.stdout,dtype='<f4').copy();sources.append(np.tile(pcm,2)[:16*rate])
  continue
 result=subprocess.run(['ffmpeg','-v','error','-i',file,'-f','f32le','-ac','1','-ar',str(rate),'-'],capture_output=True,check=True)
 pcm=np.frombuffer(result.stdout,dtype='<f4')
 if len(pcm)<77*rate:raise ValueError('Soundbed shorter than expected 80 seconds')
 for i in range(4):sources.append(pcm[(i*20+2)*rate:(i*20+18)*rate].copy())
dest=Path(sys.argv[3]);dest.mkdir(parents=True,exist_ok=True)
# Primary, secondary, primary share and colour: eight genuinely distinct environmental source sections,
# individually mixed and filtered into forty unique sound beds.
names=['alien rainforest','temperate woodland','marsh / nocturnal woodland','mountain wind','dry wind / volcanic grit','snow / ice','underwater current','cavern drips']
if sys.argv[1]=='-': names[:4]=['existing forest environmental bed','existing meadow environmental bed','existing wetland environmental bed','existing mountain environmental bed']
profile={
 'luminescent_wilds':(0,2,.88),'celestial_highlands':(3,0,.84),'spiritwood_sanctuary':(0,1,.66),
 'primordial_expanse':(0,1,.86),'luminous_reefs':(6,0,.93),'amethyst_woodlands':(1,7,.81),
 'ancient_titanwood_forest':(1,0,.76),'moonveil_forest':(1,2,.65),'shadowthorn_woods':(2,1,.9),
 'golden_evergrove':(1,3,.86),'crystalline_wastes':(4,5,.8),'emberfall_badlands':(4,7,.91),
 'frostfire_glades':(5,3,.83),'mycelial_kingdom':(2,0,.62),'subterranean_eden':(7,0,.72),
 'dreamweaver_forest':(1,0,.6),'astral_meadows':(3,1,.56),'violet_marshlands':(2,0,.83),
 'obsidian_grove':(2,4,.72),'emerald_basin':(1,0,.65),'sapphire_coast':(3,6,.66),
 'whispering_fen':(2,1,.69),'bloodroot_forest':(2,0,.73),'rainbow_canopy':(0,1,.76),
 'celestial_plains':(1,3,.57),'forgotten_grove':(1,2,.8),'glasswood_forest':(1,5,.73),
 'thunderpeak_mountains':(3,5,.88),'azure_mangroves':(0,2,.7),'enchanted_oasis':(4,1,.55),
 'eternal_twilight':(2,7,.78),'shimmering_savannah':(4,1,.7),'ivory_highlands':(3,5,.68),
 'arcane_wetlands':(2,7,.77),'sunfire_forest':(1,4,.65),'cloudwood_isles':(3,1,.83),
 'abyssal_gardens':(6,7,.91),'opal_caverns':(7,5,.86),'verdant_hollows':(7,1,.64),'phantom_marsh':(2,7,.88)}
def loop(s,length,shift,scale):
 # Circular source reading, preserving duration and creating smooth seam through overlap.
 N=len(s);idx=(np.arange(length)*scale+shift)%N
 return np.interp(idx,np.arange(N),s).astype(np.float32)
def norm(s):
 s=s-np.mean(s);return s/max(np.sqrt(np.mean(s*s)),1e-5)
def lowpass(s,hz):
 f=np.fft.rfftfreq(len(s),1/rate);return np.fft.irfft(np.fft.rfft(s)/(1+(f/hz)**4),len(s))
sounds={};manifest=[]
def jsonwrite(z,p,obj):z.writestr(p,json.dumps(obj,indent=2)+'\n')
dp=dest/'Arduous_Realistic_Ambience_MC26.3_DataPack.zip';rp=dest/'Arduous_Realistic_Ambience_MC26.3_ResourcePack.zip'
with zipfile.ZipFile(dp,'w',zipfile.ZIP_DEFLATED) as dz,zipfile.ZipFile(rp,'w',zipfile.ZIP_DEFLATED) as rz, tempfile.TemporaryDirectory() as td:
 jsonwrite(dz,'pack.mcmeta',{'pack':{'min_format':[121,0],'max_format':[121,0],'description':'Arduous MC 26.3 | Realistic biome ambience (requires audio resource pack)'}})
 jsonwrite(rz,'pack.mcmeta',{'pack':{'min_format':[97,1],'max_format':[97,1],'description':'Arduous MC 26.3 | 40 realistic biome soundscapes'}})
 for i,b in enumerate(CAT):
  n=b['id'];a,c,w=profile[n];rng=np.random.default_rng(21902+i)
  length=rate*14;fade=rate*2;total=length+fade
  primary=norm(loop(sources[a],total,int(rng.integers(0,rate)),.95+.085*rng.random()))
  secondary=norm(loop(sources[c],total,int(rng.integers(0,rate*2)),.935+.11*rng.random()))
  signal=w*primary+(1-w)*secondary
  if a>=5 or c>=5:
   # Blend low-level generated sections with an existing environment bed to avoid hiss-only backgrounds.
   reserve=norm(loop(sources[3 if a==5 else 2 if a==6 else 1],total,int(rng.integers(0,rate)),1.0))
   signal=.82*signal+.18*reserve
  # Aquatic and cavern profiles retain a natural muffled perspective.
  hz=3500 if b['type']=='ocean' else 7000 if b['type']=='cave' else 10000
  signal=lowpass(signal,hz)
  t=np.linspace(0,1,fade,endpoint=False);blend=signal[-fade:]*(1-t)+signal[:fade]*t
  signal=np.concatenate((signal[fade:-fade],blend))
  signal-=signal.mean();signal*=min(.043/max(np.sqrt(np.mean(signal*signal)),1e-6),.58/max(np.max(np.abs(signal)),1e-6))
  ogg=Path(td)/f'{n}.ogg'
  subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(rate),'-i','-','-c:a','libvorbis','-q:a','4',str(ogg)],input=signal.astype('<f4').tobytes(),check=True)
  rz.write(ogg,'assets/arduousambient/sounds/biome/'+n+'.ogg')
  sounds['biome.'+n]={'sounds':[{'name':'arduousambient:biome/'+n,'stream':True,'volume':0.8}]}
  # SoundEvent holder supports direct inline objects, so no registry injection needed.
  data=json.loads((ROOT/'src/main/resources/data/arduousfantasy/worldgen/biome'/f'{n}.json').read_text())
  data['attributes']['minecraft:audio/ambient_sounds']['loop']={'sound_id':'arduousambient:biome.'+n}
  jsonwrite(dz,'data/arduousfantasy/worldgen/biome/'+n+'.json',data)
  manifest.append({'biome':n,'primary':names[a],'secondary':names[c],'duration_s':round(len(signal)/rate,3),'peak':round(float(np.max(np.abs(signal))),5),'rms':round(float(np.sqrt(np.mean(signal*signal))),5)})
 jsonwrite(rz,'assets/arduousambient/sounds.json',sounds)
(dest/'AMBIENCE_PROFILES.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'{len(manifest)} looped ambience profiles, {dp.name}, {rp.name}')
