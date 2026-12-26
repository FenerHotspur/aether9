# Bilgisayar odasının sesi: vantilatörler, 120 Hz güç kaynakları, vakum sütunlarının nefesi, bant motorlarının tıkırtısı, uzakta yazıcı -> SW_BI_Oda.wav   python3 Tools/a9_bi_ses.py
import os
B=os.path.dirname(os.path.abspath(__file__));_s=open(os.path.join(B,'a9_el_ses.py'),encoding='utf-8').read();exec(_s[:_s.index("L=20;t=z(L+2)")]);r=np.random.default_rng(12)
h=lambda s,o,f:sosfilt(butter(4,f,o,fs=SR,output='sos'),s);L=24;t=z(L+2);n=len(t)
x=h(r.standard_normal(n),'bandpass',[110,900])*.42+h(r.standard_normal(n),'bandpass',[1600,6500])*.05
for f,g in((120,.05),(240,.022),(57.5,.03),(172.5,.018),(690,.006)): x+=g*np.sin(2*np.pi*f*t+f)*(1+.12*np.sin(2*np.pi*.11*t+f))
u=.4
while u<L+1.6:                                                               # bant sürücüsü: kısa kısa çeker
    d=r.uniform(.10,.7);i,j=int(u*SR),min(int((u+d)*SR),n);k=np.arange(j-i)/SR;e=np.minimum(1,np.minimum(k/.02,(k[-1]-k)/.03).clip(0));x[i:j]+=e*(h(r.standard_normal(j-i),'bandpass',[900,4200])*.16+.03*np.sin(2*np.pi*(310+40*np.minimum(k/.06,1))*k))
    for a,g in((i,.7),(j-1,.5)): q_=min(int(.05*SR),n-a);w=np.arange(q_)/SR;x[a:a+q_]+=g*(np.sin(2*np.pi*190*w)*np.exp(-w/.009)*.35+r.standard_normal(q_)*np.exp(-w/.0025)*.22)
    u+=d+r.uniform(.08,1.3)
m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_BI_Oda',y,-16)
