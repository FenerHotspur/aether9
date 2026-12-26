# Kilise çanı: dökme tunç, 72 cm; vuruş, uzayan alt ses ve yavaş vurum hesapla -> 08_Ses/Expedition/SW_KB_Can.wav.  python3 Tools/a9_kb_can.py
import numpy as np
from scipy.io import wavfile
SR=48000;n=int(SR*7.5);t=np.arange(n)/SR;r=np.random.default_rng(1911);f0=392.;x=np.zeros(n)
for k,a,d,v in((.5,.55,5.2,.7),(1.,.75,3.2,1.1),(1.19,1.,2.4,.9),(1.5,.35,1.5,1.4),(2.,.9,1.7,1.6),(2.52,.35,.9,2.),(2.66,.30,.8,1.8),(3.01,.42,.75,2.4),(4.03,.30,.45,3.),(5.18,.18,.28,3.6),(6.4,.12,.18,4.)):      # kısmiler: hum, prime, minör üçlü, beşli, nominal...
    for s in(-1,1): x+=a*.5*np.exp(-t/d)*np.sin(2*np.pi*(f0*k+s*v*.25)*t+r.random()*6)
v=r.normal(0,1,n)*np.exp(-t/.006);x+=np.convolve(v,np.hanning(9),'same')*.35;x*=np.minimum(t/.0015,1)*np.clip((7.5-t)/.8,0,1)
wavfile.write('/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/SW_KB_Can.wav',SR,(x/np.abs(x).max()*.8*32767).astype('int16'));print('can',len(x)/SR)
