# Yatakhane 6. oda: odanın kendi sesi, telefonun çevrilmesi ve çalması, evle konuşma (A9ExpeditionIndoor.cpp Home ile aynı satırlar).   python3 Tools/a9_yk_ses.py
# Thomas: Pocket TTS (a9_tom_ses.py, ses a). Nora: Kokoro karışımı, 1969 telefon hattından geçer. İkisi de yapay sestir, gerçek kimsenin sesi değildir.
import os,sys,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(6)
h=lambda s,o,f:sosfilt(butter(4,f,o,fs=SR,output='sos'),s)
# oda: menfezden hava, floresanın ince vızıltısı, duvar saati saniyede bir; 24 sn döngü
L=24;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[60,420])*.34+f_(r.standard_normal(n),'band',[900,2600])*.012+.010*np.sin(2*np.pi*120*t)+.006*np.sin(2*np.pi*240*t+1)
def tik(t0,f,d,g): u=np.maximum(t-t0,0);return g*(t>=t0)*(np.sin(2*np.pi*f*u)*np.exp(-u/d)+r.standard_normal(n)*np.exp(-u/.0012)*.7)
for k in range(L+2): x+=tik(k+.4,2300 if k%2 else 1950,.006,.040)
m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_YK_Oda',y,-18)
# ahize kalkar, üç rakam çevrilir (kadran geri dönerken saniyede on tık), hat iki kez çalar, açılır
t=z(5.2);n=len(t);x=tik(.08,820,.012,.5)+tik(.14,430,.02,.4)
for i,d in enumerate((4,7,2)):
    a=.45+.78*i;u=np.clip((t-a)/.22,0,1);x+=f_(r.standard_normal(n),'band',[1500,5200])*((t>a)&(t<a+.22))*.05
    for k in range(d): x+=tik(a+.26+k*.062,1650+r.uniform(-80,80),.005,.17)
    x+=tik(a+.26+d*.062+.02,600,.012,.25)
hat=((t>2.75)&(t<3.75)|(t>4.45)&(t<4.98))*1.;hat=np.convolve(hat,np.ones(200)/200,'same');x+=h((np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t))*hat,'bandpass',[320,3100])*.13+h(r.standard_normal(n),'bandpass',[320,3100])*.006*(t>2.6)+tik(5.02,900,.006,.12);yaz('SW_YK_Cal',x,-8)
t=z(.8);n=len(t);yaz('SW_YK_Kapa',tik(.05,520,.03,.8)+tik(.10,900,.012,.5)+tik(.12,2100,.10,.10),-8)
S=[('N',"Hello?"),('T',"It's me."),('N',"I know.|Nobody else breathes first."),('T',"Is your mother there?"),('N',"She's in the chair, by the radio.|She has her coat on."),('T',"Is it cold?"),('N',"No..."),('T',"Tell her it went well."),('N',"You haven't left yet."),('T',"I'm practising."),('N',"Dad?|Park it nicely.")]
exec(open(os.path.join(B,'a9_tom_ses.py'),encoding='utf-8').read().split("if __name__")[0].replace("SR=24000","SRT=24000").replace("SR","SRT").replace("SRTT","SRT").replace("ASRT","ASR").replace("__file__","'%s/x'"%B));kur()
from kokoro_onnx import Kokoro
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;NV=g('bf_lily')*.5+g('bf_emma')*.3+g('af_heart')*.2
from math import gcd
def tel(x): x=h(x/np.abs(x).max(),'bandpass',[300,3300]);x=np.tanh(x*1.7/np.abs(x).max());x=np.concatenate([np.zeros(int(.05*SR)),x,np.zeros(int(.10*SR))]);return x+h(r.standard_normal(len(x)),'bandpass',[320,3100])*.010
for i,(k,s) in enumerate(S):
    if k=='T': q=cumle(s,'a');v=np.asarray(q[1],float);sr=24000;print(i,s,q[2:],flush=True)
    else:
        o=[]
        for j,p in enumerate(s.split('|')):
            a_,sr=K.create(p,voice=NV,speed=.90 if len(p.split())>2 else .82,lang='en-gb');e=np.where(np.abs(a_)>.008)[0];o+=[np.zeros(int(sr*(.75 if s[:3]=='Dad' else .38)))] if j else [];o.append(a_[max(e[0]-200,0):e[-1]+900])
        v=np.concatenate(o).astype(float)
    d=gcd(SR,sr);v=resample_poly(v,SR//d,sr//d);yaz('SW_YK_Ara_%d'%i,tel(v) if k=='N' else np.concatenate([np.zeros(int(.04*SR)),v/np.abs(v).max(),np.zeros(int(.15*SR))]),-7 if k=='N' else -5)
