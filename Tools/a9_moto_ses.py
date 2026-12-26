"""Motorcycle engine: 1200 cc 45 degree V-twin, one crank pin, two mufflers. python3 Tools/a9_moto_ses.py [outdir]
The front cylinder fires 315 degrees after the rear one, then 405 degrees pass: that limp is the 'potato-potato'. Same event method as the pickup (a9_v8_ses.py); no cab, the rider sits in the open.
Loops SW_DV_M5_<station>_<Y load | B coast>, SW_DV_M5_Mars (two kicks, the second one catches), SW_DV_M5_Dur, and SW_MT_Surt (footboard scraping on the road)."""
import os,sys
p=os.path.dirname(os.path.abspath(__file__))+'/a9_v8_ses.py';s=open(p,encoding='utf-8').read()
def d(a,b):
    global s
    assert s.count(a)>=1,a[:60];s=s.replace(a,b)
d("RPM=(620,1250,2100,3200)","RPM=(850,1700,2900,4500)");d("CYC=40","CYC=36");d("default_rng(1965)","default_rng(1968)")
d("        i=np.searchsorted(ph,k/8.);","        if k%8 not in(0,4): continue\n        i=np.searchsorted(ph,(k-(.5 if k%8==4 else 0))/8.);")
d("cyl=k%8;b=BANK[cyl]","cyl=k%8;b=cyl//4");d("w*=(.34+.66*yuk)*(rp/1500.)**.35","w*=(.44+.56*yuk)*(rp/1500.)**.25");d("BOY=(.0021,.0034)","BOY=(.0026,.0044)")
d("np.exp(-u/(T*.030))","np.exp(-u/(T*.022+.0011))")
d("(.0031,.42),(.0047,-.30),(.0068,.33),(.0092,.21),(.0135,-.17),(.0190,.12),(.0270,.08)","(.0072,.20),(.0170,.08)")
d("ic=suz(egz,34,620,1)*1.00+suz(egz,250,6500,1)*.30","ic=suz(egz,28,1100,1)*.92+suz(egz,250,8500,1)*.46");d("/3200.","/4500.");d("SW_DV_M3_","SW_DV_M5_")
i=s.index("# start: 1.0 s of starter");s=s[:i]
exec(compile(s,p,'exec'))
def z(T): return np.arange(int(T*SR))/SR
def tekme(t,t0,g_):      # kick: pawl click, spring, the crank dragged over compression
    u=np.maximum(t-t0,0);on=t>=t0;c=np.exp(-u/.012)*np.sin(2*np.pi*620*u)*.8+np.exp(-u/.03)*np.sin(2*np.pi*150*u)*.9;rt=np.clip(u/.05,0,1)*np.clip((.34-u)/.10,0,1);r_=suz(r.standard_normal(len(t)),200,2600,1)*rt*.55+np.sin(2*np.pi*np.cumsum(60+90*rt)/SR)*rt*.5;return on*g_*(c+r_+np.exp(-((u-.40)/.012)**2)*np.sin(2*np.pi*410*u)*.5)
t=z(3.0);n=len(t);u=np.clip(t-1.0,0,None);dev=np.where(t<1.,30.,850+900*np.minimum(u/.18,1)*np.exp(-np.clip(u-.18,0,None)/.42)-520*np.exp(-u/.09));S,ph=dal(np.maximum(dev,30.),n,.6);x=karistir(S,np.maximum(dev,30.),.5,n);x/=x[int(1.5*SR):].std();x[:int(1.0*SR)]=0;x*=np.clip((t-1.)/.02,0,1);oks=np.exp(-((t-.36)/.05)**2)*suz(r.standard_normal(n),60,500,1)*1.6      # ilk tekmede bir öksürük
y=x+tekme(t,.05,1.3)+tekme(t,.65,1.4)+oks;k=int(.6*SR);y=y[:int(2.4*SR)];y[-k:]*=np.cos(np.linspace(0,np.pi/2,k));yaz('SW_DV_M5_Mars',y*10**(SEV[0]/20))
t=z(1.7);dev=np.maximum(850*(1-t/.85),12);S,_=dal(dev,len(t),.12);x=karistir(S,dev,.1,len(t));x/=x[:int(.25*SR)].std();x*=np.clip(1.15-t/.85,0,1)**.7;x+=np.exp(-((t-.84)/.03)**2)*np.sin(2*np.pi*52*t)*1.3;x*=np.clip((1.7-t)/.2,0,1);yaz('SW_DV_M5_Dur',x*10**((SEV[0]-3)/20))
n=int(4*SR);t=np.arange(n)/SR;w=suz(r.standard_normal(n),700,7500,1);o=sum(suz(r.standard_normal(n),f*.97,f*1.03,3)*a for f,a in((1240,1.),(2310,.8),(3890,.6),(5600,.35)));o=o/o.std()*.8+w/w.std()*.7;o*=1+.35*suz(r.standard_normal(n),2,30,1)/suz(r.standard_normal(n),2,30,1).std();yaz('SW_MT_Surt',o/o.std()*10**(-20/20))
if len(sys.argv)>1:
    T=[(0,850,.1),(2.5,850,.1),(2.9,2300,.9),(4.6,4300,1),(4.85,3900,.05),(5.15,2700,.05),(5.35,2800,.95),(8,4200,1),(8.3,3700,.05),(8.6,2900,.9),(12.5,3900,.9),(15,3900,.45),(15.4,3800,0),(18.5,1500,0),(19.5,870,.05),(22,850,.1)];n=int(22*SR);t=np.arange(n)/SR;dv=np.interp(t,[a[0] for a in T],[a[1] for a in T]);yk=np.interp(t,[a[0] for a in T],[a[2] for a in T]);o=np.zeros(n)
    for i,rp in enumerate(RPM):
        a=np.interp(dv,RPM,np.arange(4));w=np.clip(1-np.abs(a-i),0,1);cy=np.cumsum(dv/60./SR/2)/CYC
        for tag,g_ in(('Y',yk),('B',1-yk)): x=D[i,tag];x=x/x.std()*10**((SEV[i]-(3. if tag=='B' else 0))/20);o+=np.interp((cy%1)*len(x),np.arange(len(x)),x)*w*g_
    s_,m=wavfile.read(OUT+'/SW_DV_M5_Mars.wav');m=m/32767.;o=np.concatenate([np.zeros(int(2.*SR)),o*np.clip(t/.5,0,1)]);o[:len(m)]+=m;_,e=wavfile.read(OUT+'/SW_DV_M5_Dur.wav');yo=suz(r.standard_normal(len(o)),60,1200,1);sp=np.interp(np.arange(len(o))/SR-2,[2.5,5,12,15.4,19.5],[0,.4,1,1,0]);o+=yo/yo.std()*sp**1.5*.05;o=np.concatenate([o,e/32767.]);wavfile.write(OUT+'/moto.wav',SR,np.int16(np.clip(o*2.3,-1,1)*32767))
