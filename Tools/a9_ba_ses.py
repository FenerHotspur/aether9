# Bar: odanın sesi (iki buzdolabı motoru, havalandırma, uzak bardak) ve tezgâha konan bardak.   python3 Tools/a9_ba_ses.py
import os
h=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_lb_ses.py'),encoding='utf-8').read();exec(h[:h.index("L=32;t=z(L+2)")])
def cin(t,t0,f,g): u=np.maximum(t-t0,0);return g*(t>=t0)*sum(a*np.sin(2*np.pi*f*k*u)*np.exp(-u/d) for k,a,d in((1,1.,.11),(2.32,.55,.07),(4.1,.35,.035),(6.7,.2,.018)))
L=34;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[50,210])*.20+.030*np.sin(2*np.pi*50*t)*(1+.2*np.sin(2*np.pi*.31*t))+.016*np.sin(2*np.pi*100*t)+.007*np.sin(2*np.pi*151*t)+f_(r.standard_normal(n),'band',[700,1900])*.007
k=sum(cin(t,a,f,.05) for a,f in((6.1,2350),(6.32,2610),(17.4,1980),(27.8,2480)))
dongu('SW_BA_Oda',x+k*.4+yanki(k,.45,.7),L,-20)
t=z(.9);n=len(t);x=cin(t,.004,1480,.30)+cin(t,.034,1510,.10);u=np.maximum(t-.004,0);x+=(t>=.004)*(np.sin(2*np.pi*165*u)*np.exp(-u/.022)*.8+r.standard_normal(n)*np.exp(-u/.003)*.3);yaz('SW_BA_Bardak',x+yanki(x,.4,.25),-12)
# Evin alt katı: duvar saati, buzdolabı, arada bir gıcırdayan tahta.
L=30;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[60,260])*.10+.020*np.sin(2*np.pi*60*t)+.008*np.sin(2*np.pi*120*t)+f_(r.standard_normal(n),'band',[400,1100])*.004;k=np.zeros(n)
for i in range(L+2):
    for j,(f,g) in enumerate(((2150,.075),(1720,.055))): u=np.maximum(t-(i+.5*j+.02),0);k+=g*(u>0)*(np.sin(2*np.pi*f*u)*np.exp(-u/.006)+.6*np.sin(2*np.pi*410*u)*np.exp(-u/.012))
for a,f in((9.3,190),(22.7,150)): u=np.maximum(t-a,0);k+=.05*((u>0)&(u<.5))*np.sign(np.sin(2*np.pi*(f*u+60*u*u)))*np.sin(np.pi*np.clip(u/.5,0,1))*(.5+.5*r.standard_normal(n))
dongu('SW_EI_Oda',x+k+yanki(k,.35,.5),L,-24)
