"""Calvin Monroe'nun şarkıları (Documentation/SARKILAR.md): kendi bestemiz, çalgılar VSCO 2 CE (Versilian Studios, CC0).
_Ezgili: şarkıcının ezgisini trombon tutar; _Eslik: yalnız eşlik, üstüne şarkı söylenir.
python3 Tools/a9_sarki.py <vsco klasörü> <çıktı klasörü>"""
import re,os,sys,glob,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
import soundfile as sf
K,CIK=sys.argv[1]+'/',sys.argv[2];SR=48000;r=np.random.default_rng(1969);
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
A={k:Alet(v) for k,v in dict(ses='TromboneSus',cel='CelloEnsSusVib',vla='ViolaEnsSusVib',vln='ViolinEnsSusVib',bas='ContrabassPizz',kor='FHornSus',piy='UprightPiano',org='OrganQuiet',vur='GM-StylePerc').items()}
PAN=dict(ses=0,cel=.35,vla=.2,vln=-.4,bas=.12,kor=-.25,piy=-.18,org=.22,vur=.05)
UZ=dict(ses=.30,cel=.40,vla=.42,vln=.42,bas=.16,kor=.50,piy=.20,org=.45,vur=.30)
SEV=dict(ses=1.,cel=.62,vla=.45,vln=.42,bas=.95,kor=.55,piy=.95,org=.50,vur=.50)
class Sarki:
    """sn: bir sekizliğin saniyesi, ol: ölçüdeki sekizlik; trp: bütün şarkının aktarımı (yarım ses)"""
    def __init__(s,sn,ol,olcu,trp=0): s.sn,s.ol,s.trp,s.N,s.TR=sn,ol,trp,int((ol*olcu*sn+8)*SR),{}
    def cal(s,al,m,b,v,su,gur,at=.02,bi=.25,kab=0.,ge=.010):
        m=nt(m) if isinstance(m,str) else m
        if al!='vur': m+=s.trp
        x=A[al].ses(m,int(28+min(gur,1)*92));L=su*s.sn;n=int((L+bi)*SR);bas=(b*s.ol+v)*s.sn+r.normal(0,ge)
        if al in('ses','cel','vla','vln','kor','org') and len(x)<n:
            a,c=int(.30*len(x)),int(.72*len(x));f=min(int(.35*SR),(c-a)//3);y=x[:c].copy()
            while len(y)<n+f: w=np.sqrt(np.linspace(0,1,f))[:,None];y[-f:]=y[-f:]*w[::-1]+x[a:a+f]*w;y=np.r_[y,x[a+f:c]]
            x=y
        x=x[:n].copy();t=np.arange(len(x))/SR;e=np.minimum(1,(t+1e-4)/at)*np.clip((L+bi-t)/bi,0,1)
        if kab: e*=1+kab*np.sin(np.pi*np.clip(t/max(L,.1),0,1))
        x*=(e*gur)[:,None];d=s.TR.setdefault(al,np.zeros((s.N,2)));i=int(max(bas,0)*SR);j=min(i+len(x),s.N);d[i:j]+=x[:j-i]
    def ezgi(s,al,satir,b,gur,**k):      # "a3 2,c4 1,- 3 | ..." ölçü ölçü; toplam tutmazsa durur
        for i,o in enumerate(satir.split('|')):
            v=0
            for q in o.split(','):
                n,d=q.split();d=float(d)
                if n!='-': s.cal(al,n,b+i,v,d*.96,gur*(1.06 if v==0 else 1)*r.uniform(.93,1.05),**k)
                v+=d
            assert abs(v-s.ol)<1e-6,(i,o,v)
    def yaz(s,yol,haric=()):
        g=np.random.default_rng(7);L=int(2.2*SR);t=np.arange(L)/SR;IR=np.zeros((L,2))   # ahşap küçük kilise
        for c in range(2):
            for lo,hi,rt,k in((120,500,1.8,1.),(500,2000,1.6,.8),(2000,6000,1.1,.4),(6000,14000,.6,.14)): x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),g.normal(0,1,L));IR[:,c]+=x/x.std()*np.exp(-6.91*t/rt)*k
        IR*=(1-np.exp(-t/.006))[:,None];IR[:int(.012*SR)]=0;IR/=np.sqrt((IR**2).sum(0));kuru=np.zeros((s.N,2));oda=np.zeros((s.N,2))
        for al,x in s.TR.items():
            if al in haric: continue
            q=x[np.abs(x).max(1)>1e-4];x=x/(q.std() if al!='vur' else np.abs(x).max()*.16)*.05*SEV[al];p=PAN[al];m=x.mean(1,keepdims=True);y=(m+(x-m)*.6)*np.array([np.sqrt((1-p)/2),np.sqrt((1+p)/2)])*1.41;kuru+=y*(1-UZ[al]*.5);oda+=y*UZ[al]
        o=kuru+np.stack([fftconvolve(oda[:,c],IR[:,c])[:s.N] for c in range(2)],1)*1.2;o=sosfilt(butter(2,30,'high',fs=SR,output='sos'),o,axis=0);f=int(3*SR);o[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]
        o=o/o.std()*.1;o=np.tanh(o*1.05)/1.05;o*=min(1,.87/np.abs(o).max());wavfile.write(yol,SR,np.int16(o*32767));print(os.path.basename(yol),'%.0f sn rms %.1f'%(len(o)/SR,20*np.log10(o.std())),{k:round(20*np.log10(v.std()+1e-9)) for k,v in s.TR.items()})
