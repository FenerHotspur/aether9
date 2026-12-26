# PERON EŞYASI (sahibin 26 Aralık paftaları 02 ve 04): bank, yük arabası, tarife tahtası, saat, telefon kulübesi, çöp kutusu, gazoz dolabı, iki sundurma -> SM_HV_MkDmEsya, SM_HV_MkDmAkrep, SM_HV_MkDmYelk
# Eksen istasyon binasınındır (Tools/a9_dm_gar.py): hat tarafı -y, peron y -6,85..-2,85, z = 0.   python3 Tools/a9_dm_esya.py
import sys;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_dm_e8.py',encoding='utf-8').read();exec(kit_[:kit_.index("S=cv2.resize(")])
P2=cv2.imread(D_+'02_peron_esya.jpg');P4=cv2.imread(D_+'04_peron_sundurma_ambar.jpg');o=2576/1500.
def duz(I,Q,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(Q)*o,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC)
F2=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSansCondensed-Bold.' in f or 'DejaVuSerif-Bold.' in f];FC=[f for f in F2 if 'Condensed' in f and 'Serif' not in f][0];FS=[f for f in F2 if 'DejaVuSerif-Bold' in f][0]
def yazi(t,s_,x,y,b,renk,font=FC,orta=True):
    im=Image.fromarray(np.zeros(t.shape[:2],np.uint8));d=ImageDraw.Draw(im);d.text((x,y),s_,font=ImageFont.truetype(font,b),fill=255,anchor='mm' if orta else 'lm');m=np.array(im).astype('f')[...,None]/255.*(.86+.14*cv2.resize(rg.random((30,60)).astype('f'),(t.shape[1],t.shape[0]))[...,None]);t[:]=np.clip(t*(1-m)+np.float32(renk)*m,0,255)
