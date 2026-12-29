# RADYOLAR (sahip, 29 Aralık 2026 03:18: "hâlâ sürükle bırak assetler görüyorum, radyolar falan"): onun resimlerinden, kendi doku sayfalarıyla -> Florida/RadyoAlici/{SM_FR_Ceviz,SM_FR_Krem,...}.fbx + T_FR_{Ceviz,Krem}_{Esya,Kabart}.png
#   python3 Tools/a9_radyo_yap.py [bak]      Eksen: cm, önü +X, altı z=0 (A9MediaSet ile aynı). Ceviz: medya/08 (oyuncunun evi). Krem: medya/02 (Earl'ün evi: ucuz masa radyosu).
# Doku alfası odaların kodudur: <.18 ışıklı, .225-.268 metal, üstü pürüz. Kabart: RG eğim, B pürüz çarpanı.
import bpy,bmesh,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R0='/home/claude/aether9/';K=R0+'Kaynak_Varliklar/Florida/RadyoAlici/';AS=R0+'Kaynak_Varliklar/Paketler_2612/medya/asil/';h_=open(R0+'Tools/a9_so_oda.py',encoding='utf-8').read();rg=np.random.default_rng(1969);N=1024
exec(h_[h_.index("FB='/root"):h_.index("sm=lambda a,b,x")]);exec(h_[h_.index("def koy(ad"):h_.index("def al(r,P")]);exec(h_[h_.index("def ayr(t"):h_.index("def ciz(w")])
g_=h_[h_.index("def bol(ad"):h_.index("def res(ad")];exec(g_[:g_.index("\ndef kutu_ac")] if "\ndef kutu_ac" in g_ else g_)
duz=lambda c,h,w:np.float32(c[::-1])[None,None]*np.ones((h,w,1),"f")
def sayfa(): global A,KB,Y;A=np.zeros((N,N,4),'uint8');A[...,:3]=(60,60,60);A[...,3]=150;KB=np.full((N,N,3),128,'uint8');Y={}
def duz_(f,k,w,h): a=cv2.imread(AS+f);return cv2.warpPerspective(a,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype('f')
def firca(im,x0,y0,x1,y1,s=9):      # düğmenin yeri fırçalı metalle kapanır, üstüne gerçek düğme gelir
    h,w=y1-y0,x1-x0;p=im[y0:y1,x0:x1];L=cv2.GaussianBlur(p[:,:6].mean(1,keepdims=True),(1,0),sigmaX=.1,sigmaY=30).reshape(h,1,3);Q=cv2.GaussianBlur(p[:,-6:].mean(1,keepdims=True),(1,0),sigmaX=.1,sigmaY=30).reshape(h,1,3);t=np.linspace(0,1,w)[None,:,None]
    g=L*(1-t)+Q*t+cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=30,sigmaY=.6)[...,None]*s*3;m=np.zeros((h,w),'f');m[7:-7,7:-7]=1;m=cv2.GaussianBlur(m,(0,0),3.5)[...,None];im[y0:y1,x0:x1]=p*(1-m)+g*m
