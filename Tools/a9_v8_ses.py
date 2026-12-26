"""Pickup engine: 1960s small V8 with a two-plane crank, single exhaust. python3 Tools/a9_v8_ses.py [outdir]
Why a new one: the first engine set was shaped to a fixed curve and lost its pulses. Here every cylinder firing is an event: a sharp blow-down pulse and gas noise that follows the flow.
Both go through a measured exhaust impulse response from engine-sim (Ange Yaghi, MIT licence, Kaynak_Varliklar/08_Ses/Kaynak/engine-sim), each bank through its own pipe length, then through the cab.
Loops hold the same number of engine cycles (as in a9_motor_ses.py): SW_DV_M3_<station>_<Y load | B coast>, plus SW_DV_M3_Mars and SW_DV_M3_Dur."""
import sys,os,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/08_Ses/';OUT=sys.argv[1] if len(sys.argv)>1 else H+'Expedition';SR=48000;CYC=40;RPM=(620,1250,2100,3200)
r=np.random.default_rng(1965)
def ir(ad,sn=.55):
    s,x=wavfile.read(H+'Kaynak/engine-sim/'+ad+'.wav');x=x.astype(float);x=x if x.ndim==1 else x.mean(1);x=resample_poly(x,SR//100,s//100);k=np.argmax(np.abs(x));x=x[max(k-60,0):int(k+sn*SR)];x*=np.exp(-np.arange(len(x))/(SR*.11));return x/np.sqrt((x**2).sum())
IR=(ir('smooth_39'),ir('smooth_35'))
# firing order 1-8-4-3-6-5-7-2: left bank 1 3 5 7, right bank 8 4 6 2; the uneven spacing on each bank is the V8 beat
BANK=(0,1,1,0,1,0,0,1);BOY=(.0021,.0034)                                      # s, pipe length from each bank to the joint
def dal(dev,n0,yuk,Fs=SR):
    """event sums for an rpm curve dev(t) of n0 samples -> dictionary of source signals"""
    ph=np.cumsum(dev/60./Fs/2);S={k:np.zeros(n0) for k in('e0','e1','n0','n1','em','vu')};c0=int(np.ceil(ph[0]*8));c1=int(ph[-1]*8);ka=r.normal(1,.035 if yuk>.5 else .10,8);t=np.arange(n0)
    for k in range(c0,c1+1):
        i=np.searchsorted(ph,k/8.);
        if i>=n0: break
        rp=dev[i];cyl=k%8;b=BANK[cyl];T=60./rp;w=ka[cyl]*max(r.normal(1,.045 if yuk>.5 else .16),.15);w*=(.34+.66*yuk)*(rp/1500.)**.35
        i0=int(i+BOY[b]*Fs+r.normal(0,1.2));L=int(T*.62*Fs);u=np.arange(L)/Fs;ya=.00045+.05*T*.02;p=(1-np.exp(-u/ya))*np.exp(-u/(T*.030))+.30*np.sin(np.pi*np.clip(u/(T*.55),0,1))**2*np.exp(-u/(T*.35));p*=w;ix=(i0+np.arange(L));
        yield_=(ix,p);S['e%d'%b]+=np.bincount(ix%n0,p,n0);g=np.clip(p,0,None)**1.25;S['n%d'%b]+=np.bincount(ix%n0,g,n0)
        # combustion knock in the block and the two valves closing
        Lb=int(.012*Fs);u=np.arange(Lb)/Fs;kn=np.exp(-u/.0022)*(np.sin(2*np.pi*(410+37*cyl)*u)+.6*np.sin(2*np.pi*(1130+61*cyl)*u))*w;S['vu']+=np.bincount((i+np.arange(Lb))%n0,kn,n0)
        for d,f in((.33,2700+90*cyl),(.58,3350-70*cyl)):
            j=int(i+d*2*T*Fs+r.normal(0,2));kl=np.exp(-u/.0011)*np.sin(2*np.pi*f*u)*r.uniform(.6,1.2);S['em']+=np.bincount((j+np.arange(Lb))%n0,kl,n0)
    return S,ph
def suz(x,al=0,ust=0,n=2):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);G=np.ones(len(f))
    if al: G*=1/np.sqrt(1+(al/np.maximum(f,.5))**(2*n))
    if ust: G*=1/np.sqrt(1+(f/ust)**(2*n))
    return np.fft.irfft(X*G,len(x))
def kat(x,h):                                                                  # circular convolution: the loop closes on itself
    n=len(x);hh=np.zeros(n);hh[:min(len(h),n)]=h[:n];return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(hh),n)
def std(x): return x/(x.std()+1e-12)
KAB=np.zeros(int(.06*SR));KAB[0]=1.
for tt,g in((.0031,.42),(.0047,-.30),(.0068,.33),(.0092,.21),(.0135,-.17),(.0190,.12),(.0270,.08)): KAB[int(tt*SR)]+=g      # cab: steel roof, glass, back panel
def karistir(S,dev,yuk,n0):
    egz=0.
    for b in(0,1):
        a=S['e%d'%b];da=np.gradient(a);gz=S['n%d'%b]/max(S['n%d'%b].max(),1e-9);gu=r.standard_normal(n0);gu=suz(gu,180,5200,1)*gz**.8
        egz=egz+kat(std(a-a.mean())*.55+std(da)*.60+std(gu)*(.20+.22*yuk),IR[b])
    egz=std(egz);fan=suz(r.standard_normal(n0),120,1500,1)*(1+.35*np.sin(2*np.pi*np.cumsum(dev/60./SR)*4));em=suz(r.standard_normal(n0),260,2600,1)*np.clip(.35+S['n0']/max(S['n0'].max(),1e-9)+S['n1']/max(S['n1'].max(),1e-9),0,None)
    hiz=float(np.mean(dev))/3200.
    # through the floor and firewall: full bass, softened top; a cracked window lets a share of the exhaust in unfiltered
    ic=suz(egz,34,620,1)*1.00+suz(egz,250,6500,1)*.30+std(S['vu'])*.13+suz(std(S['em']),0,7000)*.050+std(fan)*(.05+.13*hiz)+std(em)*(.04+.20*yuk*hiz)
    ic=kat(ic,KAB);ug=np.sin(2*np.pi*np.cumsum(dev/60./SR)*2+.4)*.10*(1-hiz)+np.sin(2*np.pi*np.cumsum(dev/60./SR)*4+1.1)*.16;return suz(ic,30,9000,2)/ic.std()+ug
