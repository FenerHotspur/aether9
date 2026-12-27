# Thomas Marlow'un sesi: Content/Data/Talk/tom.txt -> Content/Data/Voice/tom.bin (crew_*.bin ile aynı biçim: A9V1, anahtar = satırın kendisi).
#   python3 Tools/a9_tom_ses.py uret [a|b|c] [yalnız anahtar ...]      python3 Tools/a9_tom_ses.py paket
# Pocket TTS (Kyutai, ağırlık CC-BY-4.0, kod Apache-2.0; sherpa-onnx), örnek ses Kokoro'dan (Apache-2.0) karıştırılmış yapay bir sestir: hiçbir gerçek insanın sesi değildir.
# Her cümle ayrı söylenir; aralardaki sessizlik metindeki [saniye] kadardır (komedi zamanlaması elle yazılır). Cümle konuşma tanımayla dinlenir; yanlış söylenen atılır, kalanların en düz olanı seçilir.
import sys,os,re,struct,difflib,numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';D='/home/claude/tts2/';AR='/home/claude/tom_ses/';SR=24000;OUT=22050
def anahtar(t):
    h=0xcbf29ce484222325
    for b in t.encode('utf-8'): h=((h^b)*0x100000001b3)&0xffffffffffffffff
    return h
def satirlar():
    k='';R=[]
    for l in open(P+'Content/Data/Talk/tom.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('@'): k=l[1:].split()[0]
        elif l[:2] in('T|','P|','H|','R|'): R.append((k,l[0],l.split('|')[1]))
    return R
duz=lambda t:re.sub(r'\s+',' ',re.sub(r'\[[\d.]+\]','',t)).strip()
def kelime(t): return re.sub(r"[^a-z' ]",' ',t.lower().replace('twelve-oh-two','1202 ').replace('twenty-one','21').replace('fourty','40')).split()
def kur():
    global T,ASR,RF,librosa
    import librosa,sherpa_onnx as so,soundfile as sf
    sys.path.insert(0,'/tmp');from kokoro_onnx import Kokoro
    K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;mix=lambda *a:sum(g(v)*w for v,w in a);RF={}
    o="I looked into it, and he has been here a good deal longer than I have. So I thought about that for a while, and then I went and sat down in the car."
    p="Copy that, Nine. We have you on the board. Take your time, nobody down here is going anywhere before lunch."
    for ad,st,sp,l,t in(('a',mix(('am_michael',.55),('am_fenrir',.45)),.92,'en-us',o),('b',mix(('bm_george',.45),('am_michael',.55)),.90,'en-gb',o),('c',mix(('am_puck',.5),('am_echo',.5)),.92,'en-us',o),('P',mix(('am_onyx',.6),('bm_lewis',.4)),.95,'en-us',p),('R',mix(('af_sarah',.6),('af_nicole',.4)),.94,'en-us',o),('H',mix(('bm_lewis',.55),('bm_daniel',.45)),.80,'en-gb','We made it very small, because small was all they would give us. It took two winters. I remember the smell of the glue, and that nobody was in a hurry.')): RF[ad]=K.create(t,voice=st,speed=sp,lang=l)[0].astype('float32')
    RF['H']=librosa.effects.pitch_shift(RF['H'],sr=SR,n_steps=-1.6).astype('float32')      # yaşlı mühendis: yapay ses, kimsenin sesi değil
    m=D+'sherpa-onnx-pocket-tts-2026-01-26/';T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=m+'lm_flow.onnx',lm_main=m+'lm_main.onnx',encoder=m+'encoder.onnx',decoder=m+'decoder.onnx',text_conditioner=m+'text_conditioner.onnx',vocab_json=m+'vocab.json',token_scores_json=m+'token_scores.json'),num_threads=2)))
    m=D+'sherpa-onnx-whisper-base.en/';ASR=so.OfflineRecognizer.from_whisper(encoder=m+'base.en-encoder.int8.onnx',decoder=m+'base.en-decoder.int8.onnx',tokens=m+'base.en-tokens.txt')
    so_=so;globals()['so']=so_
