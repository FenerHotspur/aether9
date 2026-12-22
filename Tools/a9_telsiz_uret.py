import numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
from scipy.signal import butter, sosfilt, resample_poly
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin')
out='/mnt/user-data/outputs/a9/Telsiz'; os.makedirs(out,exist_ok=True)
L={
'OrbitGo':"Aether nine, Houston. You are go for descent. Throttle up to full, and hold it.",
'OrbitHalf':"Nine, Houston. Halfway through the burn. Looking good from here.",
'P63':"Aether nine, you are go to continue powered descent. Use the throttle to hold your rate.",
'Fast':"Nine, you're coming down too fast. Give her more throttle.",
'Slow':"Nine, you're slowing down early. Ease the throttle back.",
'Alarm':"We see your twelve oh two. We are go on that alarm. Press reset, and keep flying.",
'P64':"Nine, you're through high gate. Start slowing her down.",
'P66':"The computer has your throttle now. Keep her level, and kill the drift.",
'Drift':"Watch your drift, nine.",
'Alt100':"One hundred meters. Looking good.",
'Alt50':"Fifty meters. Nice and easy.",
'Alt20':"Twenty meters. You should be seeing some dust.",
'Fuel60':"Sixty seconds of fuel.",
'Fuel30':"Thirty seconds.",
'FuelOut':"Nine, your tanks are dry! Hold her level and brace!",
'Contact':"Contact light. Engine stop.",
'Soft':"Copy, we have you down, Aether nine. That was a beautiful landing.",
'Hard':"Copy, we have you down, nine. That was a hard one. Check your landing gear.",
'Crash':"Aether nine, Houston. Aether nine, do you read? ... Nine, Houston, please respond.",
}
SR=24000; rng=np.random.default_rng(9)
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def tone(f,d): 
    t=np.arange(int(SR*d))/SR; e=np.minimum(1,np.minimum(t,d-t)/0.006); return np.sin(2*np.pi*f*t)*e
for n,t in L.items():
    crew=n=='Contact'
    s,sr=k.create(t,voice='am_michael' if crew else 'am_adam',speed=1.0 if n in('Crash',) else 1.12,lang='en-us')
    assert sr==SR
    i=np.where(np.abs(s)>0.01)[0]; s=s[max(i[0]-600,0):i[-1]+1500].astype(float); s/=np.abs(s).max()
    if crew: y=bp(s,180,5200,2); y=np.tanh(1.6*y); y=y+0.004*bp(rng.standard_normal(len(y)),300,4000)
    else:
        y=bp(s,420,2700); y/=np.abs(y).max(); y=np.tanh(3.2*y)
        y=bp(y,380,3000,2); y/=np.abs(y).max()
        pre=int(SR*.10); post=int(SR*.16); y=np.r_[np.zeros(pre),y,np.zeros(post)]
        nz=bp(rng.standard_normal(len(y)),500,2800); nz*=0.045*(1+0.5*np.sin(np.arange(len(y))/SR*2*np.pi*0.7))
        y=y*0.9+nz; e=np.ones(len(y)); r=int(SR*.02); e[:r]=np.linspace(0,1,r); e[-r:]=np.linspace(1,0,r); y*=e
        y=np.r_[0.28*tone(2525,.22),y,0.28*tone(2475,.22)]
    rms=np.sqrt(np.mean(y**2)); y=y/np.abs(y).max()*0.80
    sf.write(f'{out}/SW_A9_T_{n}.wav',y,SR,subtype='PCM_16'); print(n,round(len(y)/SR,2))
