# SILO-4 UYANIYOR sesleri: vana gıcırtısı, havanın dolması, yükselteç cızırtısı, anons düğmesi; Thomas (Pocket TTS a) ve gece bekçisinin bandı (Kokoro karışımı). A9ExpeditionWake.cpp ile aynı satırlar.   python3 Tools/a9_sl_uyan_ses.py
import os
B=os.path.dirname(os.path.abspath(__file__));_s=open(os.path.join(B,'a9_el_ses.py'),encoding='utf-8').read()
_s=_s.replace('__file__',"'%s/x'"%B) if 0 else _s
exec(_s[:_s.index("L=20;t=z(L+2)")])
h=lambda s,o,f:sosfilt(butter(4,f,o,fs=SR,output='sos'),s)
# vana: paslı çeyrek tur; sürtünme takılıp kurtulur (stick-slip), gövde boruda çınlar
t=z(.85);n=len(t);f=np.cumsum(np.maximum(210+60*np.sin(2*np.pi*1.3*t)+18*r.standard_normal(n).cumsum()/200,90))/SR;tr=np.maximum(np.sin(2*np.pi*f),.0)**6;x=h(tr*(1+.5*r.standard_normal(n)),'bandpass',[380,3200])*np.sin(np.pi*np.clip(t/.8,0,1))**.7+h(r.standard_normal(n),'bandpass',[90,420])*.35*np.sin(np.pi*np.clip(t/.8,0,1));yaz('SW_SL_UyCark',x,-9)
# hava: boruda akan basınçlı hava, döngü
L=12;t=z(L+2);n=len(t);x=h(r.standard_normal(n),'bandpass',[700,5200])*(1+.12*np.sin(2*np.pi*.4*t))+h(r.standard_normal(n),'bandpass',[120,420])*.9+.05*np.sin(2*np.pi*58*t);m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_SL_UyHava',y,-16)
# havalandırmanın uyanışı: damperler açılır, kanat dizisi hızlanır
t=z(6);n=len(t);k=np.clip(t/4.5,0,1)**1.6;ph=2*np.pi*np.cumsum(18+60*k)/SR;x=(np.sin(ph)+.4*np.sin(2*ph+.6)+.2*np.sin(5*ph))*.25*k+h(r.standard_normal(n),'bandpass',[160,1400])*.8*k
for a,g in((.12,1.),(.34,.8),(.71,.9),(1.30,.6)): u=np.maximum(t-a,0);x+=(t>=a)*g*(np.sin(2*np.pi*74*u)*np.exp(-u/.16)+.6*np.sin(2*np.pi*231*u)*np.exp(-u/.07)+h(r.standard_normal(n),'bandpass',[300,2600])*np.exp(-u/.03)*.8)
x*=np.minimum(1,(6-t)/1.6);yaz('SW_SL_UyNefes',x,-9)
# yükselteç: 60 Hz dolgusu ve lamba cızırtısı, döngü
L=10;t=z(L+2);n=len(t);x=.10*np.sin(2*np.pi*60*t)+.13*np.sin(2*np.pi*120*t+.4)+.05*np.sin(2*np.pi*180*t)+h(r.standard_normal(n),'bandpass',[600,5200])*.035;c=np.zeros(n)
for a in r.uniform(0,L+2,46): i=int(a*SR);q_=min(900,n-i);c[i:i+q_]+=r.standard_normal(q_)*np.exp(-np.arange(q_)/r.uniform(20,180))*r.uniform(.05,.5)
x+=h(c,'bandpass',[500,6000]);m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_SL_UyHis',y,-20)
t=z(1.1);n=len(t);u=np.maximum(t-.04,0);x=(t>=.04)*(r.standard_normal(n)*np.exp(-u/.004)+.6*np.sin(2*np.pi*140*u)*np.exp(-u/.05))+h(r.standard_normal(n),'bandpass',[500,4000])*.05*(t>.05)*(t<.95)+.12*np.sin(2*np.pi*1180*t)*np.clip((t-.35)/.3,0,1)*np.clip((.95-t)/.15,0,1);yaz('SW_SL_UyBas',x,-8)
# acil duş: 75 litre/dakika, saca ve betona düşen su (döngü); üçgen kolun zinciri ve vananın vuruşu
L=9;t=z(L+2);n=len(t);x=h(r.standard_normal(n),'bandpass',[500,7800])*(1+.10*np.sin(2*np.pi*.7*t))+h(r.standard_normal(n),'bandpass',[140,520])*.8;c=np.zeros(n)
for a in r.uniform(0,L+1.9,900): i=int(a*SR);q_=min(int(.02*SR),n-i);u=np.arange(q_)/SR;c[i:i+q_]+=np.sin(2*np.pi*r.uniform(900,3800)*u)*np.exp(-u/.004)*r.uniform(.2,1.)
x+=c*.9;m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_SL_UySu',y,-13)
t=z(.7);n=len(t);x=np.zeros(n)
for a,f,g in((.03,1900,.5),(.06,2700,.35),(.10,2300,.3),(.17,320,1.),(.19,760,.5)): u=np.maximum(t-a,0);x+=(t>=a)*g*(np.sin(2*np.pi*f*u)*np.exp(-u/(.02 if f>1000 else .05))+r.standard_normal(n)*np.exp(-u/.002)*.4)
yaz('SW_SL_UyZincir',x,-8)
# hoparlör ve kubbe: dar bant, hafif doyma, 3,4 s sönen yankı (kubbenin çapı 44 m: ilk yansıma 60-130 ms)
from scipy.signal import fftconvolve
def ilan(v,sure=3.4):
    v=h(v/np.abs(v).max(),'bandpass',[330,4300]);v=np.tanh(v*2.2/np.abs(v).max());k=int(sure*SR);e=np.arange(k)/SR;ir=r.standard_normal(k)*np.exp(-e*6.9/sure)*(e>.055);ir=h(ir,'bandpass',[220,3000]);ir/=np.sqrt((ir**2).sum());o=np.concatenate([v,np.zeros(k)]);o=o+fftconvolve(o,ir)[:len(o)]*.42
    for d_,g in((.062,.30),(.118,.22),(.131,.18)): j=int(d_*SR);o[j:]+=np.concatenate([v,np.zeros(k)])[:len(o)-j]*g
    return o*np.minimum(1,np.arange(len(o))[::-1]/(.4*SR))