def yaz(n,x): wavfile.write('%s/%s.wav'%(OUT,n),SR,np.int16(np.clip(np.tanh(x*.95)/.95,-1,1)*32767))
SEV=(-23.5,-21.,-19.,-17.5);D={}
for i,rp in enumerate(RPM):
    for tag,y in(('Y',.95),('B',.10)):
        n=int(round(CYC*2*60./rp*SR));dl=1+.010*(1.5-i*.4)*np.sin(2*np.pi*np.arange(n)/n*3+.7)+.006*np.sin(2*np.pi*np.arange(n)/n*7)*(i==0);dl/=np.mean(dl);dev=rp*dl;S,_=dal(dev,n,y);x=karistir(S,dev,y,n);D[i,tag]=x;yaz('SW_DV_M3_%d_%s'%(i,tag),x/x.std()*10**((SEV[i]-(3.0 if tag=='B' else 0))/20))
# start: 1.0 s of starter against compression, catches, flares to 1350, settles
n=int(2.6*SR);t=np.arange(n)/SR;dev=np.where(t<1.0,190+38*np.sin(2*np.pi*190/60*4*t),0);u=np.clip(t-1.0,0,None);dev=np.where(t>=1.0,620+730*np.minimum(u/.22,1)*np.exp(-np.clip(u-.22,0,None)/.38)-(430*np.exp(-u/.10)),dev);S,ph=dal(dev,n,.55);x=karistir(S,dev,.45,n);x/=x[int(1.3*SR):].std();x[:int(1.0*SR)]*=.10
ms=np.cumsum(dev/60./SR);krk=(np.sign(np.sin(2*np.pi*ms*62))*.35+np.sin(2*np.pi*ms*124)*.45+.5*np.sin(2*np.pi*ms*9))*(1-.35*np.cos(2*np.pi*ms*4));krk=suz(krk,140,3800,1)+suz(r.standard_normal(n),300,3000,1)*.12;x+=krk*np.where(t<1.02,1,np.exp(-(t-1.02)/.05))*.95
tk=np.exp(-t/.010)*np.sin(2*np.pi*240*t)*2.2;x+=tk;k=int(.6*SR);x=x[:int(2.3*SR)];x[-k:]*=np.cos(np.linspace(0,np.pi/2,k));yaz('SW_DV_M3_Mars',x*10**(SEV[0]/20))
n=int(1.9*SR);t=np.arange(n)/SR;dev=np.maximum(620*(1-t/1.05),12);S,_=dal(dev,n,.12);x=karistir(S,dev,.1,n);x/=x[:int(.3*SR)].std();x*=np.clip(1.15-t/1.05,0,1)**.7;x+=np.exp(-((t-1.02)/.035)**2)*np.sin(2*np.pi*46*t)*1.4+np.exp(-((t-1.12)/.04)**2)*np.sin(2*np.pi*31*t)*.7;x*=np.clip((1.9-t)/.2,0,1);yaz('SW_DV_M3_Dur',x*10**((SEV[0]-3)/20))
if len(sys.argv)>1:                                                            # a drive to listen to: idle, pull away, shift, cruise, lift off
    T=[(0,650,.1),(2.2,650,.1),(2.5,1500,.95),(5.2,3100,1),(5.45,3000,.05),(5.9,1750,.05),(6.1,1800,.95),(9.4,2900,1),(9.7,2700,.05),(10.2,1700,.1),(10.4,1750,.9),(13.5,2300,.7),(16,2300,.35),(16.3,2280,0.),(20.5,900,0.),(21.5,640,.08),(24,620,.08)];n=int(24*SR);t=np.arange(n)/SR;dv=np.interp(t,[a[0] for a in T],[a[1] for a in T]);yk=np.interp(t,[a[0] for a in T],[a[2] for a in T]);o=np.zeros(n)
    for i,rp in enumerate(RPM):
        a=np.interp(dv,RPM,np.arange(4));w=np.clip(1-np.abs(a-i),0,1);cy=np.cumsum(dv/60./SR/2)/CYC
        for tag,g in(('Y',yk),('B',1-yk)): x=D[i,tag];x=x/x.std()*10**((SEV[i]-(3. if tag=='B' else 0))/20);o+=np.interp((cy%1)*len(x),np.arange(len(x)),x)*w*g
    s,m=wavfile.read(OUT+'/SW_DV_M3_Mars.wav');m=m/32767.;o=np.concatenate([np.zeros(int(1.9*SR)),o*np.clip(t/.5,0,1)]);o[:len(m)]+=m;yo=suz(r.standard_normal(len(o)),40,700,1);sp=np.interp(np.arange(len(o))/SR-1.9,[2.2,5.2,9.4,13.5,16,21],[0,.35,.7,1,1,0]);o+=yo/yo.std()*sp**1.3*.045;wavfile.write(OUT+'/kamyonet.wav',SR,np.int16(np.clip(o*2.2,-1,1)*32767))
