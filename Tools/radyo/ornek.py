# CC0 VSCO-2-CE örnekleriyle küçük bir örnekleyici (çevrimdışı). Tools/a9_radyo_muzik.py içine kopyalanır.
import numpy as np, glob, os, re, subprocess, functools
SR=44100; K=os.environ.get("VSCO","/home/claude/muz/vsco")
N={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def oku(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def f0(x,lo,hi):
    m=x.mean(1); a=int(.35*SR); s=m[a:a+16384]
    if len(s)<16384: s=np.pad(s,(0,16384-len(s)))
    s=s*np.hanning(len(s)); X=np.abs(np.fft.rfft(s,1<<18)); f=np.fft.rfftfreq(1<<18,1/SR)
    best=(0,0)
    for c in np.arange(0,1200*np.log2(hi/lo),4):
        g=lo*2**(c/1200); v=sum(np.log(1e-9+X[int(round(g*h*(1<<18)/SR))]) / h**.5 for h in range(1,6) if g*h<SR/2)
        if best[1]==0 or v>best[0]: best=(v,g)
    return best[1]
C={ # desen, ad oktav kaydirma (C4=60 icin), zarf, surdurulur mu
 'vln':("Strings/Violin Section/susVib/*_v1.wav",24,.13,.45,1),'vla':("Strings/Viola Section/susvib/*_v1_1.wav",24,.14,.45,1),
 'vc':("Strings/Cello Section/susvib/*_v1_1.wav",24,.13,.5,1),'cb':("Strings/Solo Contrabass/SusVib/*_v1_rr1.wav",24,.1,.5,1),
 'hrp':("Strings/Harp/*.wav",12,.002,1.6,0),'fl':("Woodwinds/Flute/susvib/*_1.wav",24,.06,.25,1),'ob':("Woodwinds/Oboe/Vib/*_v1_*.wav",24,.05,.22,1),
 'hn':("Brass/F Horn/sus/*_v1_1.wav",36,.09,.4,1),'glk':("Percussion/Glock/*.wav",24,.001,2.,0),'pno':("Keys/Upright Piano/Player_dyn1_*.wav",None,.001,.35,0),
 'solo':("Strings/Solo Violin/Arco Vib/*_p.wav",12,.08,.3,1)}
@functools.lru_cache(None)
def harita(): return {int(a):int(c) for a,c in re.findall(r'^\s*(\d+)=(\d+)',open(K+'/Keys/Upright Piano/MappingChart.txt').read(),re.M)}
@functools.lru_cache(None)
def enst(ad):
    d,kay,at,rel,sus=C[ad]; o={}
    for p in sorted(glob.glob(os.path.join(K,glob.escape(d.split('*')[0].rstrip('/'))+'/' if 0 else d))):
        x=oku(p); b=os.path.basename(p)
        if kay is None: m=harita()[int(b[-7:-4])]
        else:
            q=re.search(r'_([A-G]#?)(\d)_',b) or re.search(r'_([A-G]#?)(\d)\.',b); m=N[q[1]]+12*int(q[2])+kay-0
        a=np.abs(x).max(1); i=np.argmax(a>.06*a.max()); x=x[max(0,i-200):]
        # gercek perde: ad etrafinda +-1.2 yari ton; oktav kontrolu icin 3 aday
        t=440*2**((m-69)/12)
        if kay is not None:
            g=f0(x,t*2**(-1.2/12),t*2**(1.2/12)); m2=69+12*np.log2(g/440)
        else: m2=m
        s=x[int(.2*SR):int(1.2*SR)]; r=np.sqrt((s**2).mean())+1e-6
        o[m2]=x*(.1/r if sus else .22/np.abs(x).max())
    return o
def kontrol(ad):
    """oktav adlandirmasini dogrula: tahmini -12/0/+12 icin karsilastir"""
    for m,x in list(enst(ad).items())[::5]:
        t=440*2**((m-69)/12); s=x.mean(1)[int(.3*SR):int(.3*SR)+32768]; X=np.abs(np.fft.rfft(s*np.hanning(len(s)),1<<18))
        f=np.fft.rfftfreq(1<<18,1/SR); 
        def e(h): j=int(t*h*(1<<18)/SR); return X[max(0,j-60):j+60].max()/X.max()
        print(ad,round(m,2),'0.5x %.3f 1x %.3f 1.5x %.3f 2x %.3f'%(e(.5),e(1),e(1.5),e(2)))
class Parca:
    def __init__(s,sn): s.b=np.zeros((int(sn*SR)+SR*8,2),np.float32)
    def nota(s,ad,m,t,d,v=.6,pan=0.,at=None):
        E=enst(ad); k=min(E,key=lambda q:abs(q-m)+(.3 if q>m else 0)); x=E[k]; r=2**((m-k)/12); _,_,a,rel,sus=C[ad]; a=at or a
        n=int((d+rel)*SR); 
        if sus:
            L=len(x); la,lb=int(min(1.2*SR,L*.3)),int(L*.72); xf=int(.35*SR); need=int(n*r)+4
            if need>lb and lb-la>2*xf:
                y=[x[:lb-xf]]; w=np.linspace(0,1,xf)[:,None]; got=lb-xf
                while got<need:
                    c=x[lb-xf:lb]*np.cos(w*np.pi/2)+x[la:la+xf]*np.sin(w*np.pi/2); y+= [c,x[la+xf:lb-xf]]; got+=xf+lb-2*xf-la
                x=np.concatenate(y)
        p=np.arange(n)*r; p=p[p<len(x)-1]; n=len(p); i=p.astype(np.int64); f=(p-i)[:,None].astype(np.float32)
        y=x[i]*(1-f)+x[i+1]*f; e=np.ones(n,np.float32); na=max(1,min(n,int(a*SR))); e[:na]=np.sin(np.linspace(0,np.pi/2,na))**1.5
        nd=int(d*SR)
        if nd<n: e[nd:]*=np.cos(np.linspace(0,np.pi/2,n-nd))**2
        if sus and d>2: e*= (.82+.18*np.sin(np.clip(np.arange(n)/(d*SR),0,1)*np.pi)).astype(np.float32)
        g=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)],np.float32)*1.414
        j=int(t*SR); y=y*e[:,None]*g*v
        if j<0: return
        y=y[:len(s.b)-j]; s.b[j:j+len(y)]+=y
    def bitir(s,yol,sn,oda=2.6,islak=.3,rms=-20.,sol=3.5):
        rng=np.random.default_rng(7); n=int(oda*SR); t=np.arange(n)/SR
        ir=rng.normal(size=(n,2))*np.exp(-6.9*t/oda)[:,None]; ir[:int(.018*SR)]=0
        F=np.fft.rfft(ir,axis=0); fr=np.fft.rfftfreq(n,1/SR); F*= (1/(1+(fr/3800)**2)*(fr/(fr+180)))[:,None]; ir=np.fft.irfft(F,n,axis=0); ir/=np.sqrt((ir**2).sum(0))
        L=1<<int(np.ceil(np.log2(len(s.b)+n))); w=np.fft.irfft(np.fft.rfft(s.b,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:len(s.b)]
        x=s.b*(1-islak*.4)+w*islak; X=np.fft.rfft(x,axis=0); fr=np.fft.rfftfreq(len(x),1/SR); X*=(fr/(fr+28))[:,None]; x=np.fft.irfft(X,len(x),axis=0)
        x=x[:int(sn*SR)]; nf=int(sol*SR); x[-nf:]*=np.cos(np.linspace(0,np.pi/2,nf))[:,None]**1.5
        x*=10**(rms/20)/np.sqrt((x**2).mean()); x=np.tanh(x*1.05)/1.05 if np.abs(x).max()>.9 else x
        x=x*min(1,.92/np.abs(x).max()); os.makedirs(os.path.dirname(yol) or '.',exist_ok=True)
        subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","libvorbis","-q:a","6",yol],input=x.astype(np.float32).tobytes(),check=True)
        print(os.path.basename(yol),round(len(x)/SR,1),'sn tepe %.2f rms %.1f'%(np.abs(x).max(),20*np.log10(np.sqrt((x**2).mean()))))
