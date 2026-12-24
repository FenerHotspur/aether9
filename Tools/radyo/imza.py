# Aether9 müzik imzaları ve uyarlanır katmanlar. Notalar burada elle yazılıdır; sesler CC0 VSCO-2-CE örnekleridir, tamamı özgündür.
# Ortak tema "Aether": D - A - E - F# (iki açık beşli yukarı, sonra eve dönmeyen bir üçlü). Her imza bu dört sesin başka bir hâlidir.
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from beste import *
from scipy.signal import lfilter
C['timp']=("Percussion/Timpani/Timpani*_Hit_v3_rr1_Sum.wav",None,.001,1.2,0)
CIK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Kaynak_Varliklar/08_Ses/Imza/')
def davul(e,t,guc=.8,hangi=2,kay=0.):                      # timpani: gerçek vuruş, istenen perdeye kaydırılır
    x=oku(K+'/Percussion/Timpani/Timpani%d_Hit_v3_rr%d_Sum.wav'%(hangi,1+int(t*7)%2));x=x/np.abs(x).max();r=2**(kay/12);p=np.arange(int(len(x)/r)-2)*r;i=p.astype(int);f=(p-i)[:,None];y=(x[i]*(1-f)+x[i+1]*f)*guc*.30;j=int(t*e.b*SR);y=y[:len(e.p.b)-j];e.p.b[j:j+len(y)]+=y.astype(np.float32)
def gurultu(e,t,sn,guc,a,b,zarf):                          # nefes, hava, kâğıt: süzülmüş gürültü
    r=np.random.default_rng(int(t*91+a));n=int(sn*SR);x=r.normal(0,1,(n,2));F=np.fft.rfft(x,axis=0);q=np.fft.rfftfreq(n,1/SR)[:,None];x=np.fft.irfft(F*np.exp(-(a/np.maximum(q,1))**4)*np.exp(-(q/b)**4),n,axis=0);x/=np.abs(x).max();x*=np.interp(np.linspace(0,1,n),*zarf)[:,None]*guc;j=int(t*e.b*SR);x=x[:len(e.p.b)-j];e.p.b[j:j+len(x)]+=x.astype(np.float32)
def lufs(x):                                                # ITU-R BS.1770: K ağırlığı, 400 ms pencere, -70 ve -10 kapıları
    def bq(f0,G,Q,tur):
        A=10**(G/40);w=2*np.pi*f0/SR;al=np.sin(w)/2/Q;c=np.cos(w)
        if tur=='raf': b=[A*((A+1)+(A-1)*c+2*A**.5*al),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-2*A**.5*al)];a=[(A+1)-(A-1)*c+2*A**.5*al,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-2*A**.5*al]
        else: b=[(1+c)/2,-(1+c),(1+c)/2];a=[1+al,-2*c,1-al]
        return np.array(b)/a[0],np.array(a)/a[0]
    for p in((1681.97,4.,.7072,'raf'),(38.135,0,.5003,'yuk')): b,a=bq(*p);x=lfilter(b,a,x,axis=0)
    n,h=int(.4*SR),int(.1*SR);z=np.array([(x[i:i+n]**2).mean(0).sum() for i in range(0,max(1,len(x)-n),h)]);L=-.691+10*np.log10(z+1e-12);g=z[L>-70];t=-.691+10*np.log10(g.mean()+1e-12)-10;g=z[(L>-70)&(L>t)];return -.691+10*np.log10(g.mean()+1e-12)
