# LOKANTANIN MÜZİK KUTUSU: oyunun üç kendi 45'liği (özgün beste, 1960'lar usulü; hiçbir şarkının kopyası değildir) -> 08_Ses/Expedition/SW_LN_Plak{0,1,2}.wav (mono, 44,1 kHz) + SW_LN_Kol.wav (plağın yerine inmesi).
#   0 "TIDE TABLE", The Low Causeway: ağır üçlemeli sörf baladı, titrek elektro gitar.  1 "SLOW ORBIT", Mae & the Meridians: vals, vibrafon ve org.  2 "PORCHLIGHT BOSSA", The Night Shift Four: naylon telli gitar ve vibrafon.
#   python3 Tools/a9_ln_plak.py
import numpy as np,wave
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
SR=44100;O='/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/';rg=np.random.default_rng(1966)
NN=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def hz(n): b=NN[n[0]]+(n[1]=='#')-(n[1]=='b');return 440*2**((b+12*(int(n[-1])+1)-69)/12)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),b/(SR/2)],'band',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def tel(f,sn,son=.996,par=.5,yer=.18):                                             # çekilen tel (Karplus-Strong), kesirli gecikme
    n=int(SR*sn);P=SR/f-.5;d=int(P);k=P-d;b=np.zeros(n);L=int(SR/f);u=lp(rg.uniform(-1,1,L),900+par*9000,1);u-=u.mean();y=max(1,int(L*yer));u=u-np.roll(u,y);b[:L]=u
    a=np.zeros(d+3);a[0]=1;a[d]-=son*.5*(1-k);a[d+1]-=son*.5;a[d+2]-=son*.5*k;return lfilter([1],a,b)*np.minimum(1,np.arange(n)[::-1]/(SR*.03))
def bas(f,sn):                                                                      # kontrbas: parmak, gövde, hızlı sönen üst sesler
    n=int(SR*sn);t=np.arange(n)/SR;y=sum(a*np.sin(2*np.pi*f*k*t*(1+.0002*k*k)+.3*k)*np.exp(-t*(1.6+1.5*k)) for k,a in((1,1.),(2,.55),(3,.28),(4,.12),(5,.06)));y+=.22*bp(rg.normal(size=n),300,1500)*np.exp(-t*60);return y*np.minimum(1,t/.006)*np.minimum(1,(sn-t)/.05)*.62
def vib(f,sn,hiz=5.2):                                                              # vibrafon: çubuk (1, 4, 10 kat) ve dönen kapaklar
    n=int(SR*sn);t=np.arange(n)/SR;y=np.sin(2*np.pi*f*t)*np.exp(-t*.85)+.20*np.sin(2*np.pi*f*3.98*t)*np.exp(-t*3.2)+.06*np.sin(2*np.pi*f*9.9*t)*np.exp(-t*12);y+=.05*bp(rg.normal(size=n),1500,5000)*np.exp(-t*160);return y*(1-.30*(.5+.5*np.sin(2*np.pi*hiz*t)))*np.minimum(1,t/.002)*np.minimum(1,(sn-t)/.12)*.34
def org(f,sn):
    n=int(SR*sn);t=np.arange(n)/SR;w=2*np.pi*f*t+.045*np.sin(2*np.pi*6.1*t)*f/200;y=sum(a*np.sin(w*k) for k,a in((.5,.35),(1,.8),(2,.35),(3,.16),(4,.10)));return y*np.minimum(1,t/.03)*np.minimum(1,(sn-t)/.09)*(1-.12*np.sin(2*np.pi*6.1*t))*.12
def elek(f,sn,tr=7.):                                                               # köprüye yakın elektro gitar, amfi titremesi
    y=tel(f,sn,.9975,.55,.10);y=np.tanh(hp(lp(y,3800),110)*1.7)*.55;t=np.arange(len(y))/SR;return y*(1-.42*(.5+.5*np.sin(2*np.pi*tr*t)))
