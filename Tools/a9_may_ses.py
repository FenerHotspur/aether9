"""MAY'ın sesleri (Documentation/MAY.md; sahibi: "hava bıraktığı an, motorun soğuduğu o metal sesler, ısınıp soğuduğu").   python3 Tools/a9_may_ses.py
Motor: altı silindirli, sıralı, ağır dizel; a9_v8_ses.py'nin olay yöntemi (her ateşleme ayrı bir darbe). SW_DV_M6_<durak>_<Y yük|B boş>, _Mars, _Dur.
Öteki sesler hesaplanır: SW_MY_Birak (fren körükleri), SW_MY_Regulator, SW_MY_Dolum (kompresör), SW_MY_Tik_1..8 (soğuyan metalin tek tıkları), SW_MY_Calkanti, SW_MY_Vana, SW_MY_Makara, SW_MY_Pompa, SW_MY_Korna, SW_MY_KapiAc/Kapa."""
import os,sys
B=os.path.dirname(os.path.abspath(__file__));p=B+'/a9_v8_ses.py';s=open(p,encoding='utf-8').read()
def d(a,b):
    global s
    assert s.count(a)>=1,a[:60];s=s.replace(a,b)
d("RPM=(620,1250,2100,3200)","RPM=(550,1050,1650,2300)");d("CYC=40","CYC=24");d("default_rng(1965)","default_rng(1939)")
d("ph[0]*8)","ph[0]*6)");d("ph[-1]*8)","ph[-1]*6)");d("k/8.)","k/6.)");d("cyl=k%8;b=BANK[cyl]","cyl=k%6;b=cyl%2");d("BOY=(.0021,.0034)","BOY=(.0052,.0058)")
d("w*=(.34+.66*yuk)*(rp/1500.)**.35","w*=(.52+.48*yuk)*(rp/1050.)**.3");d("w=ka[cyl]*max(r.normal(1,.045 if yuk>.5 else .16),.15)","w=ka[cyl]*max(r.normal(1,.040 if yuk>.5 else .085),.3)")
d("ic=suz(egz,34,620,1)*1.00+suz(egz,250,6500,1)*.30","ic=suz(egz,22,520,1)*1.05+suz(egz,250,5200,1)*.24")
d("np.exp(-u/.0022)","np.exp(-u/.0016)");d("(410+37*cyl)","(540+41*cyl)");d("(1130+61*cyl)","(1580+83*cyl)");d("std(S['vu'])*.13","std(S['vu'])*.27");d("/3200.","/2300.");d("SW_DV_M3_","SW_DV_M6_");d("SEV=(-23.5,-21.,-19.,-17.5)","SEV=(-22.5,-20.5,-18.5,-17.)")
d("620+730*np.minimum(u/.22,1)*np.exp(-np.clip(u-.22,0,None)/.38)-(430*np.exp(-u/.10))","550+430*np.minimum(u/.38,1)*np.exp(-np.clip(u-.38,0,None)/.55)-(360*np.exp(-u/.16))");d("190+38*np.sin(2*np.pi*190/60*4*t)","115+30*np.sin(2*np.pi*115/60*3*t)");d("620*(1-t/1.05)","550*(1-t/1.05)")
s=s[:s.index("if len(sys.argv)>1:  ")];sys.argv=sys.argv[:1];exec(compile(s,p,'exec'))
q=open(B+'/a9_arac_ses.py',encoding='utf-8').read();exec(q[:q.index('# ---- kapı: mandal')].replace('__file__','p'));O=H+'Expedition';r=np.random.default_rng(1945)
G=lambda n,a,b_:bp(r.standard_normal(n),a,b_)
# FRENİN HAVASI: körüklerdeki basınç hızlı çıkış valfinden boşalır; önce sert patlama (boğulmuş akış), sonra tıslama incelip biter; valf diyaframı kapanırken bir kez vurur
n=int(1.5*SR);t=np.arange(n)/SR;P_=np.exp(-np.maximum(t-.012,0)/.20)*np.clip((t-.008)/.005,0,1);bog=np.clip(P_*6.8-.9,0,1);x=G(n,380,7500)*bog**.7*1.0+G(n,2200,10500)*P_**1.35*1.25+G(n,90,320)*np.exp(-np.maximum(t-.010,0)/.030)*(t>.008)*2.6
x+=kip(temas(n,.006,2.2,.4,1.6),[210,470,910,1740],[.07,.05,.035,.02],[1,.8,.5,.3])*1.1+kip(temas(n,.80,1.6,.5,.55),[330,760,1480],[.05,.035,.02],[1,.7,.4])*.6;yaz('SW_MY_Birak',x,-6)
# REGÜLATÖR: tüp dolunca boşaltma valfi: kısa "pıss", ardından kompresörün yükü kalkar
n=int(.95*SR);t=np.arange(n)/SR;P_=np.exp(-np.maximum(t-.02,0)/.11)*np.clip((t-.015)/.004,0,1);yaz('SW_MY_Regulator',G(n,1400,9500)*P_+G(n,3200,7200)*P_**1.5+kip(temas(n,.012,1.2,.5,.8),[620,1350,2600],[.04,.03,.02],[1,.7,.4])*.7+kip(temas(n,.42,1.,.5,.4),[540,1210],[.04,.03],[1,.6])*.5,-9)
# KOMPRESÖR: motorun yarı devrinde iki silindir, 4,6 darbe/sn; dikişsiz döngü
N=8*SR;t=np.arange(N)/SR;x=np.zeros(N)
for k in range(37): i=int(k*N/37);L=int(.11*SR);u=np.arange(L)/SR;c=(np.sin(2*np.pi*(74+3*(k%2))*u)*np.exp(-u/.030)+.35*r.standard_normal(L)*np.exp(-u/.010)*.5+.22*np.sin(2*np.pi*690*u)*np.exp(-u/.012));np.add.at(x,(i+np.arange(L))%N,c)
yaz('SW_MY_Dolum',lp(x,2600),-14,True)
# SOĞUYAN METAL: egzoz borusu, manifold, blok ve sac kaput büzülürken sürtünen yüzeyler aniden kayar. Her ses tek bir kaymadır; ne zaman çalacağını oyundaki sıcaklık söyler
for i,(F,T,A_,ms) in enumerate((([2140,3480,5230,7600],[.11,.08,.05,.03],[1,.7,.45,.2],.35),([1730,2960,4410],[.14,.09,.05],[1,.6,.35],.45),([2680,4120,6350],[.08,.06,.03],[1,.65,.3],.3),([1210,2050,3390,5100],[.17,.12,.07,.04],[1,.75,.4,.2],.6),([3150,4890,7120],[.06,.045,.03],[1,.6,.3],.25),([860,1490,2520],[.19,.13,.08],[1,.7,.35],.9),([1960,3120],[.10,.07],[1,.55],.4),([420,790,1310,2240],[.22,.17,.11,.06],[1,.8,.5,.25],1.6))):
    n=int(.55*SR);e=temas(n,.010,ms,.35,1.);e+=temas(n,.010+r.uniform(.022,.040),ms,.5,.28) if i%3==1 else 0;yaz('SW_MY_Tik_%d'%(i+1),kip(e,np.array(F)*r.uniform(.98,1.02),T,A_),(-13,-14,-15,-12,-17,-12,-15,-11)[i])
