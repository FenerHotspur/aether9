# ESKİ ŞEHRİN ZEMİNİ (sahibin isteği, 27 Aralık 2026 23:31: "Dahice bir zemin giydirme yap, kasaba havası olsun, toprak yollar, çimler").
# Zemin boyanmaz, aşındırılır: insanların yürüyeceği yollar hesaplanır, çok geçilen yerde çim ölür. Her lekenin bir sebebi vardır.
#   python3 Tools/a9_es_zemin.py <plan.raw> <plan.r16> <sahne.json> <çıktı klasörü>
# Plan (a9.SahneDok): 0,5 m kare; bit 0 katı, 1 çatı, 2 döşeme, 3 ray. Eksen: x -520.., y -900.. (y yukarı).
import sys,json,numpy as np,cv2,re
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
W,H,HU,X0,Y0=3040,4400,.5,-520.,-900.
def oku(raw,r16): return np.fromfile(raw,np.uint8).reshape(H,W),np.fromfile(r16,np.int16).reshape(H//2,W//2)*.01
def pus(s,ol,seed):      # katmanlı gürültü, 0..1
    r=np.random.default_rng(seed);t=np.zeros(s,np.float32);g=1.;top=0
    for k in range(4):
        n=max(2,int(s[0]*HU/ol*2**k)),max(2,int(s[1]*HU/ol*2**k));t+=g*cv2.resize(r.random(n).astype(np.float32),(s[1],s[0]),interpolation=cv2.INTER_CUBIC);top+=g;g*=.5
    return np.clip((t/top-.5)*1.7+.5,0,1)
yum=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ugraklar(kat,cati,dos):      # her yapının döşemeye en yakın kenarı: kapının olduğu yer sayılır (kapı parçası bilinmeyen yapılarda varsayım)
    bina=nd.binary_closing(kat&cati,iterations=2)|(kat&cati);et,n=nd.label(nd.binary_dilation(bina,iterations=2));al=nd.sum(bina,et,range(1,n+1))*HU*HU;dd=nd.distance_transform_edt(~dos);U=[]
    dis=nd.binary_dilation(et>0,iterations=3)&~nd.binary_dilation(et>0,iterations=1)&~kat
    ge=cv2.dilate(et.astype(np.float32),np.ones((9,9),np.uint8)).astype(int)
    for i,sl in enumerate(nd.find_objects(et)):
        if al[i]<9.: continue
        a,b=max(sl[0].start-5,0),max(sl[1].start-5,0);c=(slice(a,sl[0].stop+5),slice(b,sl[1].stop+5));m=dis[c]&(ge[c]==i+1)
        if not m.any(): continue
        yy,xx=np.nonzero(m);k=np.argmin(dd[c][yy,xx]);U.append((yy[k]+a,xx[k]+b,min(al[i]/60.,6.)))
        if al[i]>80.:      # arka kapı: ön kapının karşısı
            k2=np.argmax((yy-yy[k])**2+(xx-xx[k])**2);U.append((yy[k2]+a,xx[k2]+b,1.))
    return U
def yuru(kat,dos,U,tur=3,erim=170.):      # Helbing'in patika modeli gibi: geçilen yer kolaylaşır, sonraki yürüyüş onu izler
    s=kat.shape;tra=np.zeros(s,np.float32);dik=nd.distance_transform_edt(~kat)*HU;gur=pus(s,14.,5);R=int(erim/HU)
    for t in range(tur):
        yol=1-np.exp(-tra/6.);mal=(1.0+.9*gur-.62*yol).astype(np.float32);mal[dos]=.62;mal+=1.6*np.exp(-dik/.7);mal[kat]=1e4;yeni=np.zeros(s,np.float32)
        for i,(y,x,g) in enumerate(U):
            a,b=max(y-R,0),max(x-R,0);c=(slice(a,min(y+R,s[0])),slice(b,min(x+R,s[1])));H_=[(j,q) for j,q in enumerate(U) if j>i and abs(q[0]-y)<R-2 and abs(q[1]-x)<R-2]
            if not H_: continue
            m=MCP_Geometric(mal[c]);cost,_=m.find_costs([(y-a,x-b)],[(q[0]-a,q[1]-b) for _,q in H_])
            for j,q in H_:
                e=cost[q[0]-a,q[1]-b]
                if not np.isfinite(e) or e>6e3: continue
                p=np.array(m.traceback((q[0]-a,q[1]-b)),float);p=np.rint(nd.gaussian_filter1d(p,min(7.,len(p)/8),axis=0,mode='nearest')).astype(int) if len(p)>8 else p.astype(int);p=p[~kat[p[:,0]+a,p[:,1]+b]];yeni[p[:,0]+a,p[:,1]+b]+=g*q[2]*2.2/(1+(e*HU/28.)**1.6)      # insan köşeli yürümez: yol yumuşatılır
        tra=.35*tra+cv2.GaussianBlur(yeni,(0,0),1.1)*2.4
    return tra
def teker(kat,dos,ar):      # aracın döşemeden durduğu yere geldiği iz: iki teker, ortada ot
    s=kat.shape;gen=nd.binary_dilation(kat,iterations=2);mal=np.where(gen,60.,1.).astype(np.float32);mal[kat]=1e4;mal+=.25*pus(s,12.,8);iz=np.zeros(s,np.uint8);yag=np.zeros(s,np.float32);ydos=nd.binary_opening(dos,iterations=3)
    for x,y in ar:
        j,i=int((y-Y0)/HU),int((x-X0)/HU)
        if not(120<j<s[0]-120 and 120<i<s[1]-120): continue
        yag[j,i]=1.;yag[j+1,i]=.6
        c=(slice(j-110,j+110),slice(i-110,i+110))
        if ydos[j,i] or not ydos[c].any(): continue
        ml=mal[c].copy();ml[104:117,104:117]=1.;m=MCP_Geometric(ml);co,_=m.find_costs([(110,110)]);k=np.argmin(np.where(ydos[c],co,1e9));p=np.array(m.traceback(np.unravel_index(k,co.shape)))
        q=nd.gaussian_filter1d(p.astype(float),6,axis=0,mode='nearest')[:,::-1]+(i-110,j-110);cv2.polylines(iz,[np.int32(q*8)],False,1,1,cv2.LINE_8,3)
    d=nd.distance_transform_edt(iz==0)*HU if iz.any() else np.full(s,99.);return np.exp(-((d-.78)/.30)**2),yum(1.9,1.1,d),cv2.GaussianBlur(yag,(0,0),.9)*3.4
def toprak_yol(s,sokak,yollar):      # sokak: kasabanın ana yolu (asfaltın yerine sıkışmış toprak), yollar: arka sokaklar [(x,y),..] (tek şerit: iki teker izi, ortada ot)
    top=np.zeros(s,np.float32);iz=top.copy();ot=top.copy();g=pus(s,5.,31);g2=pus(s,18.,32)
    if sokak is not None:
        d=nd.distance_transform_edt(sokak)*HU;dis=nd.distance_transform_edt(~sokak)*HU;top=yum(1.3,-.2,dis-d*0+(g-.5)*1.2);or_=np.abs(X0+(np.arange(s[1])+.5)*HU-47.25)[None,:]*np.ones((s[0],1),np.float32)      # sokağın orta çizgisi x = 47,25
        for a in(1.0,2.75): iz=np.maximum(iz,np.exp(-((or_-a-(g2-.5)*.5)/.34)**2)*(d>0))
        ot=np.maximum(ot,yum(.9,.3,np.abs(or_-1.9))*.0)
    im=np.zeros(s,np.uint8)
    for L in yollar:
        q=np.float32(L);n=max(2,int(np.hypot(*np.diff(q,axis=0).T).sum()/2));t=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];u=np.linspace(0,t[-1],n);c=np.c_[np.interp(u,t,q[:,0]),np.interp(u,t,q[:,1])];c=nd.gaussian_filter1d(c,2.2,axis=0,mode='nearest');c+=nd.gaussian_filter1d(np.random.default_rng(len(L)+int(q[0,0])).normal(0,1.,c.shape),4,axis=0)*1.6*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/4)[:,None]
        cv2.polylines(im,[np.int32((c-(X0,Y0))/HU*8)],False,1,1,cv2.LINE_8,3)
    if im.any():
        d=nd.distance_transform_edt(im==0)*HU;t=yum(1.9,1.25,d+(g-.5)*.9);ort=yum(.62,.30,d)*yum(.22,.36,g);top=np.maximum(top,t*(1-.85*ort));iz=np.maximum(iz,np.exp(-((d-.80)/.30)**2));ot=np.maximum(ot,ort*t)
    return top,iz,ot
