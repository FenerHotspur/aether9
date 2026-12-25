# Gemi sohbetlerinin sesi: her satır dört sesle (iki erkek, iki kadın) önceden seslendirilir. Kokoro (Apache-2.0), internetsiz.
# Üret: python3 Tools/a9_sohbet_ses.py uret <ses 0-3> <parça> <parça sayısı>   (kaldığı yerden sürer; ara dosyalar Saved dışında: /home/claude/sohbet_ses)
# Paketle: python3 Tools/a9_sohbet_ses.py paket   -> Content/Data/Voice/crew_<ses>.bin  (dizin + IMA ADPCM, 22 050 Hz)
# Yönetim kuralla verilir: cümle arası susma, sondaki cümle alçalır, konuya göre hız ve ses. Kural metinden gelir, zar yoktur.
import sys,os,re,glob,struct
import numpy as np
D='/home/claude/sohbet_ses/';SR=24000;OUT=22050
def anahtar(t):
    h=0xcbf29ce484222325
    for b in t.encode('utf-8'): h=((h^b)*0x100000001b3)&0xffffffffffffffff
    return h
def satirlar():                                          # (İngilizce metin, konu)
    R={};konu='everyday'
    for f in sorted(glob.glob('Content/Data/Talk/ship_*.txt')):
        for l in open(f,encoding='utf-8'):
            l=l.strip('\n\r')
            if l.startswith('@'): konu=l.split('|')[2];continue
            m=re.match(r'^(?:>[12] ?)?([A-Z])\|([^|]*)',l)
            if m: L=[m[2]]
            elif l.startswith('='): L=l.split('|')[1].split('~')
            else: continue
            for t in L:
                t=t.strip()
                if t and '<' not in t and not re.search(r'\{(past|good|seen)\}',t): R.setdefault(t,konu)
    return list(R.items())
AD_={'L':'the pilot','E':'the engineer','D':'the doctor','S':'the scientist','P':'the commander','T':'our friend'}
def sozlu(t):                                            # ad söylenmez, altyazıda kalır: seslenme düşer, cümle içindeki ad görevle söylenir
    t=re.sub(r', \{[A-Z]\}(?=[.?!,])','',t);t=re.sub(r'(^|(?<=[.?!] ))\{[A-Z]\}[,.] ',r'\1',t);t=re.sub(r'\{([A-Z])\}',lambda m:AD_.get(m[1],'our friend'),t).strip();return t[:1].upper()+t[1:]
HAVA={'deep':(.90,-2.5),'philosophy':(.92,-2),'family':(.92,-2),'dreams':(.92,-2.5),'repair':(.92,-2),'dispute':(1.05,1),'friction':(1.02,.5),'joke':(1.02,0),'gossip':(1.,-3),'work':(1.,0),'earth':(.93,-1.5)}
def plan(t,konu):
    h,g=HAVA.get(konu,(.97,-.5));P=[p for p in re.split(r'(?<=[.?!])\s+',sozlu(t)) if p];o=[]
    for i,p in enumerate(P):
        n=len(p.split());hz=h*(.88 if n<=2 else .95 if n<=4 else 1.);gc=g
        if i==len(P)-1 and len(P)>1: hz*=.95;gc-=1.2
        if i: o.append(.28+.10*(n<=3)+.08*(konu in('deep','philosophy','family'))+.05*(len(P[i-1].split())<=2))
        o.append((p,hz,gc,.25 if i==len(P)-1 and p[-1]=='.' else 0.))
    return o,len(sozlu(t))>70
def sesler():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style
    def kisi(tini,ezgi): t=sum(g(v)*w for v,w in tini);e=sum(g(v)*w for v,w in ezgi);x=t.copy();x[...,128:]=e[...,128:];return x
    return K,[(kisi([('bm_george',.6),('am_fenrir',.4)],[('am_fenrir',.6),('bm_george',.4)]),.95,'en-gb',.93),       # son sayı: perde (1 = değişmez)
     (kisi([('am_puck',.5),('am_michael',.5)],[('am_puck',.7),('am_michael',.3)]),1.0,'en-us',1.03),
     (kisi([('bf_emma',.65),('af_heart',.35)],[('af_heart',.7),('bf_emma',.3)]),.93,'en-gb',.97),
     (kisi([('af_kore',.5),('bf_isabella',.5)],[('af_bella',.6),('af_kore',.4)]),1.0,'en-us',1.03)]
