# Elektrik atölyesi: odanın uğultusu (120 Hz trafo, vantilatör), probun çıkıp takılması, Thomas'ın dört sözü (Pocket TTS ses a; A9ExpeditionShop.cpp Lead ile aynı satırlar).   python3 Tools/a9_el_ses.py
import os,sys,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(9)
L=20;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[90,520])*.30+f_(r.standard_normal(n),'band',[1400,4200])*.010
for h,g in((120,.050),(240,.028),(360,.016),(480,.007),(720,.004)): x+=g*np.sin(2*np.pi*h*t+h)*(1+.10*np.sin(2*np.pi*.17*t+h))
x+=.018*np.sin(2*np.pi*47.6*t);m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_EL_Oda',y,-17)
t=z(.75);n=len(t)
def tik(t0,f,d,g): u=np.maximum(t-t0,0);return g*(t>=t0)*(np.sin(2*np.pi*f*u)*np.exp(-u/d)+r.standard_normal(n)*np.exp(-u/.0010)*.6)
x=tik(.05,1500,.010,.5)+tik(.07,3400,.006,.25)+f_(r.standard_normal(n),'band',[1800,5000])*((t>.08)&(t<.36))*.018+tik(.44,1150,.014,.8)+tik(.455,2600,.008,.4)+tik(.52,1900,.006,.3);yaz('SW_EL_Prob',x,-8)
S=("Twenty-eight volts.|Flat as Florida.","Four hundred cycles.|A mosquito with a pension.","That's the ship talking.|It never asks how you are.","That's me...|It looks busy.")
exec(open(os.path.join(B,'a9_tom_ses.py'),encoding='utf-8').read().split("if __name__")[0].replace("SR=24000","SRT=24000").replace("SR","SRT").replace("SRTT","SRT").replace("ASRT","ASR").replace("__file__","'%s/x'"%B));kur()
from math import gcd
for i,s in enumerate(S): q=cumle(s,'a');v=np.asarray(q[1],float);d=gcd(SR,24000);v=resample_poly(v,SR//d,24000//d);print(i,s,q[2:],flush=True);yaz('SW_EL_Tom_%d'%i,np.concatenate([np.zeros(int(.04*SR)),v/np.abs(v).max(),np.zeros(int(.15*SR))]),-5)
