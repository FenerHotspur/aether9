# Üs görevlilerinin sohbeti: Content/Data/Talk/kadro.txt -> Content/Data/Voice/kadro.bin (tom.bin ile aynı biçim). Araç ve kurallar a9_tom_ses.py ile aynıdır.
#   python3 Tools/a9_kadro_ses.py uret      python3 Tools/a9_kadro_ses.py paket       Örnek sesler Kokoro'dan karıştırılmış yapay seslerdir; hiçbir gerçek insanın sesi değildir.
import sys,os,re
B=os.path.dirname(os.path.abspath(__file__))+'/';M=open(B+'a9_tom_ses.py',encoding='utf-8').read().split("if __name__=='__main__':")
G={'__file__':B+'a9_tom_ses.py','__name__':'tom'};exec(M[0],G);AR='/home/claude/kadro_ses/';os.makedirs(AR,exist_ok=True)
def satirlar():
    k='';R=[]
    for l in open(G['P']+'Content/Data/Talk/kadro.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('@'): k=l[1:].split()[0]
        elif l[:2] in('E|','R|'): R.append((k,l[0],l.split('|')[1]))
    return R
if sys.argv[1]=='uret':
    import soundfile as sf
    G['kur']();from kokoro_onnx import Kokoro
    K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');mix=lambda *a:sum(K.get_voice_style(v)*w for v,w in a);import numpy as np
    for ad,st,sp,t in(('E',mix(('am_onyx',.45),('am_eric',.55)),.96,"Well, I went down there with a flashlight, and I looked at every single one of them. It took most of the night. The coffee was terrible."),('R',mix(('af_kore',.55),('af_nicole',.1),('af_sarah',.35)),.98,"Good morning, and welcome to the Cape. Please mind the step. The large building on your left is where it all begins.")):
        x,sr=K.create(t,voice=st,speed=sp,lang='en-us');G['RF'][ad]=np.asarray(x,'float32')
    for k,w,t in satirlar():
        y=AR+'%016x.wav'%G['anahtar'](t)
        if os.path.exists(y): continue
        x,r=G['satir'](t,w,w);sf.write(y,x,24000);kotu=[z for z in r if z[1]<.8];print(k,w,round(len(x)/24000,1),'KONTROL '+str(kotu) if kotu else 'tamam',flush=True)
else:
    s=M[1].split("    else:\n",1)[1];s='\n'.join(q[8:] for q in s.split('\n')).replace("ref=sys.argv[2] if len(sys.argv)>2 else 'b'","ref=''").replace("AR+ref+'/%016x.wav'","AR+'%016x.wav'").replace('Voice/tom.bin','Voice/kadro.bin')
    G.update(satirlar=satirlar,AR=AR,sys=sys);import soundfile as sf;G['sf']=sf;exec(s,G)
