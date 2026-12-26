# Connie Hale'in sesi: dört aday. Yapay karışım (Kokoro, Apache-2.0) örnek alınır, Pocket TTS (Kyutai, CC-BY-4.0) doğal söyler. Hiçbir gerçek kişinin sesi değildir.  python3 Tools/a9_connie_ses.py <cikti klasoru>
import sys;_a=sys.argv[:];sys.argv=['x'];s=open('/home/claude/aether9/Tools/a9_tom_ses.py',encoding='utf-8').read();exec(s[:s.index('def telsiz')].replace("os.path.abspath(__file__)","'/home/claude/aether9/Tools/a9_tom_ses.py'"));kur()
import soundfile as sf
from kokoro_onnx import Kokoro
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;mix=lambda *a:sum(g(v)*w for v,w in a)
o="The train is eleven minutes late, which for that train is early. Your mail is on the desk, and somebody left a sandwich. I did not ask."
AD=dict(c1=(mix(('af_heart',1.)),.92),c2=(mix(('af_heart',.55),('af_nicole',.45)),.94),c3=(mix(('af_bella',.6),('af_sarah',.4)),.92),c4=(mix(('af_heart',.5),('af_kore',.5)),.90))
SOZ=["Good morning, Commander.",.7,"You're late.",.8,"The train is also late, so nobody has noticed.",1.0,"This one is not for you.",.6,"But I thought you might like to carry it.",1.1,"Come home, Thomas."]
def cumle2(t,ref):
    en=None;w=len(t.split())
    for s in range(1,8):
        x=kirp(soyle(t,ref,s*11+2));n=len(x)/SR
        if n<.2 or n>w*.6+1.2: continue
        r=difflib.SequenceMatcher(None,' '.join(kelime(t)),' '.join(kelime(duy(x)))).ratio();f,_,_=librosa.pyin(x,fmin=110,fmax=420,sr=SR,frame_length=2048);f=f[~np.isnan(f)];oy=12*np.std(np.log2(f/np.median(f))) if len(f)>6 else 3.
        p=-6*max(0,.9-r)-abs(oy-2.8)*.3-abs(n/w-.36)*1.1
        if en is None or p>en[0]: en=(p,x,r,float(np.median(f)) if len(f) else 0)
    return en
for ad,(st,sp) in AD.items():
    if len(_a)>2 and ad not in _a[2:]: continue
    RF[ad]=K.create(o,voice=st,speed=sp,lang='en-us')[0].astype('float32');y=[]
    for p in SOZ:
        if not isinstance(p,str): y.append(np.zeros(int(p*SR),'f'));continue
        e=cumle2(p,ad);x=e[1];y.append(x*(.085/max(1e-4,np.sqrt(np.mean(x[np.abs(x)>.01]**2)))));print(ad,p,'duyulan',round(e[2],2),'perde Hz',round(e[3]),flush=True)
    sf.write(_a[1]+'/connie_%s.wav'%ad,np.concatenate(y),SR)
