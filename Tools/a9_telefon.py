"""Kadranlı masa telefonu (Western Electric 500 biçimi, marka yok). Resimler: Paketler_2612/medya/asil/18_telefon.jpg ve atolye_elektrik/asil/08_telefon.jpg.
Ev sahibi betiğin ad alanında çalışır (tor, boru, ku, q, bol, res, disk, koy, ciz, fo, gr, A, Y, N):
   exec(open(.../a9_telefon.py).read());  TEL_DOKU('27')   doku yazılmadan önce;   tel9(), ahz9(), kordon9()   çizimde.
Yerel eksen: tabanın ortası sıfırda, ön -Y, +Z yukarı. Ahize x boyunca, ortası (0, .046, .150).  Kadransız biçim: tel9(kadran=False)."""
import math,numpy as np,cv2
from PIL import Image,ImageDraw
def TEL_DOKU(no='27',renk=(24,22,22),on='tb_',yer_=None,kadran=True):      # kadran=False: yalnız bakalit karesi (260 x 260)
    # boş yer: dolu karelerin haritasından ilk sığan 516 x 776
    d_=np.zeros((N//4+1,N//4+1),bool)
    for x,y,w,h in Y.values(): d_[max(0,y//4-1):(y+h)//4+2,max(0,x//4-1):(x+w)//4+2]=True
    if yer_ is None:
        g_,h_=(134,198) if kadran else (67,67);I_=np.pad(d_.astype('i4').cumsum(0).cumsum(1),((1,0),(1,0)));S_=I_[h_:,g_:]-I_[:-h_,g_:]-I_[h_:,:-g_]+I_[:-h_,:-g_];S_=S_[:N//4-h_,:N//4-g_];Z_=np.argwhere(S_==0)
        assert len(Z_),'telefona dokuda yer yok';yer_=(int(Z_[0][1])*4+4,int(Z_[0][0])*4+4)
    x0,y0=yer_
    # bakalit: koyu, parlak; ince gelişigüzel çizik, köşede mat toz
    s=256;c=np.float32(renk)*(1+.05*gr(s,s,30)+.03*gr(s,s,1.2))[...,None];p=np.maximum(82+7*gr(s,s,22),73)      # .225-.268 arası odaların malzemesinde METAL demektir: bakalit onun üstünde kalır
    im=Image.new('L',(s,s),0);dr=ImageDraw.Draw(im);r_=np.random.default_rng(9)
    for i in range(70): a=r_.uniform(0,math.pi);l=r_.uniform(8,70);x,y=r_.uniform(0,s,2);dr.line([x,y,x+l*math.cos(a),y+l*math.sin(a)],fill=int(r_.uniform(40,150)),width=1)
    z=np.asarray(im).astype('f')/255;koy(on+'bak',x0,y0,c*(1+.35*z)[...,None]+z[...,None]*16,p+z*70)
    if not kadran: return
    # numara levhası: dışta siyah çember, krem rakam ve harf; içte sararmış krem
    s=512;im=Image.new('RGB',(s*2,s*2),(20,20,21));dr=ImageDraw.Draw(im);m=s;C=lambda r:[m-r,m-r,m+r,m+r]
    dr.ellipse(C(735//2+4),fill=(150,140,112));dr.ellipse(C(735//2),fill=(222,211,178))
    for i in range(10):
        a=math.radians(62+26.5*i);n_=(i+1)%10;hx=lambda r:(m+r*math.cos(a),m-r*math.sin(a))
        dr.text(hx(452),str(n_),font=fo(66),fill=(232,224,200),anchor='mm');dr.ellipse([hx(272)[0]-15,hx(272)[1]-15,hx(272)[0]+15,hx(272)[1]+15],fill=(52,48,44))
        if 2<=n_: dr.text(hx(404) if 0 else (hx(395)[0],hx(395)[1]),('ABC','DEF','GHI','JKL','MNO','PRS','TUV','WXY')[n_-2],font=fo(30),fill=(214,206,184),anchor='mm')
    t=cv2.resize(np.asarray(im)[...,::-1].astype('f'),(s,s),interpolation=cv2.INTER_AREA);t*=(1-.05*np.clip(gr(s,s,34),0,2)-.03*np.clip(gr(s,s,3),0,2))[...,None];koy(on+'kad',x0,y0+260,t,96+10*gr(s,s,12))
    # ortadaki kart: numara, elle yazılmış; altında telefon cinsinden çizgiler
    im=Image.new('RGB',(248,248),(226,216,186));dr=ImageDraw.Draw(im);[dr.line([44,y,204,y],fill=(176,166,140),width=2) for y in(100,164)];dr.text((124,72),'HALCYON',font=fo(30),fill=(70,60,54),anchor='mm');dr.text((124,132),no,font=fo(62),fill=(40,44,60),anchor='mm');koy(on+'krt',x0+260,y0,np.asarray(im)[...,::-1].astype('f')*(1+.03*gr(248,248,20))[...,None],150)
def _yk(hx,yf,yb,r,m=9):      # yuvarlak köşeli dikdörtgen kesit, saatin tersine
    L=[]
    for cx,cy,a0 in((hx-r,yf+r,-90),(hx-r,yb-r,0),(-hx+r,yb-r,90),(-hx+r,yf+r,180)):
        for k in range(m): a=math.radians(a0+90*k/(m-1));L.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return L
def _loft(K,ad,ust=True):      # K: (z, hx, yf, yb, r) dilimleri
    H=[[np.array((x,y,z)) for x,y in _yk(hx,yf,yb,r)] for z,hx,yf,yb,r in K];n=len(H[0]);s=lambda j:abs(((j/n*2+.25)%2)-1)
    for i in range(len(H)-1):
        for j in range(n): j1=(j+1)%n;v0,v1=1-K[i][0]/.13,1-K[i+1][0]/.13;q([H[i][j],H[i][j1],H[i+1][j1],H[i+1][j]],[bol(ad,s(j),v0),bol(ad,s(j+1) if j1 else s(n),v0),bol(ad,s(j+1) if j1 else s(n),v1),bol(ad,s(j),v1)])
    if ust: h=K[-1][1];q(H[-1],[bol(ad,.5+p[0]*3,.5+p[1]*3) for p in H[-1]])
EGN=np.array((0,-.523,.852));KDM=np.array((0,-.0475,.0762));KDY=np.array((0,.852,.523))
def tel9(kadran=True,on='tb_',mad='celik',sari='pirinc',las='siyah'):
    B=on+'bak'
    # ayaklar, sac taban, gövde: ön yüz 40 mm dik çıkar, sonra kadranın yattığı yamaç; omuzlar ahizenin kulaklarına yer açar
    for sx in(-1,1):
        for y in(-.082,.076): tor((sx*.078,y,0),(0,0,1),[(0,.0095),(.001,.0115),(.012,.0115)],las,12)
    _loft([(.0105,.0975,-.1075,.0975,.012),(.0135,.0985,-.1085,.0985,.012)],mad,False)
    egri=lambda z:-.1085+max(0.,z-.040)*(.1160/.071);om=lambda z:.0995-.0385*(max(0.,min(1.,(z-.070)/.036))**1.35)
    _loft([(.0135,.0985,-.1085,.0985,.013),(.0165,.1005,-.1105,.1000,.015),(.026,.1010,-.1110,.1005,.016),(.034,.1005,-.1105,.1000,.017),(.040,.0998,-.1080,.0995,.018)]+[(z,om(z),egri(z)-.0005,.0990-.004*max(0,(z-.07)/.04),.018-.004*max(0,(z-.07)/.04)) for z in(.044,.050,.058,.066,.074,.080,.086,.092,.098,.103)]+[(.1065,.0585,.0010,.0935,.014),(.1090,.0555,.0060,.0905,.014),(.1102,.0510,.0115,.0860,.013)],B)
    # ahizenin çatalı: önde ve arkada iki yanda birer boynuz; dibinde krom çatal düğmesi
    for sx in(-1,1):
        for y,e in((.0195,-1),(.0725,1)):
            K=[(.100,.0095,.0090),(.120,.0085,.0070),(.138,.0078,.0055),(.146,.0070,.0045),(.1485,.0050,.0030)]
            f0=len(V);_loft([(z,a,-b,b,min(a,b)*.7) for z,a,b in K],B)
            for i in range(f0,len(V)): x_,y_,z_=V[i];V[i]=(x_+sx*.040,y_+y+e*.10*max(0,z_-.112),z_)
        tor((sx*.040,.046,.1095),(0,0,1),[(0,.0055),(.002,.0055),(.0021,.0036),(.0135,.0036),(.0150,.0020),(.0151,0)],'krom',10)
    if kadran:
        o=KDM;tor(o-EGN*.004,EGN,[(0,.0545),(.0050,.0545),(.0064,.0532),(.0066,.0500),(.0052,.0496)],B,44);disk(o+EGN*.0013,EGN,.0498,on+'kad',44,KDY)
        x_=np.cross(KDY,EGN);h=lambda a,r,z:o+EGN*z+x_*r*math.cos(a)+KDY*r*math.sin(a)
        # parmak çemberi: on delik, her birinin ağzı kalkık; dış ve iç bilezik
        for r,k in((.0350,.0011),(.0186,.0010)): boru([h(a,r,.0060) for a in np.linspace(0,2*math.pi,41)],k,'krom',6,False)
        for i in range(10): a=math.radians(62+26.5*i);c=h(a,.0265,.0060);boru([c+.0067*(x_*math.cos(t)+KDY*math.sin(t)) for t in np.linspace(0,2*math.pi,15)],.00085,'krom',5,False)
        for i in range(10):      # deliklerin arasındaki köprüler
            a=math.radians(62+13.25+26.5*i)
            if i<9: q([h(a-.075,.0190,.0060),h(a+.075,.0190,.0060),h(a+.055,.0346,.0060),h(a-.055,.0346,.0060)],[bol('krom',*t) for t in T4])
        a0,a1=math.radians(62-13.25),math.radians(62-108.25)      # parmak durağının iki yanındaki dolu dilim
        S=np.linspace(a1,a0,9);[q([h(s0,.0190,.0060),h(s0,.0346,.0060),h(s1,.0346,.0060),h(s1,.0190,.0060)],[bol('krom',*t) for t in T4]) for s0,s1 in zip(S,S[1:])]
        tor(o+EGN*.0013,EGN,[(0,.0182),(.0052,.0182),(.0058,.0174)],'krom',30);disk(o+EGN*.0070,EGN,.0175,on+'krt',30,KDY)
        a=math.radians(-24);P=[h(a+.10,.0440,.0018),h(a+.08,.0400,.0095),h(a+.03,.0330,.0098),h(a-.03,.0268,.0088)];[boru(P,.0013,'krom',6),boru([p+KDY*.0022 for p in P],.0013,'krom',6)]
    else: tor(KDM-EGN*.004,EGN,[(0,.0545),(.0050,.0545),(.0064,.0530),(.0060,.0480),(.0050,.0460),(.0054,0)],B,40)
    # sol yanda kordonun girdiği pirinç levha; arkada duvar kablosunun bileziği
    ku((-.1012,-.030,.032),(.0030,.017,.026),sari,pah=.0008);tor((-.1020,-.030,.032),(-1,0,0),[(0,.0060),(.003,.0060),(.0032,.0042),(.010,.0036),(.0101,0)],las,12);tor((.030,.0985,.030),(0,1,0),[(0,.0075),(.003,.0075),(.0032,.0045)],sari,14)
def ahz9(on='tb_',las='siyah',m=18):      # ahize: elin tuttuğu yer ince, iki uçta kubbe ve vidalı kapak
    B=on+'bak';X=np.linspace(-.088,.088,17);H=[]
    for x in X:
        u=abs(x)/.088;zc=.1560-.0120*u**2.2;a=.0128+.0100*u**3;b=.0098+.0060*u**3;H.append([np.array((x,.046+a*np.sign(math.cos(t))*abs(math.cos(t))**.72,zc+b*np.sign(math.sin(t))*abs(math.sin(t))**.72)) for t in np.linspace(0,2*math.pi,m,endpoint=False)])
    for i in range(len(H)-1):
        for j in range(m): j1=(j+1)%m;u=lambda k:abs((k/m*2)%2-1);q([H[i][j1],H[i][j],H[i+1][j],H[i+1][j1]][::-1],[bol(B,i/16,u(j+1)),bol(B,i/16,u(j)),bol(B,(i+1)/16,u(j)),bol(B,(i+1)/16,u(j+1))][::-1])
    for s in(-1,1):
        n=np.array((s*.20,0,-1.));n/=np.linalg.norm(n);o=np.array((s*.0885,.046,.1620));tor(o,n,[(0,0),(.0006,.0100),(.0030,.0185),(.0075,.0252),(.0140,.0292),(.0225,.0305),(.0300,.0308),(.0304,.0298),(.0314,.0298),(.0318,.0312),(.0400,.0306),(.0440,.0278),(.0452,.0236),(.0440,.0200),(.0436,0)],B,30)
        for r,k in((0,1),(.006,6),(.0125,12)):
            for i in range(k): a=2*math.pi*i/k;c=o+n*.0438+np.array((0,1.,0))*r*math.sin(a)+np.cross(n,(0,1.,0))*r*math.cos(a);tor(c,n,[(0,.0013),(.0003,0)],las,6)
    tor((-.1165,.046,.1500),(-1,0,-.35),[(0,.0052),(.012,.0046),(.0121,0)],las,12)
def _sar(P,adim=.0043,r=.0056):      # sarmal kordon: eğri boyunca yay
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];E=[.5*((2*Q[i])+(Q[i+1]-Q[i-1])*s+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*s*s+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*s**3) for i in range(1,len(Q)-2) for s in np.linspace(0,1,14,endpoint=False)]+[P[-1]];E=np.array(E);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))];n=int(d[-1]/adim*7);T=np.linspace(0,d[-1],n);C=np.stack([np.interp(T,d,E[:,k]) for k in range(3)],1);t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
    a=np.cross(t[0],(0,0,1.) if abs(t[0][2])<.9 else (1.,0,0));a/=np.linalg.norm(a);L=[]
    for i in range(n): a=a-t[i]*(a@t[i]);a/=np.linalg.norm(a);b=np.cross(t[i],a);f=2*math.pi*i/7;w=r*min(1,min(i,n-1-i)/6+.15);L.append(tuple(C[i]+w*(a*math.cos(f)+b*math.sin(f))))
    return L
def kordon9(las='siyah'):      # yerde kalan yarı: gövdeden masaya, kulağın altında yatar
    boru(_sar([(-.113,-.030,.031),(-.122,-.034,.016),(-.136,-.052,.0082),(-.160,-.062,.0082),(-.180,-.040,.0082),(-.176,-.006,.0082),(-.158,.018,.0082)]),.0021,las,4,False)
def sark9(las='siyah'): boru(_sar([(-.128,.046,.1455),(-.139,.046,.132),(-.146,.043,.100),(-.150,.036,.060),(-.153,.027,.026),(-.158,.018,.0100)]),.0021,las,4,False)      # ahizeyle kalkan yarı
def duvar9(P,las='siyah'): boru(P,.0028,las,6)

def TEL_KARE(no='27',renk=(24,22,22),on='tb_'):      # kendi fırçası olmayan eski odalar için: üç kareyi ayrı resim olarak verir (BGRA)
    g={'math':math,'np':np,'cv2':cv2,'Image':Image,'ImageDraw':ImageDraw,'Y':{},'N':1024,'A':np.zeros((1024,1024,4),'uint8'),'KB':np.full((1024,1024,3),128,'uint8')}
    h=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();exec("rg=np.random.default_rng(1969);from PIL import ImageFont\n"+h[h.index("FB='/root"):h.index("sm=lambda a,b,x")]+h[h.index("def koy(ad"):h.index("def al(r,P")],g)
    t=open('/home/claude/aether9/Tools/a9_telefon.py',encoding='utf-8').read();exec(t[t.index("def TEL_DOKU"):t.index("def _yk(")],g);g['TEL_DOKU'](no,renk,on,(0,0));return {k:g['A'][y:y+h_,x:x+w].copy() for k,(x,y,w,h_) in g['Y'].items()}