s=bas('MkDmEsya',4096);s.renk('demir',(48,42,38),130);s.renk('ahsap',(92,68,48),215);s.renk('sutun',(52,74,60),140);s.renk('beyaz',(214,210,196),200);s.renk('kutu',(168,136,100),225)
s.koy('lata',duz(P2,[(112,200),(368,182.5),(369,191),(113,210)],1400,110)//2*5//4,0,0,170);s.koy('oturak',duz(P2,[(118,307),(415,275),(452,277),(150,316)],1400,160)//2*5//4,0,114,170);s.koy('tahta',duz(P2,[(600,300),(925,281),(925,291),(660,318)],1400,120),0,278,215)
V_={'v1':[(618,251),(797,241),(799,283),(622,298)],'v2':[(638,209),(787,204),(788,239),(641,249)],'v3':[(674,181),(765,177),(767,203),(676,207)],'v4':[(803,210),(851,206),(851,280),(805,286)],'v5':[(790,166),(839,164),(840,203),(791,207)],'v6':[(853,234),(907,231),(907,279),(854,281)],'v7':[(850,196),(889,193),(890,229),(852,231)]}
WH={'v1':(640,190),'v2':(560,150),'v3':(380,120),'v4':(240,340),'v5':(260,210),'v6':(260,230),'v7':(200,180)};x0=0
for k in V_: s.koy(k,duz(P2,V_[k],*WH[k]),910+x0,1700,150);x0+=WH[k][0]+4
# tarife: gerçek saatler, oyundaki trenle aynı ad
t=np.full((700,1000,3),(38,36,34),np.float32);t+=cv2.resize(rg.normal(0,1,(12,16)).astype('f'),(1000,700),interpolation=cv2.INTER_CUBIC)[...,None]*3+rg.normal(0,1.5,t.shape);B=(206,212,214)
yazi(t,'HALCYON EAST COAST RAILWAY',500,62,54,B);yazi(t,'PORT HALCYON',500,122,42,B)
for y in range(160,690,66): t[y:y+3]=B
for x in(170,600,800): t[160:690,x:x+3]=B
for i,r_ in enumerate((('No.','TO','DUE','TRACK'),('9','JACKSONVILLE','7.10','1'),('10','MIAMI','9.05','1'),('33','NIGHT HERON, NEW YORK','9.40 PM','1'),('41','CAPE HALCYON, FREIGHT','6.00','BASE'),('42','CAPE HALCYON, FUEL','NIGHT','BASE'))):
    for x,w in zip((85,385,700,900),r_): yazi(t,w,x,194+66*i,34 if len(w)<20 else 27,B if i else (120,196,226))
s.koy('tarife',np.clip(t,0,255).astype(np.uint8),2720,0,190)
k=np.zeros((620,620,3),np.float32);k[:]=(172,206,222);k+=cv2.resize(rg.normal(0,1,(14,14)).astype('f'),(620,620),interpolation=cv2.INTER_CUBIC)[...,None]*np.float32((9,7,5));yy,xx=np.mgrid[:620,:620]-310.;rr=np.hypot(yy,xx);k*=(1-.28*np.clip((rr-190)/110,0,1)**2)[...,None];k[rr>298]=(40,44,52)
for i in range(60):
    a=math.pi*2*i/60;p=[(310+q*math.sin(a),310-q*math.cos(a)) for q in((262,288) if i%5 else (250,288))];cv2.line(k,tuple(int(v) for v in p[0]),tuple(int(v) for v in p[1]),(24,26,30),3 if i%5 else 8,cv2.LINE_AA)
for i,n_ in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')):
    im=Image.new('L',(620,620));ImageDraw.Draw(im).text((310,102),n_,font=ImageFont.truetype(FS,56),fill=255,anchor='mm');m=np.array(im.rotate(-30*i,resample=Image.BICUBIC)).astype('f')[...,None]/255;k=k*(1-m)+np.float32((26,28,32))*m
yazi(k,'HALCYON',310,240,32,(40,42,48),FS);s.koy('kadran',np.clip(k,0,255).astype(np.uint8),2720,704,120)
kb=duz(P2,[(736,488),(824,488),(824,512),(736,512)],600,160);s.koy('tel',kb,1404,0,140);s.koy('alt',duz(P2,[(676,682),(718,686),(718,732),(676,728)],300,320),1404,164,150);s.koy('makine',duz(P2,[(744,545),(782,545),(782,745),(744,745)],240,1000),2470,0,130);s.koy('alu',duz(P2,[(797,535),(803,535),(803,760),(797,760)],60,700),2404,0,100)
cp=duz(P2,[(1093,640),(1207,642),(1206,768),(1093,762)],520,600);s.koy('cop',cp,1710,164,160);s.koy('copu',duz(P2,[(1168,588),(1204,600),(1206,636),(1170,628)],200,200),2234,164,160)
g=duz(P2,[(1239,512),(1371,512),(1371,769),(1239,752)],600,1100);fl=np.median(g[20:40,300:500].reshape(-1,3),0);g[8:212,130:596]=fl+rg.normal(0,2,(204,466,3));yazi(g_:=g.astype('f'),'HALCYON',365,74,66,(34,30,168),FS);yazi(g_,'ORANGE SODA',365,142,40,(34,30,168));g=np.clip(g_,0,255).astype(np.uint8);s.koy('gazoz',g,0,760,110);s.koy('gazyan',cv2.resize(g[230:900,470:590],(300,1100)),604,760,110)
s.koy('sac',duz(P4,[(384,363),(858,363),(866,384),(376,384)],1700,300),910,760,170);s.koy('celik',duz(P4,[(425,420),(432,420),(432,500),(425,500)],90,900),2614,760,140);s.koy('makas',duz(P4,[(440,404),(610,404),(610,441),(440,441)],1200,260),910,1064,140)
def tel_(P,r,ad='demir',n=6):
    P=[np.array(p,float) for p in P];R_=[]
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);a=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0));a/=np.linalg.norm(a);b=np.cross(d,a);R_.append([tuple(p+r*(a*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))) for q in range(n)])
    for A,B_ in zip(R_,R_[1:]):
        for q in range(n): s.q([A[q],B_[q],B_[(q+1)%n],A[(q+1)%n]][::-1],[s.u(ad,*z) for z in((.2,.2),(.8,.2),(.8,.8),(.2,.8))])
