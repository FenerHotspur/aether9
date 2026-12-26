# HUEY'NİN İÇİ (sahibin resimleri, Paketler_2612/arac_kiti/04-09): kabuk, camların çerçeveleri, gösterge tahtası, orta ve üst konsol, koltuklar, asker sırası, yorgan duvar, oluklu zemin.
# -> Paket/Dis/SM_DV_HueyIc.fbx, SM_DV_Huey{Ibre,Kart,Top,Cubuk,Kol}.fbx, T_DV_HueyIc.png; kadran yerleri /tmp/t/hy_kadran.json (A9ExpeditionHeli.cpp Dials ile aynı).   python3 Tools/a9_hy_ic.py
# Panel yüzü resmin kendisidir (önden, düz); kadran yazıları bozuk olduğundan yeniden çizildi, ibreler oyunda gerçek değeri gösterir. Eksen a9_hv_huey.py ile aynı: x=0 rotor, z=0 yer, +Y sol.
import sys,json;sys.argv=['x','hic']
s_=open('/home/claude/aether9/Tools/a9_hv_ucak.py',encoding='utf-8').read();exec(s_[:s_.index("def avci()")]);K=R_+'Paket/Dis/'
from PIL import Image,ImageDraw,ImageFont
FT=lambda b,k='600':ImageFont.truetype('/root/.fonts/barlow-condensed-latin-%s-normal.ttf'%k,int(b))
AS=R_+'Paketler_2612/arac_kiti/asil/';s=Is('HueyIc',4096,4096);s.im=[0,3976]
gn=lambda h,w,q:(lambda t:t/(t.std()+1e-6))(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),q))
for z in(('koyu',(14,14,15),200),('siyah',(26,27,28),150),('lastik',(24,24,25),225),('celik',(118,122,122),95),('alum',(150,152,148),80),('gri',(92,100,98),150),('zeytin',(84,88,62),170),('bez',(98,98,66),232),('kayis',(82,84,56),225),('kirmizi',(168,28,20),110),('sari',(208,164,44),120),('kemik',(214,208,190),140),('pirinc',(160,124,64),90),('turuncu',(196,84,40),200),('nikel',(176,178,174),60)): s.renk(*z)
# ---- yüzeyler
def yorgan(h,w,c,ad,x,y,ad_=96):                                              # baklava dikişli yalıtım: 9,6 cm'lik baklava, dikişte çöker, ortada şişer
    yy,xx=np.mgrid[:h,:w].astype('f');a=(xx+yy)/ad_*math.sqrt(.5)*1.;b=(xx-yy)/ad_*math.sqrt(.5);da=np.abs(a-np.round(a));db=np.abs(b-np.round(b));H=np.minimum(da,db);k=1-np.exp(-(H/.10)**1.4);t=.62+.46*k
    gx=cv2.Sobel(k,cv2.CV_32F,0,1,ksize=3);t=t-np.clip(gx,-.5,.5)*.16;ik=(H<.018)&((np.floor((xx-yy if 1 else xx)/5)%2)<1);t[ik]*=1.45
    t*=1+.05*gn(h,w,1.2)+.07*gn(h,w,30)+.04*gn(h,w,8);kir=np.clip(gn(h,w,46)*.5-.35,0,1)[...,None]*.5;T=np.float32(c[::-1])*t[...,None];s.koy(ad,T*(1-kir)+np.float32((34,42,46))*kir,x,y,238)
