# Üssün radyo ve televizyon sesleri: Content/Data/Media/yayin.txt -> 08_Ses/Expedition/SW_MD_<istasyon>_<sıra>.wav, ayrıca parazit, ıslık, saat sinyali.   python3 Tools/a9_md_ses.py
# CANLANDIRMA: Kokoro (Apache-2.0) karışımı yapay sesler; gerçek spikerin, yayının ya da devlet adamının sesi değildir. AM 100-4500 Hz, kısa dalga 300-3000 Hz, televizyon hoparlörü 180-6000 Hz.
import os,sys,re,numpy as np
from math import gcd
from scipy.signal import butter,sosfilt,resample_poly
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(1957)
h=lambda s,o,f:sosfilt(butter(4,f,o,fs=SR,output='sos'),s)
def halka(x,s=1.5): m=int(s*SR);n=len(x);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];return y
# parazit: geniş gürültü, yıldırım çıtırtıları, uzakta kaybolan mors; 14 sn döngü
t=z(15.5);n=len(t);x=h(r.standard_normal(n),'bandpass',[260,3400])*(.75+.25*f_(r.standard_normal(n),'low',1.2)*30).clip(.4,1.3)*.5
for k in r.uniform(.2,14.5,34): u=np.maximum(t-k,0);x+=(t>=k)*h(r.standard_normal(n),'bandpass',[300,3000])*np.exp(-u/r.uniform(.004,.05))*r.uniform(.4,1.8)
a=4.1;kod='.- ..- .-. --- .-. .-';kapi=np.zeros(n)
for c in kod: d={'.':.07,'-':.21,' ':0}[c];kapi[(t>=a)&(t<a+d)]=1;a+=d+(.07 if c!=' ' else .16)
x+=np.sin(2*np.pi*840*t)*np.convolve(kapi,np.ones(160)/160,'same')*.07;yaz('SW_MD_Parazit',halka(x),-9)
t=z(5);yaz('SW_MD_Islik',halka(np.sin(2*np.pi*620*t+1.4*np.sin(2*np.pi*.7*t)),1.),-10)
t=z(6.2);x=np.zeros(len(t))                                                 # Greenwich sinyali: saniyede bir 1 kHz, altısı da kısa (1972 öncesi)
for i in range(6): x+=np.sin(2*np.pi*1000*t)*((t>=.1+i)&(t<.2+i))
yaz('SW_MD_Saat',x+h(r.standard_normal(len(t)),'bandpass',[300,3000])*.01,-8)
t=z(.35);yaz('SW_MD_Tik',np.exp(-t/.012)*(np.sin(2*np.pi*1450*t)+.5*r.standard_normal(len(t)))+np.exp(-np.maximum(t-.05,0)/.02)*(t>.05)*np.sin(2*np.pi*390*t)*.7,-9)
from kokoro_onnx import Kokoro
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;mix=lambda *a:sum(g(v)*w for v,w in a)
SES=dict(Halcyon=(mix(('am_puck',.5),('am_michael',.5)),1.02,'en-us'),NewYork=(mix(('am_onyx',.5),('am_eric',.5)),1.08,'en-us'),Rome=(mix(('im_nicola',.7),('am_echo',.3)),1.0,'it'),Moscow=(mix(('bm_lewis',.5),('am_onyx',.5)),.90,'en-gb'),London=(mix(('bm_george',.6),('bm_fable',.4)),.95,'en-gb'),Paris=(g('ff_siwis'),.97,'fr-fr'),Copenhagen=(mix(('bf_emma',.6),('bf_lily',.4)),.92,'en-gb'),Washington=(mix(('am_michael',.5),('am_fenrir',.5)),.90,'en-us'),TV4=(mix(('am_eric',.5),('am_liam',.5)),1.0,'en-us'))
id_=None;no=0
for l in open(os.path.join(B,'..','Content','Data','Media','yayin.txt'),encoding='utf-8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    p=l.split('|')
    if l[0]=='@': id_=p[0][1:];band=int(p[2]);no=0;continue
    if p[0]=='S':
        st,sp,dil=SES[id_];o=[]
        for c in re.split(r'(?<=[.!?])\s+',p[4]):
            s,q=K.create(c,voice=st,speed=sp,lang=dil);e=np.where(np.abs(s)>.008)[0];o+=[s[max(e[0]-200,0):e[-1]+1100],np.zeros(int(q*.34))]
        x=np.concatenate(o[:-1]).astype(float);d=gcd(SR,q);x=resample_poly(x,SR//d,q//d);x/=np.abs(x).max()
        x=h(x,'bandpass',([100,4500],[300,3000],[180,6000])[band]);x=np.tanh(x*(1.8,2.2,1.5)[band]/np.abs(x).max());x+=h(r.standard_normal(len(x)),'bandpass',[300,3000])*(.004,.012,.003)[band];yaz('SW_MD_%s_%d'%(id_,no),np.concatenate([np.zeros(int(.12*SR)),x,np.zeros(int(.2*SR))]),-5)
    no+=1
