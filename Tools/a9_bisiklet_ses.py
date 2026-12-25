"""Bicycle sounds, computed: tyre on asphalt, gravel, grass, wind at the ear, chain, freewheel, brake pads, knock, stone, bell.  python3 -I Tools/a9_bisiklet_ses.py"""
import numpy as np,os
from scipy.io import wavfile
from scipy.signal import lfilter
S=48000;r=np.random.default_rng(1969);D=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/08_Ses/Expedition/SW_BK_'
def yaz(n,x,rms=None,tepe=None):
    x=x-x.mean();x=x*(rms/x.std() if rms else tepe/np.abs(x).max());x=np.tanh(x);wavfile.write(D+n+'.wav',S,np.int16(x*32767));print(n,'%.2fs rms %.3f tepe %.2f'%(len(x)/S,x.std(),abs(x).max()))
def gur(n,f):                                                  # periodic shaped noise
    w=np.fft.rfftfreq(n,1/S);X=np.fft.rfft(r.standard_normal(n));return np.fft.irfft(X*f(np.maximum(w,1)),n)
bp=lambda w,c,q:1/np.sqrt(1+(q*(w/c-c/w))**2)
def cin(n,at,f,t,a):                                           # ringing hits that wrap round the loop
    y=np.zeros(n);k=int(.05*S);e=np.arange(k)/S
    for p,ff,tt,aa in zip(at,f,t,a): z=aa*np.sin(2*np.pi*ff*e)*np.exp(-e/tt);y[(int(p)+np.arange(k))%n]+=z
    return y
n=6*S;t=np.arange(n)/S
x=gur(n,lambda w:bp(w,210,.7)+.55*bp(w,900,.8)+.16*bp(w,3200,.7));x/=x.std();x*=1+.22*np.sin(2*np.pi*t*13/6)+.10*np.sin(2*np.pi*t*7/6);yaz('Asfalt',x,.085)
m=5200;y=cin(n,r.uniform(0,n,m),r.uniform(1100,6200,m),r.uniform(.0012,.006,m),r.pareto(2.4,m)+.15);b=gur(n,lambda w:bp(w,420,.6)+.5*bp(w,2600,.6));yaz('Cakil',y/y.std()*.75+b/b.std()*.6,.13)
g=gur(n,lambda w:bp(w,2300,.55)+.35*bp(w,300,.7)+.3*bp(w,6000,.7));k=np.convolve(np.abs(np.r_[r.standard_normal(n)]),np.ones(1800)/1800,'same');k=(k-k.mean())/k.std();yaz('Cimen',g/g.std()*(1+.22*np.clip(k,-2,3)),.10)
w=gur(n,lambda f:1/np.sqrt(1+(f/260)**2.6)/(1+(45/f)**3)+.05*bp(f,1700,.8));l=gur(n,lambda f:(f<2.2)*1.);yaz('Ruzgar',w/w.std()*(1+.30*l/l.std()).clip(.2),.12)
m=int(4*46*1.0);n2=4*S;at=np.arange(m)*n2/m+r.normal(0,60,m);y=cin(n2,at,r.uniform(2300,3900,m),r.uniform(.0015,.004,m),r.uniform(.5,1.,m));b=gur(n2,lambda w:bp(w,1500,.8));yaz('Zincir',y/y.std()*.8+b/b.std()*.45,.07)
m=64;n3=2*S;at=np.arange(m)*n3/m;y=cin(n3,at,2900+r.normal(0,60,m),np.full(m,.0022),r.uniform(.8,1.,m))+.5*cin(n3,at+70,5200+r.normal(0,90,m),np.full(m,.0011),np.ones(m));yaz('Tikirti',y,None,.55)
q=gur(2*S,lambda w:bp(w,620,.5)+.4*bp(w,2400,.5));h=np.sin(2*np.pi*t[:2*S]*1180+1.2*np.sin(2*np.pi*t[:2*S]*9));yaz('Fren',q/q.std()+.10*h,.09)
def tek(u,L): e=np.arange(int(u*S))/S;return e,L(e)
e=np.arange(int(.42*S))/S;z=1.0*np.sin(2*np.pi*(78*e-60*e*e))*np.exp(-e/.045)+.45*np.sin(2*np.pi*190*e)*np.exp(-e/.03)
for f,a,tt,d in((640,.20,.05,.0),(1370,.16,.035,.004),(2210,.13,.05,.021),(3300,.08,.04,.024),(2650,.09,.05,.052),(1810,.07,.05,.078)): u=np.maximum(e-d,0);z+=a*np.sin(2*np.pi*f*u)*np.exp(-u/tt)*(e>=d)       # rack, chain guard and bell answer
z+=.5*r.standard_normal(len(e))*np.exp(-e/.006);z*=np.minimum((e[-1]-e)/.05,1);yaz('Vur',z,None,.95)
e=np.arange(int(.12*S))/S;z=np.sin(2*np.pi*310*e)*np.exp(-e/.010)+.6*np.sin(2*np.pi*1750*e)*np.exp(-e/.005)+.4*r.standard_normal(len(e))*np.exp(-e/.003);yaz('Tas',z,None,.8)
e=np.arange(int(1.9*S))/S;z=np.zeros(len(e))
for d,v in((0,1.),(.115,.75),(.23,.9)):
    u=np.maximum(e-d,0)
    for f,a,tt in((2230,1,.55),(2238,.7,.5),(4710,.45,.28),(7420,.22,.13),(9900,.1,.07)): z+=v*a*np.sin(2*np.pi*f*u)*np.exp(-u/tt)*(e>=d)
yaz('Zil',z*np.minimum((e[-1]-e)/.1,1),None,.7)