def ufak(y0):      # ortak küçük kareler
    F2=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)[...,None]
    koy('krom',524,y0,duz((186,186,184),120,150)+F2(120,150)*18,62);koy('siyah',678,y0,duz((26,26,27),120,150)+gr(120,150,1.2)[...,None]*2,150);koy('kirm',832,y0,duz((226,44,26),56,56),30);A[y0:y0+56,832:888,3]=20
    n=180;q2=np.mgrid[:n,:n]-(n-1)/2;ra=np.hypot(*q2);an=np.arctan2(q2[0],q2[1]);t=np.zeros((n,n,3),'f');t[:]=(172+30*np.cos(2*an+.6)+8*np.sin(ra*2.3)+4*rg.normal(0,1,(n,n)))[...,None];t[ra>n*.485]=84;t[6:34,n//2-3:n//2+3]=(28,28,28);koy('yuzk',832,y0+66,t,62)
    koy('altin',524,y0+130,duz((150,146,138),60,150)+F2(60,150)*9,62);koy('fis',678,y0+130,duz((14,14,14),60,150),190)
def yaz_(ad):      # ağ: UV0 kendi sayfası; kenarları yumuşak
    global V,F,U
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in v) for v in V],[],F);l=me.uv_layers.new(name='UV0');i=0
    for u in U:
        for a,b in u: l.data[i].uv=(a,1-b);i+=1
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002);bm.to_mesh(me);bm.free();me.shade_smooth();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    me.materials.append(bpy.data.materials.get(MAL) or bpy.data.materials.new(MAL));bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons));V,F,U=[],[],[];return o
def halka(L,ad,uz=1.,kap=(True,True)):      # yuvarlak köşeli kesitler boyunca kasa: L=[(x, yarı en, z0, z1, köşe r)]
    H=[]
    for x,hw,z0,z1,r in L:
        P=[]
        for cy,cz,a0 in((hw-r,z1-r,0),(-hw+r,z1-r,90),(-hw+r,z0+r,180),(hw-r,z0+r,270)):
            for k in range(9): a=math.radians(a0+90*k/8);P.append((x,cy+r*math.cos(a),cz+r*math.sin(a)))
        H.append(P)
    n=len(H[0]);d=np.r_[0,np.cumsum([np.linalg.norm(np.array(H[0][(i+1)%n])-H[0][i]) for i in range(n)])]
    for i in range(len(H)-1):
        for j in range(n): j1=(j+1)%n;tri=lambda t:abs((t%2)-1);u0,u1=[tri(d[k]/uz/.30) for k in(j,j+1)];v0,v1=[tri((H[0][0][0]-H[e][0][0])/uz/.17*.9) for e in(i,i+1)];q([H[i][j],H[i][j1],H[i+1][j1],H[i+1][j]][::-1],[bol(ad,u0,v0),bol(ad,u1,v0),bol(ad,u1,v1),bol(ad,u0,v1)][::-1])
    if kap[1]: q(H[-1][::-1],[bol('siyah',.5+p[1],.5+p[2]) for p in H[-1]][::-1])
    return H
