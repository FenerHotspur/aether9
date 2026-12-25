import cv2,numpy as np,json
A=cv2.imread('/mnt/user-data/uploads/45af408a-image.jpg');H,W=A.shape[:2];K=1/.75
IC=[(487,232),(492,190),(512,163),(545,152),(900,152),(1200,163),(1400,172),(1450,176),(1482,190),(1497,215),(1497,250),(1470,370),(1420,590),(1388,740),(1368,815),(1345,848),(1305,864),(1085,874),(860,886),(700,888),(655,882),(625,862),(608,825),(590,745),(545,520),(530,430),(505,310)]
DIS=[(398,165),(410,125),(435,102),(475,92),(1000,92),(1300,98),(1540,103),(1585,112),(1613,138),(1623,175),(1615,240),(1570,430),(1520,650),(1470,850),(1452,905),(1425,945),(1380,966),(1000,973),(660,984),(610,970),(572,935),(552,890),(520,750),(470,500),(420,290)]
SOL=[(-10,205),(15,215),(40,240),(58,290),(95,450),(125,600),(150,760),(170,900),(182,960),(170,1000),(120,1035),(60,1066),(-10,1096)]
SAG=[(1942,440),(1915,500),(1880,610),(1850,730),(1822,850),(1810,905),(1818,935),(1850,970),(1900,993),(1942,1005)]
SOLD=[(-10,135),(30,165),(75,215),(105,290),(150,480),(190,660),(225,830),(262,960),(272,1010),(262,1060),(235,1096)]
SAGD=[(1942,280),(1900,380),(1860,520),(1810,700),(1765,860),(1745,930),(1750,985),(1790,1040),(1850,1075),(1942,1092)]
P=lambda L:np.array(L,float)*K
def egri(L,n,kap=True):                       # Catmull-Rom, eşit yay
    L=P(L);m=len(L);o=[]
    rng=range(m) if kap else range(m-1)
    for i in rng:
        g=(lambda j:L[j%m]) if kap else (lambda j:L[min(max(j,0),m-1)])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,24,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.array(o+([o[0]] if kap else [L[-1]]));s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];q=np.linspace(0,s[-1],n+1);r=np.stack([np.interp(q,s,o[:,k]) for k in(0,1)],1);return r[:-1] if kap else r