# DEPO ÇALKANTISI: yarı dolu 15 bin litrelik gövdede sıvının ilk kipi ~0,45 Hz; dalga alın sacına vurur, gövde boğuk çınlar (döngü)
N=int(4/.45*SR);t=np.arange(N)/SR;f=np.fft.rfftfreq(N,1/SR);gz=lambda S_:(lambda y:y/y.std())(np.fft.irfft(np.fft.rfft(r.standard_normal(N))*S_,N));lg=lambda c,w:np.exp(-(np.log(np.maximum(f,1)/c)/w)**2);z=np.clip(np.sin(2*np.pi*.45*t),0,1)**3;x=gz(lg(210,.55))*z*.9+gz(lg(720,.6))*np.roll(z,int(.10*SR))**1.5*.35+gz(lg(95,.35))*np.roll(z,int(.04*SR))*.8
for k in range(4):
    i=int((k+.25)/.45*SR);L=int(1.0*SR);u=np.arange(L)/SR;c=sum(a_*np.sin(2*np.pi*fr*u)*np.exp(-u/T_) for fr,T_,a_ in((48,.28,1.6),(81,.20,.9),(137,.13,.5)));np.add.at(x,(i+np.arange(L))%N,c*r.uniform(.7,1.1))
    for _ in range(26): j=int(i+r.uniform(.05,1.1)*SR);L=int(.05*SR);u=np.arange(L)/SR;fr=r.uniform(260,900);np.add.at(x,(j+np.arange(L))%N,r.uniform(.05,.28)*np.sin(2*np.pi*(fr*u+fr*3*u*u))*np.exp(-u*60))
