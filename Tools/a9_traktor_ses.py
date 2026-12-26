"""Farm tractor engine: four-cylinder diesel, open stack (owner's picture 04_motor.jpg). python3 Tools/a9_traktor_ses.py [outdir]
Even firing every half turn; each cylinder a little different, hard combustion knock, governor hunting slowly at idle. Same event method as the pickup (a9_v8_ses.py).
Governed at 2200 rpm, idles near 650. Loops SW_DV_M4_<station>_<Y load | B coast>, SW_DV_M4_Mars, SW_DV_M4_Dur."""
import os,sys
p=os.path.dirname(os.path.abspath(__file__))+'/a9_v8_ses.py';s=open(p,encoding='utf-8').read()
def d(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60];s=s.replace(a,b)
d("RPM=(620,1250,2100,3200)","RPM=(650,1100,1650,2200)");d("CYC=40","CYC=24");d("default_rng(1965)","default_rng(1960)")
d("rp=dev[i];cyl=k%8;b=BANK[cyl]","rp=dev[i];cyl=k%8\n        if cyl%2: continue\n        b=(cyl//2)%2")
d("w*=(.34+.66*yuk)*(rp/1500.)**.35","w*=(.50+.50*yuk)*(rp/1100.)**.3");d("BOY=(.0021,.0034)","BOY=(.0036,.0041)")
d("(.0031,.42),(.0047,-.30),(.0068,.33),(.0092,.21),(.0135,-.17),(.0190,.12),(.0270,.08)","(.0062,.22),(.0151,.12)")          # no cab: hood and ground only
d("ic=suz(egz,34,620,1)*1.00+suz(egz,250,6500,1)*.30","ic=suz(egz,26,900,1)*.85+suz(egz,250,7500,1)*.42")
d("/3200.","/2200.");d("SW_DV_M3_","SW_DV_M4_")
d("620+730*np.minimum(u/.22,1)*np.exp(-np.clip(u-.22,0,None)/.38)-(430*np.exp(-u/.10))","650+520*np.minimum(u/.30,1)*np.exp(-np.clip(u-.30,0,None)/.45)-(420*np.exp(-u/.12))");d("190+38*np.sin(2*np.pi*190/60*4*t)","120+26*np.sin(2*np.pi*120/60*2*t)")
d("620*(1-t/1.05)","650*(1-t/1.05)");d("std(S['vu'])*.13","std(S['vu'])*.34");d("np.exp(-u/.0022)","np.exp(-u/.0013)");d("(410+37*cyl)","(760+53*cyl)");d("(1130+61*cyl)","(2150+97*cyl)");s=s[:s.index("if len(sys.argv)>1:  ")]
exec(compile(s,p,'exec'))
if len(sys.argv)>1:
    T=[(0,650,.12),(3,650,.12),(3.6,1500,.9),(7,2100,1),(7.3,1500,.1),(7.8,1500,.95),(12,2180,.85),(15,2180,.5),(15.4,2100,0),(18,760,0),(22,650,.12)];n=int(22*SR);t=np.arange(n)/SR;dv=np.interp(t,[a[0] for a in T],[a[1] for a in T]);yk=np.interp(t,[a[0] for a in T],[a[2] for a in T]);o=np.zeros(n)
    for i,rp in enumerate(RPM):
        a=np.interp(dv,RPM,np.arange(4));w=np.clip(1-np.abs(a-i),0,1);cy=np.cumsum(dv/60./SR/2)/CYC
        for tag,g_ in(('Y',yk),('B',1-yk)): x=D[i,tag];x=x/x.std()*10**((SEV[i]-(3. if tag=='B' else 0))/20);o+=np.interp((cy%1)*len(x),np.arange(len(x)),x)*w*g_
    s_,m=wavfile.read(OUT+'/SW_DV_M4_Mars.wav');m=m/32767.;o=np.concatenate([np.zeros(int(1.9*SR)),o*np.clip(t/.5,0,1)]);o[:len(m)]+=m;_,e=wavfile.read(OUT+'/SW_DV_M4_Dur.wav');o=np.concatenate([o[:-int(.05*SR)],e/32767.]);wavfile.write(OUT+'/traktor.wav',SR,np.int16(np.clip(o*2.4,-1,1)*32767))