yorgan(1000,1000,(104,104,72),'yorgan',0,0);yorgan(700,700,(112,112,80),'tavan',1010,0,84)
def zemin_():                                                                  # oluklu zemin: uzunlamasına kabartma, sürtünmeden alüminyuma açılmış sırt, halka yuvaları
    h,w=700,1100;yy,xx=np.mgrid[:h,:w].astype('f');T=np.float32((62,84,80))*np.ones((h,w,1),'f');A=np.full((h,w),165.,'f')
    v=((yy-20)%70)/70;u=((xx+((yy-20)//70%2)*0)%550);on=(u>30)&(u<520);d=np.abs(v-.5)*70;r=np.where(on,np.clip((16-d)/5,0,1),0);T*=(1+.16*r-.35*np.exp(-((d-17)/2.4)**2)*on*np.where(v>.5,1,-.35))[...,None]
    par=np.clip(gn(h,w,9)*.5+gn(h,w,60)*.7+.25,0,1)*r;T=T*(1-par[...,None]*.85)+np.float32((158,162,158))*par[...,None]*.85;A-=80*par
    for i in range(0,w,550): T[:,i:i+3]*=.45
    kir=np.clip(gn(h,w,22)*.4+gn(h,w,70)*.5-.1,0,1)[...,None]*.6;T=T*(1-kir)+np.float32((30,38,42))*kir;T*=(1+.05*gn(h,w,1.))[...,None]
    im=Image.fromarray(np.clip(T,0,255).astype('uint8'));dr=ImageDraw.Draw(im)
    for cx,cy in((275,195),(825,195),(275,545),(825,545),(550,370)): dr.rounded_rectangle((cx-38,cy-26,cx+38,cy+26),16,fill=(26,32,33),outline=(120,126,124),width=5);dr.arc((cx-20,cy-14,cx+20,cy+16),0,360,fill=(150,156,154),width=6)
    s.koy('zemin',np.asarray(im).astype('f'),1720,0,1);x,y,_,_=s.Y['zemin'];s.A[y:y+h,x:x+w,3]=np.clip(A+45*kir[...,0],40,245)
zemin_()
def sac(ad,x,y,h,w,c,per=46,a=165):                                             # perçinli gövde sacı
    T=np.float32(c[::-1])*(1+.035*gn(h,w,1.2)+.05*gn(h,w,26))[...,None]
    for i in range(per,w,per*4): T[:,i:i+2]*=.62
    for i in range(per,h,per*4): T[i:i+2]*=.62
    dr=np.zeros((h,w),'f')
    for i in range(per,h,per*4):
        for j in range(12,w,22): cv2.circle(dr,(j,i-9),3,1.,-1)
    for j in range(per,w,per*4):
        for i in range(12,h,22): cv2.circle(dr,(j-9,i),3,1.,-1)
    T*=(1+.20*dr-.22*np.roll(dr,2,0)*(dr<.5))[...,None];so=np.clip(gn(h,w,3)*.8+gn(h,w,40)*.8-2.0,0,1)[...,None];T=T*(1-so)+np.float32((150,154,150))*so;ak=np.clip(cv2.GaussianBlur(rg.normal(0,1,(1,w)).astype('f'),(0,0),5)*4-.8,0,1)[...,None]*np.linspace(.0,.5,h)[:,None,None];s.koy(ad,T*(1-ak*.5),x,y,a)
sac('sac',0,1010,600,1000,(96,104,98));sac('sacz',1010,1010,600,900,(88,94,76))
# ---- gösterge tahtası: resmin yüzü, kadranlar yeniden
I=cv2.imread(AS+'05_huey_panel_kumanda.jpg')[225:575,75:815];Q=3;PN=cv2.resize(I,None,fx=Q,fy=Q,interpolation=cv2.INTER_CUBIC);ph,pw=PN.shape[:2]
PN=np.clip(PN.astype('f')*1.25,0,255).astype('uint8');im=Image.fromarray(PN[:,:,::-1]);d=ImageDraw.Draw(im);BG=(30,31,33);YZ=(226,224,206)
for x0,y0,x1,y1 in((231,77,273,92),(500,76,543,91),(613,284,684,334),(456,316,498,328),(232,272,278,282)): d.rectangle((x0*Q,y0*Q,x1*Q,y1*Q),fill=(33,34,36))
def yz(x,y,t,b=15,c=YZ,a='mm',k='600'): d.text((x*Q,y*Q),t,font=FT(b*Q/3,k),fill=c,anchor=a)
yz(252,84.5,'CAPE 204',22);yz(521,84,'FIRE  -  PULL',16);yz(640,300,'INVERTER',17);yz(640,326,'MAIN      SPARE',14);yz(676,300,'LAMPS',14);yz(477,322,'START GEN',16);yz(255,277,'LIMITS',16)
UY=('ENG OIL','FUEL FLTR','CHIP DET','HYD','DC GEN','DOOR','XMSN OIL','FUEL LOW','ENG ICE','AC INV','EXT PWR','SPARE','XMSN HOT','FUEL BST','ENG CHIP','IFF','AUX','SPARE')
for i,t in enumerate(UY): c,r_=i%6,i//6;xa,ya=299+c*23.6,64.5+r_*13.2;d.rectangle((xa*Q+3,ya*Q+3,(xa+22.4)*Q,(ya+12)*Q),fill=(46,26,20) if r_<2 else (40,38,22),outline=(12,12,12));d.text(((xa+11.4)*Q,(ya+6.2)*Q),t,font=FT(13),fill=(150,96,74) if r_<2 else (146,136,82),anchor='mm')
KD=[]                                                                          # ad, merkez px, yarıçap px, başlangıç ve bitiş açısı (saat yönünde, 0 tepe), en az, en çok
def kadran(ad,x,y,r,a0,a1,v0,v1,et,bas,ust,alt='',yay=(),kucuk=5,fmt='%g',tam=False):
    cx,cy,R=x*Q,y*Q,r*Q;d.ellipse((cx-R-7,cy-R-7,cx+R+7,cy+R+7),fill=(58,58,58));d.ellipse((cx-R-4,cy-R-4,cx+R+4,cy+R+4),fill=(16,16,17));d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(20,21,22))
    A=lambda v:math.radians(a0+(a1-a0)*(v-v0)/(v1-v0)-90);P=lambda v,k:(cx+math.cos(A(v))*R*k,cy+math.sin(A(v))*R*k)
    for va,vb,c in yay: d.arc((cx-R*.95,cy-R*.95,cx+R*.95,cy+R*.95),math.degrees(A(va)),math.degrees(A(vb)),fill=c,width=int(max(R*.07,3)))
    n=len(et)
    for i,v in enumerate(et):
        d.line((*P(v,.95),*P(v,.76)),fill=YZ,width=int(max(R*.035,2)));e=bas[i] if bas else fmt%v
        if e!='': d.text(P(v,.58),e,font=FT(R*.27),fill=YZ,anchor='mm')
        if i<n-1:
            for k in range(1,kucuk): vv=v+(et[i+1]-v)*k/kucuk;d.line((*P(vv,.95),*P(vv,.86)),fill=YZ,width=max(int(R*.018),1))
    if tam and kucuk>1:
        for k in range(1,kucuk): vv=et[-1]+(v1-et[-1])*k/kucuk;d.line((*P(vv,.95),*P(vv,.86)),fill=YZ,width=max(int(R*.018),1))
    d.text((cx,cy-R*.27),ust,font=FT(R*.17),fill=YZ,anchor='mm')
    if alt: d.text((cx,cy+R*.33),alt,font=FT(R*.16),fill=(196,194,176),anchor='mm')
    KD.append(dict(ad=ad,x=x,y=y,r=r,a0=a0,a1=a1,v0=v0,v1=v1))
YE,SA,KI=(66,132,70),(196,160,40),(176,36,26)
for t,(xh,xy,xv,x2) in(('L',(87,254,254,170)),('R',(478,652,652,565))):
    kadran('hiz'+t,xh,143,33,0,330,0,140,range(0,141,20),None,'AIRSPEED','KNOTS',((0,60,SA),(60,124,YE),(124,126,KI)),4)
    kadran('irtifa'+t,xy,143 if t=='L' else 145,33,0,360,0,1000,range(0,1000,100),list('0123456789'),'ALT','100 FEET',(),5,tam=True)
    kadran('dusey'+t,xv,229,33,-90-160,-90+160,-3000,3000,(-3000,-2000,-1000,0,1000,2000,3000),('3','2','1','0','1','2','3'),'CLIMB','1000 FT/MIN',(),5)
    for (px,py),n_ in(((x2,143),'ufuk'),((x2,229 if t=='L' else 237),'yon')):                       # ufuk ve pusula: dönen parça ayrı; yuvası karartılır
        R=33*Q;cx,cy=px*Q,py*Q;d.ellipse((cx-R-6,cy-R-6,cx+R+6,cy+R+6),fill=(54,54,55));d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(10,10,11));KD.append(dict(ad=n_+t,x=px,y=py,r=33,a0=0,a1=360,v0=0,v1=360))
cx,cy,R=90*Q,229*Q,33*Q;d.ellipse((cx-R-7,cy-R-7,cx+R+7,cy+R+7),fill=(58,58,58));d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(20,21,22));d.rounded_rectangle((cx-66,cy+14,cx+66,cy+44),14,fill=(206,204,190));d.line((cx-17,cy+14,cx-17,cy+44),fill=(20,20,20),width=3);d.line((cx+17,cy+14,cx+17,cy+44),fill=(20,20,20),width=3)
for a in(-28,0,28): q_=math.radians(a-90);d.line((cx+math.cos(q_)*R*.92,cy+math.sin(q_)*R*.92,cx+math.cos(q_)*R*.72,cy+math.sin(q_)*R*.72),fill=YZ,width=7)
d.text((cx,cy+66),'TURN',font=FT(15),fill=YZ,anchor='mm');KD.append(dict(ad='donus',x=90,y=229,r=33,a0=-60,a1=60,v0=-6,v1=6))
S_=dict(yay=(),kucuk=5)
kadran('tork',345,138,22,-135,135,0,60,range(0,61,10),None,'TORQUE','PSI',((0,50,YE),(50,51.5,KI)),5);kadran('rotor',402,138,22,-135,135,0,400,range(0,401,100),('0','1','2','3','4'),'ROTOR','RPM x100',((294,324,YE),(338,344,KI)),5)
kadran('n1',345,194,22,-135,135,0,110,(0,20,40,60,80,100),None,'GAS PROD','% RPM',((40,101,YE),(101,103,KI)),4);kadran('egt',402,194,22,-135,135,0,1000,(0,200,400,600,800,1000),('0','2','4','6','8','10'),'EXH TEMP','C x100',((400,610,YE),(610,625,KI)),4)
kadran('yagb',345,250,22,-135,135,0,100,range(0,101,25),None,'OIL PRESS','PSI',((60,100,YE),),5);kadran('yagi',402,250,22,-135,135,-50,150,(-50,0,50,100,150),None,'OIL TEMP','C',((0,93,YE),),5)
kadran('yakit',345,305,22,-135,135,0,1400,(0,350,700,1050,1400),('0','35','70','105','140'),'FUEL','LBS x10',((0,185,SA),),5);kadran('volt',402,305,22,-135,135,0,30,range(0,31,5),None,'DC VOLTS','V',((26,29,YE),),5)
cx,cy,R=565*Q,309*Q,19*Q;KD_=KD[:];kadran('saat',565,309,19,0,360,0,12,range(0,12,3),('12','3','6','9'),'','CLOCK',(),3,tam=True)
pn=np.asarray(im)[:,:,::-1].astype('f');s.koy('panel',pn,0,1620,1);x,y,w,h=s.Y['panel'];s.A[y:y+h,x:x+w,3]=np.clip(180-(pn.mean(2)-40)*.35,70,200)
# ---- orta ve üst konsol: modül modül, okunur yazılı
def modul(dr,x,y,w,h,ad): dr.rectangle((x+2,y+2,x+w-2,y+h-2),fill=(34,35,37),outline=(12,12,13),width=3);[dr.ellipse((a-6,b-6,a+6,b+6),fill=(96,88,66),outline=(14,14,14)) for a in(x+16,x+w-16) for b in(y+16,y+h-16)];dr.text((x+w/2,y+17),ad,font=FT(20),fill=YZ,anchor='mm')
DU=[]                                                                          # düğmeler: (konsol, u, v, tür)
im=Image.new('RGB',(720,1300),(26,27,28));dr=ImageDraw.Draw(im)
for i,(l,r_) in enumerate((('CAUTION TEST','HYD CONTROL'),('UHF COMM','INTERCOM'),('VHF COMM','VHF NAV'),('ADF','FM HOMING'),('TRANSPONDER','FORCE TRIM'),('ENGINE GOV','FUEL'),('CARGO RELEASE','RESCUE HOIST'))):
    for j,t in enumerate((l,r_)):
        x,y,w,h=8+j*354,8+i*184,350,180;modul(dr,x,y,w,h,t);u=lambda a,b:((x+a)/720,(y+b)/1300)
        if t in('UHF COMM','VHF COMM','VHF NAV','ADF','FM HOMING','TRANSPONDER'):
            dr.rounded_rectangle((x+95,y+38,x+255,y+76),6,fill=(12,10,8),outline=(80,80,78),width=2);dr.text((x+175,y+57),{'UHF COMM':'259.70','VHF COMM':'121.50','VHF NAV':'113.20','ADF':'540','FM HOMING':'40.50','TRANSPONDER':'1 2 0 4'}[t],font=FT(32),fill=(232,196,120),anchor='mm');[DU.append(('o',*u(a,122),'d')) for a in(70,175,280)];[dr.text((x+a,y+162),q,font=FT(15),fill=YZ,anchor='mm') for a,q in((70,'VOL'),(175,'TUNE'),(280,'MODE'))]
        else: [DU.append(('o',*u(a,100),'s')) for a in(70,140,210,280)];[dr.text((x+a,y+58),'ON',font=FT(15),fill=YZ,anchor='mm') for a in(70,140,210,280)];[dr.text((x+a,y+146),q,font=FT(15),fill=YZ,anchor='mm') for a,q in zip((70,140,210,280),{'CAUTION TEST':('TEST','RESET','BRT','DIM'),'HYD CONTROL':('SYS 1','SYS 2','ALT','OFF'),'INTERCOM':('1','2','3','PVT'),'FORCE TRIM':('TRIM','SAS','HDG','OFF'),'ENGINE GOV':('AUTO','EMER','DE-ICE','IDLE'),'FUEL':('MAIN','L BST','R BST','XFER'),'CARGO RELEASE':('ARM','SAFE','HOOK','OFF'),'RESCUE HOIST':('PWR','CUT','UP','DOWN')}[t])]