def main():
    cam=np.zeros((H,W),np.uint8)
    for L in(IC,): cv2.fillPoly(cam,[egri(L,400).astype(int)],255)
    # cam kenarı yırtık: grabCut ile ince ayar
    gc=np.full((H,W),cv2.GC_BGD,np.uint8);d1=cv2.erode(cam,np.ones((41,41)));d2=cv2.dilate(cam,np.ones((25,25)));gc[d2>0]=cv2.GC_PR_BGD;gc[cam>0]=cv2.GC_PR_FGD;gc[d1>0]=cv2.GC_FGD
    lab=cv2.cvtColor(A,cv2.COLOR_BGR2LAB).astype(int);tan=((lab[...,0]>95)&(lab[...,2]>129)&(d1==0)&(d2>0)).astype(np.uint8)*255
    tan=cv2.morphologyEx(tan,cv2.MORPH_CLOSE,np.ones((5,5)));ic=cam.copy();ic[tan>0]=0
    n,l,st,_=cv2.connectedComponentsWithStats(ic);ic=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255;ic=cv2.morphologyEx(ic,cv2.MORPH_OPEN,np.ones((7,7)));ic=cv2.morphologyEx(ic,cv2.MORPH_CLOSE,np.ones((5,5)))
    # delikleri doldur (iç bölgedeki parlak bulutlar)
    ic[d1>0]=255
    yan=np.zeros((H,W),np.uint8)
    for L in(SOL,SAG): e=egri(L,200,False);cv2.fillPoly(yan,[np.r_[e].astype(int)],255)
    tum=cv2.max(ic,yan);tum=cv2.GaussianBlur(tum,(0,0),.9)
    # cam üstü: yansıma, çizik, nişan çizgisi
    F=A.astype(np.float32);kucuk=cv2.medianBlur(A,5).astype(np.float32)
    limb=np.interp(np.arange(W),P([(0,437),(530,437),(750,447),(1000,475),(1200,520),(1350,565),(1420,590),(1932,760)])[:,0],P([(0,437),(530,437),(750,447),(1000,475),(1200,520),(1350,565),(1420,590),(1932,760)])[:,1])-18
    gok=(np.arange(H)[:,None]<limb[None]).astype(np.float32);gok=cv2.GaussianBlur(gok,(0,0),12);ek=np.clip(kucuk-16,0,None)*gok[...,None]
    alt=np.clip((np.arange(H)[:,None]-1010)/120.,0,1)*np.ones((1,W));ek=np.maximum(ek,np.clip(kucuk-18,0,None)*alt[...,None])
    genis=cv2.resize(cv2.medianBlur(cv2.resize(A,None,fx=.25,fy=.25),21),(W,H)).astype(np.float32);ek=np.maximum(ek,np.clip(kucuk-genis-7,0,60)*(1-gok[...,None]))
    kir=np.clip((np.arange(W)-1815)/60.,0,1)[None]*np.ones((H,1));ek=np.maximum(ek,np.clip(kucuk-14,0,90)*kir[...,None]*(1-.75*(np.abs(np.arange(H)[:,None]-limb[None]-30)<60)[...,None]))
    koyu=np.clip(1-(kucuk+6)/(genis+6),0,1).max(2)*(1-gok);koyu[koyu<.18]=0
    yb=np.arange(H)[:,None]-limb[None];bant=np.clip((yb+75)/45,0,1)*np.clip((330-yb)/120,0,1);bant*=np.clip((1880-np.arange(W))/50.,0,1)[None];bant=np.maximum(bant,np.clip((yb+20)/20,0,1)*np.clip((120-yb)/50,0,1));ek*=(1-bant)[...,None];ek[yan>0]=0
    ek[tum<250]=0;cv2.imwrite('ek.png',np.clip(ek,0,255).astype(np.uint8));cv2.imwrite('koyu.png',(koyu*255*(tum>250)).astype(np.uint8))
    # tutamak maskeleri ve arkalarının onarımı
    T=np.zeros((H,W),np.uint8)
    TU=[[(243,352),(300,342),(330,380),(325,440),(330,470),(352,640),(382,770),(415,790),(425,860),(420,875),(385,878),(372,868),(345,830),(345,775),(322,660),(275,425),(245,400)],[(1700,350),(1765,352),(1770,370),(1797,372),(1797,425),(1782,430),(1765,560),(1705,800),(1680,845),(1645,840),(1600,805),(1598,760),(1640,735),(1645,745),(1725,440),(1695,430),(1695,390)]]
    for L in TU: cv2.fillPoly(T,[P(L).astype(int)],255)
    T2=cv2.dilate(T,np.ones((9,9)));kk=cv2.inpaint(cv2.resize(A,None,fx=.5,fy=.5),cv2.resize(T2,None,fx=.5,fy=.5,interpolation=0),9,cv2.INPAINT_TELEA);arka=A.copy();u=cv2.resize(kk,(W,H));arka[T2>0]=u[T2>0]
    rng=np.random.default_rng(1);arka[T2>0]=np.clip(arka[T2>0]+rng.normal(0,3,(int((T2>0).sum()),1)),0,255)
    cv2.imwrite('cerceve.png',np.dstack([arka,255-tum]));cv2.imwrite('tutamak.png',np.dstack([A,cv2.GaussianBlur(T,(0,0),1.)]));cv2.imwrite('tam.png',np.dstack([A,np.full((H,W),255,np.uint8)]));json.dump(TU,open('tu.json','w'))
    o=A.copy();o[tum>128]=(200,60,200);o=cv2.addWeighted(o,.8,cv2.merge([T*0,T,T]),.3,0);cv2.imwrite('kontrol.jpg',cv2.vconcat([cv2.resize(o,(1400,788)),cv2.resize(cv2.convertScaleAbs(cv2.imread('ek.png'),alpha=2),(1400,788))]))
if __name__=='__main__': main()