gt=lambda f,sn:lp(tel(f,sn,.994,.18,.33),3400)*.75
def firca(sn,g=1.): n=int(SR*sn);t=np.arange(n)/SR;return bp(rg.normal(size=n),1800,8000)*np.minimum(1,t/(sn*.35))*np.exp(-np.maximum(t-sn*.35,0)*14/sn*.4)*.055*g
def trampet(g=1.): n=int(SR*.22);t=np.arange(n)/SR;return (bp(rg.normal(size=n),900,7000)*np.exp(-t*26)*.20+np.sin(2*np.pi*190*t)*np.exp(-t*34)*.16)*g
def kik(g=1.): n=int(SR*.32);t=np.arange(n)/SR;return np.sin(2*np.pi*(52*t+1.6*(1-np.exp(-t*34))))*np.exp(-t*11)*.55*g
def zil(g=1.,sn=.5): n=int(SR*sn);t=np.arange(n)/SR;y=sum(np.sin(2*np.pi*f*t+p) for f,p in zip((3170,4210,5330,6740,7890,9120),rg.uniform(0,6,6)));return (hp(rg.normal(size=n),6500)*.5+.12*y)*np.exp(-t*(3.2/sn))*.040*g
def rim(g=1.): n=int(SR*.07);t=np.arange(n)/SR;return (np.sin(2*np.pi*1720*t)+.6*np.sin(2*np.pi*2480*t))*np.exp(-t*90)*.17*g
def mrk(g=1.): n=int(SR*.075);t=np.arange(n)/SR;return hp(rg.normal(size=n),5200)*np.minimum(1,t/.02)*np.exp(-np.maximum(t-.02,0)*70)*.05*g
class Bant:
    def __init__(s,sn): s.k=np.zeros(int(SR*(sn+4)));s.e=np.zeros_like(s.k)
    def koy(s,t,y,g=1.,e=.25): i=max(0,int(SR*(t+rg.normal(0,.006))));n=min(len(y),len(s.k)-i);s.k[i:i+n]+=y[:n]*g;s.e[i:i+n]+=y[:n]*g*e
def oda(sn,renk): n=int(SR*sn);t=np.arange(n)/SR;return lp(hp(rg.normal(size=n),180),renk)*np.exp(-t*6.9/sn)*np.minimum(1,t/.004)
def yay():                                                                          # yaylı yankı: tizi önce, pesi sonra gelen cıvıltılar
    y=np.zeros(int(SR*2.2))
    for k in range(1,16): n=int(SR*.055);t=np.arange(n)/SR;c=np.sin(2*np.pi*(3400*t-24000*t*t))*np.hanning(n)*.72**k;i=int(SR*.043*k*(1+.02*rg.normal()));y[i:i+n]+=c
    return y+oda(2.2,3000)*.05
def bitir(b,ad,ir,isl,sn,igne=.7):
    y=b.k+fftconvolve(b.e,ir)[:len(b.k)]*isl;y=hp(y,45);y/=np.abs(y).max();y=np.tanh(y*1.9)/np.tanh(1.9);y=lp(y,8200);n=len(y);t=np.arange(n)/SR
    y=np.interp(np.arange(n)+9.*np.sin(2*np.pi*.75*t)*1.0,np.arange(n),y);c=np.zeros(n);q=rg.integers(0,n,int(n/SR*7));c[q]=rg.normal(0,1,len(q))*rg.random(len(q))**3;y=y*.80+(bp(c,900,7000)*.16+bp(rg.normal(size=n),300,5000)*.0022)*igne      # 45 devir dalgalanması, çıtırtı
    y=y[:int(SR*sn)];y*=np.minimum(1,np.arange(len(y))[::-1]/(SR*1.5));yaz(ad,y*.82/np.abs(y).max())
