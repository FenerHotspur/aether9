# Yük asansörünün sesi: kapı, kalkış, halat ve motor uğultusu, duruş (sentez).  python3 Tools/a9_bh_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(71)
def vur(t,t0,P,s,g=1.): u=np.maximum(t-t0,0);return g*(t>=t0)*(sum(a*np.sin(2*np.pi*f*u+f)*np.exp(-u/d) for f,d,a in P)+r.standard_normal(len(t))*np.exp(-u/s)*.7)
t=z(2.6);sur=np.clip((t-.1)/.2,0,1)*np.clip((2.0-t)/.2,0,1);teker=f_(r.standard_normal(len(t)),'band',[160,1500])*(1+.8*np.sin(2*np.pi*(11*t+2*t*t)))*sur*.20
yaz('SW_BH_Kapi',teker+vur(t,.06,((230,.05,.6),(610,.03,.4)),.01,.5)+vur(t,2.02,((74,.16,1.),(148,.10,.7),(331,.06,.5),(870,.03,.3)),.02,1.),-4)
t=z(14.);h=np.clip(t/1.3,0,1)**1.4*np.clip((12.7-t)/1.2,0,1)**1.2;f=24.6*(.35+.65*h);p=np.cumsum(f)/SR
x=(np.sin(2*np.pi*2*p)*.5+np.sin(2*np.pi*4*p+.4)*.32+np.sin(2*np.pi*17*p)*.10+np.sin(2*np.pi*34*p+1)*.05)*h+f_(r.standard_normal(len(t)),'band',[60,420])*.35*h+f_(r.standard_normal(len(t)),'band',[1400,5200])*.045*h*(1+.6*np.sin(2*np.pi*3.1*t))
for k in np.arange(1.9,12.4,1.62): x+=vur(t,k,((118,.05,.5),(260,.03,.35)),.008,.16)      # ray ekleri
x+=vur(t,.04,((52,.2,1.),(131,.10,.6),(420,.05,.3)),.012,.75)+vur(t,12.85,((46,.26,1.),(97,.16,.7),(290,.07,.35)),.02,.95);yaz('SW_BH_Asansor',np.tanh(x*.9)*np.clip((14-t)/.6,0,1),-5)
t=z(.5);yaz('SW_BH_Dugme',vur(t,.01,((1900,.008,.5),(620,.02,.6)),.002,.6)+vur(t,.09,((1500,.007,.3),(480,.015,.4)),.002,.4),-10)
t=z(1.9);yaz('SW_BH_Zil',sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d,a in((1174,.55,1.),(2350,.30,.35),(3140,.16,.25),(4690,.09,.12))),-9)
