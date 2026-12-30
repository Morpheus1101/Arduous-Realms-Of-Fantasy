#!/usr/bin/env python3
"""Original non-musical environmental noise loops. Requires numpy + ffmpeg."""
from pathlib import Path
import numpy as np
import wave, subprocess, tempfile
R=Path(__file__).resolve().parents[1]/'src/main/resources/assets/arduousfantasy/sounds/ambient'
R.mkdir(parents=True,exist_ok=True)
rate=22050;length=12;n=rate*length;t=np.arange(n)/rate
for i,kind in enumerate(['forest','mountain','meadow','wetland','dry','cold','ocean','cave','coast']):
 rng=np.random.default_rng(74321+i)
 # Circular spectral noise, with slow wind and water modulation. No song, melody or imported samples.
 white=rng.normal(0,1,n)
 f=np.fft.rfftfreq(n,d=1/rate)
 spectral=(1+f/160)**(-1.2 if kind in ('ocean','cave','mountain') else -.8)
 noise=np.fft.irfft(np.fft.rfft(white)*spectral,n)
 noise/=max(np.max(np.abs(noise)),1e-6)
 env=.48+.20*np.sin(2*np.pi*t/6+i)+.16*np.sin(2*np.pi*t/4-i)
 signal=.22*noise*env
 # Scattered chirps as wildlife textures, not pitched music.
 if kind in ('forest','wetland','meadow','coast'):
  for j in range(7):
   start=rng.integers(0,n);dur=int(rate*rng.uniform(.08,.32));x=np.arange(dur)/rate
   chirp=np.sin(2*np.pi*(rng.uniform(1800,3800)*x+rng.uniform(-1300,1300)*x*x))*np.sin(np.pi*np.arange(dur)/dur)**2
   np.add.at(signal,(start+np.arange(dur))%n,chirp*.018)
 pcm=(np.clip(signal,-1,1)*32767).astype('<i2')
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'a.wav'
  with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm.tobytes())
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-c:a','libvorbis','-q:a','4',str(R/(kind+'.ogg'))],check=True)