s.koy('konsol',np.asarray(im)[:,:,::-1].astype('f')*(1+.04*gn(1300,720,2)[...,None]),2230,1010,165)
im=Image.new('RGB',(900,800),(34,35,36));dr=ImageDraw.Draw(im);dr.line((450,10,450,790),fill=(10,10,10),width=4)
SI=(('DC CIRCUIT BREAKERS',('RADIO','IFF','ICS','LTS','PITOT','HOIST')),('ENGINE',('IGN','START','GOV','OIL','CHIP','FIRE')),('INSTRUMENTS',('ATT','HDG','TURN','FUEL','EGT','VOLT')),('LIGHTS',('PANEL','DOME','POS','ANTI-COL','LANDING','SEARCH')),('ELECTRICAL',('BAT','MAIN GEN','STBY GEN','INV','NON-ESS','EXT')))
for j in(0,1):
    for i,(b,E_) in enumerate(SI):
        y=16+i*156;x0=20+j*440;dr.rectangle((x0,y,x0+410,y+144),outline=(120,118,106),width=2);dr.text((x0+205,y+16),b if j==0 else b+(' 2' if i<3 else ''),font=FT(19),fill=YZ,anchor='mm')
        for k,e in enumerate(E_): xx=x0+38+k*67;dr.text((xx,y+126),e,font=FT(14),fill=YZ,anchor='mm');DU.append(('t',xx/900,(y+76)/800,'b' if i<3 else 's'))
