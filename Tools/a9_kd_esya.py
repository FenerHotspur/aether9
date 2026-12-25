# Kadronun elindekiler (Paketler_2412/kadro): süpürge, fırça, kürek, pano, dürbün -> Paket/Orman/SM_OY_{Supurge,Firca,Kurek,Pano,Durbun}.fbx + T_OY_Arac.png.  python3 Tools/a9_kd_esya.py
# Uzun sapların sıfırı üst elin yeri, sap -Z'ye iner, ucu -1,38 m'de yere değer. Pano ve dürbünün sıfırı ortasıdır.
s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[s0.index("import bpy"):s0.index("# --- asfalt")].replace("A=np.zeros((2048,2048,4)","A=np.zeros((1024,1024,4)"))
def koy(ad,t,x,y,p):
    h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
def bol(ad,u,v): x,y,w,h=Y[ad];return((x+2+u*(w-4))/1024,(y+2+v*(h-4))/1024)
Y.clear();R_='/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/kadro/asil/';C3,C2=cv2.imread(R_+'03_yol_saha.jpg'),cv2.imread(R_+'02_temizlik_bakim.jpg');o=lambda x0,y0,k,P:[(x0+x/k,y0+y/k) for x,y in P]
koy('sup',ac(C3,o(980,560,3,[(112,116),(238,116),(284,470),(28,432)]),300,440),0,0,225);koy('kur',ac(C3,o(280,585,3.6,[(38,152),(226,114),(306,428),(130,468)]),300,440),304,0,110);koy('tah',ac(C2,o(255,650,3,[(44,96),(344,42),(346,70),(48,122)]),400,60),608,0,215);koy('kil',ac(C2,o(255,650,3,[(56,130),(342,80),(366,146),(26,200)]),400,200),608,64,230);koy('sap',ac(C3,[(1055,345),(1062,345),(1053,498),(1046,498)],40,500),608,270,170)
koy('mdf',np.float32((60,92,128))*(1+gur(200,140,3,1.)),652,270,180);koy('kag',np.float32((196,208,214))*(1+gur(200,140,20,2.)),796,270,220);[cv2.line(A,(806,292+i*11),(806+int(rg.integers(60,112)),292+i*11),(120,112,104,220),1) for i in range(14)];koy('kara',np.float32((26,26,27))*(1+gur(100,100,2,.6)),652,480,110);koy('cam_',np.float32((70,44,26))*(1+gur(40,40,2,.6)),760,480,20);koy('cel',np.float32((104,108,110))*(1+gur(100,100,2,.6)),804,480,90)
cv2.imwrite(K+'T_OY_Arac.png',A)
MT=['OY_Arac'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);UV4=((0,1),(1,1),(1,0),(0,0));exec(s0[s0.index("def yaz_("):s0.index("L=24.")])
def elips(P,ad,n=14):                                                     # yassı fırça gövdesi: (z, yarı en, yarı kalınlık); resim önden ve arkadan yansır
    z0,z1=P[0][0],P[-1][0]
    for (a,b,c),(d,e,f) in zip(P,P[1:]):
        for i in range(n): p,r=2*math.pi*i/n,2*math.pi*(i+1)/n;q([(b*math.cos(p),c*math.sin(p),a),(e*math.cos(p),f*math.sin(p),d),(e*math.cos(r),f*math.sin(r),d),(b*math.cos(r),c*math.sin(r),a)],[bol(ad,.5+.5*math.cos(w),(z0-z)/(z0-z1)) for w,z in((p,a),(p,d),(r,d),(r,a))])
bo((0,0,.14),(0,0,-.95),.0125,'sap',8);elips([(-.93,.026,.020),(-.97,.055,.028),(-1.05,.070,.030),(-1.16,.078,.028),(-1.27,.100,.030),(-1.38,.130,.034)],'sup');yaz_('SM_OY_Supurge')
bo((0,0,.14),(0,0,-1.28),.0125,'sap',8);bo((0,0,-1.20),(0,0,-1.29),.018,'cel',8);ku((0,0,-1.305),(.46,.070,.045),'tah');elips([(-1.325,.225,.032),(-1.38,.240,.040)],'kil',20);yaz_('SM_OY_Firca')
bo((0,0,.14),(0,0,-.98),.014,'sap',8);bo((0,0,-.92),(0,0,-1.04),.019,'cel',8);xs=np.linspace(-1,1,5)
for a,b in zip(xs,xs[1:]):
    for c,d in((0,.5),(.5,1.)): f=lambda u,v:(u*(.115-.012*v),.018*(u*u)-.03*v*v,-1.0-.38*v+.02*u*u*v);q([f(a,d),f(b,d),f(b,c),f(a,c)],[bol('kur',(u+1)/2,v) for u,v in((a,d),(b,d),(b,c),(a,c))])
yaz_('SM_OY_Kurek')
ku((0,0,0),(.235,.006,.32),'mdf');q([(-.105,-.0045,-.15),(.105,-.0045,-.15),(.105,-.0045,.135),(-.105,-.0045,.135)],[bol('kag',*v) for v in UV4]);ku((0,-.008,.148),(.10,.014,.022),'cel');yaz_('SM_OY_Pano')
for s in(-1,1): bo((s*.034,-.075,0),(s*.034,.02,0),.024,'kara',12);bo((s*.034,.02,0),(s*.034,.06,0),.017,'kara',12);bo((s*.034,-.0765,0),(s*.034,-.074,0),.021,'cam_',12)
bo((0,-.02,0),(0,.03,0),.008,'kara',8);yaz_('SM_OY_Durbun')
