"""Siren sesi, sirenin çalışma prensibinden: dönen çark (rotor) gövdenin (stator) deliklerini açıp kapar; perde = delik sayısı x devir / 60.
Kalkış: motor torku ile çarkın ataleti ve hava yükü (devrin karesi) dengelenir; duruş: yalnız hava yükü ve yatak sürtünmesi.  python3 Tools/a9_siren_ses.py <çıktı klasörü>
SW_SR_Tam: 18 sn kalkış, 22 sn tam, 30 sn iniş. SW_SR_Dongu: tam sesin dikişsiz döngüsü (gövde yatayda dönmez: yön oyunda verilir). Sayılar varsayım: 9 delik, 3100 devir -> 465 Hz."""
import sys,os,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
O=sys.argv[1];os.makedirs(O,exist_ok=True);SR=48000;DELIK=9;TAM=3100.;r=np.random.default_rng(1969)
def bant(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def ses(dev):
    f=DELIK*dev/60*(1+.0016*np.cumsum(r.standard_normal(len(dev)))/np.sqrt(np.arange(1,len(dev)+1))/3);ph=np.cumsum(f)/SR;k=dev/TAM
    a=np.abs((ph%1)-.5)*2;acik=np.clip((a-.42)/.46,0,1)      # delik alanı: yamuk, ağız kenarları yuvarlak
    akis=np.diff(acik**1.5,prepend=0)*SR/np.maximum(f,20)      # hoparlörsüz kaynak: debinin değişimi
    x=np.zeros(len(dev))
    for d,g in((0,1.),(.5,.18)): x+=g*np.roll(akis,int(d*SR/500))
    x*=k**2.2;tur=1+.035*np.sin(2*np.pi*np.cumsum(dev/60)/SR);x*=tur      # her turda çok hafif salınım: çark tam dengede değildir
    ruz=bant(r.standard_normal(len(dev)),300,3800)*(.30+.70*acik)*.10*k**2.5;mot=np.sin(2*np.pi*np.cumsum(dev/60*2)/SR)*.02*k
    y=bant(x,220,5200)+ruz+mot;h=sosfilt(butter(1,[430,1500],'band',fs=SR,output='sos'),y);return np.tanh((y+.9*h)*1.1)
def devir(t_kalk,t_tam,t_in):
    dt=1/200;w=0.;D=[]
    for i in range(int((t_kalk+t_tam+t_in)*200)):
        t=i*dt;T=1. if t<t_kalk+t_tam else 0.;w+=dt*(T*.115*(1.45-.45*w)-(.115*w*w if T else .050*w*w)-.012*(w>0));w=max(w,0);D.append(w)
    D=np.array(D);D/=D.max();return np.interp(np.arange(int(len(D)/200*SR))/SR,np.arange(len(D))/200,D)*TAM
def yaz(ad,x,db=-14): x=x/np.sqrt((x[len(x)//3:len(x)//2]**2).mean())*10**(db/20);x*=min(1,.88/np.abs(x).max());wavfile.write(O+'/'+ad+'.wav',SR,np.int16(x*32767));print(ad,'%.1f sn'%(len(x)/SR))
d=devir(18,22,34);yaz('SW_SR_Tam',ses(d));n=SR*6;tur=DELIK*TAM/60;q=ses(np.full(n+SR,TAM));f=SR//2;w=np.linspace(0,1,f);y=q[:n].copy();y[:f]=y[:f]*np.sqrt(w)+q[n:n+f]*np.sqrt(1-w);yaz('SW_SR_Dongu',y)
print('devir sn 5,10,18,40,50,60:',[int(d[min(int(s*SR),len(d)-1)]) for s in(5,10,18,40,50,60)])