def yay(c,r,a0,a1,n=8,ax='xz'): return [(c[0]+(r*math.cos(math.radians(a0+(a1-a0)*i/n)) if ax=='xz' else 0),c[1]+(r*math.cos(math.radians(a0+(a1-a0)*i/n)) if ax=='yz' else 0),c[2]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def don_(i0,c,a,t=(0,0,0)):
    dondur(s,i0,c,'z',a)
    for i in range(i0,len(s.V)): s.V[i]=tuple(np.array(s.V[i])+t)
def bank(x,y,a=0):                                                            # yüzü -y'ye bakar
    i0=len(s.V);L=.92
    for j in range(5): z=.52+j*.092;yb=.17+j*.026;kutu(s,(-L,yb,z),(L,yb+.022,z+.072),{q:'lata' for q in('y-','y+','z+','z-')},'lata')
    for j in range(4): yb=-.28+j*.105;kutu(s,(-L,yb,.425),(L,yb+.088,.447),{q:'oturak' for q in('y-','y+','z+','z-')},'oturak')
    for x_ in(-.80,0,.80):
        tel_([(x_,-.30,.0),(x_,-.27,.12),(x_,-.20,.28),(x_,-.27,.41)],.018);tel_([(x_,.24,.0),(x_,.19,.13),(x_,.08,.28),(x_,.16,.42),(x_,.21,.62),(x_,.30,.99)],.018);tel_([(x_,-.20,.28),(x_,-.06,.20),(x_,.08,.28)],.014);tel_([(x_,-.28,.41),(x_,.16,.41)],.016)
        for y_ in(-.30,.24): kutu(s,(x_-.03,y_-.05,0),(x_+.03,y_+.05,.02),{},'demir')
        if x_: tel_([(x_,.22,.68),(x_,.0,.72),(x_,-.20,.70),(x_,-.29,.63),(x_,-.28,.55),(x_,-.21,.53),(x_,-.17,.58),(x_,-.21,.62)],.016)
    don_(i0,(0,0,0),a,(x,y,0))
def teker(c,r):
    tel_(yay(c,r,0,360,18),.022,n=5);tel_([(c[0],c[1]-.05,c[2]),(c[0],c[1]+.05,c[2])],.045)
    for q in range(6): a=math.radians(60*q);tel_([c,(c[0]+r*math.cos(a),c[1],c[2]+r*math.sin(a))],.013,n=4)
def araba(x,y,a):
    i0=len(s.V);kutu(s,(-1.0,-.42,.56),(1.0,.42,.66),{q:'tahta' for q in('y-','y+','z+','z-','x-','x+')},'tahta')
    for x_ in(-.68,.68):
        for y_ in(-.47,.47): teker((x_,y_,.26),.25)
        tel_([(x_,-.47,.26),(x_,.47,.26)],.02);kutu(s,(x_-.08,-.36,.28),(x_+.08,.36,.56),{},'demir')
    tel_([(-.95,-.36,.62),(-.95,-.36,1.34),(-.95,-.28,1.42),(-.95,.28,1.42),(-.95,.36,1.34),(-.95,.36,.62)],.02);tel_([(-1.0,0,.60),(-1.22,0,1.05),(-1.27,0,1.25)],.016)
    for k_,x0_,x1_,z0_,h,d in(('v1',-.86,.10,.66,.26,.50),('v2',-.78,.04,.92,.21,.44),('v3',-.62,-.06,1.13,.16,.38),('v4',.14,.44,.66,.44,.52),('v5',-.02,.40,1.12,.22,.36),('v6',.48,.86,.66,.30,.46),('v7',.46,.76,.96,.22,.32)):
        yan=(k_,.02,.05,.10,.95);kutu(s,(x0_,-d/2,z0_),(x1_,d/2,z0_+h),{'y-':k_,'y+':k_,'x-':yan,'x+':yan,'z+':(k_,.25,.05,.75,.14)},'kutu')
    don_(i0,(0,0,0),a,(x,y,0))
def tahta_(x,y,a):
    i0=len(s.V);kutu(s,(-.86,-.03,1.02),(.86,.03,2.22),{'y-':'tarife','y+':'tarife'},'ahsap')
    for q in(((-.92,-.05,.96),(.92,.05,1.03)),((-.92,-.05,2.21),(.92,.05,2.29)),((-.93,-.05,.96),(-.86,.05,2.29)),((.86,-.05,.96),(.93,.05,2.29))): kutu(s,*q,{},'ahsap')
    for sg in(-1,1):
        kutu(s,(sg*1.0-.045,-.045,0),(sg*1.0+.045,.045,1.75),{},'ahsap');kutu(s,(sg*1.0-.05,-.34,0),(sg*1.0+.05,.34,.08),{},'ahsap');[tel_([(sg*1.0,q*.30,.08),(sg*1.0,0,.42)],.03,'ahsap',4) for q in(-1,1)]
    don_(i0,(0,0,0),a,(x,y,0))
def kulube(x,y,a):
    i0=len(s.V);w=.46
    for x_ in(-w,w):
        for y_ in(-w,w): kutu(s,(x_-.035,y_-.035,0),(x_+.035,y_+.035,2.12),{q:'alu' for q in('x-','x+','y-','y+')},'alu')
    kutu(s,(-w-.05,-w-.05,2.08),(w+.05,w+.05,2.30),{q:'tel' for q in('x-','x+','y-','y+')},'alt');kutu(s,(-w-.08,-w-.08,2.30),(w+.08,w+.08,2.35),{q:('alt',.1,.2,.9,.6) for q in('x-','x+','y-','y+','z+')},'alt');kutu(s,(-w,-w,0),(w,w,.04),{},'galv')
    for z in(.72,1.40):
        for q in(((-w,-w-.02,z),(-w+.03,w,z+.05)),((w-.03,-w-.02,z),(w,w,z+.05)),((-w,w-.03,z),(w,w,z+.05))): kutu(s,*q,{},'galv')
    for q in(((-w-.01,-w,.10),(-w+.02,w,.70)),((w-.02,-w,.10),(w+.01,w,.70)),((-w,w-.02,.10),(w,w+.01,.70))): kutu(s,*q,{k_:'alt' for k_ in('x-','x+','y-','y+')},'alt')
    kutu(s,(-.17,w-.24,.55),(.17,w-.02,1.95),{'y-':'makine'},'demir');kutu(s,(-w,w-.30,1.00),(w,w-.03,1.03),{},'galv')
    kutu(s,(w-.10,-w-.50,.05),(w-.06,-w,2.02),{},'galv') if 0 else None;don_(i0,(0,0,0),a,(x,y,0))
def cop(x,y,a):
    i0=len(s.V);kutu(s,(-.25,-.25,.08),(.25,.25,.72),{q:'cop' for q in('x-','x+','y-','y+')},'copu');[kutu(s,(q*.21-.03,r_*.21-.03,0),(q*.21+.03,r_*.21+.03,.08),{},'copu') for q in(-1,1) for r_ in(-1,1)];p=yay((0,-.25,.76),.25,0,180,10)
    for A,B_ in zip(p,p[1:]): s.q([(A[0],-.25,A[2]),(B_[0],-.25,B_[2]),(B_[0],.25,B_[2]),(A[0],.25,A[2])][::-1],[s.u('copu',*z) for z in((.1,.1),(.9,.1),(.9,.9),(.1,.9))]);s.q([(A[0],.25,A[2]),(B_[0],.25,B_[2]),(0,.25,.72),(0,.25,.72)],[s.u('copu',.5,.5)]*4)
    don_(i0,(0,0,0),a,(x,y,0))
def gazoz(x,y,a): i0=len(s.V);kutu(s,(-.40,-.34,0),(.40,.34,1.72),{'y-':'gazoz','x-':'gazyan','x+':'gazyan','y+':'gazyan'},'beyaz');don_(i0,(0,0,0),a,(x,y,0))
def sundurma(x,y):
    """14,4 m; üç sütun, kelebek değil beşik çatı, makas ve dört küre lamba"""
    L=7.2
    for x_ in(-5.6,0,5.6):
        kutu(s,(x+x_-.13,y-.13,0),(x+x_+.13,y+.13,3.55),{q:'celik' for q in('x-','x+','y-','y+')},'sutun');kutu(s,(x+x_-.24,y-.24,0),(x+x_+.24,y+.24,.05),{},'sutun')
        for sg in(-1,1): tel_([(x+x_,y+sg*.12,2.50),(x+x_,y+sg*.55,2.95),(x+x_,y+sg*1.15,3.12),(x+x_,y+sg*1.75,3.12)],.055,'sutun');kutu(s,(x+x_-.05,y+(-1.95 if sg<0 else .1),3.10),(x+x_+.05,y+(-.1 if sg<0 else 1.95),3.22),{},'sutun');tel_([(x+x_,y+sg*.12,3.52),(x+x_,y+sg*1.9,3.20)],.04,'sutun')
    for z in(2.72,3.42): kutu(s,(x-5.6,y-.04,z),(x+5.6,y+.04,z+.09),{},'sutun')
    for i in range(8):
        a=x-5.6+1.4*i;tel_([(a,y,2.8),(a+1.4,y,3.42)],.022,'sutun',4);tel_([(a,y,3.42),(a+1.4,y,2.8)],.022,'sutun',4)
    n=48
    for sg in(-1,1):
        for i in range(n):
            a=x-L+2*L*i/n;b=a+L/n;c=a+2*L/n
            for p,q,hp,hq in((a,b,0,.028),(b,c,.028,0)):
                Q=[(p,y,3.92+hp),(q,y,3.92+hq),(q,y+sg*2.05,3.36+hq),(p,y+sg*2.05,3.36+hp)];u_=lambda v,w_:s.u('sac',(v-(x-L))/(2*L),w_);U=[u_(p,0),u_(q,0),u_(q,1),u_(p,1)];s.q(Q[::-1] if sg<0 else Q,U[::-1] if sg<0 else U) if 0 else s.q(Q[::sg],U[::sg]);s.q([(v[0],v[1],v[2]-.02) for v in Q[::-sg]],U[::-sg])
        kutu(s,(x-L,y+sg*2.05-.05,3.22),(x+L,y+sg*2.05+.05,3.37),{},'sutun')
    for x_ in(-2.8,2.8):
        for sg in(-1,1):
            c=(x+x_,y+sg*.95,2.72);tel_([(c[0],c[1],3.12),(c[0],c[1],2.86)],.018);r=.13
            for i in range(6):
                for j in range(10):
                    f=lambda i,j:(c[0]+r*math.sin(math.pi*i/6)*math.cos(2*math.pi*j/10),c[1]+r*math.sin(math.pi*i/6)*math.sin(2*math.pi*j/10),c[2]+r*math.cos(math.pi*i/6));s.q([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)],[s.u('beyaz',.5,.5)]*4)
bank(-7.9,-.55);bank(-1.4,-.55);bank(4.4,-.55);bank(7.4,-.55) if 0 else None;bank(-22,-4.0);bank(-29,-4.0);bank(22,-4.0);bank(29,-4.0)
araba(9.1,-1.5,.12);araba(16.5,-4.6,-.5);tahta_(-13.0,-3.4,.0);kulube(12.3,-.9,0);cop(-10.9,-3.2,0);cop(11.0,-3.25,0);gazoz(-9.55,-.42,0)
sundurma(-25.6,-4.55);sundurma(25.6,-4.55)
# saat: sundurma ayağına asılı, iki yüzlü; ibreler ayrı
SA=(2.95,-3.62,2.62);tel_([(SA[0],-2.80,3.14),(SA[0],-4.02,3.14)],.022);tel_([(SA[0],-2.82,2.62),(SA[0],-3.0,2.92),(SA[0],-3.28,3.12)],.016);tel_([(SA[0],-3.62,3.16),(SA[0],-3.62,2.92)],.02);kutu(s,(SA[0]-.03,-2.84,2.5),(SA[0]+.03,-2.77,3.3),{},'demir');n=28;r=.33
for i in range(n):
    a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;p=lambda a,x_,r_:(SA[0]+x_,SA[1]+r_*math.sin(a),SA[2]+r_*math.cos(a));s.q([p(a,-.075,r),p(b,-.075,r),p(b,.075,r),p(a,.075,r)],[s.u('demir',.5,.5)]*4);s.q([p(a,-.075,r),p(b,-.075,r),p(b,.075,r),p(a,.075,r)][::-1],[s.u('demir',.5,.5)]*4)
    for x_,t_ in((.06,1),(-.06,-1)): U=[s.u('kadran',.5+t_*.5*q*math.sin(w),.5-.5*q*math.cos(w)) for q,w in((0,a),(1,a),(1,b),(0,b))];Q=[p(a,x_,0),p(a,x_,.305),p(b,x_,.305),p(b,x_,0)];s.q(Q[::-t_],U[::-t_])
s.yaz('SM_HV_MkDmEsya');print('saat',SA)
for ad,L,w in(('MkDmAkrep',.17,.020),('MkDmYelk',.265,.013)):
    s=bas(ad,512)
    for x_,t_ in((.068 if 'Ak' in ad else .072,1),(-.068 if 'Ak' in ad else -.072,-1)): Q=[(x_,-w*.5,-.05),(x_,w*.5,-.05),(x_,w*.35,L),(x_,-w*.35,L)];s.q(Q[::t_],[s.u('lastik',.5,.5)]*4)
    s.yaz('SM_HV_'+ad)
