"""MEŞE YOLU'nun müziği (sahip, 28 Aralık 2026 03:36: "AAA bir müzik çalsın orada"). Kendi bestemiz; çalan gerçek oda orkestrası kayıtları: VSCO 2 Community Edition (Versilian Studios, CC0).
Re majör, 66 vuruş/dk, 48 ölçü. Motif: re-mi-la-fa# (ev), sonra genişler. 1 piyano+arp, 2 çello, 3 yaylılar+korno (manzara açılır), 4 solo flüt, 5 kapanış. Döner.
python3 Tools/a9_my_muzik.py <vsco klasörü> <çıktı.wav>"""
import re,os,sys,glob,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
import soundfile as sf
K,CIK=sys.argv[1]+'/',sys.argv[2];SR=48000;r=np.random.default_rng(1969);BPM=66.;V=60./BPM
AD=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11);nt=lambda s:12*(int(s[-1])+1)+AD[s[0].lower()]+(1 if '#' in s else -1 if 'b' in s[1:] else 0)
class Alet:
    def __init__(s,sfz,kat=None):
        t=open(K+sfz+'.sfz',errors='ignore').read();dp=(re.findall(r'default_path=(.*)',t) or [''])[0].strip().replace('\\','/');s.R=[];s.C={}
        for p in t.split('<region>')[1:]:
            p=p.split('<')[0];g=lambda k,d=None:(re.findall(r'\b'+k+r'=([^\r\n]+)',p) or [d])[0]
            f=g('sample');
            if not f: continue
            key=lambda x:int(x) if re.fullmatch(r'-?\d+',x.strip()) else nt(x.strip())
            c=g('pitch_keycenter',g('key'));lo,hi=g('lokey',g('key',c)),g('hikey',g('key',c))
            if c is None: continue
            s.R.append((dp+f.strip().replace('\\','/'),key(c),key(lo),key(hi),int(g('lovel','0')),int(g('hivel','127')),float(g('tune','0') or 0)))
    def ses(s,m,vel):
        c=[q for q in s.R if q[2]<=m<=q[3] and q[4]<=vel<=q[5]] or [q for q in s.R if q[4]<=vel<=q[5]] or s.R;q=min(c,key=lambda q:abs(q[1]-m)+r.random()*.3);f=q[0]
        if f not in s.C:
            y=next((x for x in(K+f,) if os.path.exists(x)),None)
            if not y: raise FileNotFoundError(f)
            x,sr=sf.read(y,always_2d=True);x=x[:,:2] if x.shape[1]>1 else np.repeat(x,2,1);x=resample_poly(x,SR,sr,axis=0) if sr!=SR else x;a=np.abs(x).max(1);i=int(np.argmax(a>.012*a.max()));s.C[f]=x[max(i-200,0):]
        k=2**((m-q[1]+q[6]/100)/12);x=s.C[f];n=int(len(x)/k);t=np.arange(n)*k;i=np.minimum(t.astype(int),len(x)-2);w=(t-i)[:,None];return x[i]*(1-w)+x[i+1]*w