s.koy('ustk',np.asarray(im)[:,:,::-1].astype('f')*(1+.04*gn(800,900,2)[...,None]),2960,1010,165)
# pusula kartı ve ufuk topu
im=Image.new('RGB',(512,512),(16,16,17));dr=ImageDraw.Draw(im)
for a in range(0,360,5):
    q_=math.radians(a-90);k=.80 if a%30==0 else .86 if a%10==0 else .90;dr.line((256+math.cos(q_)*250*.97,256+math.sin(q_)*250*.97,256+math.cos(q_)*250*k,256+math.sin(q_)*250*k),fill=YZ,width=5 if a%30==0 else 3)
    if a%30==0:
        t=Image.new('L',(90,90),0);ImageDraw.Draw(t).text((45,45),{0:'N',90:'E',180:'S',270:'W'}.get(a,str(a//10)),font=FT(58),fill=255,anchor='mm');t=t.rotate(-a,resample=3);im.paste(YZ,(int(256+math.cos(q_)*158-45),int(256+math.sin(q_)*158-45)),t)
s.koy('kart',np.asarray(im)[:,:,::-1].astype('f'),2830,0,160)
im=Image.new('RGB',(1024,512),(74,138,186));dr=ImageDraw.Draw(im);dr.rectangle((0,256,1024,512),fill=(72,50,34));dr.line((0,256,1024,256),fill=(236,232,220),width=6)
for p in(10,20,30):
    for g_ in(1,-1): y=256-g_*p*512/180;w_={10:34,20:52,30:70}[p];[dr.line((c-w_,y,c+w_,y),fill=(236,232,220),width=4) for c in(512,)]
s.koy('top',np.asarray(im)[:,:,::-1].astype('f'),2830,520,90)
im=Image.new('RGB',(700,110),(206,204,192));dr=ImageDraw.Draw(im);dr.text((350,38),'CAPE HALCYON  RECOVERY',font=FT(50),fill=(40,40,40),anchor='mm');dr.text((350,86),'ARMOR PLATE  -  DO NOT REMOVE',font=FT(30),fill=(40,40,40),anchor='mm')
L_=np.asarray(im).astype('f').mean(2)[...,None]/206;s.koy('koltukyazi',np.float32((98,100,92))*(1-(1-L_)*0)+np.float32((110,110,104))*0+(1-L_)*np.float32((112,116,120)),3350,0,150)
# ---- yardımcılar
c_=lambda ad,a=.5,b=.5:s.u(ad,a,b)
def kutu(m,b,ad,R=None,uvf=None):
    x,y,z=(k/2 for k in b);C=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];C=[tuple(np.array(m)+(np.array(p)@R.T if R is not None else np.array(p))) for p in C]
    for i,(f,(u_,v_)) in enumerate((((0,3,2,1),(1,0)),((4,5,6,7),(1,0)),((0,1,5,4),(0,2)),((1,2,6,5),(1,2)),((2,3,7,6),(0,2)),((3,0,4,7),(1,2)))): 
        P=[C[k] for k in f];s.q(P,[uvf(p,i) if uvf else c_(ad,*((a,b_))) for p,(a,b_) in zip(P,((.2,.8),(.8,.8),(.8,.2),(.2,.2)))])
def ry(a): return np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
def duvar(fn,U,W,ad,delik=(),olc=(1.,1.),ters=False):                          # fn(u,w)->nokta; U,W dilimleri; delik: (u0,u1,w0,w1)
    for i in range(len(U)-1):
        for j in range(len(W)-1):
            a,b=(U[i]+U[i+1])/2,(W[j]+W[j+1])/2
            if any(d0<a<d1 and e0<b<e1 for d0,d1,e0,e1 in delik): continue
            P=[(U[i],W[j]),(U[i+1],W[j]),(U[i+1],W[j+1]),(U[i],W[j+1])];ox,oy=math.floor(U[i]/olc[0]+1e-6),math.floor(W[j]/olc[1]+1e-6)
            Z=[c_(ad,p/olc[0]-ox,1-(q_/olc[1]-oy)) for p,q_ in P];N=[fn(*p) for p in P];s.q(N[::-1] if ters else N,Z[::-1] if ters else Z)
def kes(a,b,h,ek=()): return sorted(set([round(v,4) for v in list(np.arange(a,b-1e-6,h))+[b]+[e for e in ek if a<e<b]]))
G=[(542,.42),(556,.74),(576,.98),(600,1.12),(620,1.21),(640,1.26),(670,1.29),(720,1.30),(870,1.30),(910,1.28)];yan=lambda x:float(np.interp(843-x*69.2,[g[0] for g in G],[g[1] for g in G]))-.05
F0,TV=1.18,3.03;tz=lambda y:TV-.075*y*y
# zemin, tavan, yanlar, arka duvar
duvar(lambda x,y:(x,min(max(y,-yan(x)),yan(x)),F0),kes(-.55,3.55,.275),kes(-1.25,1.25,.25),'zemin',(),(2.2,1.4))
duvar(lambda x,y:(x,min(max(y,-yan(x)),yan(x)),tz(y)),kes(-.55,2.42,.25),kes(-1.25,1.25,.25),'tavan',(),(1.25,1.25),True)
KP=((2.24,3.05,1.88,2.72),(1.40,1.78,1.86,2.56),(.24,1.02,1.86,2.56))              # ön kapı, küçük, büyük cam
yn=lambda x,z,g:g*(yan(x)-.13*max(0,(z-2.55)/.5)**2-.06*max(0,(1.55-z)/.4)**2)
def cerceve(g,KAPI=False):
    for (a,b,c,d_),r_ in zip(KP[:1] if g<0 and not KAPI else KP[1:] if KAPI else KP,(.03,.022,.022) if not KAPI else (.022,.022)):                              # cam çerçeveleri ve lastiği
        P=[(a,c),(b,c),(b,d_),(a,d_)] if a>2 else [(a,c),(b,c),(b,d_),(a,d_)];P=[(a,c),(b if a<2 else b,c),(b if a<2 else 2.62,d_),(a,d_)] if a>2 else P
        Pk=[];n=4
        for i,(px,pz) in enumerate(P):
            q0,q1=np.array(P[i-1]),np.array(P[(i+1)%4]);p=np.array((px,pz));e0=(q0-p)/np.linalg.norm(q0-p)*.09;e1=(q1-p)/np.linalg.norm(q1-p)*.09
            K_=[(1-t)**2*(p+e0)+2*t*(1-t)*p+t*t*(p+e1) for t in np.linspace(0,1,n)];o3=lambda v:(v[0],yn(v[0],v[1],g),v[1])
            for v,w in zip(K_,K_[1:]): s.q([o3(p),o3(v),o3(w)],[c_('sac',.3,.5),c_('sac',.32,.5),c_('sac',.32,.52)])      # köşe dolgusu
            for t in np.linspace(0,1,n): Pk.append((1-t)**2*(p+e0)+2*t*(1-t)*p+t*t*(p+e1))
        Pk.append(Pk[0]);s.boru([(p[0],yn(p[0],p[1],g)-g*.012,p[1]) for p in Pk],r_,'gri',7);s.boru([(p[0],yn(p[0],p[1],g)-g*.036,p[1]) for p in Pk],.009,'lastik',5)
for g in(1,-1):
    duvar(lambda x,z:(x,yn(x,z,g),z),kes(-.55,3.55,.25,[k for q_ in KP for k in q_[:2]]+[.02,2.02]),kes(F0,2.96,.2,[k for q_ in KP for k in q_[2:]]),'sac',KP+((3.05,3.6,1.88,3.0),)+(((.02,2.02,F0,2.97),) if g<0 else ()),(1.6,1.0),g<0)
    cerceve(g)
    # ön kapının eğik ön üst köşesi sacla kapanır
    s.q([(3.05,yn(3.05,1.88,g),1.88),(3.05,yn(3.05,2.72,g),2.72),(2.62,yn(2.62,2.72,g),2.72)][::g],[c_('sac',.2,.8),c_('sac',.2,.2),c_('sac',.5,.2)][::g])
    s.boru([(2.42,yn(2.42,1.88,g)-g*.02,1.88),(2.42,yn(2.42,2.72,g)-g*.02,2.72)],.016,'gri',6)
    kutu((2.09,g*1.17,2.1),(.12,.10,1.84),'sac');kutu((-.02,g*1.18,2.1),(.09,.08,1.84),'sac')
    s.boru([(2.02,g*1.15,1.95),(2.02,g*1.10,1.97),(2.02,g*1.10,2.25),(2.02,g*1.15,2.27)],.013,'alum',7)
duvar(lambda y,z:(-.55,y,z),kes(-1.25,1.25,.25),kes(F0,TV,.23),'yorgan',(),(1.25,1.25),True)
# şanzıman çıkıntısı: yorgan kaplı
KS=[(-.55,.40,1.45,2.35),(-.42,.40,1.45,2.35),(-.30,.33,1.55,2.22),(-.26,.20,1.7,2.05)]
for (x0,w0,a0,b0),(x1,w1,a1,b1) in zip(KS,KS[1:]):
    A=[(x0,-w0,a0),(x0,w0,a0),(x0,w0,b0),(x0,-w0,b0)];B=[(x1,-w1,a1),(x1,w1,a1),(x1,w1,b1),(x1,-w1,b1)]
    for k in range(4): e=(k+1)%4;s.q([A[k],A[e],B[e],B[k]],[c_('yorgan',.1+.5*(p[1]+.4),.1+.5*(p[2]-1.4)+.1*(p[0]+.55)) for p in(A[k],A[e],B[e],B[k])])
s.q([(KS[-1][0],-.2,1.7),(KS[-1][0],.2,1.7),(KS[-1][0],.2,2.05),(KS[-1][0],-.2,2.05)],[c_('yorgan',a,b) for a,b in((.3,.6),(.5,.6),(.5,.4),(.3,.4))])
kutu((-.53,0,2.68),(.03,.74,.44),'alum');kutu((-.53,.78,2.62),(.03,.36,.34),'alum');kutu((-.53,-.78,2.62),(.03,.36,.34),'alum')
# tavan kirişleri, kablo demeti, kubbe lambası, tutamak kayışları
for x in(2.42,1.55,.68,-.18): s.boru([(x,y,tz(y)-.02) for y in np.linspace(-1.18,1.18,9)],.028,'gri',6)
for y in(.35,-.75): s.boru([(x,y+.02*math.sin(x*5),tz(y)-.055-.015*math.sin(x*7)) for x in np.linspace(-.5,2.4,18)],.013,'siyah',6)
for x in(1.1,.2): s.govde([(0,0,0,0)]*0 or [(x-.10,tz(0)-.02,tz(0)-.075,.055),(x+.10,tz(0)-.02,tz(0)-.075,.055)],lambda P,N:[c_('gri')]*4,n=10);s.boru([(x-.05,0,tz(0)-.07),(x-.05,0,tz(0)-.085)],.034,'kirmizi',12);s.boru([(x+.05,0,tz(0)-.07),(x+.05,0,tz(0)-.085)],.034,'kemik',12)
for x,y in((1.4,.95),(1.4,-.95),(.4,.95),(.4,-.95)): s.boru([(x,y,tz(y)-.02),(x+.012,y,tz(y)-.20),(x,y,tz(y)-.23),(x-.012,y,tz(y)-.20),(x-.004,y,tz(y)-.02)],.011,'kayis',5)
# ---- burun: ön cam çerçevesi, alın, çene camları
al=lambda y:3.74-.30*abs(y)**2.2;aw=1.02                                        # ön camın alt kenarı
top_=lambda y:(2.93-.10*y*y,y*1.06,3.03-.09*y*y)
Y9=np.linspace(-aw,aw,13);s.boru([(al(y),y,2.20-.06*y*y) for y in Y9],.040,'gri',8);s.boru([top_(y) for y in Y9],.040,'gri',8);s.boru([(al(0)-.02,0,2.20),(2.93,0,3.03)],.036,'gri',8)
for g in(1,-1):
    s.boru([(3.05,g*yn(3.05,1.90,1),1.88),(3.55,g*yn(3.55,2.0,1),2.10)],.032,'gri',8);s.boru([(3.05,g*yn(3.05,2.9,1),2.94),(3.05,g*yn(3.05,2.4,1),2.40),(3.05,g*yn(3.05,1.9,1),1.88)],.026,'gri',7)
    s.boru([(al(aw)-.0,g*aw,2.14),(3.22,g*1.10,2.60),top_(g*aw)],.046,'gri',8);s.boru([(3.05,g*yn(3.05,1.9,1),1.88),(2.62,g*yn(2.62,2.72,1),2.74)],.034,'gri',8)
    # köşe sacı: ön cam direği ile kapı arası, alt
    s.q([(3.55,g*yn(3.55,F0,1),F0),(3.55,g*yn(3.55,2.1,1),2.1),(3.05,g*yn(3.05,1.88,1),1.88),(3.05,g*yn(3.05,F0,1),F0)][::-g],[c_('sac',a,b) for a,b in((.1,.9),(.1,.3),(.4,.3),(.4,.9))][::-g])
    # tavan camı: alın ile ilk kiriş arası, iki yanda (yeşil cam oyunda ayrı); ortada üst konsol
    s.boru([(2.90,g*.36,3.03),(2.42,g*.36,TV-.02)],.030,'gri',7);s.boru([(2.86,g*1.10,2.94),(2.42,g*1.16,2.93)],.036,'gri',7)
duvar(lambda x,y:(x,y,3.02),[2.42,2.66,2.92],[-.36,0,.36],'tavan',(),(1.25,1.25),True)
bz=[(3.55,F0),(3.95,1.24),(4.22,1.44),(4.30,1.66),(4.18,1.92),(3.74,2.20)]              # burnun orta kesiti
bw=lambda x:min(yan(min(x,4.28))+.02,1.03)
for (x0,z0),(x1,z1),ad in zip(bz,bz[1:],('sacz','sacz','sacz','siyah','siyah')):
    Yk=[-1,-.72,-.30,0,.30,.72,1]
    for a,b in zip(Yk,Yk[1:]):
        w0,w1=bw(x0),bw(x1);m=abs(a+b)/2
        if ad=='sacz' and .28<m<.74 and x0>=3.9 and x0<4.29 and z0<1.66: continue          # çene camı: inişte yeri buradan görürsün
        P=[(x0-.22*(a*w0)**2*(x0>3.6),a*w0,z0),(x0-.22*(b*w0)**2*(x0>3.6),b*w0,z0),(x1-.22*(b*w1)**2,b*w1,z1),(x1-.22*(a*w1)**2,a*w1,z1)];s.q(P,[c_(ad,.5+a*.4,.9),c_(ad,.5+b*.4,.9),c_(ad,.5+b*.4,.6),c_(ad,.5+a*.4,.6)])
for g in(1,-1):
    for y in(.30,.72): s.boru([(x-.22*(y*bw(x))**2,g*y*bw(x),z) for x,z in bz[1:4]],.018,'gri',6)
# ---- gösterge tahtası (pafta 521 piksel = 1 m) ve güneşliği
PX,pm=3.34,521.;py_=lambda a:(370-a)/pm;pz_=lambda b:2.235-(b-10)/pm
OU=[(38,60),(100,46),(200,33),(370,27),(540,33),(640,46),(702,60),(702,330),(690,342),(50,342),(38,330)]
s.q([(PX,py_(a),pz_(b)) for a,b in OU][::-1],[s.u('panel',a/740,b/350) for a,b in OU][::-1])
for (a,b),(c,e) in zip(OU,OU[1:]+OU[:1]): s.q([(PX,py_(a),pz_(b)),(PX,py_(c),pz_(e)),(PX+.17,py_(c)*.96,pz_(e)),(PX+.17,py_(a)*.96,pz_(b))],[c_('siyah')]*4)
s.q([(PX+.17,py_(a)*.96,pz_(b)) for a,b in OU],[c_('siyah')]*len(OU))
GS=[(16,216),(12,110),(34,78),(110,46),(220,24),(370,12),(520,24),(630,46),(706,78),(728,110),(724,216)]      # güneşlik: tahtanın üstünden pilota doğru taşar
for (a,b),(c,e) in zip(GS,GS[1:]):
    P=[(PX+.10,py_(a),pz_(b)),(PX+.10,py_(c),pz_(e)),(PX-.15,py_(c)*1.02,pz_(e)+.012),(PX-.15,py_(a)*1.02,pz_(b)+.012)];s.q(P,[c_('koyu',.3,.3)]*4);s.q([(p[0],p[1]*.985,p[2]-.014) for p in P][::-1],[c_('koyu',.6,.6)]*4)
s.boru([(PX-.15,py_(a)*1.012,pz_(b)+.006) for a,b in GS],.010,'lastik',7)
for a,b,r in [(k['x'],k['y'],k['r']) for k in KD]: s.boru([(PX-.0005,py_(a)+math.cos(t)*(r+2.6)/pm,pz_(b)+math.sin(t)*(r+2.6)/pm) for t in np.linspace(0,2*math.pi,25)],.0032,'siyah',5)
for a in(-.30,.30): kutu((PX+.06,a,1.40),(.06,.05,.45),'gri')
# orta konsol
kA,kB=(3.30,1.60),(2.20,1.50);W_=.27;k3=lambda u,v:(kA[0]+(kB[0]-kA[0])*v,W_-2*W_*u,kA[1]+(kB[1]-kA[1])*v)
s.q([k3(0,1),k3(1,1),k3(1,0),k3(0,0)],[s.u('konsol',a,b) for a,b in((0,1),(1,1),(1,0),(0,0))])
for y in(W_,-W_): P=[(3.30,y,F0),(2.20,y,F0),(2.20,y,1.50),(3.30,y,1.60)];s.q(P if y>0 else P[::-1],[c_('siyah')]*4)
s.q([(2.20,W_,F0),(2.20,-W_,F0),(2.20,-W_,1.50),(2.20,W_,1.50)],[c_('siyah')]*4)
# üst konsol: tavandan pilota eğik
u3=lambda u,v:(2.86-.62*v,.33-.66*u,2.80+.10*v)
s.q([u3(0,0),u3(1,0),u3(1,1),u3(0,1)],[s.u('ustk',a,b) for a,b in((0,0),(1,0),(1,1),(0,1))])
for a,b in(((0,0),(0,1)),((0,1),(1,1)),((1,1),(1,0)),((1,0),(0,0))): p,q_=u3(*a),u3(*b);s.q([p,q_,(q_[0],q_[1],3.02),(p[0],p[1],3.02)],[c_('siyah')]*4)
for k,u,v,t in DU:
    p=np.array((k3 if k=='o' else u3)(u,v));n=np.array((-.09,0,1.) if k=='o' else (-.16,0,-1.));n/=np.linalg.norm(n)
    if t=='d': s.boru([p,p+n*.004,p+n*.005,p+n*.020],[.0135,.0135,.0105,.0095],'siyah',12);s.boru([p+n*.020+np.array((.004,0,0)),p+n*.0208+np.array((-.006,0,0))],.0012,'kemik',4)
    elif t=='s': s.boru([p,p+n*.005],.0065,'nikel',8);s.boru([p+n*.004,p+n*.020+np.array((.004,0,0))],[.0022,.0034],'nikel',6)
    else: s.boru([p,p+n*.012],.0048,'siyah',7);s.boru([p+n*.012,p+n*.0135],.0036,'kemik',6)
for u,v in((.86,.93),(.60,.075)): p=np.array(k3(u,v));kutu(p+np.array((0,0,.018)),(.034,.018,.030),'kirmizi')
# ---- koltuklar
def koltuk(y):
    o=np.array((2.16,y,F0))
    for g in(1,-1):
        s.boru([o+(-.26,g*.21,.02),o+(.28,g*.21,.02)],.018,'gri',6);[s.boru([o+(a,g*.21,.03),o+(b,g*.21,.34)],.014,'gri',7) for a,b in((-.22,-.12),(.22,.16),(-.02,-.12))]
        P=[(-.24,.30),(.27,.33),(.27,.47),(.06,.55),(-.24,.52)];Pd=[tuple(o+(a,g*.262,b)) for a,b in P];Pi=[tuple(o+(a,g*.250,b)) for a,b in P];s.q(Pd[::g],[c_('sac',.1+a*.6+.2,.5-b*.5+.2) for a,b in P][::g]);s.q(Pi[::-g],[c_('sac',.3+a*.6,.7-b*.5) for a,b in P][::-g])
        P=[(-.24,.50),(-.06,.62),(-.10,.86),(-.24,1.08),(-.31,1.08)];Pd=[tuple(o+(a,g*.262,b)) for a,b in P];Pi=[tuple(o+(a,g*.250,b)) for a,b in P];s.q(Pd[::g],[c_('sac',.4+a*.6,.9-b*.5) for a,b in P][::g]);s.q(Pi[::-g],[c_('sac',.4+a*.6,.9-b*.5) for a,b in P][::-g])
    kutu(o+(0,0,.33),(.52,.50,.03),'sac');R9=ry(-.12);kutu(o+(-.275,0,.80),(.016,.52,.60),'sac',R9)
    for i in range(3): kutu(o+(-.13+i*.155,0,.405),(.150,.46,.085+.01*(i==2)),'bez');
    for i in range(4): kutu(o+(-.225-.018*i,0,.55+i*.135),(.075,.46,.128),'bez',R9)
    kutu(o+(-.30,0,1.20),(.065,.27,.17),'bez',R9);[s.boru([o+(-.32,g*.09,1.02),o+(-.345,g*.09,1.22)],.010,'celik',6) for g in(1,-1)]
    for g in(1,-1): s.boru([o+(-.285,g*.10,1.085),o+(-.215,g*.095,1.05),o+(-.165,g*.07,.80),o+(-.10,g*.03,.50)],.013,'kayis',5);s.boru([o+(-.10,g*.24,.46),o+(-.03,g*.12,.47),o+(-.03,g*.03,.475)],.012,'kayis',5)
    s.boru([o+(-.03,0,.47),o+(-.03,0,.495)],.026,'nikel',14)
    P=[o+(-.292,g*.20,b) for g,b in((1,.70),(-1,.70),(-1,.83),(1,.83))];s.d([tuple(p-np.array((.022,0,0))) for p in P],'koltukyazi',((0,1),(1,1),(1,0),(0,0)))
koltuk(.60);koltuk(-.60)
# ---- asker sırası, ilk yardım çantası, yangın tüpü, telsiz kutusu, kask
for y in np.linspace(-1.05,1.05,4): s.boru([(-.10,y,F0),(-.06,y,1.62)],.013,'gri',7);s.boru([(-.44,y,F0),(-.40,y,1.62)],.013,'gri',7)
for x in(-.04,-.44): s.boru([(x,-1.10,1.62),(x,1.10,1.62)],.015,'gri',8)
s.boru([(-.48,-1.10,2.12),(-.48,1.10,2.12)],.015,'gri',8)
for i in range(3):
    a,b=-1.05+.70*i+.02,-1.05+.70*(i+1)-.02;n=6
    for k in range(n): x0,x1=-.44+.40*k/n,-.44+.40*(k+1)/n;h=lambda x:1.622-.035*math.sin((x+.44)/.40*math.pi);s.q([(x0,a,h(x0)),(x1,a,h(x1)),(x1,b,h(x1)),(x0,b,h(x0))],[c_('bez',.2,.3),c_('bez',.3,.3),c_('bez',.3,.7),c_('bez',.2,.7)])
    s.q([(-.44,a,1.64),(-.44,b,1.64),(-.485,b,2.06),(-.485,a,2.06)],[c_('bez',.2,.8),c_('bez',.8,.8),c_('bez',.8,.2),c_('bez',.2,.2)]);m=(a+b)/2;s.boru([(-.47,m,2.13),(-.455,m,1.66),(-.24,m,1.612),(-.03,m,1.64),(-.02,m,1.45)],.014,'turuncu',5)
    for e in(a+.06,b-.06): s.boru([(-.485,e,2.06),(-.48,e,2.135)],.010,'kayis',5)
s.govde([(0,0,0,0)]*0 or [(1.88,1.62,1.61,.01),(1.88,1.62,1.61,.01)],lambda P,N:[c_('koyu')]*4)
X0,Y0=1.94,1.08;s.boru([(X0,Y0,1.55),(X0,Y0,1.58),(X0,Y0,1.94),(X0,Y0,1.99),(X0,Y0,2.02)],[.055,.062,.062,.030,.018],'kirmizi',16);s.boru([(X0,Y0,2.02),(X0+.07,Y0-.02,2.06)],.008,'pirinc',6);s.boru([(X0,Y0,1.72),(X0,Y0,1.75)],.066,'pirinc',16)
kutu((2.02,-1.09,2.42),(.05,.12,.13),'zeytin');s.boru([(2.0,-1.03,2.40)]+[(2.0+.020*math.cos(t*2.2),-1.02+.020*math.sin(t*2.2),2.38-.006*t) for t in np.linspace(0,40,110)],.0045,'koyu',4)
kutu((2.0,1.09,2.36),(.07,.13,.20),'bez');kutu((2.0-.04,1.09,2.41),(.02,.135,.09),'bez')
s.V.extend([]);n0=len(s.V);s.govde([(-.13,.02,-.02,.02),(-.115,.07,-.07,.07),(-.06,.115,-.10,.112),(0,.13,-.11,.125),(.06,.118,-.10,.115),(.10,.085,-.02,.085),(.115,.03,.0,.03)],lambda P,N:[c_('sari')]*4,n=18,us=2.);s.V[n0:]=[(x-.22,y-.62,z+1.755) for x,y,z in s.V[n0:]]
# pedallar ve ayaklık
for y in(.60,-.60):
    for g in(1,-1): s.boru([(3.42,y+g*.13,F0),(3.40,y+g*.13,1.44)],.013,'gri',7);s.boru([(3.40,y+g*.06,1.45),(3.40,y+g*.20,1.45)],.020,'lastik',9)
    # kulaklık: kapı direğinde asılı
    g=1 if y>0 else -1;s.boru([(2.20,g*1.06,2.52+.0),(2.20,g*1.05,2.60),(2.20,g*.98,2.63),(2.20,g*.91,2.60),(2.20,g*.90,2.52)],.008,'koyu',6);[s.boru([(2.20,g*q_,2.50),(2.20,g*(q_-.035),2.50)],[.040,.034],'zeytin',14) for q_ in(1.075,.925)]
s.im=s.im;import builtins
_w=cv2.imwrite;cv2.imwrite=lambda p,a:_w(p.replace('T_HV_','T_DV_'),a)
s.yaz('SM_DV_HueyIc')
# sağ sürgülü kapı ayrı: vinç işinde geriye kayar
duvar(lambda x,z:(x,yn(x,z,-1),z),kes(.02,2.02,.25,[k for q_ in KP[1:] for k in q_[:2]]),kes(F0,2.97,.2,[k for q_ in KP[1:] for k in q_[2:]]),'sac',KP[1:],(1.6,1.0),True);cerceve(-1,True)
for z in(F0+.03,2.93): s.boru([(.04,yn(1,z,-1)+.02,z),(2.0,yn(1,z,-1)+.02,z)],.018,'alum',6)
s.boru([(1.90,-1.20,2.02),(1.90,-1.13,2.02),(1.90,-1.13,2.16),(1.90,-1.20,2.16)],.011,'alum',6);s.yaz('SM_DV_HueyKapi',False)
# ---- oynar parçalar: ibre (boyu 1 m, yarıçapla ölçeklenir), pusula kartı, ufuk topu, çubuk, kolektif
P=[(-.018,.10,-.22),(-.018,.10,.05),(-.018,.035,.80),(-.018,0,.88),(-.018,-.035,.80),(-.018,-.10,.05),(-.018,-.10,-.22)];s.q(P[::-1],[c_('kemik')]*7);s.q(P,[c_('kemik')]*7);s.boru([(-.012,0,0),(-.05,0,0)],.11,'koyu',14);s.yaz('SM_DV_HueyIbre',False)
A=np.linspace(0,2*math.pi,41)[:-1];s.q([(-.02,-math.sin(a),math.cos(a)) for a in A][::1],[c_('kart',.5+.49*math.sin(a),.5-.49*math.cos(a)) for a in A]);s.yaz('SM_DV_HueyKart',False)
nb,nl=16,28;Sp=lambda i,j:(lambda t,f:((-math.cos(t)*math.cos(f)*1.,-math.cos(t)*math.sin(f),math.sin(t))))(math.pi*(i/nb-.5),2*math.pi*(j/nl-.5))
for i in range(nb):
    for j in range(nl): s.q([Sp(i,j),Sp(i,j+1),Sp(i+1,j+1),Sp(i+1,j)],[c_('top',b/nl,1-a/nb) for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
s.yaz('SM_DV_HueyTop',False)
s.boru([(0,0,0),(0,0,.012),(0,0,.03),(0,0,.045),(0,0,.06),(0,0,.08)],[.075,.075,.055,.062,.042,.030],'lastik',16);s.boru([(0,0,.05),(.02,0,.24),(.045,0,.36),(.015,0,.45),(-.03,0,.50)],.014,'alum',10);s.boru([(-.03,0,.49),(-.045,0,.53),(-.035,0,.60),(-.028,0,.655),(-.035,0,.68)],[.021,.024,.021,.026,.020],'siyah',12);s.boru([(-.055,.010,.655),(-.066,.010,.658)],.007,'kirmizi',8);s.boru([(-.012,0,.60),(-.005,0,.575)],.006,'kirmizi',6);s.yaz('SM_DV_HueyCubuk',False)
s.boru([(-.10,0,0),(.12,0,.06),(.30,0,.10)],.016,'siyah',10);s.boru([(.30,0,.10),(.45,0,.133)],.024,'lastik',14);kutu((.48,0,.142),(.06,.055,.05),'siyah',ry(-.2));[s.boru([(.485,g*.015,.165),(.487,g*.015,.186)],.003,'nikel',6) for g in(1,-1)];s.boru([(-.10,-.03,0),(-.10,.03,0)],.030,'gri',12);s.yaz('SM_DV_HueyKol',False)
json.dump(dict(PX=PX,k=[dict(k,yy=round(py_(k['x']),4),zz=round(pz_(k['y']),4),rr=round(k['r']/pm,4)) for k in KD]),open('/tmp/t/hy_kadran.json','w'),indent=0);print(len(KD),'kadran')
