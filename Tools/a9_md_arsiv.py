# Radyoda çalan gerçek arşiv kayıtları: yayin.txt'nin A satırları -> 08_Ses/Expedition/SW_MD_<istasyon>_<sıra>.wav.  python3 Tools/a9_md_arsiv.py
# Asıl dosyaları sahibi indirdi (Paketler_2612/medya/asil/arsiv, git dışında; kaynak ve lisans: ARSIV_KAYNAKLAR.txt). Söz değiştirilmez, yalnız kesilir ve alıcının bandından geçirilir.
# 04 (1963 haber filmi) kullanılmaz: Ulusal Arşiv kaydında telif kısıtı olabileceği yazıyor.
import os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');A=R+'/Kaynak_Varliklar/Paketler_2612/medya/asil/arsiv/';O=R+'/Kaynak_Varliklar/08_Ses/Expedition/';SR=48000
KES={'THE SOUND OF SPUTNIK 1':('05_Sputnik_1_Bip_Sesi_BigSoundBank_2568.mp3',0,10.5),'PRESIDENT KENNEDY, 22 OCTOBER 1962':('03_Kuba_Krizi_JFK_Konusmasi_JFKWHA-142-001.mp3',8.9,21.35),'APOLLO 8, 24 DECEMBER 1968':('02_Apollo_8_TV_Broadcast_4_Noel_Gecesi.mp4',1428.55,1440.9)}
id_=None;no=0;r=np.random.default_rng(1968)
for l in open(R+'/Content/Data/Media/yayin.txt',encoding='utf-8'):
    p=l.rstrip('\n').split('|')
    if l[0]=='#' or not l.strip(): continue
    if l[0]=='@': id_=p[0][1:];band=int(p[2]);no=0;continue
    if p[0]=='A':
        f,a,b=KES[p[5]];x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-to',str(b),'-i',A+f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
        x=sosfilt(butter(4,([100,4500],[300,3000],[180,6000])[band],'bandpass',fs=SR,output='sos'),x);n=int(.05*SR);w=np.ones(len(x));w[:n]=np.linspace(0,1,n);w[-n*3:]=np.linspace(1,0,n*3);x=x*w/np.abs(x).max()*10**(-5/20)
        x=np.concatenate([np.zeros(int(.12*SR)),x,np.zeros(int(.2*SR))]);sf.write(O+'SW_MD_%s_%d.wav'%(id_,no),x,SR,subtype='PCM_16');print('SW_MD_%s_%d'%(id_,no),p[5],'%.1f sn'%(len(x)/SR))
    no+=1