yaz('SW_MY_Calkanti',x,-11,True)
# VANA: pirinç volan, kuru keçe gıcırdar, üç çeyrek tur; sonunda yerine oturur
n=int(1.5*SR);t=np.arange(n)/SR;w=np.clip(np.sin(np.pi*np.clip(t/1.25,0,1)),0,1);f0=610+140*np.sin(2*np.pi*1.7*t)+60*np.sin(2*np.pi*5.3*t);ph=2*np.pi*np.cumsum(f0)/SR;st=np.sign(np.sin(2*np.pi*np.cumsum(26+20*w)/SR))*.5+.5;x=(np.sin(ph)+.5*np.sin(2.01*ph)+.3*np.sin(3.98*ph))*w**2*lp(st,300)*.35+G(n,500,3200)*w*.12+kip(temas(n,1.27,3.,.3,1.3),[540,980,1720,2900],[.12,.09,.06,.04],[1,.8,.5,.3]);yaz('SW_MY_Vana',x,-11)
# MAKARA: mandal dişleri ve sarılan kalın hortum (döngü)
N=4*SR;x=np.zeros(N)
for k in range(28): i=int(k*N/28+r.normal(0,60))%N;L=int(.09*SR);u=np.arange(L)/SR;np.add.at(x,(i+np.arange(L))%N,(np.sin(2*np.pi*1340*u)*np.exp(-u/.012)+.8*np.sin(2*np.pi*610*u)*np.exp(-u/.02)+.6*np.sin(2*np.pi*190*u)*np.exp(-u/.03))*r.uniform(.6,1.))
f=np.fft.rfftfreq(N,1/SR);gz=lambda S_:(lambda y:y/y.std())(np.fft.irfft(np.fft.rfft(r.standard_normal(N))*S_,N));x+=gz(np.exp(-(np.log(np.maximum(f,1)/480)/.7)**2))*.13*(1+.4*np.sin(2*np.pi*np.arange(N)/N*2));yaz('SW_MY_Makara',x,-12,True)
# POMPA: PTO'dan dönen dişli pompa ve borudan geçen yakıt (döngü)
t=np.arange(N)/SR;x=sum(a_*np.sin(2*np.pi*fr*t+a_) for fr,a_ in((45,.5),(90,.35),(405,.55),(810,.25),(1215,.12)))*(1+.08*np.sin(2*np.pi*4.5*t))+gz(np.exp(-(np.log(np.maximum(f,1)/900)/.8)**2))*.55+gz(np.exp(-(np.log(np.maximum(f,1)/240)/.5)**2))*.35;yaz('SW_MY_Pompa',x,-12,True)
# HAVALI KORNA: tek uzun boru (resimde tavanda): 185 Hz ve düzgün harmonikleri; hava açılırken perde aşağıdan gelir
n=int(1.7*SR);t=np.arange(n)/SR;z=np.clip(t/.045,0,1)*np.clip((1.45-t)/.12,0,1);f0=185*(1-.10*np.exp(-t/.035))*(1+.0022*np.sin(2*np.pi*5.6*t));ph=2*np.pi*np.cumsum(f0)/SR;x=sum(np.sin(h*ph+h*h*.3)*g_ for h,g_ in((1,.75),(2,1.),(3,.95),(4,.7),(5,.52),(6,.36),(7,.24),(8,.17),(10,.09),(12,.05)))*z+G(n,700,5000)*z*.12+G(n,1800,8000)*np.exp(-((t-1.47)/.05)**2)*.5;yaz('SW_MY_Korna',x,-4)
# KAPI: ağır, dolgun sac; kapanışta kabinin havası sıkışır, cam ve ayna kolu titrer
n=int(1.2*SR);t=np.arange(n)/SR;me=np.exp(-((t-.48)/.24)**2)*np.sin(2*np.pi*np.cumsum(228+70*np.sin(2*np.pi*1.4*t))/SR)*(.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(31+22*t)/SR)));x=mandal(n,.03,1.2)+sac(n,temas(n,.05,6,.4,.5),1.6)*.55+lp(me,2200)*.13+govde(n,temas(n,.86,16,.1,.4),1.4)*.7;yaz('SW_MY_KapiAc',x,-9)
n=int(1.2*SR);t=np.arange(n)/SR;x=govde(n,temas(n,.10,13,.12,1.),1.5)*3.4+sac(n,temas(n,.10,5,.45,.7),1.5,.8)*.8+mandal(n,.114,1.)*.8+cam(n,.118,.3)+lp(r.standard_normal(n),120)*np.exp(-np.maximum(t-.10,0)/.07)*(t>.10)*1.1+sum(kip(temas(n,.16+.06*k,1.,.7,.22*.6**k),[740,1390],[.08,.05],[1,.6]) for k in range(4));yaz('SW_MY_KapiKapa',x,-6)
# ---- dinletme: soğuk marş, rölanti, hava, yola çıkış, fren, durma, soğuyan metal
if 1:
    T=[(0,550,.12),(5,550,.12),(5.6,1300,.95),(8.2,2100,1),(8.6,1500,.05),(9.3,1350,.95),(13,2150,1),(13.5,1500,.05),(14.2,1400,.9),(18,1800,.7),(21,1700,.3),(22,1650,0),(26,700,0),(27.5,550,.1),(31,550,.12)];n=int(31*SR);t=np.arange(n)/SR;dv=np.interp(t,[a[0] for a in T],[a[1] for a in T]);yk=np.interp(t,[a[0] for a in T],[a[2] for a in T]);o=np.zeros(n)
    for i,rp in enumerate(RPM):
        a=np.interp(dv,RPM,np.arange(4));w=np.clip(1-np.abs(a-i),0,1);cy=np.cumsum(dv/60./SR/2)/CYC
        for tag,g_ in(('Y',yk),('B',1-yk)): x=D[i,tag];x=x/x.std()*10**((SEV[i]-(3. if tag=='B' else 0))/20);o+=np.interp((cy%1)*len(x),np.arange(len(x)),x)*w*g_
    ok=lambda ad:wavfile.read(O+'/'+ad+'.wav')[1]/32767.;m=ok('SW_DV_M6_Mars');o=np.concatenate([np.zeros(int(1.9*SR)),o*np.clip(t/.5,0,1)]);o[:len(m)]+=m;e=ok('SW_DV_M6_Dur');o=np.concatenate([o,e,np.zeros(34*SR)]);o*=2.2
    def ek(ad,at,g_): x=ok(ad);i=int(at*SR);o[i:i+len(x)]+=x*g_
    ek('SW_MY_Regulator',5.2,.35);ek('SW_MY_Birak',6.6,.40);ek('SW_MY_Birak',28.6,.42);ek('SW_MY_Birak',31.4,.50);ek('SW_MY_KapiAc',36.4,.4);ek('SW_MY_KapiKapa',38.4,.55)
    q=39.4;dt_=.42
    while q<65: ek('SW_MY_Tik_%d'%r.integers(1,9),q,r.uniform(.35,.85));q+=dt_*r.exponential(1.)+.12;dt_*=1.085
    wavfile.write('/tmp/x/may_ses.wav',SR,np.int16(np.clip(o,-1,1)*32767))
