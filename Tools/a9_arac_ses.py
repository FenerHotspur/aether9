"""Araçların motor dışındaki sesleri: kapı, vites, fren, el freni, hava, korna, zemin, lastik, şanzıman, gevşek parçalar.   python3 Tools/a9_arac_ses.py
Hepsi hesaplanır, hazır kayıt yoktur. Darbe = kısa bir temas gürültüsü, parçanın kendi titreşim kiplerinden geçer (sac ince ve uzun, gövde kalın ve kısa çınlar).
Araç: 0 minibüs (ince sac), 1 tanker (ağır kabin, havalı fren), 2 otobüs (havalı fren, sac gövde)."""
import os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,lfilter
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Kaynak_Varliklar','08_Ses','Expedition');SR=48000;r=np.random.default_rng(1964)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'bandpass',fs=SR,output='sos'),x)
lp=lambda x,a,o=2:sosfilt(butter(o,a,fs=SR,output='sos'),x)
Z=lambda s:np.zeros(int(s*SR))
def yaz(n,x,db,donen=False):
    x=x-x.mean()
    if not donen: k=int(.03*SR);x[-k:]*=np.linspace(1,0,k)
    x=np.tanh(x/np.abs(x).max()*1.15)/np.tanh(1.15)*10**(db/20);sf.write('%s/%s.wav'%(O,n),x,SR,subtype='PCM_16');print('%-18s %.2f sn  tepe %.1f  ort %.1f dB'%(n,len(x)/SR,20*np.log10(np.abs(x).max()),20*np.log10(x.std())))
def kip(e,F,T,A):                                                             # her kip: iki kutuplu rezonatör; T: 60 dB sönme süresi
    y=np.zeros(len(e))
    for f,t,a in zip(F,T,A): R_=10**(-3/(t*SR));w=2*np.pi*f/SR;y+=a*(1-R_)*lfilter([1.],[1,-2*R_*np.cos(w),R_*R_],e)*np.sin(w)*40
    return y
def temas(n,at,ms,sert,g=1.):                                                 # temas: kısaldıkça tizleşir
    e=np.zeros(n);k=max(int(ms*SR/1000),4);i=int(at*SR);w=np.hanning(k)*(1-sert+sert*r.standard_normal(k));m=min(k,n-i);e[i:i+m]=w[:m]*g;return e
def sac(n,e,boy=1.,uz=1.): F=np.sort(r.uniform(140,2600,26))/boy;return kip(e,F,uz*.32*(300/F)**.45,(200/F)**.55*r.uniform(.4,1.,26))
def govde(n,e,boy=1.): F=np.array([62,91,128,171,236,310])/boy;return kip(e,F,[.20,.17,.13,.11,.08,.06],[1,.9,.7,.5,.35,.25])
def mandal(n,at,g=1.): e=temas(n,at,1.2,.7,g)+temas(n,at+.021,.9,.8,g*.7);return kip(e,[1180,1930,2870,4210,5600],[.05,.04,.035,.025,.02],[.8,1,.8,.5,.3])
def cam(n,at,g=1.): e=sum(temas(n,at+.004+d,.8,.9,g*a) for d,a in((0,1),(.019,.6),(.034,.4),(.052,.22)));return kip(e,[2150,3330,4720,6900],[.06,.05,.04,.03],[1,.7,.5,.3])
# ---- kapı: mandal, menteşe, sac; kapanışta gövdenin havası sıkışır, cam oynar
for a,(boy,ag) in enumerate(((1.,1.),(1.35,1.5),(1.15,1.2))):
    n=int(1.05*SR);t=np.arange(n)/SR;me=np.exp(-((t-.42)/.20)**2)*np.sin(2*np.pi*(310+90*np.sin(2*np.pi*1.7*t))*t/boy)*(.5+.5*np.sign(np.sin(2*np.pi*(38+26*t)*t)))
    x=mandal(n,.03,1.1)+sac(n,temas(n,.05,5,.4,.5),boy)*.6+bp(me,240,2600)*.10+govde(n,temas(n,.72,14,.1,.35),boy)*.7+cam(n,.73,.10);yaz('SW_DV_KapiAc_%d'%a,x,-9)
    n=int(1.0*SR);t=np.arange(n)/SR;h=temas(n,.10,9*boy,.15,1.)
    x=govde(n,h,boy)*2.4*ag+sac(n,temas(n,.10,4,.5,.8),boy,.7)*.9+mandal(n,.112,.9)*.8+cam(n,.115,.35)+lp(r.standard_normal(n),160*1/boy)*np.exp(-np.maximum(t-.10,0)/.055)*(t>.10)*.9+bp(r.standard_normal(n),200,900)*np.exp(-((t-.085)/.02)**2)*.10;yaz('SW_DV_KapiKapa_%d'%a,x,-4)