A={k:Alet(v) for k,v in dict(cel='CelloEnsSusVib',vla='ViolaEnsSusVib',vln='ViolinEnsSusVib',bas='ContrabassSusVB',kor='FHornSus',arp='Harp',piy='UprightPiano',flu='FluteExpVib',obu='OboeSusVib',tim='TimpaniRolls').items()}
OLC=52;N=int((OLC*4*V+9)*SR);TR={};PAN=dict(cel=.38,vla=.15,vln=-.42,bas=.52,kor=-.22,arp=-.55,piy=.05,flu=.08,obu=.18,tim=.1);UZ=dict(cel=.34,vla=.38,vln=.36,bas=.40,kor=.58,arp=.34,piy=.26,flu=.42,obu=.42,tim=.6)
def cal(al,m,olcu,vur,sure,gur,at=.0,bi=.35,kab=0.):      # ölçü (0'dan), vuruş, süre (vuruş), gürlük 0-1; kab: içe doğru kabarma
    m=nt(m) if isinstance(m,str) else m;x=A[al].ses(m,int(30+gur*90));bas=(olcu*4+vur)*V+(r.normal(0,.010) if al not in('piy','arp') else r.normal(0,.006));L=sure*V;n=int((L+bi)*SR)
    if al in('cel','vla','vln','bas','kor','flu','obu') and len(x)<n:      # örnek kısaysa ortası dikişsiz uzatılır
        a,b=int(.30*len(x)),int(.72*len(x));f=int(.35*SR);f=min(f,(b-a)//3);y=x[:b].copy()
        while len(y)<n+f: w=np.sqrt(np.linspace(0,1,f))[:,None];y[-f:]=y[-f:]*w[::-1]+x[a:a+f]*w;y=np.r_[y,x[a+f:b]]
        x=y
    x=x[:n].copy();t=np.arange(len(x))/SR;e=np.minimum(1,(t+1e-4)/max(at,1e-3))*np.clip((L+bi-t)/bi,0,1)**1.4 if al not in('piy','arp') else np.clip((L+bi-t)/bi,0,1)
    if kab: e*=1+kab*np.sin(np.pi*np.clip(t/max(L,.1),0,1))**1.3
    x*=(e*gur)[:,None];d=TR.setdefault(al,np.zeros((N,2)));i=int(max(bas,0)*SR);j=min(i+len(x),N);d[i:j]+=x[:j-i]
# armoni (4 ölçülük cümleler): D  A/C#  Bm  G | D/F#  G  Em7  Asus-A
AK=[('D',['d','f#','a']),('A/C#',['e','a','c#']),('Bm',['d','f#','b']),('G',['d','g','b']),('D/F#',['d','f#','a']),('G',['d','g','b']),('Em',['e','g','b']),('A',['e','a','c#'])]
KOK=['d2','c#2','b1','g1','f#1','g1','e1','a1'];IK=['d3','c#3','b2','g2','f#2','g2','e2','a2']
SOL=[('d3','a3','d4','f#4'),('c#3','a3','c#4','e4'),('b2','f#3','b3','d4'),('g2','d3','g3','b3'),('f#2','d3','a3','d4'),('g2','d3','g3','b3'),('e2','b2','g3','b3'),('a2','e3','a3','c#4')]
EZ=[[('d4',0,1.5),('e4',1.5,.5),('a4',2,2)],[('f#4',0,3),('e4',3,1)],[('d4',0,1.5),('e4',1.5,.5),('b4',2,2)],[('a4',0,3),('g4',3,1)],[('f#4',0,1.5),('g4',1.5,.5),('a4',2,1),('d5',3,1)],[('b4',0,3),('a4',3,1)],[('g4',0,2),('f#4',2,1),('e4',3,1)],[('e4',0,4)]]
def ust(s,o): return s[:-1]+str(int(s[-1])+o)
for b in range(OLC):
    k=b%8;p=SOL[k];bol=b//8                                      # 0 piyano, 1 çello, 2-3 açılış, 4 flüt, 5 doruk, 6 kapanış
    son=b>=48
    # arp ve piyano: akan sekizlikler
    if not son:
        g=(.34,.30,.36,.40,.26,.46)[min(bol,5)]
        de=(0,1,2,3,2,1,2,1)
        for i,d in enumerate(de): cal('arp' if bol in(1,3,5) or i%2 else 'piy',p[d],b,i*.5,1.6,g*(.9 if i else 1.12)*r.uniform(.9,1.05),bi=.9)
        if bol in(0,2,4): cal('piy',ust(p[0],-1) if nt(p[0])>40 else p[0],b,0,3.8,g*.9,bi=1.2)
    elif b==48:
        for i,d in enumerate(('d2','a2','d3','f#3','a3','d4','f#4','a4','d5')): cal('arp',d,b,i*.33,8,.34,bi=3.)
    # ezgi
    for n_,v0,su in EZ[k] if not son else ([('d4',0,8)] if b==48 else []):
        if bol==0: cal('piy',ust(n_,1),b,v0,su,.40*r.uniform(.94,1.05),bi=.9)
        elif bol==1: cal('cel',ust(n_,-1),b,v0,su,.62,at=.10,bi=.45,kab=.35)
        elif bol==2: cal('vln',n_,b,v0,su,.50,at=.14,bi=.5,kab=.3);cal('cel',ust(n_,-1),b,v0,su,.40,at=.14,bi=.5,kab=.3)
        elif bol==3: cal('vln',ust(n_,1),b,v0,su,.58,at=.12,bi=.5,kab=.35);cal('kor',ust(n_,-1),b,v0,su,.50,at=.10,bi=.5,kab=.3)
        elif bol==4: cal('flu',ust(n_,1),b,v0,su,.46,at=.08,bi=.4,kab=.35)
        elif bol==5: cal('vln',ust(n_,1),b,v0,su,.72,at=.10,bi=.55,kab=.35);cal('vln',n_,b,v0,su,.50,at=.10,bi=.55);cal('kor',ust(n_,-1),b,v0,su,.62,at=.08,bi=.5,kab=.3)
        else: cal('cel',ust(n_,-1),b,v0,su,.45,at=.3,bi=2.5)
    # yaylı yatağı
    if bol>=1 and not son:
        g=(0,.24,.36,.46,.20,.60)[min(bol,5)]
        a=AK[k][1]
        cal('bas',KOK[k] if nt(KOK[k])>=28 else ust(KOK[k],1),b,0,4,g*1.05,at=.25,bi=.6)
        cal('cel',IK[k],b,0,4,g,at=.25,bi=.6,kab=.2)
        for i,n_ in enumerate(a[:2]): cal('vla',n_+'3',b,0,4,g*.8,at=.3,bi=.6,kab=.2)
        if bol in(2,3,5): cal('vln',a[2]+'4',b,0,4,g*.42,at=.4,bi=.6,kab=.2)
        if bol==5: cal('kor',a[0]+'3',b,0,4,.34,at=.2,bi=.6,kab=.2)
    if bol==4 and k in(3,7): cal('obu','b4' if k==3 else 'c#5',b,1,3,.30,at=.1,bi=.5,kab=.3)
    if son and b==48:
        for a_,n_,g in(('bas','d2',.42),('cel','a2',.36),('vla','d3',.34),('vla','f#3',.30),('vln','a4',.26),('vln','d5',.24),('kor','d3',.26)): cal(a_,n_,b,0,12,g,at=.8,bi=4.)
    if b in(15,39): cal('tim','a2' if b==39 else 'd3',b,1,3,.34 if b==39 else .20,at=1.6,bi=.6)
# salon: kayıtlar kuru değil; ortak bir büyük oda hepsini aynı yere koyar (iki kulak ayrı, tizi önce söner)
L=int(2.9*SR);t=np.arange(L)/SR;IR=np.zeros((L,2))
for c in range(2):
    for lo,hi,rt in((120,500,2.7),(500,2000,2.3),(2000,6000,1.5),(6000,14000,.8)): x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.normal(0,1,L));IR[:,c]+=x/x.std()*np.exp(-6.91*t/rt)*{120:1.,500:.8,2000:.42,6000:.16}[lo]