def yaz(e,ad,sn,hedef=-20.,oda=2.8,islak=.34,gir=.004,sol=1.8,don=False):
    s=e.p;rng=np.random.default_rng(7);n=int(oda*SR);t=np.arange(n)/SR;ir=rng.normal(size=(n,2))*np.exp(-6.9*t/oda)[:,None];ir[:int(.018*SR)]=0;F=np.fft.rfft(ir,axis=0);fr=np.fft.rfftfreq(n,1/SR);F*=(1/(1+(fr/3800)**2)*(fr/(fr+180)))[:,None];ir=np.fft.irfft(F,n,axis=0);ir/=np.sqrt((ir**2).sum(0))
    m_=int(sn*SR);b=s.b
    if don: b=np.concatenate([s.b[:m_],s.b[:m_]]) if 0 else s.b.copy();kuy=b[m_:].copy();b=b[:m_];b[:min(len(kuy),m_)]+=kuy[:m_]            # dikişsiz döngü: kuyruk başa katlanır
    L=m_ if don else 1<<int(np.ceil(np.log2(len(b)+n)))
    if don: ii=np.zeros((L,2));k=np.arange(n)%L;np.add.at(ii,k,ir);w=np.fft.irfft(np.fft.rfft(b,axis=0)*np.fft.rfft(ii,axis=0),L,axis=0)
    else: w=np.fft.irfft(np.fft.rfft(b,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:len(b)]
    x=b*(1-islak*.4)+w*islak;X=np.fft.rfft(x,axis=0);fr=np.fft.rfftfreq(len(x),1/SR);X*=(fr/(fr+28))[:,None];x=np.fft.irfft(X,len(x),axis=0)
    if not don: x=x[:m_];g=int(gir*SR);x[:g]*=np.linspace(0,1,g)[:,None];f=int(sol*SR);x[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]**1.5
    x*=10**((hedef-lufs(x))/20);tp=10**(-2.5/20)                                                                    # gerçek tepe: dört kat örneklemeyle, -2,5 dBTP
    def tepe(q): Q=np.fft.rfft(q,axis=0);return np.abs(np.fft.irfft(Q,4*len(q),axis=0)*4).max()
    p=tepe(x)
    if p>tp: x*=tp/p
    os.makedirs(CIK,exist_ok=True);r=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',CIK+ad+'.wav'],input=x.astype(np.float32).tobytes());R[ad]=[round(len(x)/SR,2),round(float(lufs(x)),1),round(float(20*np.log10(tepe(x))),1)];print(ad,*R[ad],flush=True)
R={}
def giris():                                                # oyuna giriş: karanlıkta tek kontrbas, temanın ilk iki sesi, cevap yok
    e=Eser(60,14);e.n('cb',m('D2'),0,8,.5);e.n('vc',m('D3'),1,7,.22);e.n('hn',m('D4'),2,2.2,.30,.1);e.n('hn',m('A4'),4,4,.34,.1);e.n('pno',m('E5'),6.6,4,.20,-.2);e.n('vln',m('E5'),6.5,3.4,.16,-.3,1.2);e.n('glk',m('F#6'),8.4,2,.05);yaz(e,'IMZ_Giris',12.5,-23,4,.45,.3,3.5)
def kabul():                                                # görev alındı: imza atılmış bir kâğıt, iki nota
    e=Eser(84,5);gurultu(e,0,.35,.05,1800,7000,([0,.2,1],[0,1,0]));e.n('pno',m('D3'),.4,2,.42);e.n('pno',m('A4'),.4,2,.30);e.n('vla',m('A4'),.5,2.4,.16,.1,.3);e.n('vla',m('E4'),.5,2.4,.14,.2,.3);yaz(e,'IMZ_Kabul',3.6,-22,2,.3,.004,1.6)
def basla():                                                # görev başlar: beklenti; tema yükselir ve açık kalır
    e=Eser(72,11);davul(e,0,.7,2);e.yay(0,"Dsus2:4 Gmaj7/D:4",.26,52,72,dol=yuksel(0,.4,4,.8,8,1.1));e.n('hn',m('D4'),1,1.6,.42,.1);e.n('hn',m('A4'),2.5,1.6,.48,.1);e.n('hn',m('E5')-12,4,4,.42,.1);e.n('vln',m('E5'),4,4.2,.34,-.3,.6);[e.n('hrp',m(k),4+i*.18,2,.26,-.2) for i,k in enumerate(('D4','A4','E5','A5'))];davul(e,4,.45,2);yaz(e,'IMZ_Basla',8.6,-19.5,3,.36,.004,2.2)
def tamam():                                                # görev bitti: tema evine varır (F#), sonra söner
    e=Eser(76,14);davul(e,0,.9,2);davul(e,.5,.4,2);davul(e,4,1.,2);e.yay(0,"D:2 A/C#:2 Gmaj9:2 Dadd9:6",.40,54,79,dol=yuksel(0,.7,4,1,7,1,12,.35));e.ezgi('hn',0,"D4:1 A4:1 | E5:2 | D5:1 E5:1 | F#5:6",.62,.12,-1 if 0 else 0) if 0 else e.ezgi('hn',0,"D4:1 A4:1 E4:2 D4:1 E4:1 F#4:6",.62,.12)
    e.ezgi('vln',2,"E5:2 D5:1 E5:1 F#5:6",.42,-.3);[e.n('hrp',m(k),6+i*.16,3,.32,-.2) for i,k in enumerate(('D3','A3','D4','F#4','A4','E5','F#5'))];e.n('glk',m('A6'),7.4,2,.06);yaz(e,'IMZ_Tamam',11.,-18.5,3,.36,.004,3.2)
def kayip():                                                # başarısız: suçlama yok; tema yarım kalır, tek çello
    e=Eser(54,11);davul(e,0,.45,1);e.n('vc',m('D3'),.4,1.6,.42,.1);e.n('vc',m('A3'),2,1.8,.38,.1);e.n('vc',m('G3'),3.9,4,.32,.1);e.n('cb',m('D2'),.4,7,.34);e.n('vla',m('Bb3'),4,3.8,.16,.2,.8);yaz(e,'IMZ_Kayip',8.8,-22.5,3.6,.42,.05,3)
def buluntu():                                              # yeni bir şey: soru gibi, yukarıda asılı
    e=Eser(66,8);[e.n('hrp',m(k),i*.33,3,.30,-.25+.1*i) for i,k in enumerate(('D4','A4','E5','G#5'))];e.n('fl',m('G#5'),1.4,2.6,.20,.15,.25);e.n('vln',m('E5'),.6,4,.12,-.3,1.);e.n('vln',m('B5'),1.6,3,.09,-.4,1.);e.n('glk',m('B6'),2.4,2,.05);yaz(e,'IMZ_Buluntu',6.2,-22,3.4,.42,.004,2.6)
def bilim():                                                # bilimsel atılım: parçalar üst üste oturur
    e=Eser(96,11);D=['D4','F#4','A4','E5','A4','F#4'];[e.n('pno',m(D[i%6]),i*.5,1.4,.26+.012*i,-.2) for i in range(16)];e.yay(4,"Gmaj7:4 Dadd9:5",.30,54,78,dol=yuksel(0,.4,4,1,9,.4));e.ezgi('ob',4,"B4:1.5 D5:.5 E5:2 F#5:5",.36,.1);[e.n('glk',m(k),8+i*.5,2,.055) for i,k in enumerate(('D6','A6','E7'))];yaz(e,'IMZ_Bilim',8.8,-20,2.8,.34,.004,2.4)
def teknik():                                               # teknoloji hazır: makine gibi düzenli, sonunda sıcak
    e=Eser(120,8);[davul(e,i,.28,3) for i in(0,1.5,3)];[e.n('vc',m(k),i*.5,.4,.40,.2,.02) for i,k in enumerate(('D3','D3','A3','D3','A3','E4'))];[e.n('pno',m(k),i*.5,.8,.24,-.2) for i,k in enumerate(('D4','D4','A4','D4','A4','E5'))];e.yay(4,"D:6",.34,54,74,dol=yuksel(0,1,6,.4));e.n('hn',m('F#4'),4,4.5,.36,.1);yaz(e,'IMZ_Teknoloji',6.,-20,2.4,.30,.004,2.)
def yer():                                                  # yeni yer: genişlik; yalnız uzun yaylılar
    e=Eser(60,11);e.n('cb',m('G1')+12,0,6.5,.34);e.yay(0,"Gmaj9:3 D/F#:4",.26,54,81,cb=False,dol=yuksel(0,.5,2.5,1.,7,.4));e.n('hn',m('D4'),1.6,1.4,.22,.3);e.n('hn',m('A4'),3,3.4,.26,.3);yaz(e,'IMZ_Yer',9.,-21.5,4.2,.46,.12,3.4)
def us():                                                   # üs büyür: ölçülü yürüyüş, el emeği
    e=Eser(88,11);[davul(e,i,.5 if i%4==0 else .26,2) for i in range(0,9,2)];e.ezgi('vc',0,"D3:1 A3:1 B3:1 A3:1 G3:1 A3:1 D3:4",.40,.25);e.yay(4,"G:2 A7sus:2 D:4",.34,54,76,dol=yuksel(0,.6,4,1,8,.4));e.ezgi('hn',4,"B3:1 D4:1 E4:2 F#4:4",.46,.1);yaz(e,'IMZ_Us',8.4,-20,2.8,.34,.004,2.4)
def mars():                                                 # Mars'a iniş: insanlığın adımı; tema en geniş hâliyle
    e=Eser(63,17);davul(e,0,.5,1);e.yay(0,"Dm7:3 Bbmaj7:3 F/A:2 A7sus:2 D:6",.42,52,81,dol=yuksel(0,.35,6,.8,10,1.1,16,.4));e.ezgi('hn',0,"D4:1.5 A4:1.5 | F4:3 | A4:2 | E4:2 | F#4:6",.56,.12);e.ezgi('vln',6,"C5:2 E5:2 F#5:6",.46,-.3);[davul(e,t,g,2) for t,g in((6,.4),(8,.6),(9,.7),(10,1.))];[e.n('hrp',m(k),10+i*.14,4,.30,-.2) for i,k in enumerate(('D3','A3','E4','F#4','A4','E5','F#5','A5'))];e.n('glk',m('F#6'),11.6,3,.06);yaz(e,'IMZ_Mars',14.6,-18.5,3.6,.40,.03,3.8)
def kenet():                                                # kenetlenme: iki ses birbirine yaklaşır, tek sese kapanır
    e=Eser(72,8);e.n('vc',m('D3'),0,1.4,.34,.3);e.n('vla',m('A3'),0,1.4,.30,-.3);e.n('vc',m('E3'),1.4,1.2,.36,.2);e.n('vla',m('G3'),1.4,1.2,.32,-.2);davul(e,2.6,.6,3);e.n('vc',m('F#3'),2.6,3.4,.38,.05);e.n('vla',m('F#4'),2.6,3.4,.32,-.05);e.n('vln',m('A4'),2.7,3.2,.24,-.2,.4);e.n('cb',m('D2'),2.6,3.4,.34);e.n('pno',m('D5'),2.6,3,.18);yaz(e,'IMZ_Kenetlenme',6.6,-20.5,2.8,.34,.03,2.2)
def cozuldu():                                              # tehlike geçti: tutulan nefes bırakılır
    e=Eser(60,9);e.n('vla',m('C#4'),0,1.8,.24,.1,.1);e.n('vc',m('G3'),0,1.8,.24,.2,.1);e.yay(1.8,"Dadd9:5",.26,54,74,dol=yuksel(0,1,5,.35));e.n('ob',m('A4'),2.4,1.4,.24,.1);e.n('ob',m('F#4'),3.8,2.6,.24,.1);gurultu(e,1.5,2.2,.022,300,1600,([0,.25,1],[0,1,0]));yaz(e,'IMZ_Cozuldu',7.4,-22,3.,.38,.05,2.6)
def anlati():                                               # hikâyenin büyük anı: tek piyano, uzak keman; tema geriye doğru
    e=Eser(52,13);e.n('pno',m('F#5'),0,2.4,.30,-.1);e.n('pno',m('E5'),1.2,2.4,.26,-.1);e.n('pno',m('A4'),2.4,2.4,.26,-.1);e.n('pno',m('D4'),3.6,4,.32,-.1);e.n('pno',m('B2'),3.6,4,.30,.1);e.n('solo',m('F#5'),3.8,4.4,.18,-.3,.8);e.n('vc',m('B2'),3.6,4.6,.20,.3,1.);yaz(e,'IMZ_Anlati',10.6,-22,4,.44,.004,3.6)
def hedef():                                                # küçük işaretler: hedef geldi, değişti, bitti, kontrol noktası. Çok kısa, sık duyulsa da yormaz.
    for ad,L,sn in(('IMZ_HedefYeni',(('pno','A4',0,.22),('pno','E5',.22,.20)),1.7),('IMZ_HedefDegisti',(('pno','E5',0,.18),('pno','A4',.2,.16)),1.5),('IMZ_HedefBitti',(('pno','D4',0,.24),('pno','A4',.16,.22),('glk','E6',.34,.06)),1.9),('IMZ_Kontrol',(('hrp','D4',0,.24),('hrp','A4',.09,.22),('hrp','E5',.18,.20)),2.)):
        e=Eser(60,3);[e.n(a,m(k),t,1.2,v,0,None,.0) for a,k,t,v in L];yaz(e,ad,sn,-25,1.6,.28,.003,.9)
def ekip():                                                 # mürettebat başarısı: sıcak, küçük; iki kişi konuşur gibi
    e=Eser(80,8);e.ezgi('ob',0,"D5:.75 E5:.25 F#5:2",.30,-.25);e.ezgi('vc',1.6,"A3:.75 B3:.25 D4:3",.34,.3);e.yay(2,"G:2 D:3",.18,54,72,cb=False);yaz(e,'IMZ_Ekip',5.6,-22,2.6,.34,.004,2.)
# ---- uyarlanır katmanlar: aynı uzunluk (48 vuruş, 60 bpm = 48 s), aynı ton; üst üste çalınca tek parça olur
def katman():
    e=Eser(60,48);A="Dsus2:8 Gmaj7/D:8 Dsus2:8 Em9:8 Gmaj7:8 A7sus:8".replace('Em9','Em7');e.yay(0,A,.26,50,69,tut=1.12);e.n('hn',m('A3'),20,5,.10,.4);yaz(e,'KAT_Sakin',48,-29,4.5,.5,don=True)                  # sakin zemin
    e=Eser(60,48);[e.n('pno',m(k),t,6,.20,p) for t,k,p in((3,'E5',-.3),(9.5,'A4',.2),(15,'F#5',-.1),(22,'D5',.3),(27.5,'B4',-.2),(33,'E5',.1),(39,'F#5',-.3),(44,'A4',.2))];[e.n('glk',m(k),t,3,.035,p) for t,k,p in((12,'B6',.4),(30,'E6',-.4))];yaz(e,'KAT_Merak',48,-31,5,.55,don=True)                                  # merak: seyrek piyano
    e=Eser(60,48);[e.n('cb',m('D2') if (i//16)%3<2 else m('Bb1')+12,i*1.,.55,.42 if i%4==0 else .24,.2,.02) for i in range(48)];[e.n('vc',m('D3')+(1 if i%16>=12 else 0),i*.5,.34,.18,.3,.015) for i in range(96)];[davul(e,t,.22,1) for t in range(0,48,8)];yaz(e,'KAT_Gerilim1',48,-27,1.8,.24,don=True)      # yaklaşan tehlike: nabız
    e=Eser(60,48);e.yay(0,"Dm:8 Bbmaj7/D:8 Gm6/D:8 Dm:8 Em7b5/D:8 A7sus/D:8".replace('Em7b5/D','Gm6/D').replace('A7sus/D','A7sus'),.30,53,72,cb=False,tut=1.1);[e.n('vln',m('D5')+k,t,7.6,.13,-.35,1.6) for t,k in((0,0),(8,1),(16,0),(24,3),(32,1),(40,-1))];yaz(e,'KAT_Gerilim2',48,-26,2.6,.34,don=True)              # tehlike: sıkışan yaylılar
if __name__=='__main__':
    import json
    F=[giris,kabul,basla,tamam,kayip,buluntu,bilim,teknik,yer,us,mars,kenet,cozuldu,anlati,hedef,ekip,katman];s=sys.argv[1:]
    [f() for f in F if not s or f.__name__ in s];json.dump(R,open(CIK+'olcum.json','w'),indent=0) if not s else None
