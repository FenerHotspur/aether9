"""Earl'ün evinin ve çiftliğinin sesleri -> Florida/AgirKurtarma/gorev/ses/SW_AK_Cv*.wav.  Kural: Documentation/SES_DERSI.md.   python3 Tools/a9_cv_ses.py
Vuruşlar gerçek kayıttan (OGA, Kenney; CC0). Su, kumaş ve tahıl süzülmüş gürültüden kurulur: TAHMİN. Çalar saat: tek tokmak iki çana sırayla vurur, saniyede 13 kez."""
import os
s_=open(os.path.dirname(os.path.abspath(__file__))+'/a9_ck_mekanik_ses.py',encoding='utf-8').read()
exec(s_[:s_.index('# --- vurmalılar')]);exec(s_[s_.index('# --- dönenler'):s_.index('L=4.;N=')]);O=H+'Florida/AgirKurtarma/gorev/ses/SW_AK_'
g=np.random.default_rng(1969)
def gurultu(L,a,b): return bp(g.standard_normal(int(L*SR)),a,b)
def zarf(L,P): return np.interp(np.arange(int(L*SR))/SR,[p[0] for p in P],[p[1] for p in P])
def damla(L,n,f0,f1,d0=.008,d1=.030):      # su: çok sayıda kabarcık, her biri yükselen kısa ton
    x=np.zeros(int(L*SR))
    for _ in range(n):
        f=np.exp(g.uniform(np.log(f0),np.log(f1)));d=g.uniform(d0,d1);m=int(d*SR);u=np.arange(m)/SR;c=np.sin(2*np.pi*(f*u+f*4*u*u))*np.exp(-u/(d*.35))*(1-np.exp(-u/.001));i=int(g.uniform(0,len(x)-m));x[i:i+m]+=c*g.uniform(.3,1.)
    return x/(np.abs(x).max()+1e-9)
