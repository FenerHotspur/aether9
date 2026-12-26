# Laboratuvarın sesi: çeker ocağın vantilatörü, buzdolabı uğultusu, damlayan musluk -> SW_LA_Oda.wav; Thomas'ın terazi sözü (Pocket TTS ses a) -> SW_LA_Tom_0.wav   python3 Tools/a9_la_ses.py
import os
B=os.path.dirname(os.path.abspath(__file__));_s=open(os.path.join(B,'a9_el_ses.py'),encoding='utf-8').read();exec(_s[:_s.index("L=20;t=z(L+2)")]);r=np.random.default_rng(21)
L=24;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[70,360])*.34+f_(r.standard_normal(n),'band',[500,2400])*.030
for h,g in((60,.030),(120,.034),(29.2,.040),(87.6,.016)): x+=g*np.sin(2*np.pi*h*t+h)*(1+.10*np.sin(2*np.pi*.13*t+h))
u=1.3
while u<L:                                                                   # damla: kısa, tiz, sonra küçük bir çan
    i=int(u*SR);m=min(int(.16*SR),n-i);w=np.arange(m)/SR;f0=r.uniform(900,1300);x[i:i+m]+=.16*np.sin(2*np.pi*(f0*w+2600*w*w))*np.exp(-w/.020)+.05*np.sin(2*np.pi*f0*2.3*w)*np.exp(-w/.045);u+=r.uniform(2.6,3.4)
m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_LA_Oda',y,-18)
S=("Eighteen point four grams.|That's a very small beach.","All that wood.|One cup.")
_e=_s[_s.index("exec(open(os.path.join(B,'a9_tom_ses.py')"):_s.index('# ---- interkom')];exec(_e.replace("SW_EL_Tom_%d","SW_LA_Tom_%d"))