def soyle(t,ref,seed):
    q=so.GenerationConfig();q.reference_audio=RF[ref];q.reference_sample_rate=SR;q.speed=1.;q.num_steps=10;q.extra={'max_reference_audio_len':'12','seed':str(seed),'temperature':'0.62','max_frames':str(int(12.5*(len(t.split())*.75+2.2)))};return np.array(T.generate(t,q).samples,'float32')
def duy(x): s=ASR.create_stream();s.accept_waveform(16000,librosa.resample(np.pad(x,(SR//4,SR//4)),orig_sr=SR,target_sr=16000));ASR.decode_stream(s);return s.result.text.strip()
def kirp(x):
    e=np.convolve(np.abs(x),np.ones(240)/240,'same');k=np.where(e>max(.012,.045*e.max()))[0]
    if not len(k): return x[:0]
    a,b=max(0,k[0]-int(.03*SR)),min(len(x),k[-1]+int(.12*SR));y=x[a:b].copy();n=int(.012*SR);y[:n]*=np.linspace(0,1,n);y[-n*4:]*=np.linspace(1,0,n*4);return y
def cumle(t,ref):
    """en iyi söyleyiş: önce doğru duyulan, sonra ezgisi düz ve temposu ağır olan"""
    en=None;w=max(1,len(t.split()))
    for s in range(1,7):
        x=kirp(soyle(t,ref,s*7+3));n=len(x)/SR
        if n<.12 or n>w*.62+1.1: continue
        r=difflib.SequenceMatcher(None,' '.join(kelime(t)),' '.join(kelime(duy(x)))).ratio();f,_,_=librosa.pyin(x,fmin=55,fmax=300,sr=SR,frame_length=2048);f=f[~np.isnan(f)]
        oy=12*np.std(np.log2(f/np.median(f))) if len(f)>6 else 3.;son=12*np.log2(np.median(f[-6:])/np.median(f)) if len(f)>12 else 0.
        puan=-6*max(0,.9-r)-abs(oy-2.1)*.35-max(0,son)*.10*(t[-1]!='?')-abs(n/w-.40)*1.2
        if en is None or puan>en[0]: en=(puan,x,r,s)
        if r>.93 and puan>-.75 and s>=2: break
    return en
def telsiz(x):
    from scipy.signal import butter,sosfilt
    y=sosfilt(butter(4,[340,2900],'bandpass',fs=SR,output='sos'),np.pad(x,(int(.10*SR),int(.14*SR))));y=np.tanh(y*3.2)/2.2;g=np.random.default_rng(3).standard_normal(len(y))*.0065;g=sosfilt(butter(2,[500,2600],'bandpass',fs=SR,output='sos'),g);y=y+g;t=np.arange(int(.05*SR))/SR
    y[:len(t)]+=np.sin(2*np.pi*2475*t)*.05*np.hanning(len(t));y[-len(t):]+=np.sin(2*np.pi*2525*t)*.05*np.hanning(len(t));return y.astype('float32')
def satir(t,kim,ref):
    o=[];rap=[]
    for p in re.split(r'(\[[\d.]+\])',t):
        p=p.strip()
        if not p: continue
        if p[0]=='[': o.append(np.zeros(int(float(p[1:-1])*SR),'float32'));continue
        z=cumle(p,kim if kim in 'PHR' else ref);o.append(z[1]*(.085/max(1e-4,np.sqrt(np.mean(z[1][np.abs(z[1])>.01]**2)))));rap.append((p,round(z[2],2),z[3]));o.append(np.zeros(int(.03*SR),'float32'))
    x=np.concatenate(o);x=telsiz(x) if kim=='P' else x;m=np.abs(x).max();return x*min(1.,.89/m),rap
def kubbe(x):
    # SILO-4'ün kubbesi: 17 m yarıçaplı beton çanak sesi ortada duran adama geri toplar. İlk dönüş ~2 x 15 m / 343 = 88 ms, sonra kubbe-zemin arası gidiş gelişler; beton tizi her dönüşte biraz yer. Kuyruk 5 sn civarı.
    from scipy.signal import butter,sosfilt,fftconvolve
    r=np.random.default_rng(4);n=int(5.5*SR);ir=np.zeros(n);ir[0]=1.;t=np.arange(n)/SR;w=r.standard_normal(n)*10**(-3*t/4.6)*np.clip((t-.04)/.10,0,1);w=sosfilt(butter(2,[160,2600],'bandpass',fs=SR,output='sos'),w);ir+=.020*w/np.abs(w).max()*3
    for i in range(1,15):
        k=int((.0875*i+.0011*i*i)*SR);g=.50*.76**(i-1);b=np.exp(-np.arange(int(.004*SR*(1+i*.6)))/(.0009*SR*(1+i*.5)));ir[k:k+len(b)]+=g*b/b.sum()
    sig=[(a,b) for a,b in ((0,len(x)),)];i0=np.where(np.abs(x)>.02)[0][0];s=np.abs(x)>.012;j=i0;bos=0
    while j<len(x) and bos<int(.9*SR): bos=0 if s[j] else bos+1;j+=1
    ilk=np.zeros_like(x);ilk[:j]=x[:j];y=fftconvolve(ilk,ir)[:len(x)]*1.;son=x-ilk;y+=son+.35*fftconvolve(son,ir)[:len(x)];y=np.concatenate([y,.35*fftconvolve(son,ir)[len(x):len(x)+int(1.5*SR)]]);return (y*min(1.,.89/np.abs(y).max())).astype('float32')
if __name__=='__main__':
    import soundfile as sf
    if sys.argv[1]=='uret':
        ref=sys.argv[2];sec=sys.argv[3:];kur();os.makedirs(AR+ref,exist_ok=True)
        for k,w,t in satirlar():
            if sec and k not in sec: continue
            y=AR+ref+'/%016x.wav'%anahtar(t)
            if os.path.exists(y): continue
            x,r=satir(t,w,ref);x=kubbe(x) if k=='siloecho' else x;sf.write(y,x,SR);kotu=[z for z in r if z[1]<.8];print(k,w,round(len(x)/SR,1),'KONTROL '+str(kotu) if kotu else 'tamam',flush=True)
    else:
        exec(open(P+'Tools/a9_sohbet_ses.py',encoding='utf-8').read().split("def paket")[0].split("def sesler")[0]) if 0 else None
        import librosa;ref=sys.argv[2] if len(sys.argv)>2 else 'b';S=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767];U=[-1,-1,-1,-1,2,4,6,8]
        def adpcm(v):
            now=0;ix=0;o=bytearray((len(v)+1)//2)
            for i,s in enumerate(v):
                st=S[ix];d=int(s)-now;c=0
                if d<0: c=8;d=-d
                f=st>>3
                if d>=st: c|=4;d-=st;f+=st
                if d>=st>>1: c|=2;d-=st>>1;f+=st>>1
                if d>=st>>2: c|=1;f+=st>>2
                now=max(-32768,min(32767,now-f if c&8 else now+f));ix=max(0,min(88,ix+U[c&7]));o[i>>1]|=c<<4 if i&1 else c
            return bytes(o)
        G={};
        for k,w,t in satirlar(): G[anahtar(duz(t))]=AR+ref+'/%016x.wav'%anahtar(t)
        h=b'';v=b''
        for a,y in G.items():
            x,sr=sf.read(y,dtype='float32');x=librosa.resample(x,orig_sr=sr,target_sr=OUT);z=adpcm((x*32767).clip(-32768,32767).astype(int));h+=struct.pack('<QII',a,len(v),len(x));v+=z
        open(P+'Content/Data/Voice/tom.bin','wb').write(b'A9V1'+struct.pack('<I',len(G))+h+v);print(len(G),'cümle',(len(h)+len(v))//1024,'KB')
