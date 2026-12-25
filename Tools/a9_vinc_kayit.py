"""Vinç motoru: gerçek kayıt. freesound.org craigsmith 487161 (CC0), "R19-48-Old Large Truck Start Idle Out", HQ mp3 önizleme.
Kayıttaki motor sıra altı, ateşleme ~29,3 Hz = ~585 dev/dk. Rölanti döngüleri (M2_0_B, M2_0_Y) ve marş (M2_Mars) kayıttan; üst devirler hesaplanmış kalır.
a9_motor_ses.py'den SONRA çalışır (o, aynı adları yeniden yazar)."""
import subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt,resample
H=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../Kaynak_Varliklar/08_Ses/';E=H+'Expedition/SW_DV_M2_'
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',H+'Kayit/craigsmith_487161_old_large_truck_start_idle_out.mp3','-f','f32le','-ac','1','-ar','48000','-'],capture_output=True,check=True).stdout,'f4').astype(float)
x=sosfiltfilt(butter(3,28,'hp',fs=48000,output='sos'),x)
_,o=wavfile.read(E+'0_B.wav');o=o/32768.;_,oy=wavfile.read(E+'0_Y.wav');oy=oy/32768.;_,om=wavfile.read(E+'Mars.wav');om=om/32768.
N=len(o);CYC=40;f0=29.3/6                                              # çevrim hızı (Hz): altı ateşleme bir çevrim
L0=CYC/f0*48000;F=int(.35*48000);best=(-1,)
for a in range(20*48000,56*48000,12000):                                # en iyi kapanan parça: uçlar birbirine en çok benzeyen
    s=x[a:a+F];w=x[int(a+L0*.985):int(a+L0*1.015)+F];c=np.correlate(w,s,'valid');e=np.sqrt(np.convolve(w*w,np.ones(F),'valid')*(s*s).sum());r=c/e;k=r.argmax()
    if r[k]>best[0]: best=(r[k],a,int(L0*.985)+k)
r,a,L=best;s=x[a:a+L+F].copy();t=np.linspace(0,1,F);d=s[:L].copy();d[:F]=s[:F]*np.sqrt(t)+s[L:L+F]*np.sqrt(1-t)
print('kapanma %.2f, bas %.1f s, boy %.2f s, devir %.0f'%(r,a/48000,L/48000,CYC*2*60/(L/48000)))
d=resample(d,N);rms=lambda v:np.sqrt((v*v).mean());yum=lambda v:np.tanh(v)
yaz=lambda n,v:wavfile.write(E+n+'.wav',48000,np.int16(np.clip(v,-1,1)*32767))
yaz('0_B',yum(d*rms(o)/rms(d)));b=sosfiltfilt(butter(1,900,'hp',fs=48000,output='sos'),d);y=d+b*.5;yaz('0_Y',yum(y*rms(oy)/rms(y)))
m=x[:int(3.2*48000)]*rms(o)/rms(x[48000*20:48000*30])*1.1;n=len(m);g=np.ones(n);i0,i1=int(1.7*48000),int(2.5*48000);g[i0:i1]=np.cos(np.linspace(0,np.pi/2,i1-i0));g[i1:]=0;g[:240]=np.linspace(0,1,240);yaz('Mars',yum(m*g))
print('N',N/48000,'mars once',len(om)/48000,'tepe',[round(float(abs(wavfile.read(E+k+'.wav')[1]).max()/32767),2) for k in('0_B','0_Y','Mars')])