IR*=(1-np.exp(-t/.012))[:,None];IR[:int(.018*SR)]=0;IR/=np.sqrt((IR**2).sum(0))
kuru=np.zeros((N,2));oda=np.zeros((N,2));SEV=dict(cel=1.,vla=.9,vln=.85,bas=1.05,kor=.72,arp=1.15,piy=.95,flu=.70,obu=.55,tim=.8)
for al,x in TR.items():
    # her aletin ham gürlüğü eşitlenir (paketler farklı kaydedilmiş), sonra dengesi verilir
    q=x[np.abs(x).max(1)>1e-4];s=q.std() if len(q) else 1.;x=x/s*.05*SEV[al];p=PAN[al];m=x.mean(1,keepdims=True);y=m+(x-m)*.6;y=y*np.array([np.sqrt((1-p)/2),np.sqrt((1+p)/2)])*1.41;kuru+=y*(1-UZ[al]*.5);oda+=y*UZ[al]
o=kuru+np.stack([fftconvolve(oda[:,c],IR[:,c])[:N] for c in range(2)],1)*1.5
o=sosfilt(butter(2,28,'high',fs=SR,output='sos'),o,axis=0)
son=int((OLC*4*V+8)*SR);o=o[:son];f=int(4*SR);o[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]**1.2
o=o/np.sqrt((o**2).mean())*10**(-20/20);o=np.tanh(o*1.05)/1.05;o*=min(1,10**(-1.2/20)/np.abs(o).max());wavfile.write(CIK,SR,np.int16(o*32767));print('sure %.0f sn'%(len(o)/SR),'rms %.1f'%(20*np.log10(o.std())),{k:round(20*np.log10(v.std()+1e-9),1) for k,v in TR.items()})