def onyuz(ad,x,W,z0,H,nx=1): q([(x,-W/2,z0),(x,W/2,z0),(x,W/2,z0+H),(x,-W/2,z0+H)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
def tirtik(o,r,l,ad='krom',n=44):      # tırtıllı düğme: dişler gerçek
    for i in range(n):
        a0,a1,a2=[2*math.pi*(i+k)/n for k in(0,.5,1)];C=lambda a,rr,x:(o[0]+x,o[1]+rr*math.sin(a),o[2]+rr*math.cos(a))
        for(aa,ra),(ab,rb) in(((a0,r),(a1,r*.955)),((a1,r*.955),(a2,r))): q([C(aa,ra,.0012),C(ab,rb,.0012),C(ab,rb,l-.0012),C(aa,ra,l-.0012)],[bol(ad,.3,.1),bol(ad,.32,.1),bol(ad,.32,.9),bol(ad,.3,.9)])
        q([C(a0,r,l-.0012),C(a2,r,l-.0012),C(a2,r*.93,l),C(a0,r*.93,l)],[bol(ad,.5,.4),bol(ad,.52,.4),bol(ad,.52,.5),bol(ad,.5,.5)])
    m=36;q([(o[0]+l,o[1]+r*.93*math.sin(2*math.pi*i/m),o[2]+r*.93*math.cos(2*math.pi*i/m)) for i in range(m)][::-1],[bol('yuzk',.5+.5*math.sin(2*math.pi*i/m),.5-.5*math.cos(2*math.pi*i/m)) for i in range(m)][::-1])
bpy.ops.wm.read_factory_settings(use_empty=True);V,F,U=[],[],[];OB={}
# =============================== CEVİZ ALICI: ön yüz medya/08'in düzeltilmişi (kadranı a9_md_alici.py yeniden yazar: istasyonlar oyundakilerdir)
sayfa();MAL='M_FR_Ceviz';md=cv2.imread(R0+'Kaynak_Varliklar/Paket/Medya/T_MD_Kasa.png',-1);r=cv2.resize(md[:840,:1400,:3],(1020,612),interpolation=cv2.INTER_AREA).astype('f');k_=1020/1400
al=np.full((612,1020),62.,'f');al[int(330*k_):int(800*k_),int(55*k_):int(785*k_)]=225;x0,y0,x1,y1=[int(v*k_) for v in(62,54,1342,246)];al[y0:y1,x0:x1]=88
hh=ayr(r,.7,5)*.5;b_=slice(int(326*k_),int(806*k_)),slice(int(50*k_),int(790*k_));hh[b_]=ayr(r,.6,3)[b_]*2.6;hh[y0-3:y1+3,x0-3:x1+3]*=.15
koy('on',2,2,r,al,hh,.28)
t=duz_('08_radyo.jpg',[(930,372),(1880,452),(1640,548),(700,455)],510,390);t=t*(t.mean()/np.maximum(cv2.GaussianBlur(t.mean(2),(0,0),60),20))[...,None]*.92;koy('ceviz',2,624,t,122,ayr(t,.7,4)*1.2,.30);ufak(624)
W,H,D=.28,.168,.15;ex=.012
Hx=halka([(D/2+.002,W/2-.0005,.0125,.012+H-.0005,.006),(D/2+.0045,W/2+.003,.009,.012+H+.003,.008),(D/2+.0045,W/2+.0095,.0025,.012+H+.0095,.0125),(D/2+.0020,W/2+ex,0,.024+H,.015),(-D/2+.004,W/2+ex,0,.024+H,.015),(-D/2,W/2+ex-.004,.004,.020+H,.012)],'ceviz')
halka([(D/2-.004,W/2,.012,.012+H,.006),(D/2+.002,W/2-.0005,.0125,.012+H-.0005,.006)][::-1],'ceviz',kap=(False,False));onyuz('on',D/2-.0005,W,.012,H)
yr=lambda px,py:((px/1400-.5)*W,.012+(840-py)/840*H)
def cerceve(x0,y0,x1,y1,kal=.0016,x=D/2-.0005,ad='siyah'):      # pencerenin ve bezin ince çerçevesi
    (a,b),(c,d_)=yr(x0,y1),yr(x1,y0)
    for P0,P1 in(((a,b),(c,b)),((c,b),(c,d_)),((c,d_),(a,d_)),((a,d_),(a,b))): boru([(x+.0004,*P0),(x+.0004,*P1)],kal*.6,ad,6)
cerceve(62,54,1342,246);cerceve(55,330,785,800,.0022)
for px,py,rr in((964,708,.0095),(1233,708,.0095)): y,z=yr(px,py);tor((D/2-.001,y,z),(1,0,0),[(0,rr*1.2),(.0012,rr*1.15),(.0013,rr)],'siyah',28);tirtik((D/2,y,z),rr,.012)
y,z=yr(843,708);tor((D/2-.001,y,z),(1,0,0),[(0,.0055),(.002,.0055),(.0021,.0040),(.006,.0036),(.0061,.0)],'krom',16);boru([(D/2+.003,y,z),(D/2+.010,y,z+.0035),(D/2+.014,y,z+.0055)],.0019,'krom',10)
tor((-.03,.118,.024+H-.001),(0,0,1),[(0,.0095),(.003,.0090),(.0045,.0060),(.010,.0055),(.013,.0040),(.0131,0)],'krom',20)
B0,B1=np.array((-.03,.118,H+.034)),np.array((-.046,-.13,H+.115));T_=lambda t:tuple(B0+(B1-B0)*t)
for t0,t1,rr in((0,.40,.0032),(.39,.70,.0025),(.69,.98,.0018)): boru([T_(t0),T_(t1)],rr,'krom',10)
tor(T_(.975),B1-B0,[(0,.0018),(.002,.0034),(.006,.0034),(.008,.0020),(.0081,0)],'krom',12)
for sx in(1,-1):
    for sy in(1,-1): tor((sx*.052,sy*.120,.0005),(0,0,-1),[(0,.0085),(.0035,.0080),(.004,0)],'siyah',14)
ku((-D/2-.0006,0,.10),(.003,W-.02,H-.02),'siyah',pah=.001);[ku((-D/2-.0024,0,.05+.011*k),(.0012,W-.09,.004),'fis',pah=0.) for k in range(10)];boru([(-D/2-.002,.09,.030),(-D/2-.012,.09,.024),(-D/2-.030,.10,.004),(-D/2-.05,.12,.0035)],.0030,'siyah',8)
OB['ceviz']=yaz_('SM_FR_Ceviz')
ku((0,0,0),(.0007,.0012,.0245),'kirm',pah=0.);yaz_('SM_FR_Ibre');tirtik((0,0,0),.0165,.018,n=56);tor((0,0,0),(1,0,0),[(-.0010,.0190),(.0004,.0186),(.0006,.0165)],'siyah',36);yaz_('SM_FR_Dugme')
def isikli(ad,W,z0,H,px,kare,x):      # yanınca görünen kadran: aynı resim, kendi ışığı
    X,Y_,w,h=Y['on'];a0,b0,a1,b1=kare;P=[((a/px[0]-.5)*W,z0+(px[1]-b)/px[1]*H) for a,b in((a0,b1),(a1,b1),(a1,b0),(a0,b0))];return P
def kad(ad,W,z0,H,px,kare,x):
    P=isikli(ad,W,z0,H,px,kare,x);a0,b0,a1,b1=kare;q([(x,*p) for p in P],[bol('kad',*t) for t in((0,1),(1,1),(1,0),(0,0))]);yaz_(ad)
def kadkare(kare,px,w,h,y):      # kadranın ışıklı kopyası aynı sayfada
    X,Y_,w0,h0=Y['on'];a0,b0,a1,b1=[v*k for v,k in zip(kare,(w0/px[0],h0/px[1])*2)];c=A[Y_+int(b0):Y_+int(b1),X+int(a0):X+int(a1),:3];c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA).astype('f')*np.float32((.92,1.02,1.10));koy('kad',524,y,c,20)
def bitir(ad): cv2.imwrite(K+'T_FR_%s_Esya.png'%ad,A,[cv2.IMWRITE_PNG_COMPRESSION,4]);cv2.imwrite(K+'T_FR_%s_Kabart.png'%ad,KB[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,4])
kadkare((66,58,1338,242),(1400,840),490,72,624+252);kad('SM_FR_CevizIsik',W,.012,H,(1400,840),(66,58,1338,242),D/2-.0001);bitir('Ceviz');Yc=dict(Y)
# =============================== KREM MASA RADYOSU (medya/02): 28 x 13,4 x 12,5 cm; kadranı okunur yazıyla yeniden
sayfa();MAL='M_FR_Krem';O=(1180,390);r=duz_('02_yatakhane_masasi_radyo.jpg',[(O[0]+x/2,O[1]+y/2) for x,y in((142,130),(912,236),(896,630),(144,494))],1020,490);r=r*np.float32((1.10,1.03,.97));r=np.clip(r+2.0*(r-cv2.GaussianBlur(r,(0,0),2.2)),0,255)
for b in((484,322,1006,474),(484,226,1006,340)): firca(r,*b,6)
r[8:210,476:1010]=cv2.resize(r[16:40,520:930],(534,202),interpolation=cv2.INTER_LINEAR).mean((0,1))*(1+.05*gr(202,534,1.4)+.04*gr(202,534,40))[...,None]
# hoparlör çıtaları keskin: resimdeki aralık ve dikme yerleriyle yeniden çizilir, rengi resminki
kr=np.float32((150,176,196));g=np.zeros((470,452,3),'f');g[:]=kr;yy=np.arange(470);sat=(yy-14)%14.35<6.2;dik=np.ones(452,bool)
for c in(12,128,236,342,444): dik[max(0,c-6):c+6]=False
m=(sat[:,None]&dik[None])[...,None];g=np.where(m,np.float32((22,30,38)),g)*(1+.02*gr(470,452,40))[...,None];hg=np.where(m[...,0],-1.6,0.);r[10:480,8:460]=g;r[378:432,42:190]=np.float32((120,134,142))+gr(54,148,1.)[...,None]*3;r[378:380,42:190]=200;hg[368:422,34:182]=.5
KR=(58,40,22);X0,Y0,X1,Y1=512,46,956,186;xx,yy=np.meshgrid(np.arange(X1-X0),np.arange(Y1-Y0));g=np.float32((120,190,238))*(.86+.20*np.exp(-((xx-120)/110)**2-((yy-20)/70)**2)+.18*np.exp(-((xx-330)/110)**2-((yy-20)/70)**2))[...,None];e=np.minimum(np.minimum(xx,X1-X0-xx)/16,np.minimum(yy,Y1-Y0-yy)/12).clip(0,1)[...,None];r[Y0:Y1,X0:X1]=g*(.5+.5*e)
p=Image.fromarray(np.clip(r[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(p);SX=lambda t:560+350*t;AMx=lambda f:SX((f-540)/1060);d.line([548,118,922,118],fill=KR,width=2)
for f in range(550,1601,50): d.line([AMx(f),108 if f%100 else 102,AMx(f),118],fill=KR,width=2)
for f in(600,800,1000,1200,1400,1600): d.text((AMx(f),84),str(f//10),font=fo(28),fill=KR,anchor='mm')
for l in open(R0+'Content/Data/Media/yayin.txt',encoding='utf-8'):
    if l[0]=='@' and l.split('|')[1]=='R' and l.split('|')[2]=='0': x=AMx(float(l.split('|')[3]));d.polygon([(x-4,132),(x+4,132),(x,123)],fill=(170,44,24))
d.text((735,154),'STANDARD BROADCAST',font=fo(20),fill=KR,anchor='mm');[d.text((x,y),s,font=fo(17),fill=(58,56,52),anchor='mm') for x,y,s in((560,356,'VOLUME'),(676,356,'TONE'),(872,246,'TUNING'))];d.text((116,405),'HALCYON',font=fo(30),fill=(44,40,36),anchor='mm');r=np.asarray(p)[:,:,::-1].astype('f')
al=np.full((490,1020),62.,'f');al[:, :466]=132;al[Y0:Y1,X0:X1]=88;al[378:432,42:190]=62;hh=ayr(r,.7,5)*.4;hh[10:480,8:460]=hg;hh[Y0-3:Y1+3,X0-3:X1+3]*=.1;koy('on',2,2,r,al,hh,.268)
yp=gr(390,510,60);cz=gr(390,510,1.);lk=np.clip(gr(390,510,18)-1.5,0,1);koy('ceviz',2,624,duz((214,200,164),390,510)*(1+.022*yp+.010*cz-.10*lk)[...,None],118+10*yp,cz*.10,.30);ufak(624)
W,H,D=.268,.129,.120
halka([(D/2+.0015,W/2-.0005,.0135,.013+H-.0005,.008),(D/2+.0040,W/2+.0022,.0108,.013+H+.0022,.010),(D/2+.0040,W/2+.0040,.0090,.013+H+.0040,.011),(D/2+.0010,W/2+.0065,.0065,.013+H+.0065,.0135),(-D/2+.006,W/2+.0050,.0080,.013+H+.0050,.0130),(-D/2,W/2,.0130,.013+H,.0100)],'ceviz')
halka([(D/2+.0015,W/2-.0005,.0135,.013+H-.0005,.008),(D/2-.004,W/2,.013,.013+H,.008)],'krom',kap=(False,False));onyuz('on',D/2-.0005,W,.013,H)
yk=lambda px,py:((px/1020-.5)*W,.013+(490-py)/490*H);yr=lambda px,py:yk(px,py)
cerceve(X0,Y0,X1,Y1,.0016,D/2-.0005,'krom');cerceve(466,4,467,486,.0010,D/2-.0005,'krom')
for px in(560,676): y,z=yk(px,412);tor((D/2-.001,y,z),(1,0,0),[(0,.0092),(.002,.0088),(.0021,.0074)],'krom',24);tirtik((D/2+.001,y,z),.0072,.013,n=30)
for sy in(1,-1): ku((.030,sy*.095,.004),(.010,.012,.018),'ceviz',don(sy*.0),pah=.002);ku((-.035,sy*.095,.004),(.010,.012,.018),'ceviz',pah=.002)
ku((-D/2-.0006,0,.078),(.003,W-.03,H-.03),'siyah',pah=.001);[ku((-D/2-.0024,0,.045+.011*k),(.0012,W-.09,.004),'fis',pah=0.) for k in range(7)];boru([(-D/2-.002,.09,.030),(-D/2-.012,.09,.024),(-D/2-.030,.10,.004),(-D/2-.05,.12,.0035)],.0028,'siyah',8)
OB['krem']=yaz_('SM_FR_Krem');kadkare((X0+2,Y0+2,X1-2,Y1-2),(1020,490),300,94,624+252);kad('SM_FR_KremIsik',W,.013,H,(1020,490),(X0+2,Y0+2,X1-2,Y1-2),D/2-.0001);bitir('Krem')
for ad,a,b,z,kn in(('Krem',yk(AMx(540),118),yk(AMx(1600),118),yk(735,110)[1],yk(872,356)),): print(ad,'ibre y0 %.2f y1 %.2f z %.2f  dugme y %.2f z %.2f  on x %.2f'%(a[0]*100,b[0]*100,z*100,kn[0]*100,kn[1]*100,D/2*100))
# =============================== MASA TELSİZİ ve MİKROFONU (Karakol/sahip/02_on_masa_telsiz): 42 x 17 x 27 cm; resmin yerleri ölçü, yazısı okunur biçimde yeniden. Garaj, siren odası, liman kulübesi, karakol
sayfa();MAL='M_FR_Telsiz';w,h=1020,408;P_=lambda x,y:((x-195)*1.2,(y-545)*1.2)      # resim büyütmesindeki yerden sayfaya
kr=np.float32((168,186,190));r=np.ones((h,w,3),'f')*kr*(1+.018*gr(h,w,60)+.012*gr(h,w,1.1)-.05*np.clip(gr(h,w,26)-1.3,0,1))[...,None];al=np.full((h,w),118.,'f')+8*gr(h,w,30);hh=.014*gr(h,w,1.2)
cz_=Image.fromarray(np.clip(r[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(cz_);X0,Y0=P_(365,572);X1,Y1=P_(870,727);d.rounded_rectangle([X0,Y0,X1,Y1],9,fill=(24,27,30),outline=(8,9,10),width=3)
OL=[]
for k,(xa,xb,ad,bi) in enumerate(((388,538,'S','SIGNAL'),(708,855,'W','OUTPUT'))):
    (a0,b0),(a1,b1)=P_(xa,588),P_(xb,668);d.rectangle([a0,b0,a1,b1],fill=(236,218,172),outline=(12,12,12),width=3);cx,cy,R_=(a0+a1)/2,b1+34,96;OL.append((a0,b0,a1,b1,cx,cy))
    d.arc([cx-R_,cy-R_,cx+R_,cy+R_],228,312,fill=(40,34,28),width=3);d.arc([cx-R_,cy-R_,cx+R_,cy+R_],290,312,fill=(176,40,26),width=5)
    for i in range(11): t=math.radians(-42+8.4*i);l_=12 if i%5==0 else 7;d.line([cx+R_*math.sin(t),cy-R_*math.cos(t),cx+(R_+l_)*math.sin(t),cy-(R_+l_)*math.cos(t)],fill=(176,40,26) if i>7 else (40,34,28),width=2)
    for i,t_ in enumerate(('0','5','10') if k else ('1','5','9')): t=math.radians(-42+42*i);d.text((cx+(R_+20)*math.sin(t),cy-(R_+20)*math.cos(t)),t_,font=fo(17),fill=(40,34,28),anchor='mm')
    d.text((cx,b1-12),bi,font=fo(15),fill=(60,50,40),anchor='mm')
(a0,b0),(a1,b1)=P_(556,592),P_(690,708)
for i,t_ in enumerate(('BASE','TOWER','HARBOR','RANGE','WEATHER')): y=b0+14+i*24;d.ellipse([a0+8,y-5,a0+18,y+5],fill=(236,150,40) if i==0 else (70,60,48));d.text((a0+28,y),t_,font=fo(18),fill=(206,204,190),anchor='lm');d.text((a1-6,y),str(i+1),font=fo(18),fill=(206,204,190),anchor='rm')
DG=[(395,805,.0165,'siyah','AF GAIN'),(503,805,.0165,'siyah','RF GAIN'),(738,805,.0165,'siyah','SQUELCH'),(852,805,.0165,'siyah','TUNE'),(620,805,.0120,'krom','CHANNEL'),(286,634,.0130,'krom','POWER'),(955,634,.0130,'krom','LIGHT'),(286,724,.0085,'krom','PILOT'),(950,727,.0085,'krom','KEY'),(280,816,.0080,'krom','MIC'),(950,813,.0085,'krom','PHONES')]
for x,y,r0,_a,t_ in DG:
    X,Y_=P_(x,y);d.text((X,Y_-(r0/.42*1020)-19),t_,font=fo(17),fill=(52,54,54),anchor='mm')
    if r0>.011:
        for i in range(11): t=math.radians(-135+27*i);q0=r0/.42*1020+6;d.line([X+q0*math.sin(t),Y_-q0*math.cos(t),X+(q0+6)*math.sin(t),Y_-(q0+6)*math.cos(t)],fill=(52,54,54),width=2)
d.text(P_(905,868),'PORT HALCYON MOTOR POOL',font=fo(15),fill=(96,98,96),anchor='mm');[d.ellipse([x-6,y-6,x+6,y+6],fill=(120,122,120),outline=(60,60,60)) for x,y in((14,14),(1006,14),(14,394),(1006,394))]
r=np.asarray(cz_)[:,:,::-1].astype('f');al[int(Y0):int(Y1),int(X0):int(X1)]=96
for a0,b0,a1,b1,_x,_y in OL: al[int(b0):int(b1),int(a0):int(a1)]=88
koy('on',2,2,r,al,hh,.42);kk=np.float32((64,72,74));t=np.ones((390,510,3),'f')*kk[::-1]*(1+.02*gr(390,510,50)+.03*gr(390,510,1.3))[...,None];cizik=np.clip(gr(390,510,9)-2.1,0,1)[...,None];t=t*(1-cizik)+np.float32((130,132,130))*cizik;koy('ceviz',2,624,t,128,.16*gr(390,510,1.4),.42);ufak(624)
m_=np.ones((60,150,3),'f')*np.float32((150,154,152))*(1+.03*gr(60,150,1.))[...,None];koy('gri',524,890,m_,100);el=np.full((60,60,3),34.,'f');el[(np.arange(60)%6<2)[:,None]|(np.arange(60)%6<2)[None]]=150;koy('izg',690,890,el,62)
W,H,D=.420,.168,.270;ze=.016
halka([(D/2+.001,W/2-.0005,ze+.0005,ze+H-.0005,.004),(D/2+.006,W/2+.0015,ze-.0015,ze+H+.0015,.005),(D/2+.006,W/2+.0050,ze-.005,ze+H+.005,.007),(D/2+.003,W/2+.0065,ze-.0065,ze+H+.0065,.008),(-D/2,W/2+.0065,ze-.0065,ze+H+.0065,.008)],'ceviz',uz=1.4);halka([(D/2+.001,W/2-.0005,ze+.0005,ze+H-.0005,.004),(D/2-.004,W/2,ze,ze+H,.004)],'ceviz',kap=(False,False));onyuz('on',D/2-.0005,W,ze,H)
yt=lambda x,y:((P_(x,y)[0]/1020-.5)*W,ze+(408-P_(x,y)[1])/408*H)
for x,y,r0,ad,t_ in DG:
    y_,z=yt(x,y)
    if ad=='siyah': tor((D/2-.001,y_,z),(1,0,0),[(0,r0*1.12),(.0022,r0*1.10),(.0024,r0*.86),(.006,r0*.80)],'siyah',28);tirtik((D/2+.005,y_,z),r0*.78,.014,'siyah',n=24)
    elif t_ in('PHONES','MIC'): tor((D/2-.001,y_,z),(1,0,0),[(0,r0),(.0025,r0),(.0035,r0*.8),(.0036,r0*.45),(-.004,r0*.42),(-.0041,0,'siyah')],'krom',22)
    elif t_=='PILOT': tor((D/2-.001,y_,z),(1,0,0),[(0,r0),(.003,r0),(.0031,r0*.75)],'krom',22);PL=(y_,z)
    elif t_=='KEY': tor((D/2-.001,y_,z),(1,0,0),[(0,r0),(.003,r0),(.0031,.004),(.007,.0036),(.0071,0)],'krom',18);boru([(D/2+.004,y_,z),(D/2+.015,y_,z+.006)],.0021,'krom',10)
    else: tor((D/2-.001,y_,z),(1,0,0),[(0,r0*1.1),(.002,r0*1.05),(.0021,r0*.8)],'siyah',26);tirtik((D/2+.001,y_,z),r0*.78,.014,n=26)
for a0,b0,a1,b1,cx,cy in OL:      # göstergelerin camlı çerçevesi ve duran ibresi
    f=lambda X,Y_:((X/1020-.5)*W,ze+(408-Y_)/408*H);(p0,z1),(p1,z0)=f(a0,b0),f(a1,b1)
    for A_,B_ in(((p0,z0),(p1,z0)),((p1,z0),(p1,z1)),((p1,z1),(p0,z1)),((p0,z1),(p0,z0))): boru([(D/2+.0006,*A_),(D/2+.0006,*B_)],.0013,'siyah',6)
for sy in(1,-1):
    [boru([(D/2+.004,sy*(W/2+.0005),ze+.030),(D/2+.026,sy*(W/2+.0005),ze+.034),(D/2+.026,sy*(W/2+.0005),ze+H-.034),(D/2+.004,sy*(W/2+.0005),ze+H-.030)],.0042,'krom',10)]
    [tor((sx*.105,sy*.180,ze-.006),(0,0,-1),[(0,.012),(.008,.011),(.0085,0)],'siyah',16) for sx in(1,-1)]
    [ku((-.02+.013*k,sy*(W/2+.0068),ze+.10),(.005,.0008,.070),'fis',pah=0.) for k in range(-5,6)]
for k in range(9):
    for j in(-1,1): ku((-.075+.016*k,j*.085,ze+H+.0068),(.006,.110,.0008),'fis',pah=0.)
OB['telsiz']=yaz_('SM_FR_Telsiz')
def lamba_(): tor((0,0,0),(1,0,0),[(0,.0064),(.002,.0060),(.0052,.0036),(.0062,0)],'kirm',18)
lamba_();yaz_('SM_FR_TelsizLamba');A[624:680,832:888,:3]=(40,150,246)
def mik():      # masa mikrofonu: ağır döküm taban, kare ayak, eğik kapsül, basılan çubuk
    ku((0,0,.011),(.150,.105,.022),'gri',pah=.006);ku((.050,0,.024),(.040,.070,.007),'krom',pah=.002);tor((-.012,0,.022),(0,0,1),[(0,.036),(.004,.034),(.012,.020),(.016,.0165)],'gri',30)
    L=[(.034,.0150),(.10,.0122),(.176,.0095)];[ [q([(-.012+a*r0,b*r0,z0),(-.012+a2*r0,b2*r0,z0),(-.012+a2*r1,b2*r1,z1),(-.012+a*r1,b*r1,z1)],[bol('gri',.2,.9),bol('gri',.3,.9),bol('gri',.3,.1),bol('gri',.2,.1)]) for (a,b),(a2,b2) in zip(((-1,-1),(1,-1),(1,1),(-1,1)),((1,-1),(1,1),(-1,1),(-1,-1)))] for (z0,r0),(z1,r1) in zip(L[:-1],L[1:])]
    tor((-.012,0,.174),(0,0,1),[(0,.0098),(.004,.0098),(.005,.0062),(.022,.0062),(.023,.0078),(.028,.0078),(.029,0)],'krom',20)
    n=np.array((.90,0,.44));n/=np.linalg.norm(n);o=np.array((-.012,0,.219));tor(o-n*.034,n,[(0,0),(.001,.014),(.007,.0215),(.016,.0238),(.052,.0238),(.053,.0252),(.059,.0252),(.060,.0232)],'gri',34);tor(o+n*.026,n,[(0,.0232,'izg'),(.0045,.019,'izg'),(.007,.010,'izg'),(.0078,0,'izg')],'izg',26)
    boru([(-.070,.02,.006),(-.090,.03,.004),(-.12,.06,.004),(-.15,.05,.004),(-.18,.00,.004)],.0028,'siyah',8)
mik();yaz_('SM_FR_Mikrofon');bitir('Telsiz');print('Telsiz lamba y %.2f z %.2f x %.2f'%(PL[0]*100,PL[1]*100,D/2*100+.2),'ibre',[(round(((o[4])/1020-.5)*W*100,2),round((ze+(408-o[5])/408*H)*100,2)) for o in OL])
bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/fr.blend');print('bitti')