def uret(v,k,n):
    import soundfile as sf
    from scipy.signal import butter,sosfilt,resample
    K,S=sesler();sty,h0,dil,per=S[v];rng=np.random.default_rng(9);os.makedirs(D+str(v),exist_ok=True)
    bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),x)
    for i,(t,konu) in enumerate(satirlar()):
        y=D+'%d/%016x.wav'%(v,anahtar(t))
        if i%n!=k or os.path.exists(y): continue
        P,uzun=plan(t,konu);o=[]
        if uzun: q=np.linspace(0,1,int(SR*.3));o+=[(bp(rng.standard_normal(len(q)),700,5200)*np.sin(np.pi*q**.7)**2*.005),np.zeros(int(SR*.04))]
        for p in P:
            if isinstance(p,float): o.append(np.zeros(int(SR*p)));continue
            m,hz,db,son=p;s,_=K.create(m,voice=sty,speed=h0*hz/per,lang=dil);a=np.where(np.abs(s)>.008)[0]
            if not len(a): continue
            s=s[max(a[0]-300,0):a[-1]+1300].astype(float)
            if per!=1: s=resample(s,int(len(s)/per))          # perde ve hız birlikte; hız yukarıda geri alındı
            s/=np.sqrt(np.mean(s[np.abs(s)>.02]**2))/.10
            if son: s*=np.interp(np.arange(len(s)),[0,len(s)*.55,len(s)],[1,1,1-son])
            o.append(s*10**(db/20))
        x=np.concatenate(o);x=np.tanh(x*1.2)/1.2;sf.write(y+'.tmp.wav',x,SR);os.rename(y+'.tmp.wav',y);print(v,i,t[:50],flush=True)
AD=[-1,-1,-1,-1,2,4,6,8]*2
ST=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
def adpcm(x):
    p=0;ix=0;o=bytearray();b=0
    for i,s in enumerate(x):
        st=ST[ix];d=int(s)-p;c=0
        if d<0: c=8;d=-d
        e=st>>3
        if d>=st: c|=4;d-=st;e+=st
        if d>=st>>1: c|=2;d-=st>>1;e+=st>>1
        if d>=st>>2: c|=1;e+=st>>2
        p=max(-32768,min(32767,p-e if c&8 else p+e));ix=max(0,min(88,ix+AD[c]))
        if i&1: o.append(b|c<<4)
        else: b=c
    if len(x)&1: o.append(b)
    return bytes(o)
def coz(b,n):
    p=0;ix=0;o=np.empty(n,np.int16)
    for i in range(n):
        c=b[i>>1]>>4 if i&1 else b[i>>1]&15;st=ST[ix];e=st>>3
        if c&4:e+=st
        if c&2:e+=st>>1
        if c&1:e+=st>>2
        p=max(-32768,min(32767,p-e if c&8 else p+e));ix=max(0,min(88,ix+AD[c]));o[i]=p
    return o
def paket():
    import soundfile as sf
    from scipy.signal import resample_poly
    os.makedirs('Content/Data/Voice',exist_ok=True);L=satirlar()
    for v in range(4):
        E=[];B=b'';eksik=0;kod=0;sn=0
        for t,_ in L:
            y=D+'%d/%016x.wav'%(v,anahtar(t))
            if not os.path.exists(y): eksik+=1;continue
            x,_=sf.read(y);x=np.clip(resample_poly(x,147,160)*32767,-32768,32767).astype(np.int16);c=adpcm(x)
            if not E: q=coz(c,len(x)).astype(float)-x;kod=20*np.log10(np.sqrt(np.mean(x.astype(float)**2))/np.sqrt(np.mean(q**2)))
            E.append((anahtar(t),len(B),len(x)));B+=c;sn+=len(x)/OUT
        if E: open('Content/Data/Voice/crew_%d.bin'%v,'wb').write(b'A9V1'+struct.pack('<I',len(E))+b''.join(struct.pack('<QII',*e) for e in E)+B)
        print('ses %d: %d satır, %.1f dk, eksik %d, %.1f MB, ilk satırın sıkıştırma payı %.0f dB'%(v,len(E),sn/60,eksik,len(B)/1e6,kod))
if __name__=='__main__':
    if sys.argv[1]=='uret': uret(*map(int,sys.argv[2:5]))
    elif sys.argv[1]=='paket': paket()
    else:
        L=satirlar();print(len(L),'satır',sum(len(t) for t,_ in L),'harf');[print(plan(t,k)) for t,k in L[:5]];print([sozlu(t) for t,_ in L if '{' in t])
