# Huey'nin telsiz sesleri (Kokoro, telsiz bandı) -> 08_Ses/Expedition/SW_HY_*.wav   python3 Tools/a9_hy_ses.py
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
from kokoro_onnx import Kokoro
SR=48000;r=np.random.default_rng(204);KO=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=KO.get_voice_style;KU=g('am_michael')*.55+g('am_eric')*.45
KP=g('am_puck')*.7+g('am_eric')*.3;VN=g('am_fenrir')*.6+g('am_onyx')*.4;DL=g('am_liam')*.8+g('am_adam')*.2;GM=g('am_onyx')*.6+g('am_michael')*.4
PL=g('am_echo')*.55+g('am_michael')*.45
S={'Devir':(PL,"Halcyon Nine, this is Recovery One.|I can see you.|You look very small.|Stay where you are."),
'Kule_0':(KU,"Two oh four, tower.|The range is closed out there.|Bring her home."),
'Kap_0':(KP,"Recovery, Halcyon Nine.|We're down.|We're upright.|Nobody has been sick yet."),
'Kule_1':(KU,"Recovery One, tower.|You are cleared to go.|Follow the needle, she'll take you right to them."),
'Vinc_0':(VN,'Smoke!|Orange smoke, on the water.'),
'Vinc_1':(VN,'Bring her down low and hold her still.|The boys will do the jumping.'),
'Vinc_2':(VN,"Swimmers away!|Climb, climb.|Don't blow their hats off."),
'Dalgic_0':(DL,"Collar's on.|Raft's on.|I knocked three times.|They knocked back."),
'Vinc_3':(VN,'Now put me over that raft.|Slow is smooth.'),
'Vinc_4':(VN,'Hold it there.|My turn.|I have the net.'),
'Vinc_5':(VN,"First man's in the net."),
'Kap_1':(KP,'Permission to drip on your floor?'),
'Vinc_6':(VN,"Second man's in."),
'Kap_2':(KP,'Is there coffee on this thing?'),
'Vinc_7':(VN,"Third man.|That's the commander.|He would not leave until the others did."),
'Kap_3':(KP,"That's everybody.|The seat is still warm, if anyone wants it."),
'Vinc_8':(VN,"Net's stowed.|She's all yours.|Find me a ship to stand on."),
'Gemi_0':(GM,"Recovery One, the deck is clear.|Aft circle.|Wind down the deck, and there's a band.|I'm sorry about the band."),
'Kap_4':(KP,'That was softer than our last one.')}
import sys;S={k:v for k,v in S.items() if not sys.argv[1:] or k in sys.argv[1:]}
for ad,(v,m) in S.items():
    o=[]
    for j,p in enumerate(m.split('|')): a,sr=KO.create(p,voice=v,speed=1.04,lang='en-us');e=np.where(np.abs(a)>.008)[0];o+=[np.zeros(int(sr*.22))] if j else [];o.append(a[max(e[0]-200,0):e[-1]+900])
    x=resample_poly(np.concatenate(o).astype(float),SR,sr);x=np.concatenate([np.zeros(int(.08*SR)),x/np.abs(x).max(),np.zeros(int(.12*SR))]);h=lambda q,b:sosfilt(butter(4,b,'bandpass',fs=SR,output='sos'),q)
    x=np.tanh(h(x,[380,3200])*3.2);n=len(x);x=x/np.abs(x).max()+h(r.standard_normal(n),[500,4000])*.035;x[:260]+=r.standard_normal(260)*.4;x[-1400:]+=h(r.standard_normal(1400),[800,5000])*.5
    x*=10**(-17/20)/np.sqrt((x**2).mean());x=np.tanh(x);wavfile.write('/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/SW_HY_%s.wav'%ad,SR,(x*32000).astype('int16'));print(ad,round(n/SR,2))
