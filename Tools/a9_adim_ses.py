# Adım sesleri: gerçek kayıt (Kenney "Impact Sounds", CC0). Yüzey x (y yürüyüş, k koşu) x 5 -> 08_Ses/Expedition/SW_AD_<yuzey>_<y|k>_<1-5>.wav + deneme karışımı.   python3 Tools/a9_adim_ses.py [deneme.wav]
# Eskisi (SW_TN_Adim) tamamen sentezdi, 4 saniyelik tünel yankısı içindeydi ve koşarken saniyede altı kez basıyordu (sahibin uyarısı, 27 Aralık 2026).
import subprocess,sys,os,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from scipy.io import wavfile
B=os.path.dirname(os.path.abspath(__file__));S=B+'/../Kaynak_Varliklar/08_Ses/';K=S+'Kaynak_CC0/Kenney_Impact/';SR=48000
def ac(ad): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',K+ad+'.ogg','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype('f8')
f_=lambda x,t,f,n=2: sosfilt(butter(n,f,t,fs=SR,output='sos'),x)
def kes(x):                                                                          # vuruşun başı ve sessizliğe inen kuyruk
    e=np.convolve(np.abs(x),np.ones(240)/240,'same');i=max(int(np.argmax(e>e.max()*.06))-240,0);j=len(e)-int(np.argmax(e[::-1]>e.max()*.004));x=x[i:min(j,i+int(.42*SR))].copy();n=min(len(x)//3,1600);x[-n:]*=np.linspace(1,0,n)**2;x[:48]*=np.linspace(0,1,48);return x
def hiz(x,k): p=int(round(k*100));return resample_poly(x,100,p)                       # k>1 tiz ve kısa
def kat(*L):
    y=np.zeros(max(int(d*SR)+len(x) for d,x,_ in L))
    for d,x,g in L: i=int(d*SR);y[i:i+len(x)]+=x*g
    return y
rg=np.random.default_rng(1969);Y=dict(Asfalt=('concrete',.92),Tahta=('wood',.95),Cim=('grass',.92),Cakil=('snow',1.06),Hali=('carpet',.95));OUT={}
for ad,(kay,p) in Y.items():
    H=[kes(ac('footstep_%s_%03d'%(kay,i))) for i in range(5)];H=[h/np.sqrt((h**2).max()) for h in H]
    for i,h in enumerate(H):
        g=H[(i+2)%5];taban=lambda a,k,f:f_(hiz(a,k),'low',f)                           # aynı kaydın kalın hâli: gövdenin ağırlığı
        yur=kat((0,f_(hiz(h,p),'low',7200),.80),(0,taban(h,.62,240),.55),(.085,f_(hiz(g,p*1.12),'band',(300,6000)),.30))      # topuk, sonra parmak ucu
        kos=kat((0,f_(hiz(h,p*1.02),'low',8200),.85),(0,taban(h,.52,190),1.05),(.034,f_(hiz(g,p*1.20),'band',(400,7000)),.34))  # tek, ağır basış
        for t,x,db in(('y',yur,-9.),('k',kos,-6.)):
            x=f_(x,'high',45);x=np.tanh(x/np.abs(x).max()*1.15);x*=10**((db-13)/20)/np.sqrt((x[:int(.16*SR)]**2).mean());x*=min(1,.89/np.abs(x).max());OUT[ad,t,i]=x;wavfile.write(S+'Expedition/SW_AD_%s_%s_%d.wav'%(ad,t,i+1),SR,(x*32767).astype('i2'))
print(len(OUT),'ses, en uzun %.2f sn'%(max(map(len,OUT.values()))/SR))
if len(sys.argv)>1:                                                                  # oyundaki adım kuralıyla: aralık hızdan gelir
    y=np.zeros(SR*32);t=.4
    for yer,v,sure in(('Asfalt',1.5,5.),('Asfalt',4.6,6.),('Cim',1.5,4.),('Cim',4.6,4.),('Cakil',4.6,3.),('Tahta',1.5,3.5)):
        son=t+sure;ara=(.62+.21*v)/v;n=-1
        while t<son:
            i=rg.choice([k for k in range(5) if k!=n]);n=i;x=hiz(OUT[yer,'k' if v>2.6 else 'y',i],rg.uniform(.95,1.05))*rg.uniform(.82,1.);a=int(t*SR);y[a:a+len(x)]+=x[:len(y)-a];t+=ara*rg.uniform(.97,1.03)
        t+=.35
    wavfile.write(sys.argv[1],SR,(np.clip(y[:int(t*SR)],-1,1)*32767).astype('i2'))
