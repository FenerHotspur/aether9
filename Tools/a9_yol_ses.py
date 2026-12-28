"""Toprak yolda teker sesi: gerçek küçük çarpma kayıtlarından binlerce tane (Farnell'in tane yöntemi). Çakıl lastiğin altında tek tek ezilir; tonu yoktur, uğultusu yoktur.
SW_FL_Toprak (dönen, 7 sn) ve SW_FL_TasVur_1..5 (çamurluğa sıçrayan taş). Kaynak: Kayit_CC0 (Kenney, OGA; CC0). python3 Tools/a9_yol_ses.py"""
import os,glob,subprocess,numpy as np
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';K=H+'08_Ses/Kayit_CC0/';C=H+'Florida/Araclar/ses/SW_FL_';SR=48000;r=np.random.default_rng(12)
def oku(f): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float);i=max(int(np.argmax(np.abs(x)>.15*np.abs(x).max()))-20,0);return x[i:]/np.abs(x).max()
def yaz(ad,x,db,tepe=.8): x=x/x.std()*10**(db/20);x*=min(1,tepe/np.abs(x).max());wavfile.write(C+ad+'.wav',SR,np.int16(x*32767));print(ad,round(len(x)/SR,2),round(20*np.log10(x.std()),1))
G=[oku(f) for f in sorted(glob.glob(K+'impactGeneric_light_*.ogg')+glob.glob(K+'impactWood_light_*.ogg')+[K+'cardShove1.wav',K+'cardShove2.wav',K+'cardSlide4.wav'])]
def tane(ms,k):      # kısa, tok bir taş kırığı
    x=G[r.integers(len(G))];b=int(r.uniform(0,min(len(x)-1,900)));n=int(ms*48);y=np.interp(np.arange(n)*k+b,np.arange(len(x)),x,right=0.);e=np.exp(-np.arange(n)/(n*.28));e[:24]*=np.linspace(0,1,24);return y*e
def suz(x,f): X=np.fft.rfft(x);q=np.maximum(np.fft.rfftfreq(len(x),1/SR),1);return np.fft.irfft(X*f(q),len(x))
n=7*SR;x=np.zeros(n)
for adet,ms,k,g in((9000,(4,11),(1.6,3.2),.35),(2600,(9,24),(.8,1.7),.7),(420,(30,70),(.35,.7),1.)):
    for i in r.integers(0,n,adet): y=tane(r.uniform(*ms),r.uniform(*k))*g*r.exponential(1.);a=np.arange(i,i+len(y))%n;x[a]+=y
x=suz(x,lambda q:(q/(q+55))/(1+(q/5200)**2)**.9*(1-.35*np.exp(-(np.log2(q/900)/.8)**2)));t=np.arange(n)/SR;x*=1+.16*np.sin(2*np.pi*3*t/7+1)+.10*np.sin(2*np.pi*11*t/7);yaz('Toprak',np.tanh(x/x.std()*.45),-22)
M=sorted(glob.glob(K+'impactMetal_light_*.ogg'))
for i in range(5): y=oku(M[i%len(M)])[:int(.22*SR)];y=np.interp(np.arange(0,len(y)-1,r.uniform(.8,1.3)),np.arange(len(y)),y);y=suz(y,lambda q:(q/(q+160))/(1+(q/3800)**2)**.8);y*=np.exp(-np.arange(len(y))/(.05*SR));yaz('TasVur_%d'%(i+1),y,-26,.6)
# alt katman (Alyx: baş, gövde, alt, kuyruk): kapı, kaput, kapak gibi ağır vuruşların göğüste duyulan 40-120 Hz payı; yönü yoktur. Kaynak yine gerçek vuruş kaydı.
Y=sorted(glob.glob(K+'impactWood_heavy_*.ogg'))
for i in range(3):
    y=oku(Y[i])[:int(.5*SR)];y=np.r_[y,np.zeros(int(.6*SR)-len(y))];y=np.interp(np.arange(0,len(y)-1,.55),np.arange(len(y)),y);y=suz(y,lambda q:(q/(q+34))**2/(1+(q/105)**4));y=y[:int(.45*SR)]*np.exp(-np.arange(int(.45*SR))/(.11*SR));yaz('Alt_%d'%(i+1),y,-17,.8)
