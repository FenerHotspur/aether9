import numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
from scipy.signal import butter, sosfilt, resample_poly
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin')
out='/mnt/user-data/outputs/a9/er/telsiz'; os.makedirs(out,exist_ok=True)
L={
'ER_Coast':"Aether nine, Houston. You are on the corridor. Entry angle, six point five degrees.",
'ER_Sep':"Nine, Houston. You are go for service module separation.",
'ER_SepCrew':"Separation. She's away clean.",
'ER_Align':"Turn her around, nine. Heat shield forward.",
'ER_Interface':"Entry interface in thirty seconds. We'll lose you in the blackout. See you on the other side.",
'ER_Blackout':"Aether nine, Houston. Standing by.",
'ER_Reacquire':"Aether nine, Houston, we have your signal! How do you read?",
'ER_ReadCrew':"Loud and clear, Houston. That was quite a ride.",
'ER_HighG':"Watch your load, nine. Roll her lift up.",
'ER_Skip':"Nine, you're climbing out. Roll her lift down, now!",
'ER_Drogue':"Drogues are out. Good drogues.",
'ER_DrogueCall':"Nine, you are clear for drogues. Deploy.",
'ER_Mains':"Three good mains, nine. Beautiful.",
'ER_MainsCrew':"Mains are out. Reefed. Waiting on full.",
'ER_Ocean':"Five hundred feet. Stand by for splashdown.",
'ER_Splash':"Splashdown! Aether nine is home.",
'ER_Collar':"Swimmers are in the water. Collar is going on.",
'ER_Heli':"Aether nine, this is Recovery One. We have you in sight.",
'ER_Home':"Welcome home, Aether nine.",
'ER_Lost':"Aether nine, Houston. Aether nine, Houston. Comm check, over.",
}
SR=24000; rng=np.random.default_rng(9)
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def tone(f,d): 
    t=np.arange(int(SR*d))/SR; e=np.minimum(1,np.minimum(t,d-t)/0.006); return np.sin(2*np.pi*f*t)*e
for n,t in L.items():
    crew=n.endswith('Crew')
    s,sr=k.create(t,voice='am_michael' if crew else ('am_puck' if n=='ER_Heli' else 'am_adam'),speed=1.0 if n in('ER_Lost',) else 1.12,lang='en-us')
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
