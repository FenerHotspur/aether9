import numpy as np, subprocess, sys
sys.path.insert(0,'/home/claude/tts')
from kokoro_onnx import Kokoro
from scipy.signal import butter, sosfilt
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin'); SR=24000
S=["This is the Aether Earth Service, calling all crews between Earth and Moon. The time at mission control is twenty one hundred hours.",
"Tonight, music for the quiet side of the watch. We begin with Bach. The Air, from his third orchestral suite.",
"You are listening to the Aether Earth Service. If your signal fades, turn your antenna toward the blue one.",
"A message for the night shift at the tracking station. Your relief is late. The road is iced over. There is coffee in the second drawer.",
"Next, Debussy. For everyone who can see the Moon tonight, and for the few of you who are standing on it.",
"The weather at the recovery area is calm. Light wind, low swell, and a clear sky. The ships are waiting for you.",
"To the crews on the surface. Your families have asked us to say good night. So. Good night. We leave you with Bach. This has been the Aether Earth Service."]
V=[k.create(s,voice='bm_george',speed=.94,lang='en-gb')[0] for s in S]
def oku(f,a,b):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",f,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout; x=np.frombuffer(r,np.float32).copy()
    n=int(2.2*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x*.95
B=lambda t: np.zeros(int(t*SR),np.float32)
bip=lambda: np.concatenate([np.concatenate([.12*np.sin(2*np.pi*880*np.arange(int(.12*SR))/SR),B(.88)]) for _ in range(4)]+[.12*np.sin(2*np.pi*1175*np.arange(int(.5*SR))/SR),B(.7)])
sv=lambda i: V[i]/np.abs(V[i]).max()*.62
P=[bip(),sv(0),B(1.4),sv(1),B(.8),oku('KLS_Bach_Air.ogg',0,81),B(.8),sv(2),B(2),sv(3),B(1.6),sv(4),B(.8),oku('KLS_Debussy_Clair.ogg',0,150),B(.8),sv(5),B(1.8),sv(6),B(.8),oku('KLS_Bach_Prelude.ogg',0,70),B(3)]
x=np.concatenate(P).astype(np.float64); rng=np.random.default_rng(1969)
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x)
y=bp(x,170,4300); y=np.tanh(1.7*y)/1.5
t=np.arange(len(y))/SR; sol=.86+.14*np.sin(2*np.pi*t/13.7)*np.sin(2*np.pi*t/5.1+1)
y=y*sol+bp(rng.standard_normal(len(y)),300,5200)*(.007+.006*(1-sol)/.14)+.0025*np.sin(2*np.pi*100*t)
y*=.13/np.sqrt((y**2).mean()); y=np.clip(y,-.95,.95)
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-ar","24000","-c:a","libvorbis","-q:a","5","PRG_Earth_Service_1969.ogg"],input=y.astype(np.float32).tobytes(),check=True); print('1969',round(len(y)/SR,1))