exec(open(os.path.join(B,'a9_tom_ses.py'),encoding='utf-8').read().split("if __name__")[0].replace("SR=24000","SRT=24000").replace("SR","SRT").replace("SRTT","SRT").replace("ASRT","ASR").replace("__file__","'%s/x'"%B));kur()
from math import gcd
def tom(s): q=cumle(s,'a');v=np.asarray(q[1],float);d=gcd(SR,24000);print(s,q[2:],flush=True);return resample_poly(v,SR//d,24000//d)
kuru=lambda v:np.concatenate([np.zeros(int(.04*SR)),v/np.abs(v).max(),np.zeros(int(.15*SR))])
for i,(p,s) in enumerate(((0,"Two lamps.|The silo is still asleep."),(0,"There.|She's breathing."),(0,"Testing.|I am talking to a stick."),(0,"The tubes are cold.|Give them a minute.|They're older than the program."),(1,"Hello?|This is Thomas Marlow.|I'm in the basement."),(0,"Ventilation.|Sure."))): v=tom(s);yaz('SW_SL_UyT_%d'%i,ilan(v) if p else kuru(v),-5)
for i,q_ in enumerate(("Cold!|Cold.|Cold.|Good pressure, though.","Nora will ask.|I'll say it rained.")): yaz('SW_SL_UyD_%d'%i,kuru(tom(q_)),-5)
from kokoro_onnx import Kokoro
KO=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=KO.get_voice_style;BV=g('bm_george')*.0+g('am_onyx')*.45+g('am_michael')*.30+g('am_santa')*.25
for i,s in enumerate(("This is a recording.|If you can hear it, somebody turned my valve.|Thank you.|It sticks.","I'm the night man down here.|I count five lamps, five tools, and one Marlow.","He sits on the crate.|He thinks nobody knows.|So...|Thomas.|Look up.","I write it in the book as ventilation.")):
    o=[]
    for j,p in enumerate(s.split('|')): a_,sr=KO.create(p,voice=BV,speed=.86,lang='en-us');e=np.where(np.abs(a_)>.008)[0];o+=[np.zeros(int(sr*.42))] if j else [];o.append(a_[max(e[0]-200,0):e[-1]+900])
    v=np.concatenate(o).astype(float);d=gcd(SR,sr);v=resample_poly(v,SR//d,sr//d);k=np.arange(len(v));wf=k+14*np.sin(2*np.pi*.9*k/SR)+5*np.sin(2*np.pi*6.3*k/SR);v=np.interp(wf,k,v)+h(r.standard_normal(len(v)),'bandpass',[1500,7000])*.012      # bandın dalgalanması ve hışırtısı
    yaz('SW_SL_UyB_%d'%i,ilan(v,3.0),-5)
