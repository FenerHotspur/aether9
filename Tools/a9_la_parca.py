# Laboratuvarın ayrı parçaları: hassas terazinin kolu ve kefesi (Paket/Laboratuvar, T_LA_Terazi.png), musluğun suyu ve kontrol binasının kuzey yüzündeki kapı (SM_LA_Kapi + Paket/Dis/T_DV_Lab.png).   python3 Tools/a9_la_parca.py
_b=open('/home/claude/aether9/Tools/a9_bi_parca.py',encoding='utf-8').read()
_s=open('/home/claude/aether9/Tools/a9_el_parca.py',encoding='utf-8').read().replace('Paket/Elektrik/','Paket/Laboratuvar/');exec(_s[:_s.index("B4=[")]);B4=[(0,1),(1,1),(1,0),(0,0)]
# doku: sütun 0 pirinç, 1 çelik; dikey: yüzün yönüne göre pişmiş ışık (0 yukarı bakan, 1 aşağı bakan)
T=np.zeros((128,64,3),'f');v=np.linspace(0,1,128)[:,None]
for i,c in enumerate(((96,168,206),(176,180,178))): T[:,32*i:32*i+32]=np.float32(c)*(1.08-.78*v**.8+.55*np.exp(-((v-.36)/.05)**2))[...,None]
cv2.imwrite(K+'T_LA_Terazi.png',T.clip(0,255).astype('uint8'))
def boru_(P,r,m,n=6):
    P=[np.array(p,float) for p in P]
    for a,b in zip(P,P[1:]):
        t=(b-a)/np.linalg.norm(b-a);u=np.cross(t,(0,1,0) if abs(t[1])<.9 else (1,0,0));u/=np.linalg.norm(u);w=np.cross(t,u);C=[(math.cos(2*math.pi*i/n)*u+math.sin(2*math.pi*i/n)*w) for i in range(n)]
        for i in range(n): c,d=C[i],C[(i+1)%n];f=lambda e:((m*32+16)/64,.5-.47*e[2]);q([tuple(a+c*r),tuple(a+d*r),tuple(b+d*r),tuple(b+c*r)],[f(c),f(d),f(d),f(c)])
def torna_(z0,P,m,n=22):
    for (za,ra),(zb,rb) in zip(P,P[1:]):
        nz=(ra-rb)/max(math.hypot(ra-rb,zb-za),1e-9)
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;f=lambda t:((m*32+16)/64,.5-.47*max(-1,min(1,nz*.9+.25*math.cos(t-2.))));q([(ra*math.cos(a),ra*math.sin(a),z0+za),(ra*math.cos(b),ra*math.sin(b),z0+za),(rb*math.cos(b),rb*math.sin(b),z0+zb),(rb*math.cos(a),rb*math.sin(a),z0+zb)],[f(a),f(b),f(b),f(a)])
A_=.068                                                                      # kolun yarı boyu
boru_([(-A_-.012,0,.004),(-A_,0,.002),(-.03,0,.016),(0,0,.022),(.03,0,.016),(A_,0,.002),(A_+.012,0,.004)],.0026,1);boru_([(-A_,0,.0),(-.03,0,-.004),(0,0,-.008),(.03,0,-.004),(A_,0,.0)],.0024,1)
for x in(-.045,-.022,0,.022,.045): boru_([(x,0,-.004),(x+.011*(1 if x<0 else -1 if x>0 else 0),0,.013)],.0018,1)
boru_([(0,-.006,-.004),(0,-.012,-.19)],.0012,1);torna_(0,[(.022,.004),(.028,.007),(.033,.004),(.034,.0002)],0);[boru_([(s*A_,0,.004),(s*A_,0,-.006)],.0032,0) for s in(-1,1)];yaz('SM_LA_Kol','LA_Terazi')
R_=.036;boru_([(0,0,0),(0,0,-.010)],.0016,0);[boru_([(0,0,-.010),(s*R_,0,-.040),(s*R_,0,-.166)],.0013,0) for s in(-1,1)];torna_(-.172,[(0,.0002),(0,.022),(.004,.031),(.011,.037),(.013,.038),(.012,.036),(.005,.030),(.002,.021),(.002,.0002)],0);yaz('SM_LA_Kefe','LA_Terazi')
torna_(0,[(0,.0002),(0,.0055),(.012,.0055),(.0125,.0030),(.016,.0030),(.018,.0050),(.0205,.0045),(.021,.0002)],0,14);yaz('SM_LA_Agirlik','LA_Terazi')
n=10;[q([(.0055*math.cos(a),.0055*math.sin(a),0),(.0055*math.cos(b),.0055*math.sin(b),0),(.0042*math.cos(b),.0042*math.sin(b),-.34),(.0042*math.cos(a),.0042*math.sin(a),-.34)],[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]) for i in range(n) for a,b in((2*math.pi*i/n,2*math.pi*(i+1)/n),)];yaz('SM_LA_Su','SL_Su')
MK='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/mimari_kiti/asil/'
_k=_b[_b.index("# ---- kapı"):].replace('COMPUTER ROOM','LABORATORY').replace('DOOR IS HEAVY.  SO IS THE COMPUTER.','PLEASE LEAVE THE LAKE OUTSIDE.').replace('CONTROL, EAST SIDE','CONTROL, NORTH SIDE').replace('T_DV_Bil','T_DV_Lab').replace('SM_BI_Kapi','SM_LA_Kapi').replace("'DV_Bil'","'DV_Lab'");exec(_k)
