# Arşivdeki makaralı teybin bantları -> 08_Ses/Expedition/SW_BT_<kimlik>.wav + Content/Data/Media/bant.txt.   python3 Tools/a9_md_bant.py
# Kennedy ve Apollo 8 gerçek kayıttır, yalnız kesildi; Sputnik'in kökeni doğrulanmadığı için canlandırma yazılır; Joan Hale bizim karakterimizdir (yapay ses, Kokoro). "Nine" boş banttır: yalnız hışırtı.
# bant.txt:  @kimlik|1 gerçek 0 canlandırma|kutudaki yazı     L|saniye|konuşan|söz     Z|göstergenin 20 Hz zarfı, örnek başına iki hane (0-99; 71 = 0 VU)
import os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');A=R+'/Kaynak_Varliklar/Paketler_2612/medya/asil/arsiv/';O=R+'/Kaynak_Varliklar/08_Ses/Expedition/';SR=48000;r=np.random.default_rng(1957)
def oku(f,a,b): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-to',str(b),'-i',A+f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
def joan():
    from kokoro_onnx import Kokoro
    K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;st=g('bf_emma')*.45+g('af_kore')*.55;o=[];T=[];t=0.
    for c,ara in JOAN:
        s,q=K.create(c,voice=st,speed=.93,lang='en-us');e=np.where(np.abs(s)>.008)[0];s=resample_poly(s[max(e[0]-200,0):e[-1]+1200].astype(float),SR//np.gcd(SR,q),q//np.gcd(SR,q));T.append(t);o+=[s/np.abs(s).max(),np.zeros(int(ara*SR))];t+=len(s)/SR+ara
    return np.concatenate(o),T
JOAN=(("Testing. This is Joan Hale, Records.",.7),("It is the sixteenth of July, twenty past six in the morning.",.9),("If you are listening to this, then either it went well, or you are looking for the stapler.",1.1),("It is in the second drawer.",1.0),("I have an empty box on the shelf. It says nine.",.8),("I would like to put something in it, please.",.6))
B=[('Sputnik',0,'SPUTNIK 1, OCTOBER 1957',lambda:(oku('05_Sputnik_1_Bip_Sesi_BigSoundBank_2568.mp3',0,10.5),[0.]),(('SPUTNIK 1','(A thin, steady beep.)'),)),
('Kennedy',1,'PRESIDENT KENNEDY, 22 OCTOBER 1962',lambda:(oku('03_Kuba_Krizi_JFK_Konusmasi_JFKWHA-142-001.mp3',8.6,JB),JT),(('PRESIDENT KENNEDY','Good evening, my fellow citizens. This government, as promised, has maintained the closest surveillance of the Soviet military buildup on the island of Cuba.'),('PRESIDENT KENNEDY','Within the past week, unmistakable evidence has established the fact that a series of offensive missile sites is now in preparation on that imprisoned island.'),('PRESIDENT KENNEDY','The purpose of these bases can be none other than to provide a nuclear strike capability against the Western Hemisphere.'))),
('Apollo8',1,'APOLLO 8, 24 DECEMBER 1968',lambda:(oku('02_Apollo_8_TV_Broadcast_4_Noel_Gecesi.mp4',1428.55,1440.9),[0.]),(('APOLLO 8','And from the crew of Apollo 8, we close with good night, good luck, a merry Christmas, and God bless all of you, all of you on the good Earth.'),)),
('Joan',0,'RECORDS, 16 JULY 1969',joan,tuple(('JOAN HALE',c) for c,_ in JOAN)),
('Nine',0,'NINE',lambda:(np.zeros(9*SR),[1.5]),(('NINE','(The tape is empty. It is ready.)'),))]
JB,JT=43.4,[0.,13.3,26.3]   # saniye: Kennedy kaydının sonu ve cümle başları
if __name__=='__main__':
    L=['# Makaralı teybin bantları; Tools/a9_md_bant.py yazar, elle değiştirilmez. Z: göstergenin zarfı, 20 Hz, iki hane (71 = 0 VU).']
    for ad,ger,baslik,ses,soz in B:
        x,T=ses();x=x-x.mean();x=sosfilt(butter(4,[70,7500],'bandpass',fs=SR,output='sos'),x);tp=np.abs(x).max()
        if tp>0: x=x/tp*.62
        n=int(.04*SR);w=np.ones(len(x));w[:n]=np.linspace(0,1,n);w[-n*4:]=np.linspace(1,0,n*4);x=np.concatenate([np.zeros(int(.5*SR)),x*w,np.zeros(int(.7*SR))]);T=[t+.5 for t in T]
        k=np.arange(len(x))/SR;x=x+sosfilt(butter(2,[900,9000],'bandpass',fs=SR,output='sos'),r.standard_normal(len(x)))*.0042*(1+.12*np.sin(2*np.pi*k*3.1))      # bant hışırtısı; makara bir turda hafifçe dalgalanır
        sf.write(O+'SW_BT_%s.wav'%ad,x,SR,subtype='PCM_16');h=SR//20;e=np.abs(x[:len(x)//h*h]).reshape(-1,h).mean(1);v=0.;Z=[]
        for a in e: v+=(a-v)*(1-np.exp(-.05/.065));db=20*np.log10(max(v,1e-5)/.125);Z.append(int(np.clip(71*10**(db/20),0,99)))                                          # VU: 300 ms'de yüzde 99
        L+=['@%s|%d|%s'%(ad,ger,baslik)]+['L|%.2f|%s|%s'%(t,a,b) for t,(a,b) in zip(T,soz)]+['Z|'+''.join('%02d'%z for z in Z)];print(ad,'%.1f sn'%(len(x)/SR),'en yuksek',max(Z),[round(t,2) for t in T])
    open(R+'/Content/Data/Media/bant.txt','w',encoding='utf-8').write('\n'.join(L)+'\n')
