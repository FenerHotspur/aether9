# BAKKALIN ÖNÜ: ana caddeye (y 50,5) inen kabuk kırığı otopark, tekerlek kütükleri, bisiklet demiri -> Florida/Bakkal/SM_FL_BkOnYol.fbx (T_FL_Bk_Park.png kendi dokusu değil, T_FL_Bk'nin toprağıdır)
#   python3 Tools/a9_bk_park.py; python3 Tools/a9_fl_isik.py Bakkal BkOnYol 512       Eksen a9_bk_oda.py ile aynı; yol y = -26,7
d_=open('/home/claude/aether9/Tools/a9_bk_dis.py',encoding='utf-8').read();i=d_.index("t=isiksiz(cv2.resize(RM['cephe']");exec(d_[:i]);t_=d_.index("cv2.imwrite(K+'T_FL_Bk.png'")
A=cv2.imread(K+'T_FL_Bk.png',-1);Y={'toprak':(764,1538,250,250),'mese':(2,1538,250,250),'beton':(764,1284,250,250),'celik':(1272,1284,250,250),'koyu':(1018,1284,250,250)}
rk=np.random.default_rng(5);c=duz((168,156,132),508,508);g1=gr(508,508,2.2);g2=gr(508,508,30);c=c*(1+.10*g1+.05*g2)[...,None]
for _ in range(2600): p=(int(rk.integers(508)),int(rk.integers(508)));e=float(rk.uniform(.75,1.35));cv2.ellipse(c,p,(int(rk.integers(1,4)),int(rk.integers(1,3))),float(rk.uniform(0,180)),0,360,tuple(float(v)*e for v in(150,176,188)),-1,cv2.LINE_AA)
x0,y0=1022,770;assert A[y0:y0+508,x0:x0+508,:3].sum()==0 or 'kabuk' in open(K+'park.txt').read();A[y0:y0+508,x0:x0+508,:3]=np.clip(c,0,255);A[y0:y0+508,x0:x0+508,3]=225;Y['kabuk']=(x0,y0,508,508);cv2.imwrite(K+'T_FL_Bk.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);open(K+'park.txt','w').write('kabuk 1022 770')
j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k]);q_=open('/home/claude/aether9/Tools/a9_so_dis.py',encoding='utf-8').read();exec(q_[q_.index('def yaz(ad)'):q_.index('X0,X1,Y0,Y1,H=')])
zz=lambda x,y:-.215+(y+8.3)/18.4*.150+.010*math.sin(x*.8+y*.5)      # önde -0,215; yolda -0,365
XA=lambda y:8.2+1.4*sm(-22.,-26.7,y)
for a in range(6):
    for b in range(7):
        y0,y1=-26.7+18.4*b/7,-26.7+18.4*(b+1)/7;P=[]
        for u,y in((a,y0),(a+1,y0),(a+1,y1),(a,y1)): X=float(XA(y));x=-X+2*X*u/6;P.append((x,y,zz(x,y)))
        q(P,[bol('kabuk',*t) for t in T4])
for s in(-1,1):      # kenarı toprağa iner
    for b in range(7):
        y0,y1=-26.7+18.4*b/7,-26.7+18.4*(b+1)/7;xa,xb=s*float(XA(y0)),s*float(XA(y1));q([(xa,y0,zz(xa,y0)),(xb,y1,zz(xb,y1)),(xb+s*.7,y1,zz(xb,y1)-.30),(xa+s*.7,y0,zz(xa,y0)-.30)][::s],[bol('toprak',*t) for t in T4][::s])
for i in range(4): x=-5.7+3.8*i;boru([(x-.95,-9.3,zz(x,-9.3)+.09),(x+.95,-9.3,zz(x,-9.3)+.09)],.105,'mese',10)
for i in range(3): x=6.6+.42*i;boru([(x,-8.9,-.4),(x,-8.9,.42),(x+.14,-8.9,.50),(x+.28,-8.9,.42),(x+.28,-8.9,-.4)],.017,'celik',7)
yaz('BkOnYol')
