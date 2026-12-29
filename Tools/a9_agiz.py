# SESTEN AĞIZ (29 Aralık 2026; sahip: "Eddie'yi fırsat buldukça geliştir"): sözün sesi -> saniyede 50 kare açıklık ve genişlik. Çıktı Content/Data/Florida/agizlar.txt: ad|AçGen onaltılık çiftleri.   python3 Tools/a9_agiz.py
# Açıklık: 250-3500 Hz gücünün karekökü, sözün kendi tepesine göre; m, b, p'de kapanır (güç düşer). Genişlik: ilk iki tınının bandı: 'i, e' yana çeker (1700-3200 Hz), 'o, u' toplar (300-800 Hz).
import glob,os,re,numpy as np
from scipy.io import wavfile
from scipy.signal import stft
from scipy.ndimage import gaussian_filter1d
K='Kaynak_Varliklar/Florida/AgirKurtarma/gorev/ses/SW_AK_Soz_';o=[]
for f in sorted(glob.glob(K+'Ed[A-Z]*.wav')):
    sr,x=wavfile.read(f);x=x.astype(float);x=x if x.ndim==1 else x.mean(1);fr,t,Z=stft(x,sr,nperseg=int(sr*.032),noverlap=int(sr*.032)-sr//50);g=np.abs(Z)**2;b=lambda a,c:g[(fr>=a)&(fr<c)].sum(0)
    e=np.sqrt(b(250,3500));e/=np.percentile(e,97);ac=np.clip((e-.06)/.80,0,1)**.75;ac=gaussian_filter1d(ac,.8);ge=np.log10((b(1700,3200)+1e-9)/(b(300,800)+1e-9));m=ac>.15;ge=np.clip((ge-np.median(ge[m]))/1.1,-1,1)*np.clip(ac*3,0,1);ge=gaussian_filter1d(ge,1.2)
    o.append(os.path.basename(f)[len('SW_AK_Soz_'):-4]+'|'+''.join('%02x%02x'%(int(a*255),int((c*.5+.5)*255)) for a,c in zip(ac,ge)));print(o[-1][:24],len(ac)/50.,'acik %.2f gen %.2f..%.2f'%(ac.mean(),ge.min(),ge.max()))
open('Content/Data/Florida/agizlar.txt','w').write('\n'.join(o)+'\n')
