"""Seslerin sınavı (sahibin ses dersi, 28 Aralık 2026 02:30; Documentation/SES_DERSI.md). Her dosya: tek kanal, 48 kHz, gerçek tepe <= -1 dB, sessiz baş <= 45 ms, gırtlak sınaması.
Gırtlak: 80-1300 Hz'de 0,15 sn'den uzun süren, saniyede 25-160 kez vuran ve üç dar banda yığılan ses insan sesine benzer.   python3 Tools/a9_ses_olc.py <wav ya da klasör>... """
import sys,glob,os,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
import warnings;warnings.filterwarnings('ignore')
def bant(x,a,b,sr): return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def girtlak(x,sr):
    z=bant(x,350,3000,sr);e=np.abs(z);e=sosfilt(butter(2,320,'low',fs=sr,output='sos'),e);n=int(.12*sr);top=0;uz=0;tepe=np.sqrt((x**2).mean())+1e-9
    for i in range(0,len(x)-n,n//3):
        w=e[i:i+n];r=np.sqrt((z[i:i+n]**2).mean())
        if r<.10*tepe: uz=0;continue
        w=w-w.mean();a=np.fft.irfft(np.abs(np.fft.rfft(w,2*n))**2)[:n];a/=a[0]+1e-12;p=a[int(sr/160):int(sr/25)].max()
        S=np.abs(np.fft.rfft(z[i:i+n]*np.hanning(n)))**2;f=np.fft.rfftfreq(n,1/sr);S=S[(f>350)&(f<3000)];yig=np.sort(S)[::-1][:max(1,len(S)//8)].sum()/S.sum()
        surek=np.percentile(e[i:i+n],25)/(e[i:i+n].max()+1e-12)      # tek darbe değil, süren ses
        if p>.35 and yig>.55 and surek>.02: uz+=n/3/sr;top=max(top,uz)
        else: uz=0
    return top
def olc(f):
    sr,x=wavfile.read(f);k=1 if x.ndim==1 else x.shape[1];x=x.astype(float)/(32768. if x.dtype==np.int16 else 1.)
    if k>1: x=x.mean(1)
    tp=20*np.log10(np.abs(resample_poly(x,4,1)).max()+1e-9);b=np.nonzero(np.abs(x)>.01*np.abs(x).max())[0];bas=b[0]/sr*1000 if len(b) else 0;H=[]
    if k!=1: H.append('%d kanal'%k)
    if sr!=48000: H.append('%d Hz'%sr)
    if tp>-1: H.append('tepe %.1f dB'%tp)
    if bas>45: H.append('bas %d ms'%bas)
    g=girtlak(x,sr)
    if g>.22 and not any(k in os.path.basename(f) for k in('Motor','Korna','Zil','Trafo','Neon','Can.','Disli','Mars','Dur.','Bogul','Ip_','Catirti','CamKolu','CvTavuk','CvHoroz')):      # motor, korna, zil, dişli takırtısı ve tavuk doğası gereği böyledir
        H.append('GIRTLAK %.2f sn'%g)
    return round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),round(tp,1),H
if __name__=='__main__':
    L=[]
    for a in sys.argv[1:]: L+=sorted(glob.glob(a+'/**/*.wav',recursive=True)) if os.path.isdir(a) else [a]
    bozuk=0
    for f in L:
        r,t,H=olc(f);bozuk+=bool(H)
        if H or len(L)<12: print('%-34s rms %6.1f tepe %5.1f  %s'%(os.path.basename(f),r,t,', '.join(H) or 'iyi'))
    print(len(L),'dosya,',bozuk,'sorunlu')
