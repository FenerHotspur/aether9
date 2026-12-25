# Nora'nın babasına pastel boyayla çizdiği roket: T_IM_Foto.png'nin alt yarısı (eskiden aile fotoğrafının ikinci, neredeyse aynı karesi vardı; sahibi fark etti, 25 Aralık).
#   python3 Tools/a9_nora_resim.py      -> Kaynak_Varliklar/Immersion/Foto/T_IM_Foto.png (alfa ve üst yarı değişmez)
import cv2,numpy as np,math,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Immersion/Foto/T_IM_Foto.png';im=cv2.imread(P,-1);R=np.random.default_rng(7);W,H=1500,1010
n=lambda s,a:cv2.resize(R.standard_normal((max(2,H//s),max(2,W//s))).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*a
kagit=np.empty((H,W,3),'f4');kagit[:]=(196,217,226);kagit+=(n(90,5)+n(14,2.2)+n(2,2.6))[...,None]
yy,xx=np.mgrid[0:H,0:W];kenar=np.minimum.reduce([xx,yy,W-xx,H-yy]).astype('f4');kagit*=(1-.13*np.exp(-kenar/38))[...,None]
dis=np.clip(.62+n(3,.30)+n(1,.20),0,1)                                                    # kâğıdın dişi: mum yalnız tepelere tutunur
def cizgi(p,renk,kal,bas=.85,tur=2):
    global kagit
    for _ in range(tur):
        q=[]
        for a,b in zip(p,p[1:]):
            m=max(2,int(math.dist(a,b)/9))
            for i in range(m): q.append((a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m))
        q.append(p[-1]);q=np.array(q,'f4');t=np.arange(len(q));q+=np.stack([np.interp(t,np.arange(0,len(q)+8,8),R.normal(0,2.6,len(np.arange(0,len(q)+8,8)))) for _ in 'xy'],1)+R.normal(0,2.2,2)
        M=np.zeros((H,W),np.uint8);cv2.polylines(M,[np.round(q*8).astype(int)],False,255,kal,cv2.LINE_AA,3);M=cv2.GaussianBlur(M,(0,0),1.1).astype('f4')/255
        g=np.clip((M*1.15-(1-dis))*2.4,0,1)*bas;kagit=kagit*(1-g[...,None])+np.array(renk[::-1],'f4')*g[...,None]
def boya(poly,renk,aci,ara,kal,bas=.7):                                                   # içini çocuk gibi karala: tek yöne zikzak, dışarı taşar
    poly=np.array(poly,'f4');c=poly.mean(0);a=math.radians(aci);u=np.array([math.cos(a),math.sin(a)]);v=np.array([-u[1],u[0]]);d=(poly-c)@v;z=[]
    for k in np.arange(d.min(),d.max(),ara):
        s=[]
        for i in range(len(poly)):
            p,q=poly[i],poly[(i+1)%len(poly)];dp,dq=(p-c)@v-k,(q-c)@v-k
            if dp*dq<0: s.append(((p+(q-p)*dp/(dp-dq))-c)@u)
        if len(s)>1: a_,b_=min(s)-R.uniform(-3,8),max(s)+R.uniform(-3,8);e=[c+u*a_+v*k,c+u*b_+v*k];z+=e if len(z)%4==0 else e[::-1]
    if len(z)>1: cizgi([tuple(x) for x in z],renk,kal,bas,1)
daire=lambda x,y,r,n_=26,ey=1:[(x+r*math.cos(t),y+r*ey*math.sin(t)) for t in np.linspace(.3,2*math.pi+.55,n_)]
kirmizi,mavi,sari,yesil,kahve,siyah,gri,ten,turuncu=(196,48,40),(44,84,160),(232,184,44),(64,128,62),(120,74,42),(44,40,42),(126,128,132),(222,164,126),(222,116,40)
boya([(0,850),(1500,830),(1500,1000),(0,1000)],yesil,4,17,13,.62);cizgi([(20,852),(500,838),(980,848),(1480,834)],yesil,12)
# roket
g=[(690,250),(640,360),(636,760),(790,760),(786,360),(735,250),(713,196)];boya(g,gri,82,15,10,.42);cizgi(g+[g[0]],siyah,11);boya([(690,250),(735,250),(713,196),(700,215)],kirmizi,20,9,10,.8);boya([(640,360),(786,360),(738,252),(688,252)],kirmizi,8,12,11,.8)
for s in(-1,1): f=[(713+s*76,640),(713+s*160,790),(713+s*78,760)];boya(f,kirmizi,70*s,12,11,.8);cizgi(f+[f[0]],siyah,9)
boya(daire(713,455,46),mavi,30,11,9,.35);cizgi(daire(713,455,47),siyah,10);boya(daire(713,462,24,14),ten,10,8,8,.8);cizgi(daire(713,462,25,16),siyah,5,.8,1);cizgi([(704,456),(705,459)],siyah,7);cizgi([(722,456),(723,459)],siyah,7);cizgi([(702,470),(713,477),(724,470)],kirmizi,5)
cizgi([(740,440),(790,410),(800,392)],siyah,7)                                           # pencereden sallanan kol
for x,b,r in((660,80,turuncu),(690,125,sari),(716,95,kirmizi),(742,130,sari),(768,78,turuncu)): cizgi([(x,772),(x-10,772+b*.5),(x+4,772+b),(x+9,772+b*.4),(x+8,772)],r,12,.85)
# Ay ve yıldızlar, bekleyen aile
boya(daire(1250,205,112),sari,35,15,12,.7);cizgi(daire(1250,205,114),turuncu,10);cizgi([(1212,180),(1214,190)],siyah,10);cizgi([(1286,180),(1288,190)],siyah,10);cizgi([(1200,236),(1230,262),(1272,262),(1302,234)],siyah,9)
for x,y in((160,140),(420,90),(960,130),(1040,330),(330,300),(1400,430)): [cizgi([(x-20*math.cos(t),y-20*math.sin(t)),(x+20*math.cos(t),y+20*math.sin(t))],mavi,7,.8,1) for t in(.1,1.15,2.2)]
def kisi(x,y,b,renk,sac,etek):
    cizgi(daire(x,y-b,b*.24),siyah,7);cizgi([(x-b*.24,y-b*1.08),(x-b*.1,y-b*1.27),(x+b*.12,y-b*1.27),(x+b*.25,y-b*1.05)],sac,13)
    p=[(x-b*.12,y-b*.74),(x+b*.12,y-b*.74),(x+b*(.27 if etek else .15),y-b*.26),(x-b*(.27 if etek else .15),y-b*.26)];boya(p,renk,80,10,9,.8);cizgi(p+[p[0]],siyah,6)
    for s in(-1,1): cizgi([(x+s*b*.09,y-b*.26),(x+s*b*.11,y)],siyah,7);cizgi([(x+s*b*.12,y-b*.68),(x+s*b*.36,y-b*(.95 if s>0 else .5))],siyah,7)
    cizgi([(x-b*.08,y-b*1.02),(x-b*.075,y-b)],siyah,6);cizgi([(x+b*.08,y-b*1.02),(x+b*.085,y-b)],siyah,6);cizgi([(x-b*.1,y-b*.9),(x,y-b*.86),(x+b*.1,y-b*.9)],kirmizi,5)
kisi(1080,872,215,(92,60,120),kahve,True);kisi(1240,880,140,sari,kahve,True)
# yazı: elle, yamuk
HR={'D':[[(0,0),(0,1)],[(0,0),(.6,.2),(.62,.8),(0,1)]],'A':[[(0,1),(.35,0),(.7,1)],[(.14,.62),(.56,.62)]],'Y':[[(0,0),(.33,.48),(.66,0)],[(.33,.48),(.3,1)]],'N':[[(0,1),(0,0),(.6,1),(.6,0)]],'O':[[(.33+.34*math.sin(t),.5-.5*math.cos(t)) for t in np.linspace(0,6.6,14)]],'R':[[(0,1),(0,0),(.55,.12),(.52,.46),(0,.52),(.6,1)]],'M':[[(0,1),(.05,0),(.38,.6),(.7,0),(.76,1)]]}
def yaz(m,x,y,b,renk,kal):
    for c in m:
        k=b*R.uniform(.9,1.1);e=R.uniform(-.1,.1);dy=R.uniform(-7,7)
        for h in HR[c]: cizgi([(x+(p*math.cos(e)-q*math.sin(e))*k,y+dy+(p*math.sin(e)+q*math.cos(e))*k) for p,q in h],renk,kal)
        x+=b*.92
yaz('DADDY',95,420,98,kirmizi,13);yaz('NORA',1010,930,54,mavi,9)
cizgi([(470,500),(560,492),(612,478)],siyah,7);cizgi([(588,462),(614,478),(592,496)],siyah,7)
# kat izi, sararma, kahve halkası
kagit*=(1-.10*np.exp(-np.abs(yy-H*.47+3*np.sin(xx/90))/3.2)+.05*np.exp(-np.abs(yy-H*.47-6)/3))[...,None];kagit*=np.clip(np.array([.90,.965,1.]),0,1);kagit+=n(1,1.6)[...,None]
im[1024:1024+H,0:W,:3]=np.clip(kagit,0,255).astype(np.uint8);cv2.imwrite(P,im);print(im.shape,'yazıldı')