AK={}
def ak(ad):      # "Bb7/D" -> (bas, sesler) ; sesler c3..b3 çevresinde
    if ad in AK: return AK[ad]
    a,_,bs=ad.partition('/');m=re.match(r'([A-G][#b]?)(.*)',a);k=nt(m[1].lower()+'3')%12
    T={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'dim':(0,3,6,9),'sus':(0,5,7)}[m[2]]
    s=sorted(52+((k+t-52)%12) for t in T);b=nt(bs.lower()+'2')%12 if bs else k;AK[ad]=(28+((b-28)%12),s,k);return AK[ad]
VUR=dict(davul=36,tap=37,trm=38,tef=54,tefs=53,fren=68)
def on_ikilik(S,b,ch,g,kat):       # 12/8 eşlik: piyano sol el+yuvarlanan sağ el, kontrbas, org, fırça
    P=ch.split();P=P*(4//len(P)) if len(P)<4 else P
    for v,ad in enumerate(P):
        bs,s,k=ak(ad);t=v*3
        if v in(0,2) or P[v]!=P[v-1]: S.cal('piy',bs+12,b,t,3.4 if v%2 else 5.4,g*.62,bi=.5)
        for i in range(3): S.cal('piy',s[(i+v)%len(s)]+12 if i else s[-1]+12,b,t+i,1.5 if i<2 else 1.2,g*(.40,.24,.31)[i]*r.uniform(.9,1.08),bi=.45)
        if v%2: 
            for n in s[:3]: S.cal('piy',n+12,b,t,2.2,g*.36,bi=.4,ge=.006)
        if 'b' in kat: S.cal('bas',bs+(0,7,12,7)[v] if P[v]==P[0] and v and bs+12<=52 else bs,b,t,2.7,.62 if v%2==0 else .5,bi=.2);
        if 'b' in kat and v==3: S.cal('bas',bs+(2 if r.random()<.5 else -1),b,t+2,1,.40,bi=.12)
        if 'o' in kat and (v==0 or P[v]!=P[v-1]):
            u=next((j for j in range(v+1,4) if P[j]!=P[v]),4)-v
            for n in s[:3]: S.cal('org',n+12,b,t,u*3,g*.34,at=.12,bi=.35)
        if 'f' in kat:
            S.cal('vur',VUR['tap'],b,t,2,.34 if v%2 else .16,bi=.3)
            if v%2==0: S.cal('vur',VUR['tap'],b,t+2,1,.12,bi=.2)
            if v%2==0: S.cal('vur',VUR['davul'],b,t,3,.36,bi=.4)
        if 't' in kat and v%2: S.cal('vur',VUR['tef'],b,t,2,.34,bi=.3)
SK=dict(at=.045,bi=.16,kab=.28,ge=.018)    # söyleyen ses gibi: yumuşak giriş, hafif geç
def isik():
    F='4 8 8 8 8 8 8 2'.split();S=Sarki(60/58/3,12,55)
    vk='F|F7|Bb|F|F|Dm|G7 C7|F C7'.split('|');ve='a3 2,c4 1,d4 3,c4 2,a3 1,f3 3|g3 2,a3 1,c4 6,- 3|d4 2,d4 1,f4 3,d4 2,c4 1,bb3 3|a3 9,- 3|a3 2,c4 1,d4 3,c4 2,a3 1,f3 3|d4 2,c4 1,a3 6,- 3|g3 2,a3 1,b3 3,c4 2,d4 1,e4 3|f4 9,- 3'
    nk='F|A7|Dm|F7|Bb Bdim|F/C D7|G7 C7|F Bb F F'.split('|');ne='f4 3,f4 2,d4 1,c4 3,a3 3|c#4 3,e4 3,d4 2,c#4 1,a3 3|d4 2,f4 1,a3 3,d4 6|c4 2,d4 1,eb4 6,- 3|d4 3,f4 3,d4 2,f4 1,g4 3|f4 3,c4 3,a3 2,c4 1,d4 3|b3 2,d4 1,f4 3,e4 2,d4 1,c4 3|f4 9,- 3'
    kk='Dm|Dm/C|Bb|F|Gm|D7|G7|Csus C7'.split('|');ke='a3 2,a3 1,d4 3,f4 2,e4 1,d4 3|c4 2,d4 1,a3 6,- 3|bb3 2,c4 1,d4 3,f4 2,d4 1,bb3 3|c4 9,- 3|bb3 2,c4 1,d4 3,g4 2,f4 1,d4 3|f#4 2,e4 1,d4 6,- 3|g4 2,f4 1,d4 3,b3 2,d4 1,f4 3|e4 6,c4 6'
    for i,c in enumerate(nk[4:]): on_ikilik(S,i,c,.62,'')
    b=4
    for ch,e,g,kat in((vk,ve,.58,''),(nk,ne,.72,'bo'),(vk,ve,.64,'bo'),(nk,ne,.82,'bof'),(kk,ke,.60,'bo'),(nk,ne,1.,'boft')):
        for i,c in enumerate(ch): on_ikilik(S,b+i,c,g,kat)
        S.ezgi('ses',e,b,.35+g*.45,**SK)
        if g>=.82:
            for i,c in enumerate(ch):
                for n in ak(c.split()[0])[1][:2]: S.cal('cel',n,b+i,0,12,.4*g,at=.25,bi=.5)
        b+=8
    for i,c in enumerate(('Bb Bb F F','F')): on_ikilik(S,b+i,c if i==0 else 'F',.5-.12*i,'bo')
    return S
def duvar():
    S=Sarki(60/66/3,12,66);k='Cm|Fm|Cm|Cm7|Fm|Fm|Cm|Cm|Ab7|G7|Cm Fm|Cm G7'.split('|');z='- 12'
    e='|'.join(('c4 2,eb4 1,f4 2,eb4 1,c4 3,bb3 3|c4 3,eb4 2,c4 1,g3 6',z,z,'f4 2,g4 1,f4 2,eb4 1,c4 3,bb3 3|c4 3,eb4 2,c4 1,ab3 6',z,z,'eb4 2,eb4 1,gb4 2,f4 1,eb4 3,c4 3|d4 2,f4 1,eb4 2,d4 1,b3 6|c4 9,- 3',z))
    cv=['eb5 2,f5 1,gb5 1,f5 1,eb5 1,c5 3,bb4 3|c5 7,- 5','- 3,g5 2,f5 1,eb5 2,c5 1,bb4 3|c5 2,eb5 1,c5 6,- 3','- 3,c5 1,eb5 1,f5 1,gb5 2,f5 1,eb5 3|c5 3,bb4 2,g4 1,c5 6']
    for i,c in enumerate(('Ab7','G7','Cm Fm','Cm G7')): on_ikilik(S,i,c,.6,'b')
    S.ezgi('piy','eb5 2,eb5 1,gb5 2,f5 1,eb5 3,c5 3|d5 2,f5 1,eb5 2,d5 1,b4 6|c5 9,- 3|- 12',0,.62,bi=.5)
    b=4
    for kt,(g,kat,solo) in enumerate(((.55,'b',0),(.62,'bf',0),(.80,'bfo',1),(.70,'bfo',0),(.66,'bf',0))):
        for i,c in enumerate(k): on_ikilik(S,b+i,c,g,kat)
        if solo:
            S.ezgi('piy','c5 1,eb5 1,f5 1,g5 3,gb5 1,f5 1,eb5 1,c5 3|ab5 3,g5 2,f5 1,c5 6|eb5 1,f5 1,gb5 1,g5 3,eb5 2,c5 1,bb4 3|c5 9,- 3|f5 2,ab5 1,c6 3,ab5 2,g5 1,f5 3|gb5 1,f5 1,eb5 1,c5 3,ab4 6|g4 2,c5 1,eb5 3,g5 2,f5 1,eb5 3|c5 6,bb4 3,g4 3|gb5 2,f5 1,eb5 3,c5 3,ab4 3|b4 2,d5 1,f5 3,ab5 2,g5 1,f5 3|eb5 2,c5 1,c5 9|- 12',b,.80,bi=.5)
        else:
            S.ezgi('ses',e,b,.62+.05*kt,**SK);S.ezgi('piy',cv[0],b+2,.56,bi=.5);S.ezgi('piy',cv[1 if kt%2 else 2],b+6,.56,bi=.5)
        b+=12
    on_ikilik(S,b,'Cm',.4,'b')
    return S
def nehir():
    S=Sarki(60/62/2,6,63,-3);vk='Dm Dm Gm Dm F C Bb Dm'.split();ve='a3 2,d4 2,e4 2|f4 3,e4 1,d4 2|g4 3,f4 1,d4 2|a3 6|c4 2,f4 2,g4 2|g4 3,e4 1,c4 2|d4 2,f4 2,e4 2|d4 6'
    nk='Bb F Gm A Bb C A7 Dm'.split();ne='f4 2,f4 2,g4 2|a4 4,f4 2|g4 2,bb4 2,g4 2|a4 6|f4 2,d4 2,f4 2|g4 3,e4 1,c4 2|e4 2,g4 1,f4 1,e4 2|d4 6'
    mk='G D Em A G A A7 D'.split();me=ne.replace('bb4','b4').replace('f4','f#4').replace('c4','c#4')
    def es(b,c,g,kat):
        bs,s,_=ak(c)
        if 'o' in kat:
            S.cal('org',bs+12,b,0,6,g*.5,at=.2,bi=.4)
            for n in s: S.cal('org',n+12,b,0,6,g*.36,at=.2,bi=.4)
        if 'y' in kat:
            S.cal('cel',bs+12,b,0,6,g*.6,at=.3,bi=.5,kab=.2)
            for n in s[:2]: S.cal('vla',n,b,0,6,g*.5,at=.3,bi=.5,kab=.2)
            S.cal('vln',s[2]+12,b,0,6,g*.36,at=.4,bi=.5,kab=.2)
        if 'p' in kat:
            S.cal('piy',bs+12,b,0,5.6,g*.55,bi=.6)
            for i,n in enumerate((s[0],s[1],s[2],s[1],s[2])): S.cal('piy',n+12,b,i+1,1.8,g*.30*r.uniform(.9,1.1),bi=.6)
        if 'b' in kat: S.cal('bas',bs,b,0,5,.5,bi=.3)
        if 'k' in kat: S.cal('kor',s[0],b,0,6,g*.45,at=.2,bi=.5)
    b=1
    for vkat,nkat,g,son in(('','o',.45,0),('op','opyb',.62,0),('opyb','opyb',.78,1)):
        for i,c in enumerate(vk): es(b+i,c,g,vkat)
        S.ezgi('ses',ve,b,.5+g*.3,**SK);b+=8
        for i,c in enumerate(nk): es(b+i,c,g*1.1,nkat)
        S.ezgi('ses',ne,b,.55+g*.3,**SK);b+=8
        if son:
            for i,c in enumerate(mk): es(b+i,c,.98,'opybk')
            S.ezgi('ses',me,b,.85,**SK);S.ezgi('vln',re.sub(r'4 ','5 ',me),b,.42,at=.15,bi=.4,kab=.3);b+=8
    for i,c in enumerate(('G','D')): es(b+i,c,.5-.1*i,'opy')
    S.cal('ses','d4',b+1,0,9,.5,at=.2,bi=1.2)
    return S
def tarla():
    S=Sarki(60/72/2,8,54,-3)
    ve='e4 2,g4 1,e4 1,d4 2,b3 2|- 8|e4 1,e4 1,g4 2,a4 2,g4 2|- 8|b4 3,a4 1,g4 2,e4 2|- 8|g4 2,e4 1,d4 1,b3 2,d4 2|- 8'
    cv='- 8|e3 2,g3 2,e3 4|- 8|b3 2,a3 2,e3 4|- 8|e3 2,g3 2,a3 4|- 8|g3 2,d3 2,e3 4'
    nk='Em C G D Em C B7 Em'.split();ne='b4 4,a4 2,g4 2|e4 6,- 2|g4 4,a4 2,b4 2|a4 6,- 2|b4 3,a4 1,g4 2,e4 2|g4 4,e4 4|f#4 3,a4 1,f#4 2,d#4 2|e4 8'
    def ayak(b,g,tef):
        for v in(0,4): S.cal('vur',36,b,v,3,g,bi=.4,ge=.012)
        for v in(2,6): S.cal('vur',68,b,v,2,g*.28,bi=.25,ge=.012)        # kazmanın demir sesi
        if tef:
            for v in(2,6): S.cal('vur',54,b,v,2,g*.55,bi=.3)
    for b in range(2): ayak(b,.6,0)
    b=2
    for tur in((0,),(1,),(2,),(3,),(4,)):
        t=tur[0];nak=t in(2,4)
        for i in range(8):
            ayak(b+i,.62+.05*t,t>=2)
            if nak:
                bs,s,_=ak(nk[i]);g=.62 if t==2 else .92
                for v in(0,4): S.cal('bas',bs+(0 if v==0 else 7 if bs+7<=50 else 0),b+i,v,3.6,.62,bi=.2)
                S.cal('piy',bs+12,b+i,0,7.4,g*.6,bi=.6)
                for v in(2,3,6,7): 
                    for n in s[:3]: S.cal('piy',n+12,b+i,v,1.6,g*(.38 if v%2==0 else .22),bi=.35,ge=.006)
                for n in s[:3]: S.cal('org',n+12,b+i,0,8,g*.36,at=.12,bi=.4)
                S.cal('cel',s[0],b+i,0,8,g*.45,at=.2,bi=.5);S.cal('kor',s[1],b+i,0,8,g*.34,at=.2,bi=.5)
            elif t>=1: S.cal('bas','e2',b+i,0,3.4,.55,bi=.2);S.cal('bas','g2' if i%2 else 'e2',b+i,4,1.8,.45,bi=.2);S.cal('bas','d2' if i%2 else 'b1',b+i,6,1.8,.42,bi=.2)
        if nak: S.ezgi('ses',ne,b,.66 if t==2 else .86,**SK)
        else:
            S.ezgi('ses',ve,b,.62+.07*t,**SK);S.ezgi('cel',cv,b,.60,at=.05,bi=.2);S.ezgi('kor',cv,b,.42,at=.05,bi=.2)
        b+=8
        if t==4:
            for i in range(8):      # nakarat bir kez daha
                bs,s,_=ak(nk[i]);ayak(b+i,.85,1);S.cal('bas',bs,b+i,0,3.6,.62,bi=.2);S.cal('bas',bs,b+i,4,3.6,.5,bi=.2);S.cal('piy',bs+12,b+i,0,7.4,.6,bi=.6)
                for v in(2,3,6,7):
                    for n in s[:3]: S.cal('piy',n+12,b+i,v,1.6,.36 if v%2==0 else .2,bi=.35,ge=.006)
                for n in s[:3]: S.cal('org',n+12,b+i,0,8,.36,at=.12,bi=.4)
                S.cal('cel',s[0],b+i,0,8,.42,at=.2,bi=.5)
            S.ezgi('ses',ne,b,.9,**SK);b+=8
    for i in range(2): ayak(b+i,.5-.15*i,0)
    S.cal('cel','e3',b,0,12,.4,at=.3,bi=1.5);S.cal('kor','e3',b,0,12,.3,at=.3,bi=1.5)
    return S
os.makedirs(CIK,exist_ok=True)
for ad,f in(('Row_by_Row',tarla),('Name_on_the_Wall',duvar),('River_to_Stars',nehir),('Porch_Light',isik)):
    S=f();S.yaz(CIK+'/SW_CM_%s_Ezgili.wav'%ad);S.yaz(CIK+'/SW_CM_%s_Eslik.wav'%ad,haric=('ses',))
