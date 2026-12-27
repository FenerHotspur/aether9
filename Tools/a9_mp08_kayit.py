"""Kamyonet ve çekicinin elle tutulan sesleri GERÇEK KAYITTAN (sahibin verdiği iki CC0 paket, 28 Aralık 2026; Kayit_CC0/KAYNAK.md). Sentez olanların yerine geçer; a9_mp08_ses.py ve a9_ck_ses.py'den SONRA çalıştırılır.
Her ses dört katman: baş, gövde, alt, kuyruk; üç çekim ayrı kayıtlardan.   python3 Tools/a9_mp08_kayit.py"""
import os,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';SR=48000;KK=H+'08_Ses/Kayit_CC0/OGA/';MP=H+'Florida/Kamyonet/ses/SW_MP_';CK=H+'Florida/AgirKurtarma/ses/SW_CK_'
r=np.random.default_rng(3)
def K(ad,hiz=1.,al=None,ust=None):      # kayıt: hiz<1 kalın ve uzun (büyük parça)
    f=KK+ad+('.ogg' if os.path.exists(KK+ad+'.ogg') else '.flac');x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
    if hiz!=1: x=np.interp(np.arange(0,len(x)-1,hiz),np.arange(len(x)),x)
    e=np.convolve(np.abs(x),np.ones(240)/240,'same');b=np.nonzero(e>e.max()*.06)[0];x=x[max(0,b[0]-60):min(len(x),b[-1]+int(.06*SR))]
    if al: x=sosfilt(butter(2,al,'high',fs=SR,output='sos'),x)
    if ust: x=sosfilt(butter(2,ust,'low',fs=SR,output='sos'),x)
    k=min(1200,len(x)//3);x[-k:]*=np.linspace(1,0,k)**2;x[:48]*=np.linspace(0,1,48);return x/(np.abs(x).max()+1e-9)
def alt(f0,f1,L=.32,ta=.075): t=np.arange(int(L*SR))/SR;return np.sin(2*np.pi*np.cumsum(np.interp(t,[0,L],[f0,f1]))/SR)*np.exp(-t/ta)*(1-np.exp(-t/.004))
def kar(*P):      # (zaman, güç, ses)
    n=max(int(t*SR)+len(y) for t,_,y in P);x=np.zeros(n)
    for t,g,y in P: i=int(t*SR);x[i:i+len(y)]+=g*y
    return x
_h=r.standard_normal(int(.13*SR))*np.exp(-np.arange(int(.13*SR))/(SR*.028));_h=sosfilt(butter(2,3800,'low',fs=SR,output='sos'),_h);_h/=np.sqrt((_h**2).sum())
def yaz(yol,ad,cek,tepe=.8,oda=.16):
    for i,x in enumerate(cek):
        x=np.r_[x,np.zeros(int(.12*SR))];x=x+oda*fftconvolve(x,_h)[:len(x)];x=sosfilt(butter(2,32,'high',fs=SR,output='sos'),x);x=x/np.abs(x).max()*tepe;k=400;x[-k:]*=np.linspace(1,0,k);wavfile.write(yol+ad+('' if i==0 else '_%d'%(i+1))+'.wav',SR,np.int16(x*32767))
    print(ad,len(cek),[round(len(x)/SR,2) for x in cek])
# kapı: kol, dil, sac; kapanış: tok gövde, sacın titremesi, alçak vuruş
yaz(MP,'KapiAc',[kar((0,.8,K('door_open_01',.92)),(.10,.7,K('metal_open_01',.82,ust=5200)),(.16,.18,K('metal_sheet_03',.6,ust=2500))),kar((0,.7,K('lock_open_01',.9)[:9000]),(.12,.8,K('metal_open_01',.9,ust=5000))),kar((0,.8,K('metal_hit_01',.8)),(.09,.75,K('metal_close_01',.8,ust=4800)),(.18,.15,K('metal_sheet_06',.6,ust=2300)))],.62)
yaz(MP,'KapiKapa',[kar((0,.9,K('metal_slam_01',.9)),(.004,.55,K('wood_close_01',.85)),(.012,.30,K('metal_sheet_03',.72,ust=3500)),(.002,.55,alt(58,40)),(.055,.22,K('metal_hit_03',.9))),kar((0,.8,K('metal_slam_01',.82)),(.0,.6,K('wood_slam_04',.8)),(.014,.30,K('metal_sheet_06',.75,ust=3300)),(.002,.55,alt(54,38)),(.06,.22,K('metal_hit_01',.8))),kar((0,.85,K('metal_slam_01',.97)),(.003,.55,K('wood_slam_01',.75)),(.01,.28,K('metal_sheet_05',.7)),(.002,.55,alt(61,42)),(.05,.2,K('metal_hit_03',.8)))],.84)
yaz(MP,'KaputAc',[kar((0,.8,K('metal_hit_03',.75)),(.09,.5,K('metal_spring_01',.6,ust=4200)),(.22,.55,K('metal_sheet_06',.55,ust=2600)),(.74,.35,K('metal_hit_01',.7))),kar((0,.8,K('metal_close_01',.7,ust=4500)),(.16,.6,K('metal_sheet_03',.52,ust=2600)),(.80,.35,K('metal_hit_03',.7))),kar((0,.8,K('metal_hit_01',.65)),(.10,.45,K('metal_spring_02',.55,ust=4200)),(.24,.55,K('metal_sheet_02',.5,ust=2800)),(.72,.35,K('metal_hit_01',.75)))],.62)
yaz(MP,'KaputKapa',[kar((0,.9,K('misc_06',.8)),(.0,.7,K('metal_slam_01',.7)),(.008,.6,K('metal_sheet_03',.6,ust=4200)),(.002,.7,alt(50,34,.4,.10)),(.09,.25,K('metal_hit_03',.7))),kar((0,.8,K('misc_03',.85)),(.0,.8,K('metal_slam_01',.76)),(.008,.6,K('metal_sheet_01',.55)),(.002,.7,alt(47,33,.4,.10)),(.10,.25,K('metal_hit_01',.7))),kar((0,.8,K('misc_06',.72)),(.0,.8,K('metal_slam_01',.66)),(.01,.6,K('metal_sheet_06',.65)),(.002,.7,alt(52,36,.4,.10)))],.84)
yaz(MP,'KapakVur',[kar((0,.9,K('metal_slam_01',.78)),(.0,.7,K(a,b)),(.09,.3,K(c,.7)),(.002,.6,alt(54,38))) for a,b,c in(('metal_sheet_04',.6,'keys_03'),('metal_sheet_02',.6,'keys_02'),('metal_sheet_01',.58,'keys_03'))],.84)
yaz(MP,'TorpidoAc',[kar((0,.7,K('metal_hit_04',.9)),(.06,.7,K(a,b))) for a,b in(('wood_misc_08',.95),('wood_misc_03',1.),('wood_hit_03',.9))],.5);yaz(MP,'TorpidoKapa',[kar((0,.9,K(a,b)),(.02,.4,K('metal_hit_04',c))) for a,b,c in(('wood_close_02',1.1,.9),('wood_hit_08',1.,.85),('wood_close_01',1.15,.95))],.6)
yaz(MP,'Zincir',[kar((0,.8,K('keys_02',.50)),(.16,.7,K('keys_03',.46)),(.05,.25,K('metal_hit_03',.6))),kar((0,.8,K('keys_03',.52)),(.20,.7,K('keys_02',.44))),kar((0,.7,K('keys_01',.42)),(.14,.8,K('keys_03',.5)),(.3,.4,K('keys_02',.48)))],.6)
yaz(MP,'Vites',[K('gear01',1.),K('gear07',1.),K('gear11',1.),K('gear10',1.),K('gear06',1.)][:3],.72,.08);yaz(CK,'Vites',[kar((0,1.,K('gear05',.8)),(.05,.3,K('metal_hit_01',.55))),kar((0,1.,K('gear01',.78)),(.04,.3,K('metal_hit_03',.6))),kar((0,1.,K('gear12',.8)),(.06,.3,K('metal_hit_01',.6)))],.78,.10)
yaz(CK,'Yardimci',[kar((0,.9,K('gear10',.85)),(.03,.12,K('metal_spring_01',1.4,al=3000))),kar((0,.9,K('gear06',.85)),(.03,.12,K('metal_spring_02',1.4,al=3000))),K('gear09',.85)],.62,.08)
yaz(MP,'ElFrenCek',[K('handbrake',1.),K('handbrake',.94),K('handbrake',1.05)],.6,.08);yaz(MP,'ElFrenBirak',[kar((0,.7,K('metal_hit_04',.8)),(.04,.9,K(a,.95))) for a in('gear11','gear07','gear10')],.6,.08)
yaz(MP,'Koltuk',[kar((0,.8,K('wood_misc_06',.7,ust=1600)),(.05,.22,K(a,.5,ust=2600))) for a in('metal_spring_02','metal_spring_01','metal_spring_02')],.42);yaz(MP,'Gicir',[kar((0,.6,K(a,b)),(.10,.4,K('metal_hit_04',1.1))) for a,b in(('wood_misc_04',1.2),('wood_misc_08',1.25),('wood_misc_03',1.3))],.36)
yaz(CK,'Zangir',[kar(*[(max(0,r.normal(.03*k,.01)),.8**k*r.uniform(.4,1),K(['metal_hit_04','metal_hit_03','tools_05','tools_09','metal_hit_01'][(k+c)%5],r.uniform(.8,1.25),ust=6500)[:5200]) for k in range(4)],(0,.4,K('wood_hammer_01',.8,ust=1400))) for c in range(3)],.6,.10)