def zemin(plan,yuk,sahne,sokak=None,yollar=()):
    yt,yi,yo=toprak_yol(plan.shape,sokak,yollar)
    kat,cati,dos,ray=[(plan&b)>0 for b in(1,2,4,8)];s=plan.shape;dos=nd.binary_closing(dos,iterations=1)&~(kat&cati);z=cv2.resize(yuk.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
    ar=[]
    for d in sahne:
        n=d['m'].split('.')[-1]
        if not d['gizli'] and re.search('Araba|Sedan|Kamyon|Pikap|Minibus|Van$|Tanker|Otobus|Jip|Traktor|Kabin|Wagon|Plymouth',n): ar+=[(q[0]*.01,-q[1]*.01) for q in d['yer']]
    U=ugraklar(kat,cati,dos|(yt>.6));tra=yuru(kat,dos|(yt>.6),U);iz,serit,yag=teker(kat,dos|(yt>.6),ar);iz=np.maximum(iz,yi*.85);g1,g2,g3=pus(s,40.,1),pus(s,7.,2),pus(s,1.6,3)
    dk=nd.distance_transform_edt(~kat)*HU;dd=nd.distance_transform_edt(~dos)*HU;dr=nd.distance_transform_edt(~ray)*HU if ray.any() else np.full(s,99.);db=nd.distance_transform_edt(~(kat&cati))*HU
    pat=(1-np.exp(-tra/9.5))*(.70+.5*g3)
    kenar=yum(1.5,.1,dd+(g2-.5)*1.6)*.75                                       # yolun kıyısı: tekerlek taşar, çim tutunmaz
    esik=yum(1.6,.3,db+(g2-.5)*1.2)*.45                                         # duvar dibi: saçak damlası çimi seyreltir
    cc=cati&~kat;sac=yum(1.1,.2,np.abs(nd.distance_transform_edt(~cc)*HU-.4))*.5*(db>.2)
    kel=yum(.70,.86,g2*.55+g3*.45)*.55*yum(40.,8.,db)                          # yazın kuruyan çim
    top=np.clip(np.maximum.reduce([pat,iz*.95,kenar,esik,kel,yt])*(1-.7*yo),0,1);top=np.clip(top+(g3-.5)*.5*top*(1-top)*4,0,1)
    cuk=cv2.GaussianBlur(z,(0,0),12)-z;nem=np.clip(yum(.02,.16,cuk)*.8+iz*(.42+.55*yum(.50,.75,g1))+sac,0,1)*top      # çukurda, teker izinde ve saçağın altında ıslak kalır
    kum=np.clip(yum(3.2,.4,dd+(g1-.5)*3.)*(.35+.6*g2)*top+yum(.66,.9,g1)*.25,0,1)                       # yoldan savrulan kum ve çakıl
    bak=yum(26.,14.,db+(g1-.5)*6.)*(1-yum(.55,.15,dk))*(1-yo)                          # biçilmiş bahçe; duvarın ve direğin dibine makine girmez
    uzun=np.clip((1-bak)*(1-top)*(.45+.7*g1)+yum(.6,.2,dk)*(1-pat)*.8,0,1)*(1-.5*yo);yap=np.clip(yum(9.,2.,db)*yum(.45,.8,g2)*.5,0,1)      # rüzgârın duvara sürdüğü yaprak
    cak=yum(2.9,1.6,dr+(g3-.5)*.5);pas=yum(1.3,.4,dr)
    kapa=dos|kat
    return dict(yt=yt,top=top,nem=nem,kum=kum,bak=bak,uzun=uzun,yap=yap,yag=np.clip(cv2.GaussianBlur(np.float32(yag),(0,0),1.),0,1),cak=cak,pas=pas,serit=serit,kapa=kapa.astype(np.float32),tra=tra),U,ar
def onizle(K,yer):      # kabaca renk: yalnız düzeni görmek için, oyunun içi değildir
    c=lambda *q:np.float32(q)[None,None,::-1];M=lambda a,b,t:a*(1-t[...,None])+b*t[...,None];g=np.float32(pus(K['top'].shape,3.,9))
    o=M(c(96,104,52)*(.8+.4*g[...,None]),c(148,136,84)*(.8+.4*g[...,None]),K['uzun']);o=M(o,c(150,118,82)*(.85+.3*g[...,None]),K['top']);o=M(o,c(190,172,136),K['kum']*.7);o=M(o,c(84,62,44),K['nem']*.8);o=M(o,c(120,80,44),K['yap']*.4);o=M(o,c(126,120,114)*(.7+.6*g[...,None]),K['cak']);o=M(o,c(110,66,46),K['pas']*.4);o=M(o,c(40,36,34),K['yag']*.6)
    return np.uint8(np.clip(o,0,255))
if __name__=='__main__':
    raw,r16,js,cik=sys.argv[1:5];plan,yuk=oku(raw,r16);K,U,ar=zemin(plan,yuk,json.load(open(js,encoding='utf-8')));o=onizle(K,None)
    o[(plan&4)>0]=(98,96,94);o[(plan&1)>0]=(62,60,70);o[(plan&3)==3]=(96,104,150);[cv2.circle(o,(x,y),3,(0,200,255),-1) for y,x,_ in U]
    q=lambda *k:np.dstack([np.uint8(np.clip(K[i],0,1)*255) for i in k]);cv2.imwrite(cik+'/T_ES_Zemin1.png',q('kum','nem','top','bak'));cv2.imwrite(cik+'/T_ES_Zemin2.png',q('cak','yap','uzun','yag'))      # BGRA sırası: R=top G=nem B=kum A=bak / R=uzun G=yap B=cak A=yag
    cv2.imwrite('/tmp/es_onizle.png',o[::-1]);print('uğrak',len(U),'araç',len(ar))