# ---- vites: kol yuvadan çıkar, senkromeç halkası sürtünür, diş oturur, uzun kolun bağlantıları sallanır
for i in range(3):
    n=int(.62*SR);t=np.arange(n)/SR;u=.22+.03*i;tik=kip(temas(n,.03,2,.5,.8)+temas(n,u,3.2,.4,1.4),[165,240,420,760,1240,1980],[.10,.09,.07,.05,.04,.03],[1,1,.8,.6,.45,.3])
    sur=bp(r.standard_normal(n),900,3200)*np.exp(-((t-u+.05)/.022)**2)*(.6+.4*np.sin(2*np.pi*(520+120*i)*t))*.22
    x=tik+sur+sum(kip(temas(n,u+.05+.043*k,1.,.8,.25*.6**k),[1450,2300,3500],[.04,.03,.02],[1,.7,.4]) for k in range(4));yaz('SW_DV_Vites_%d'%(i+1),x,-10)
# ---- el freni: çekerken diş diş, bırakınca yay
n=int(.80*SR);x=sum(kip(temas(n,.05+.062*k-.0016*k*k,.9,.7,.6+.07*k),[1320+22*k,2210,3650,5200],[.035,.03,.025,.02],[1,.9,.6,.3])+govde(n,temas(n,.05+.062*k,4,.2,.12)) for k in range(8))+govde(n,temas(n,.55,16,.1,.5))*.8;yaz('SW_DV_ElFren_Cek',x,-9)
n=int(.55*SR);x=kip(temas(n,.03,1.2,.7,1.),[1250,2300,3900],[.04,.03,.02],[1,.8,.5])+govde(n,temas(n,.09,12,.2,1.))*1.2+sac(n,temas(n,.09,3,.5,.25),1.2)*.5;yaz('SW_DV_ElFren_Birak',x,-9)
# ---- havalı fren: valf açılır, basınç üstel düşer
n=int(1.15*SR);t=np.arange(n)/SR;q=np.exp(-np.maximum(t-.03,0)/.24)*np.clip((t-.02)/.012,0,1);x=bp(r.standard_normal(n),700,9000)*q+bp(r.standard_normal(n),2400,5200)*q**1.6*1.1+kip(temas(n,.02,2,.5,1.),[420,980,1900],[.06,.04,.03],[1,.8,.5])*.5;yaz('SW_DV_Hava',x,-8)
# ---- korna: titreşen diyafram (testere dalga) kısa bir boruda; tanker ve otobüs havalı ya da çift
def korna(F,s,tir,boru,kal):
    n=int(s*SR);t=np.arange(n)/SR;x=np.zeros(n)
    for f in F: ph=2*np.pi*np.cumsum(f*(1-.035*np.exp(-t/.030))*(1+.0016*np.sin(2*np.pi*5.1*t+f)))/SR;d=np.sin(ph);x+=np.tanh(tir*d+.35*tir*np.sin(2*ph+.6))
    x=lp(sum(bp(x,b/1.35,b*1.35)*g for b,g in boru)+x*.12,7000);z=np.clip(t/.018,0,1)*np.clip((s-.06-t)/.05,0,1);return x*z+bp(r.standard_normal(n),900,4000)*z*kal
yaz('SW_DV_Korna_0',korna((392,494),.72,4.,((900,.8),(2100,1.),(3100,.5)),.02),-6)
yaz('SW_DV_Korna_1',korna((233,294,349),1.15,2.6,((420,1.),(900,.9),(1700,.6)),.10),-4)
yaz('SW_DV_Korna_2',korna((311,370),.85,3.4,((700,1.),(1500,.9),(2600,.4)),.03),-5)
# ---- süspansiyon: yaprak yay, sac, arkadaki takım kutusu
for i in range(3):
    n=int(.75*SR);x=govde(n,temas(n,.02,18-3*i,.1,1.),1.1)*2.+sac(n,temas(n,.03,4,.5,.35),1.2,.8)*.8+sum(kip(temas(n,.06+.055*k+r.uniform(0,.02),1.,.8,.4*.62**k),[880,1720,2900,4300],[.07,.05,.04,.03],[.8,1,.6,.3]) for k in range(6))+cam(n,.05,.2);yaz('SW_DV_Yay_%d'%(i+1),x,-7)