def yaz(ad,y): w=wave.open(O+ad+'.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close();print(ad,round(len(y)/SR,1),'sn')
AK={'Am':'A2 E3 A3 C4 E4','F':'F2 C3 A3 C4 F4','C':'C3 G3 C4 E4 G4','G':'G2 D3 G3 B3 D4','E7':'E2 B2 G#3 D4 E4','Dm':'D3 A3 D4 F4 A4',
 'Dmaj7':'D3 A3 C#4 F#4','Bm7':'B2 A3 D4 F#4','Em7':'E3 G3 B3 D4','A7':'A2 G3 C#4 E4','Gmaj7':'G2 F#3 B3 D4','Gm6':'G2 E3 Bb3 D4','F#m7':'F#2 E3 A3 C#4','B7':'B2 A3 D#4 F#4'}
# ---- 0: TIDE TABLE. 12/8, La minör, vuruş 0,86 sn (üçleme)
v=.86;b=Bant(24*4*v/1.);D=['Am','F','C','G']*2+['Dm','Am','E7','Am']+['Am','F','C','G']+['F','G','C','E7']+['Am','F','Dm','E7','Am','Am']
EZ={0:[(0,'E4',2),(2,'C4',.67),(2.67,'D4',.33),(3,'E4',1)],1:[(0,'F4',1.5),(1.67,'E4',.33),(2,'C4',2)],2:[(0,'G4',2),(2,'E4',.67),(2.67,'F4',.33),(3,'G4',1)],3:[(0,'D4',3),(3.33,'B3',.33),(3.67,'D4',.33)],
 4:[(0,'E4',1),(1,'A4',1.67),(2.67,'G4',.33),(3,'E4',1)],5:[(0,'F4',1),(1,'C5',2),(3,'A4',1)],6:[(0,'G4',2.67),(2.67,'E4',.33),(3,'C4',1)],7:[(0,'D4',2),(2,'G4',2)],8:[(0,'A4',1.67),(1.67,'F4',.33),(2,'D4',2)],9:[(0,'C5',1.67),(1.67,'B4',.33),(2,'A4',2)],10:[(0,'G#4',2),(2,'B4',1),(3,'D5',1)],11:[(0,'C5',2),(2,'A4',2)]}
for m,ak in enumerate(D):
    T=m*4*v;kn=AK[ak].split()
    if m<22:
        for q in range(4):
            for u in range(3): b.koy(T+(q+u/3)*v,elek(hz(kn[(1,2,3)[u] if q%2==0 else (4,3,2)[u]]),1.1),.17 if m>1 or 1 else 0,.5)
            b.koy(T+q*v,bas(hz(kn[0].replace('3','2') if q%2==0 else kn[1].replace('3','2')),v*.95),.62,.04);[b.koy(T+(q+u/3)*v,zil(1. if u==0 else .55,.28),.9,.1) for u in range(3)]
            b.koy(T+q*v,kik() if q%2==0 else trampet(.8),.8,.15 if q%2==0 else .55)
        if m%4==3: [b.koy(T+(3+u/3)*v,trampet(.45+.15*u),.7,.5) for u in range(3)]
    e=EZ.get(m-0 if m<12 else (m-12 if m<16 else None)) if m<16 else None
    if m in(16,17,18,19): e=[[(0,'A4',1),(1,'C5',1),(2,'F5',2)],[(0,'D5',2),(2,'B4',1),(3,'G4',1)],[(0,'E5',2.67),(2.67,'D5',.33),(3,'C5',1)],[(0,'B4',2),(2,'G#4',1),(3,'E4',1)]][m-16]
    if m in(20,21): e=[EZ[0],EZ[1]][m-20]
    if m==22: e=[(0,'D4',1),(1,'F4',1),(2,'A4',2)]
    if m==23: e=[(0,'G#4',2),(2,'E4',2)]
    for q,n_,L in e or(): b.koy(T+q*v,elek(hz(n_),L*v+.9,5.5),.62,.62)
for i,n_ in enumerate(('A2','E3','A3','C4','E4','A4')): b.koy(24*4*v-.0+.05*i,elek(hz(n_),3.4,5.5),.40,.7)
bitir(b,'SW_LN_Plak0',yay(),.055,24*4*v+3.6)
# ---- 1: SLOW ORBIT. 3/4, Re majör, vuruş 0,58 sn
v=.58;D=['Dmaj7','Bm7','Em7','A7','F#m7','Bm7','Em7','A7','Gmaj7','Gm6','F#m7','B7','Em7','A7','Dmaj7','A7'];D=D+D[:8]+['Gmaj7','Gm6','F#m7','B7','Em7','A7','Dmaj7','Dmaj7'];b=Bant(len(D)*3*v)
M1=[[(0,'F#5',2),(2,'E5',1)],[(0,'D5',2),(2,'B4',1)],[(0,'G5',2),(2,'F#5',1)],[(0,'E5',3)],[(0,'A5',2),(2,'G#5',1)],[(0,'F#5',1),(1,'D5',2)],[(0,'E5',1),(1,'G5',1),(2,'B5',1)],[(0,'A5',3)],[(0,'B5',2),(2,'A5',1)],[(0,'Bb5',2),(2,'G5',1)],[(0,'A5',2),(2,'F#5',1)],[(0,'D#5',3)],[(0,'E5',1),(1,'F#5',1),(2,'G5',1)],[(0,'C#5',2),(2,'E5',1)],[(0,'D5',3)],[]]
for m,ak in enumerate(D):
    T=m*3*v;kn=AK[ak].split();b.koy(T,bas(hz(kn[0].replace('3','2')),v*1.9),.62,.04);b.koy(T+2*v,bas(hz(kn[1].replace('3','2') if m%2 else kn[0].replace('3','2')),v*.9),.40,.04)
    for q in(1,2): [b.koy(T+q*v+.012*i,gt(hz(n_),.7),.20,.25) for i,n_ in enumerate(kn[1:])];b.koy(T+q*v,firca(.30),1.1,.2)
    b.koy(T,firca(.5,.8),1.,.2);b.koy(T,zil(.7,.7),.8,.2)
    if m>=16: [b.koy(T,org(hz(n_),3*v),.42,.3) for n_ in kn[1:]]
    for q,n_,L in M1[m%16 if m<30 else 14]: b.koy(T+q*v+(.02 if q else 0),vib(hz(n_),L*v+1.3),.80,.5);(m>=16 and m<24) and b.koy(T+q*v,vib(hz(n_)/2*1.0,L*v+1.),.30,.4)
for i,n_ in enumerate(('D3','A3','C#4','F#4','A4','E5')): b.koy(len(D)*3*v+.07*i,vib(hz(n_),3.2),.5,.6)
bitir(b,'SW_LN_Plak1',oda(1.7,4200),.030,len(D)*3*v+3.4)
# ---- 2: PORCHLIGHT BOSSA. 4/4, Re majör, sekizlik 0,215 sn
v=.215;D=['Dmaj7','Dmaj7','B7','B7','Em7','A7','Dmaj7','A7','Gmaj7','Gm6','F#m7','B7','Em7','A7','Dmaj7','A7'];D=D+D+D[8:16];b=Bant(len(D)*8*v)
RT=((0,3,6),(1,4,7));CL=((0,3,6),(2,4))
M2=[[(1,'A5',2),(3,'F#5',1),(4,'E5',3)],[(1,'F#5',1),(2,'A5',4)],[(1,'B5',2),(3,'A5',1),(4,'F#5',3)],[(0,'D#5',5)],[(1,'E5',1),(2,'G5',2),(4,'B5',3)],[(1,'A5',2),(3,'G5',1),(4,'E5',3)],[(0,'F#5',6)],[],[(1,'B5',1),(2,'D6',3),(5,'B5',2)],[(1,'Bb5',1),(2,'D6',3),(5,'Bb5',2)],[(1,'A5',1),(2,'C#6',3),(5,'A5',2)],[(0,'F#5',5)],[(1,'G5',1),(2,'B5',2),(4,'G5',3)],[(1,'E5',1),(2,'G5',2),(4,'C#5',3)],[(0,'D5',6)],[]]
for m,ak in enumerate(D):
    T=m*8*v;kn=AK[ak].split();r0=hz(kn[0].replace('3','2'));[b.koy(T+q*v,bas(r0*(1 if q in(0,3) else 1.4983 if r0<100 else .7492),L*v),g_,.03) for q,L,g_ in((0,2.8,.62),(3,.9,.34),(4,2.8,.55),(7,.9,.32))]
    for q in RT[m%2]: [b.koy(T+q*v+.008*i,gt(hz(n_),.55 if q<6 else .8),.27,.2) for i,n_ in enumerate(kn[1:])]
    for q in range(8): b.koy(T+q*v,mrk(1. if q%2==0 else .6),1.1,.1)
    for q in CL[m%2]: b.koy(T+q*v,rim(),.55,.3)
    b.koy(T,kik(.5),.7,.05);b.koy(T+4*v,kik(.4),.7,.05)
    if 16<=m<24:                                                                    # gitarın solosu
        s=[kn[1+i%3] for i in(0,1,2,1,2,0)];[b.koy(T+q*v,gt(hz(n_)*2,1.),.62,.35) for q,n_ in zip((0,2,3,5,6,7),s) if rg.random()<.85]
    else:
        for q,n_,L in M2[m%16 if m<32 else 8+(m-32)]: b.koy(T+q*v,vib(hz(n_)/1.,L*v+1.,4.4),.62,.45)
for i,n_ in enumerate(('D3','A3','C#4','F#4','B4','E5')): b.koy(len(D)*8*v+.06*i,gt(hz(n_),2.8),.45,.5)
bitir(b,'SW_LN_Plak2',oda(1.1,4800),.030,len(D)*8*v+3.)
# ---- plak kolu: seçim düğmesi, motor, plağın yerine oturması, iğnenin değmesi
n=int(SR*3.4);t=np.arange(n)/SR;y=np.zeros(n)
def tk(t0,f,g,s): i=int(SR*t0);k=int(SR*.12);u=np.arange(k)/SR;y[i:i+k]+=(np.sin(2*np.pi*f*u)+.7*bp(rg.normal(size=k),f*.6,min(f*3,12000)))*np.exp(-u*s)*g
tk(.05,900,.5,60);tk(.09,340,.4,45);mo=(t>.35)&(t<2.35);y+=np.where(mo,np.sin(2*np.pi*58*t)*.05+.06*np.sign(np.sin(2*np.pi*29*t))*np.sin(2*np.pi*410*t)+bp(rg.normal(size=n),200,1400)*.06,0)*np.clip((t-.35)*6,0,1)*np.clip((2.35-t)*6,0,1)
for i in range(9): tk(.45+.2*i,1500+60*i,.10,130)
tk(2.38,210,.75,38);tk(2.44,1200,.22,80);tk(2.95,150,.45,30);k=t>2.97;y+=k*bp(rg.normal(size=n),300,6000)*.05;yaz('SW_LN_Kol',lp(y,7000)/np.abs(y).max()*.7)
