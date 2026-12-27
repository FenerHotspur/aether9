# MAY yakıt şirketinin garajı (sahibin isteği, 27 Aralık 2026 12:41): MAY'ın garajının aynısı + beton giriş, yakıt tankı, dolum ağzı, yol levhası. Üç yerde aynı parça durur (A9MaySim.h Home).
#   python3 Tools/a9_my_depo.py            -> /tmp/t/mg.blend yerine /tmp/my_bake; ardından: python3 /tmp/my_pisir.py mg pisir   (güneş bu yönde: kapı doğuya bakar)
# Eksen a9_mg_may_garaj.py ile aynı: kapı y=0'da -Y'ye bakar; yolun ortası y=-14; x = tünelin +Y'si. Doku garajın atlasıdır.
s_=open('/home/claude/aether9/Tools/a9_mg_may_garaj.py',encoding='utf-8').read().replace("cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/MayGaraj/T_MG_Esya.png',A)","")
s_=s_.replace("/home/claude/aether9/Kaynak_Varliklar/Paket/MayGaraj/kati.json","/tmp/my_bake/kati.json").replace("/tmp/t/mg.blend","/tmp/my_bake/mg.blend").replace("/tmp/t/mg_isik.json","/tmp/my_bake/mg_isik.json")
i=s_.index("print('köşe',len(V)");EK='''
# --- giriş betonu: kapıdan yolun kenarına; 2,2 m'lik döküm derzleriyle
_n=4
for k in range(_n):
    a,b_=-2.2-7.35*k/_n,-2.2-7.35*(k+1)/_n;za,zb=-.045-.040*k/_n,-.045-.040*(k+1)/_n
    for s0_,s1_ in((-3.6,0.),(0.,3.6)): q([(s0_+.006,b_+.012,zb),(s1_-.006,b_+.012,zb),(s1_-.006,a,za),(s0_+.006,a,za)],[bol('beton',.10+.4*(k%2),1 if s0_<0 else .5),bol('beton',.10+.4*(k%2),.5 if s0_<0 else 0),bol('beton',.50+.4*(k%2),.5 if s0_<0 else 0),bol('beton',.50+.4*(k%2),1 if s0_<0 else .5)])
    for sx in(1,-1): P=[(sx*3.594,b_,zb),(sx*3.594,a,za),(sx*3.594,a,-.42),(sx*3.594,b_,-.42)];q(P if sx<0 else P[::-1],[bol('beton',*t) for t in((0,0),(.3,0),(.3,.05),(0,.05))])
# --- tank: 16.000 L, iki beton beşik üstünde, alçak blok havuzun içinde
TX,TY=-6.55,3.6
bx((TX,TY,-.10),(3.7,6.2,.16),'beton')
for o_,u_,L_ in(((TX-1.95,TY-3.2),(1,0,0),3.9),((TX+1.95,TY-3.2),(0,1,0),6.4),((TX+1.95,TY+3.2),(-1,0,0),3.9),((TX-1.95,TY+3.2),(0,-1,0),6.4)): duv((o_[0],o_[1],-.25),u_,L_,.62)
bx((TX,TY-3.1,.39),(3.94,.22,.05),'kasagri');bx((TX,TY+3.1,.39),(3.94,.22,.05),'kasagri');[bx((TX+sx*1.86,TY,.39),(.22,6.0,.05),'kasagri') for sx in(1,-1)]
for o_,u_,L_ in(((TX+1.75,TY-3.0),(-1,0,0),3.5),((TX-1.75,TY-3.0),(0,1,0),6.0),((TX-1.75,TY+3.0),(1,0,0),3.5),((TX+1.75,TY+3.0),(0,-1,0),6.0)): duv((o_[0],o_[1],-.03),u_,L_,.40)
[bx((TX,TY+y_,.42),(1.7,.34,.90),'beton') for y_ in(-1.45,1.45)]
R_=1.06;tor((TX,TY-2.45,1.72),(0,1,0),[(0,.001),(.02,.55),(.10,.88),(.22,R_)]+[(.22+4.46*k/6.,R_+(.006 if k%2 else 0)) for k in range(1,7)]+[(4.80,.88),(4.88,.55),(4.90,.001)],'galv',34)
[tor((TX,TY-2.45+y_,1.72),(0,1,0),[(0,R_),(.0,R_+.014),(.06,R_+.014),(.06,R_)],'kasagri',34) for y_ in(1.0,2.45,3.90)]
tor((TX,TY-.6,2.74),(0,0,1),[(0,.30),(.14,.30),(.15,.34),(.19,.34),(.20,.001)],'kasagri',20);boru([(TX,TY+1.5,2.74),(TX,TY+1.5,3.9),(TX+.10,TY+1.5,4.02),(TX+.22,TY+1.5,3.90)],.035,'galv',8)
for sx in(-.22,.22): boru([(TX+1.13,TY+.9+sx,-.02),(TX+1.13,TY+.9+sx,2.55),(TX+.55,TY+.9+sx,2.92),(TX+.20,TY+.9+sx,2.80)],.018,'sarib',7)
[boru([(TX+1.13,TY+.68,.28+.28*k),(TX+1.13,TY+1.12,.28+.28*k)],.011,'sarib',5) for k in range(9)]
# --- tanktan garajın içine: boru, el vanası, kapaklı dolum ağzı (içeride, kapının solunda: x -2,86; y 1,35; z 0,92)
boru([(TX+.55,TY-1.9,.90),(TX+1.45,TY-1.9,.90),(TX+1.45,TY-1.9,.62),(TX+2.45,TY-1.9,.62),(TX+2.45,1.35,.92),(-3.40,1.35,.92),(-2.98,1.35,.92)],.055,'kirmizi',12)
tor((-3.02,1.35,.92),(1,0,0),[(0,.10),(.03,.10),(.032,.062),(.14,.062),(.145,.078),(.17,.078),(.172,.001)],'celik',18);tor((-2.93,1.35,1.02),(0,0,1),[(0,.03),(.06,.03),(.065,.012),(.12,.012)],'kasagri',10);tor((-2.93,1.35,1.14),(0,0,1),[(-.012,.105),(0,.118),(.012,.105),(0,.092),(-.012,.105)],'kirmizi',20);[bx((-2.93,1.35,1.14),((.20,.014,.010) if k else (.014,.20,.010)),'kirmizi') for k in range(2)]
tor((TX+1.45,TY-1.9,.76),(0,0,1),[(-.06,.09),(.06,.09)],'kasagri',14);tor((TX+1.62,TY-1.9,.90),(1,0,0),[(-.012,.13),(0,.145),(.012,.13),(0,.115),(-.012,.13)],'kirmizi',20)
KATI.append((TX-1.95,TX+1.95,TY-3.2,TY+3.2));KATI.append((-WI,-2.80,1.20,1.50))
# --- yol levhası: iki direk, iki yüz; yoldan gelen ve giden okur
LX,LY=5.0,-7.7
for y_ in(-1.5,1.5): boru([(LX,LY+y_,-.5),(LX,LY+y_,2.75)],.045,'kasagri',10)
bx((LX,LY,2.35),(.05,3.3,.66),'tahta')
for sx in(1,-1): P=[(LX+sx*.031,LY-1.62*sx,2.06),(LX+sx*.031,LY+1.62*sx,2.06),(LX+sx*.031,LY+1.62*sx,2.64),(LX+sx*.031,LY-1.62*sx,2.64)];res('tabela',P)
KATI+=[(LX-.10,LX+.10,LY-1.6,LY-1.4),(LX-.10,LX+.10,LY+1.4,LY+1.6)]
# --- yağ varilleri
for x_,y_ in((4.75,-.75),(5.35,-.60),(5.02,-.10)): yer(fici,x_,y_)
KATI.append((4.45,5.65,-1.05,.20))
'''
exec(s_[:i]+EK+s_[i:])
