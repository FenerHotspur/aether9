"""MAY ve ağır çekicinin motoru GERÇEK KAMYON KAYDINDAN (sahip, 28 Aralık 2026 02:52: 487161, CC0; Kayit_CC0/KAYNAK.md).
Kaydın kalkış bölümü sabit devire düzeltilir (dişli iniltisinin eğrisi spektrumdan okundu), her katmana kendi devrine en yakın parça verilir.
Kaydın 100-240 Hz arası eskiden kesilmiş; o bölge ve göğüs sesi OGA motor kaydından dolar. a9_motor_kayit.py'den SONRA çalışır. python3 Tools/a9_kamyon_kayit.py"""
import os,sys,runpy,io,contextlib,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()): G=runpy.run_path(H+'/a9_motor_kayit.py')
SR,CK,FL,TIR,MAYE,motor,suz,dB,dongu_kat,yaz,suru=(G[k] for k in('SR','CK','FL','TIR','MAYE','motor','suz','dB','dongu_kat','yaz','suru'))
K=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',H+'/../Kaynak_Varliklar/08_Ses/Kayit_CC0/Freesound/487161_eski_buyuk_kamyon.flac','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
# dişli iniltisi (sn, Hz) -> motor devri; rölanti 520 d/dk kabul (vuruş belirsiz, kulakla)
IN=[(68.4,205),(71,235),(74,300),(77,315),(80,330),(81.5,360),(83,420),(84.2,455)];DV=lambda s:np.interp(s,[p[0] for p in IN],[p[1] for p in IN])*3.9      # 800..1775 d/dk
def parca(a,b,d):      # a..b saniyesini sabit d devrine düzeltir
    n=int((b-a)*SR);k=d/DV(a+np.arange(n)/SR);say=np.cumsum(1/k);m=int(say[-1]);return np.interp(np.arange(m),say,K[int(a*SR):int(a*SR)+n])
def dis(x,P): return suz(x,lambda q:dB(q,P))
EG=[(20,8),(60,9),(110,8),(240,3),(400,0),(700,-2),(1200,-5),(2500,-8),(5000,-13),(9000,-26),(20000,-50)]      # eski bandın incesi alınır, altı verilir
def katman(x,n,d,y,egri,alt,hizi):
    x=dis(dongu_kat(x,n),EG);e=np.sqrt(np.convolve(np.r_[x[-9600:],x,x[:9600]]**2,np.ones(19200)/19200,'same')[9600:-9600]);x=x/np.maximum(e,1e-9)**.8;x/=x.std()
    z=motor(d*hizi/20.,egri,y,n/SR);z=z[:n] if len(z)>=n else np.resize(z,n);z=suz(z,lambda q:1/(1+(q/260.)**4));z/=z.std();o=x+alt*z;return o/o.std()
def doy(x,y): return np.tanh(x*(.5+.6*y))
for ad,D,c in(('MAY',(550,1050,1650,2300),.92),('CK',(560,1000,1500,2050),1.08)):
    P=(K[int(33*SR):int(41.5*SR)],(70.2,76.8),(76.5,82.2),(80.2,84.2))
    for i,d in enumerate(D):
        n=int((6.4,5.2,4.4,3.0)[i]*SR)
        if i==0: x=P[0];x=np.interp(np.arange(0,len(x)-1,c),np.arange(len(x)),x)
        else: x=parca(*P[i],min(d*c,DV(P[i][1])*1.12))
        if len(x)<n+4800: n=len(x)-4900
        if ad=='MAY':
            for b,y in(('B',.15),('Y',.35+.2*i)): yaz(FL+'SW_FL_M6_%d_%s'%(i,b),doy(katman(x,n,d,y,MAYE,.95 if b=='Y' else .8,.94),y),(-19.5,-18,-17,-16.5)[i]-(3 if b=='B' else 0))
        else: yaz(CK+'Motor_%d'%i,doy(katman(x,n,d,.2+.23*i,TIR,.7,1.),.2+.23*i),(-19,-17.5,-16.8,-16.3)[i])
# marş: kaydın kendi marşı (0.40-1.25 sn çevirme, sonra tutuşma), çevirme eski ağır motora yakışır uzunlukta
def mars(yol,c,tur,egri):
    a=K[int(.41*SR):int(1.02*SR)];t=K[int(.90*SR):int(5.2*SR)];w=int(.05*SR);o=a.copy()
    for _ in range(tur): b=a.copy();g=np.sqrt(np.linspace(0,1,w));o[-w:]=o[-w:]*g[::-1]+b[:w]*g;o=np.r_[o,b[w:]]
    g=np.sqrt(np.linspace(0,1,w));o[-w:]=o[-w:]*g[::-1]+t[:w]*g;L0=len(o);o=np.r_[o,t[w:]];o=np.interp(np.arange(0,len(o)-1,c),np.arange(len(o)),o);k=int((L0+.35*SR)/c);x=dis(o,[(p,g*.8) for p,g in EG]);x/=x[:k].std()
    hz=np.interp(np.arange(len(x)),[0,k,k+int(.5*SR),k+int(1.6*SR)],[7,14,40,26]);z=suru(hz,egri);z=suz(z,lambda q:1/(1+(q/260.)**4));z/=z.std();x=x*np.interp(np.arange(len(x)),[0,k,k+SR],[1,1,1.7])+z*np.interp(np.arange(len(x)),[0,k-1000,k+3000,len(x)],[.25,.35,.95,.7]);e=int(.6*SR);x[-e:]*=np.cos(np.linspace(0,np.pi/2,e));yaz(yol,x,-18)
mars(FL+'SW_FL_M6_Mars',.90,2,MAYE);mars(CK+'Mars',1.06,1,TIR)
for yol,egri,c,L in((FL+'SW_FL_M6_Dur',MAYE,.92,2.4),(CK+'Dur',TIR,1.08,2.0)):      # stop: rölanti yavaşlayıp susar
    n=int(L*SR);h=c*np.maximum(1-np.arange(n)/SR/(L*.75),.08);x=np.interp(45*SR+np.cumsum(h),np.arange(len(K)),K);x=dis(x,EG);x/=x[:SR//3].std();z=suru(np.maximum(27*h,2.),egri);z=suz(z,lambda q:1/(1+(q/260.)**4));z/=z[:SR//3].std();x=(x+.8*z)*np.clip(1.08-np.arange(n)/SR/(L*.75),0,1)**.7;yaz(yol,x[:int(L*.84*SR)],-23.5)