for c in range(3):
    p=(1.,.95,1.05)[c];n=lambda ad:'%s_%d'%(ad,c+1)
    L=1.05;N=int(L*SR);t=np.arange(N)/SR;x=np.zeros(N)
    for w,(f0,gg) in enumerate(((2350*p,1.),(2790*p,.9))):
        for k,a in zip((1,2.35,3.9),(1.,.38,.12)):
            e=np.zeros(N)
            for i in range(7): j=int((.004+(2*i+w)/13.*.96)*SR);e[min(j,N-1)]+=1+.15*g.normal()
            e=sosfilt(np.array([[1,0,0,1,-np.exp(-1/(.16/k*SR)),0]]),e);x+=gg*a*e*np.sin(2*np.pi*f0*k*t+g.uniform(0,6))
    v=np.zeros(N)
    for i in range(14): j=int((.004+i/13.*.96)*SR);q=bp(oku(ME('light',i%5),2.4,0,.03),900,7000);m=min(len(q),N-j);v[j:j+m]+=q[:m]*.16
    yaz(n('CvCalarZil'),oda(x/np.abs(x).max()*.7+v+.3*lp(v,600),.12,.18),.50)      # komodinin tahtası altından titrer
    yaz(n('CvCalarSus'),oda(kat(.3,(0,.5,oku(ME('light',c),1.6*p,0,.08)),(.0,.4,alt(.08,190,140)),(.01,.3,bp(oku(WO('light',c),1.3*p,0,.08),300,5000))),.12,.18),.35)
    L=.9;yaz(n('CvKumas'),kat(L,(0,1.,gurultu(L,500,5200)*zarf(L,[(0,.0),(.03,.8),(.16,.25),(.26,.9),(.42,.2),(.55,.7),(.78,.1),(.9,0)])*(1+.5*np.interp(np.arange(int(L*SR)),np.linspace(0,L*SR,40),g.standard_normal(40)))),(.02,.25,gurultu(.6,120,420)*zarf(.6,[(0,0),(.05,1),(.6,0)]))),.22)
    yaz(n('CvBot'),oda(kat(.9,(0,.8,lp(oku(WO('heavy',c),.75*p,0,.25),1600)),(.0,.8,alt(.12,92,64)),(.42,.75,lp(oku(WO('heavy',c+1),.72*p,0,.25),1700)),(.42,.7,alt(.12,86,60)),(.1,.12,gurultu(.5,900,5000)*zarf(.5,[(0,0),(.1,1),(.3,.3),(.5,0)]))),.14,.2),.5)
    L=1.9;yaz(n('CvDok'),kat(L,(0,.9,damla(L,260,500,1900)*zarf(L,[(0,.0),(.05,.9),(1.4,.75),(1.7,.1),(1.9,0)])*np.linspace(.8,1.15,int(L*SR))),(0,.18,gurultu(L,900,6500)*zarf(L,[(0,.0),(.05,1),(1.4,.7),(1.65,0),(1.9,0)])),(.0,.15,oku(ME('light',c),1.3*p,0,.1))),.30)      # kahve emaye kupaya
    yaz(n('CvYudum'),kat(.8,(0,.8,gurultu(.32,1300,6000)*zarf(.32,[(0,0),(.05,1),(.22,.7),(.32,0)])),(.02,.3,damla(.3,16,700,1800)),(.62,.5,oku(ME('light',c+1),1.5*p,0,.12)),(.62,.4,alt(.08,150,110))),.24)
    yaz(n('CvPompa'),kat(.95,(0,.7,lp(oku(ME('medium',c),.62*p,0,.3),2600)),(.0,.8,alt(.20,80,52)),(.05,.30,gurultu(.45,220,1500)*zarf(.45,[(0,0),(.08,1),(.35,.5),(.45,0)])),(.55,.55,lp(oku(ME('heavy',c),.6*p,0,.3),2000)),(.55,.5,alt(.14,96,66))),.6)      # deri conta silindirde sürtünür, kol dayanağa vurur; menteşe gıcırtısı yoktur (ses dersi)
    L=1.1;yaz(n('CvFiskir'),kat(L,(0,.9,damla(L,420,350,2600)*zarf(L,[(0,.0),(.06,1),(.5,.8),(.9,.2),(1.1,0)])),(0,.45,gurultu(L,500,7000)*zarf(L,[(0,.0),(.05,1),(.45,.6),(.9,.1),(1.1,0)])),(.02,.35,bp(oku(ME('light',c),.8*p,0,.4),300,3000))),.45)      # su galvaniz kovaya
    L=.9;x=np.zeros(int(L*SR))
    for i in range(150): q=bp(oku(WO('light',i%5),g.uniform(2.2,3.4),0,.02),1500,9000);j=int((.02+abs(g.normal(0,.20)))*SR);m=min(len(q),len(x)-j);m>0 and x.__setitem__(slice(j,j+m),x[j:j+m]+q[:m]*g.uniform(.1,1.))
    yaz(n('CvYem'),kat(L,(0,1.,x/np.abs(x).max()),(0,.12,gurultu(.4,800,4000)*zarf(.4,[(0,0),(.04,1),(.4,0)]))),.30)
    yaz(n('CvKilit'),kat(.7,(0,.6,oku(OG('keys_0%d.ogg'%(c+1)),1.05*p,0,.45)),(.40,.9,oku(ME('light',c),1.0*p)),(.40,.5,alt(.07,150,110)),(.43,.4,bp(oku(ME('medium',c),1.5*p,0,.12),500,7000))),.45)
    yaz(n('CvKagit'),kat(.9,(0,.9,oku('Kenney/bookFlip%d.ogg'%(c+1),.85*p)),(.1,.3,gurultu(.5,1200,7000)*zarf(.5,[(0,0),(.1,1),(.2,.2),(.32,.8),(.5,0)]))),.32)
    yaz(n('CvTokmak'),oda(kat(.55,(0,.6,lp(oku(ME('light',(0,1,0)[c]),.75*(1,.95,1.08)[c]),3000)),(.10,.55,lp(oku(ME('light',(1,2,1)[c]),.8*(1,.95,1.08)[c]),3200)),(.03,.8,lp(oku(WO('medium',(0,1,0)[c]),(.8,.76,.84)[c],0,.16),1300)),(.03,.6,alt(.14,96,70))),.20,.26),.38)      # kilitli kapı: tokmak döner, dil oynamaz, kapı pervazına yaslanır
    yaz(n('CvAtes'),oda(kat(.6,(0,.5,bp(oku(ME('light',c),1.4*p,0,.08),700,7000)),(.10,.9,gurultu(.40,140,1400)*zarf(.40,[(0,0),(.012,1),(.09,.35),(.40,0)])),(.10,.6,alt(.16,120,70))),.10,.16),.40)
    # bisiklet zili: baş parmak kolu iter, iki pul çelik çanağa ardı ardına değer (gerçek kaydı yok; çanağın kendi titreşimlerinden kurulur: TAHMİN)
    L=1.5;N=int(L*SR);t=np.arange(N)/SR;x=np.zeros(N)
    for j,(at,gg) in enumerate(((.03,.8),(.095,.55),(.16,.95),(.225,.6),(.40,.45))):
        u=np.maximum(t-at*p,0);on=(t>=at*p)
        for f,a,d in ((2480,1.,.42),(2497,.7,.40),(4390,.45,.20),(6730,.25,.10),(9200,.12,.05)): x+=gg*on*a*np.sin(2*np.pi*f*p*u+j)*np.exp(-u/d)
    v=np.zeros(N)
    for at in (.0,.065,.13,.195,.37): q=bp(oku(ME('light',c),2.0,0,.04),1500,9000);i=int(at*p*SR);m=min(len(q),N-i);v[i:i+m]+=q[:m]*.25
    yaz(n('CvZil'),x/np.abs(x).max()*.7+v,.36)
for c in range(3):      # işbaşı saati: kol, yay, damga; ince saçın içinde
    p=(1.,.95,1.05)[c];yaz('CvDamga_%d'%(c+1),oda(kat(.7,(0,.5,oku(ME('light',c),1.2*p,0,.12)),(.09,1.,lp(oku(ME('medium',c),1.05*p,0,.16),4200)),(.09,.7,alt(.09,170,120)),(.17,.35,oku(ME('light',c+1),1.7*p,0,.10)),(.30,.3,oku(OG('gear')if 0 else ME('light',c+2),1.4*p,0,.1))),.16,.22),.42)
L=4.;N=int(L*SR);x=gur(L,lambda q:tepe(np.maximum(q,1),2100,.9)+.5*tepe(np.maximum(q,1),420,.7),31)*(1+.10*gur(L,lambda q:(q<9)*1.,32));dz('CvGaz',x,.06)
import glob,subprocess;print(subprocess.run(['python3',os.path.dirname(os.path.abspath(__file__))+'/a9_ses_olc.py',*sorted(glob.glob(O+'Cv*.wav'))],capture_output=True,text=True).stdout[-1500:])