n=int(1.4*SR);t=np.arange(n)/SR;e=temas(n,.02,8,.6,1.6)+sum(temas(n,.03+.012*k*(1+r.uniform(-.4,.4)),2.,.9,.8*.86**k) for k in range(26));yaz('SW_DV_Carpma',govde(n,temas(n,.02,16,.2,1.5),1.2)*2.6+sac(n,e,1.1,1.3)*1.5+sum(cam(n,.10+.05*k,.3*.7**k) for k in range(7)),-3)
# ---- dönen sesler: 8 sn, gürültü frekansta kurulur, bu yüzden dikişsizdir
N=8*SR;f=np.fft.rfftfreq(N,1/SR);t=np.arange(N)/SR;gur=lambda s:np.fft.irfft(np.fft.rfft(r.standard_normal(N))*s,N);tepe=lambda c,w:np.exp(-(np.log(np.maximum(f,1)/c)/w)**2);yavas=lambda a,k:1+a*np.fft.irfft(np.where((f>0)&(f<k),np.fft.rfft(r.standard_normal(N)),0),N)/np.fft.irfft(np.where((f>0)&(f<k),np.fft.rfft(np.random.default_rng(3).standard_normal(N)),0),N).std()
def taneler(say,F,T,ms,g):                                                    # tek tek taş çarpmaları; döngünün sonu başına sarar
    x=np.zeros(N)
    for _ in range(say): i=r.integers(0,N);k=int(T*5*SR);u=np.arange(k)/SR;fr=r.uniform(*F);y=np.sin(2*np.pi*fr*u+r.uniform(0,6))*np.exp(-u/T)*g*r.pareto(2.6);np.add.at(x,(i+np.arange(k))%N,y.clip(-3*g,3*g))
    return x
x=gur(tepe(850,.55)+.6*tepe(260,.6)+.25*tepe(2400,.5));yaz('SW_DV_Asfalt',x/x.std()*yavas(.10,3).clip(.6,1.5),-10,True)
x=gur(tepe(330,.7)+.35*tepe(1900,.6));x=x/x.std()*yavas(.30,6).clip(.3,2)+taneler(900,(700,3800),.004,1,1.3)+taneler(130,(120,320),.020,1,1.6);yaz('SW_DV_Toprak',x,-8,True)
x=gur(tepe(3600,.60)+.5*tepe(1300,.5)+.15*tepe(8000,.4));yaz('SW_DV_Islak',x/x.std()*yavas(.22,5).clip(.4,1.8)+taneler(260,(1800,5200),.003,1,.6),-10,True)
def ciglik(F,oyn,hiz,nef):                                                    # tutunup kayan yüzey: temel frekans gezinir, katları vardır
    s=yavas(oyn,hiz);ph=2*np.pi*np.cumsum(F*s)/SR;ph*=np.round(ph[-1]/(2*np.pi))*2*np.pi/ph[-1];return (np.sin(ph)+.55*np.sin(2*ph+.4)+.30*np.sin(3*ph+1)+.14*np.sin(5*ph))*yavas(.35,9).clip(.1,2)+nef
x=gur(tepe(900,.5));yaz('SW_DV_Lastik',ciglik(760,.035,7,x/x.std()*.35)+.6*ciglik(905,.04,8,0),-9,True)
x=gur(tepe(420,.6)+.5*tepe(2600,.4));yaz('SW_DV_Fren',.45*ciglik(1180,.012,4,0)+x/x.std()*.8*yavas(.35,14).clip(.1,2),-10,True)
k=np.round(np.array([1,2,3,4])*430*8)/8;x=sum(a*np.sin(2*np.pi*q*t+b) for q,a,b in zip(k,(1,.45,.28,.10),(0,1,2,3)))*(1+.16*np.sin(2*np.pi*19*t)+.07*np.sin(2*np.pi*38*t));y=gur(tepe(900,.7));yaz('SW_DV_Disli',x+y/y.std()*.22,-12,True)
x=taneler(170,(900,4600),.012,1,1.)+taneler(70,(300,800),.018,1,1.2)+taneler(60,(2400,6500),.008,1,.8);yaz('SW_DV_Tikirti',x,-9,True)
