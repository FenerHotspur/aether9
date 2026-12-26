# DAKTİLO (ayaklı teleprinter; sahibin Batch33 paftası, mimari_kiti/36_teleprinter.jpg) -> Paket/Daktilo/SM_TE_*.fbx + T_TE_Alb.png + T_TE_Isik.png + T_TE_Harf.png
#   python3 Tools/a9_te_daktilo.py [pisir|bak]     -Y ön (yazan kişi), +X sağ, sıfır ayağın ortası, metre. Tuşlar tek parça: her tuşun numarası üçüncü UV'de, basılan tuşu materyal indirir.
import bpy,bmesh,cv2,math,os,sys,json,numpy as np
from mathutils import Vector,Matrix
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Daktilo/';I=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/mimari_kiti/asil/36_teleprinter.jpg')
S=.0012688;NA=4096;A=np.zeros((NA,NA,4),'uint8');A[:]=(96,100,98,150);YR={};im=[0,0,0]
def koy(ad,t,p=140):
    h,w=t.shape[:2]
    if im[0]+w+8>NA: im[0]=0;im[1]+=im[2]+8;im[2]=0
    assert im[1]+h<NA,ad
    x,y=im[0]+4,im[1]+4;A[y-4:y+h+4,x-4:x+w+4,:3]=cv2.copyMakeBorder(np.clip(t,0,255).astype('uint8'),4,4,4,4,cv2.BORDER_REPLICATE)[:A[y-4:y+h+4,x-4:x+w+4].shape[0],:A[y-4:y+h+4,x-4:x+w+4].shape[1]];A[y-4:y+h+4,x-4:x+w+4,3]=p;YR[ad]=(x,y,w,h);im[0]+=w+8;im[2]=max(im[2],h)
def kes(x0,y0,x1,y1,b=2.): return cv2.resize(I[y0:y1,x0:x1],None,fx=b,fy=b,interpolation=cv2.INTER_CUBIC)
rg=np.random.default_rng(5)
def duzgun(c,w,h,g=.05,ince=.03):                                                        # boyalı sac: geniş ton oynaması ve ince portakal kabuğu
    n=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),w/9);n/=abs(n).max();m=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),1.1);return np.float32(c)*(1+g*n+ince*m)[...,None]
# ön yüzün tuşları ve mandalı resimde: gövdenin düz yüzleri resimden, tuş yatağı temiz sac
mz_=np.zeros(I.shape[:2],'uint8')
for a_ in((442,482,484,497),(492,482,530,494),(500,494,503,512),(518,494,527,512)): cv2.rectangle(mz_,a_[:2],a_[2:],255,-1)      # okunmayan uydurma yazılar gider
I=cv2.inpaint(I,mz_,5,cv2.INPAINT_TELEA);on=kes(100,335,580,690);yan=kes(690,335,1185,690);ar=kes(1395,335,1855,690)
# yan yüz: bant kutusu ve makaraları resimden çıkar, yerini kendi boyası alır (ayrı modeldir)
m=np.zeros(I.shape[:2],'uint8');cv2.rectangle(m,(856,496),(1082,646),255,-1);yb=I.copy();temiz=I[560:600,1090:1130].reshape(-1,3).mean(0);yy=duzgun(temiz,226,150,.03,.02);yb[496:646,856:1082]=yy.astype('uint8');bm=cv2.GaussianBlur(m,(0,0),7)[...,None]/255.;yb=(I*(1-bm)+yb*bm).astype('uint8');I0=I;I=yb;yan=kes(690,335,1185,690);I=I0
koy('on',on);koy('yan',yan);koy('ar',ar);koy('kutu',kes(926,514,1074,640,3.));koy('bant',kes(583,498,612,560,4.));koy('kol',kes(306,712,368,1156,1.5),150);koy('ayak',kes(500,1212,540,1262,4.),160)
koy('krem',duzgun(I[395:445,960:1040].reshape(-1,3).mean(0),700,420,.045,.018));koy('gri',duzgun(temiz,700,420,.05,.02));koy('bej',duzgun(I[604:616,200:480].reshape(-1,3).mean(0),900,420,.05,.02));koy('yatak',duzgun((134,142,142),900,420,.05,.03),170)
koy('siyah',duzgun((30,31,32),220,220,.08,.05),190);koy('celik',duzgun((158,160,160),220,220,.10,.04),60);koy('lastik',duzgun((40,40,42),220,220,.10,.08),215);koy('kirmizi',duzgun((34,30,150),160,160,.1,.06),200);koy('kumas',duzgun((26,26,28),160,160,.1,.12),220);koy('tel',duzgun((120,124,126),120,120,.08,.04),90);koy('topuz',kes(567,398,578,442,8.),150);koy('kordon',kes(1616,840,1632,960,4.),220)
kg=duzgun(I[300:340,260:420].reshape(-1,3).mean(0),1016,1016,.03,.012);rk=cv2.GaussianBlur(rg.normal(0,1,(1016,1016)).astype('f'),(0,0),.8);kg*=(1+.012*rk)[...,None]
# tuşlar: dönemin yuvarlatılmış koyu gri kapağı, beyaz dökme harf
from PIL import Image,ImageDraw,ImageFont
FB=lambda b:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',b)
SIRA=[list('1234567890-=')+['BACK'],list('QWERTYUIOP[]')+['\\'],list("ASDFGHJKL;'")+['RETURN'],['SHIFT']+list('ZXCVBNM,./')+['SHIFT'],['SPACE']]
UST={'1':'!','2':'@','3':'#','4':'$','5':'%','6':'^','7':'&','8':'*','9':'(','0':')','-':'_','=':'+','[':'{',']':'}','\\':'|',';':':',"'":'"',',':'<','.':'>','/':'?'}
TUS=[]                                                                                # (ad, x, sıra, genişlik)
P_=.0242
for r,s in enumerate(SIRA):
    gen=[{'RETURN':1.9,'SHIFT':1.7,'SPACE':7.2,'BACK':1.6}.get(t,1.) for t in s];x=-sum(gen)*P_/2+[0,.004,.007,.003,0][r]
    for t,g in zip(s,gen): TUS.append((t,x+g*P_/2,r,g*P_-.0048));x+=g*P_
tk=[]
for i,(t,x,r,w) in enumerate(TUS):
    pw=int(96*max(w/.0194,1.));z=duzgun((78,82,80),pw,96,.05,.03).clip(0,255).astype('uint8');J=Image.fromarray(z);d=ImageDraw.Draw(J);c=(222,226,222)
    if t in UST: d.text((pw/2,30),UST[t],font=FB(26),fill=c,anchor='mm');d.text((pw/2,64),t,font=FB(30),fill=c,anchor='mm')
    elif len(t)==1: d.text((pw/2,48),t,font=FB(42),fill=c,anchor='mm')
    elif t!='SPACE': d.text((pw/2,48),t,font=FB(24),fill=c,anchor='mm')
    z=np.asarray(J).astype('f');yy,xx=np.mgrid[0:96,0:pw];kn=np.minimum(np.minimum(xx,pw-1-xx),np.minimum(yy,95-yy)).astype('f');z*=(.80+.20*np.clip(kn/14,0,1))[...,None];z=z*(1+.10*np.exp(-((xx-pw/2)**2/(pw*.32)**2+(yy-48)**2/30.**2)))[...,None];koy('t%d'%i,z,105)
cv2.imwrite(K+'T_TE_Alb.png',A)
# ---------------------------------------------------------------- geometri
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
X=lambda u:(u-337)*S;Z=lambda v:(1270-v)*S;Yy=lambda u:(u-977)*S
mat=bpy.data.materials.new('M_TE_Daktilo');mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes['Principled BSDF'];im_=nt.nodes.new('ShaderNodeTexImage');im_.image=bpy.data.images.load(K+'T_TE_Alb.png');uvn=nt.nodes.new('ShaderNodeUVMap');uvn.uv_map='UV0';nt.links.new(uvn.outputs[0],im_.inputs[0]);nt.links.new(im_.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.42
def uv(ad,a,b): x,y,w,h=YR[ad];return((x+min(max(a,0),1)*w)/NA,1-(y+min(max(b,0),1)*h)/NA)
PAR={}
class Pc:
    def __init__(s): s.b=bmesh.new();s.u=s.b.loops.layers.uv.new('UV0');s.k=s.b.loops.layers.uv.new('UV2')
    def ekle(s,me,fn,T=None,kim=0.):                                                       # me: bmesh; fn(yüz, köşe)->uv
        mp={}
        for v in me.verts: mp[v]=s.b.verts.new(T@v.co if T else v.co)
        for f in me.faces:
            try: g=s.b.faces.new([mp[v] for v in f.verts])
            except ValueError: continue
            g.smooth=f.smooth
            for a,l in zip(f.loops,g.loops): l[s.u].uv=fn(f,a.vert);l[s.k].uv=(kim,0)
        me.free()
    def yaz(s,ad):
        bmesh.ops.recalc_face_normals(s.b,faces=s.b.faces) if 0 else None
        me=bpy.data.meshes.new(ad);s.b.to_mesh(me);s.b.free();o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);me.materials.append(mat);PAR[ad]=o;return o
def cokgen(P,x0,x1,pah=.006,n=3):                                                        # yandan kesit (y,z) -> genişlik boyunca, kenarı yuvarlatılmış
    b=bmesh.new();a=[b.verts.new((x0,y,z)) for y,z in P];c=[b.verts.new((x1,y,z)) for y,z in P];k=len(P);b.faces.new(a);b.faces.new(c[::-1])
    for i in range(k): b.faces.new((a[(i+1)%k],a[i],c[i],c[(i+1)%k]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if pah: bmesh.ops.bevel(b,geom=[e for e in b.edges if e.calc_face_angle(0)>.35],offset=pah,segments=n,profile=.5,affect='EDGES',clamp_overlap=True)
    for f in b.faces: f.smooth=True
    return b
def kutu(c,b_,pah=.002,n=2,rot=None):
    b=bmesh.new();bmesh.ops.create_cube(b,size=1.);bmesh.ops.scale(b,vec=b_,verts=b.verts)
    if pah: bmesh.ops.bevel(b,geom=b.edges[:],offset=pah,segments=n,profile=.5,affect='EDGES',clamp_overlap=True)
    for f in b.faces: f.smooth=True
    M=Matrix.Translation(c)@(rot if rot else Matrix());bmesh.ops.transform(b,matrix=M,verts=b.verts);return b
def torna(c,ax,prof,n=28,kapa=True):
    b=bmesh.new();ax=Vector(ax).normalized();e1=ax.orthogonal().normalized();e2=ax.cross(e1);c=Vector(c);H=[[b.verts.new(c+ax*h+r*(math.cos(2*math.pi*j/n)*e1+math.sin(2*math.pi*j/n)*e2)) for j in range(n)] for h,r in prof]
    for p,q in zip(H,H[1:]):
        for j in range(n): b.faces.new((p[j],p[(j+1)%n],q[(j+1)%n],q[j])).smooth=True
    if kapa: b.faces.new(H[0][::-1]);b.faces.new(H[-1])
    return b
def boru(P,r,n=8):
    b=bmesh.new();P=[Vector(p) for p in P];H=[];q=None
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();q=t.orthogonal().normalized() if q is None else (q-t*q.dot(t)).normalized();w=t.cross(q);rr=r[i] if hasattr(r,'__len__') else r;H.append([b.verts.new(p+(q*math.cos(a)+w*math.sin(a))*rr) for a in[2*math.pi*k/n for k in range(n)]])
    for p,q_ in zip(H,H[1:]):
        for j in range(n): b.faces.new((p[j],p[(j+1)%n],q_[(j+1)%n],q_[j])).smooth=True
    b.faces.new(H[0][::-1]);b.faces.new(H[-1]);return b
def delik(me,kesici):                                                                   # bmesh - bmesh
    a=bpy.data.meshes.new('a');me.to_mesh(a);me.free();oa=bpy.data.objects.new('a',a);sc.collection.objects.link(oa);c=bpy.data.meshes.new('c');kesici.to_mesh(c);kesici.free();oc=bpy.data.objects.new('c',c);sc.collection.objects.link(oc)
    mo=oa.modifiers.new('b','BOOLEAN');mo.object=oc;mo.operation='DIFFERENCE';mo.solver='EXACT';dg=bpy.context.evaluated_depsgraph_get();b=bmesh.new();b.from_mesh(oa.evaluated_get(dg).to_mesh());bpy.data.objects.remove(oa);bpy.data.objects.remove(oc);return b
duz=lambda ad,sx=1.6,sy=1.6:(lambda f,v:uv(ad,.5+(v.co.x*.9+v.co.y*.35)*sx,.5-(v.co.z*.9+v.co.y*.5-.85)*sy))
def govde_uv(ust):                                                                     # yüzün baktığı yöne göre pafta: ön, yan, arka; yatık yüzler kendi boyası
    def f_(f,v):
        n=f.normal;x,y,z=v.co;ad='krem' if ust else 'gri'
        if abs(n.x)>.62: u=(y/S+977);return uv('yan',(u-690)/495.,(1270-z/S-335)/355.)
        if not ust and n.y<-.3 and n.z>.3 and Z(600)<f.calc_center_median().z<Z(520): return uv('bej',.5+x*1.6,.5+y*1.5)
        if n.y<-.50: return uv('on',(x/S+337-100)/480.,(1270-z/S-335)/355.)
        if n.y>.62: return uv('ar',((1626-x/S)-1395)/460.,(1270-z/S-335)/355.)
        return uv('krem' if ust else 'bej',.5+x*1.6,.5+y*1.5)
    return f_
G=Pc()
# alt gövde: klavye yatağı oyuk
alt=[(703,640),(702,606),(724,592),(836,524),(846,506),(863,474),(1172,466),(1173,640),(1160,656),(714,656)]
b=cokgen([(Yy(u),Z(v)) for u,v in alt],X(113),X(563),.0085,4)
eg=math.atan2(Z(524)-Z(592),Yy(836)-Yy(724));dM=Vector((0,(Yy(724)+Yy(836))/2,(Z(592)+Z(524))/2));RT=Matrix.Rotation(eg,4,'X')
b=delik(b,kutu(tuple(dM+RT@Vector((0,.002,0))),(.365,.150,.020),.004,3,RT));G.ekle(b,govde_uv(False))
ta=cokgen([(Yy(u),Z(v)) for u,v in((712,654),(1163,654),(1158,677),(722,677))],X(122),X(554),.006,3);G.ekle(ta,duz('gri'))
yt=bmesh.new();q_=[yt.verts.new(dM+RT@Vector((x,y,-.0092))) for x,y in((-.182,-.073),(.182,-.073),(.182,.077),(-.182,.077))];yt.faces.new(q_);G.ekle(yt,duz('yatak'))
# üst kapak: iki yanak ve arka; önü ve üstü camlı
us=[(862,473),(886,390),(1066,345),(1112,342),(1138,354),(1151,384),(1171,468)]
b=cokgen([(Yy(u),Z(v)) for u,v in us],X(126),X(552),.011,5)
ic=[(840,466),(872,384),(884,372),(1056,328),(1056,466)];b=delik(b,cokgen([(Yy(u),Z(v)) for u,v in ic],X(189),X(511),.0,1));G.ekle(b,lambda f,v:(uv('siyah',.5+v.co.x,.5+v.co.y*2) if (X(188)<f.calc_center_median().x<X(512) and Yy(868)<f.calc_center_median().y<Yy(1057.5) and f.calc_center_median().z<Z(350)-(Yy(1057)-f.calc_center_median().y)*.0 and (f.normal.y<-.5 and f.calc_center_median().y>Yy(1050) or abs(f.normal.x)>.8)) else govde_uv(True)(f,v)))
ku=lambda c,b_,ad,p=.0015,rot=None:G.ekle(kutu(c,b_,p,2,rot),duz(ad))
to=lambda c,a,p,ad,n=24:G.ekle(torna(c,a,p,n),duz(ad,4,4))
bo=lambda P,r,ad,n=8:G.ekle(boru(P,r,n),duz(ad,4,4))
ku((0,Yy(960),Z(468.5)),(.4075,.238,.004),'siyah',0);[ku((s*.2030,Yy(975),Z(420)),(.0016,.200,.110),'siyah',0) for s in()]
# merdane, uçları, kâğıt yolu
YR_=Yy(1012);ZR_=Z(418);RR=.019
to((-.200,YR_,ZR_),(1,0,0),[(0,.006),(.012,.006),(.012,RR),(.388,RR),(.388,.006),(.400,.006)],'lastik',36);bo([(X(100),YR_,Z(418)),(X(575),YR_,Z(418))],.0055,'celik',12)
for s in(-1,1):
    xk=X(563)+.0 if s>0 else X(113)
    G.ekle(torna((xk-s*.004,YR_,ZR_),(s,0,0),[(0,.010),(.012,.010),(.012,.033),(.016,.036),(.036,.036),(.040,.032),(.0405,.001)],40,False),lambda f,v,s=s:uv('topuz',.1+.8*((math.atan2(v.co.z-ZR_,v.co.y-YR_)/math.pi*4)%1),.5+(v.co.x*s-.29)*8) if abs(f.normal.x)<.5 else uv('gri',.5+v.co.y*5,.5-v.co.z*2+1.5))
bo([(-.196,YR_-.012,ZR_+.034),(.196,YR_-.012,ZR_+.034)],.0028,'celik',8);[to((x,YR_-.012,ZR_+.034),(1,0,0),[(0,.0055),(.014,.0055)],'lastik',14) for x in(-.13,-.045,.03,.115)]
# şerit makaraları, şerit, kafa rayı
for s in(-1,1): to((s*.135,Yy(925),Z(452)),(0,0,1),[(0,.036),(.003,.037),(.003,.029),(.012,.029),(.012,.037),(.015,.036),(.0152,.007),(.021,.006)],'kumas',32);to((s*.135,Yy(925),Z(452)+.015),(0,0,1),[(0,.012),(.002,.012),(.0022,.001)],'celik',20)
for z,ad in((-.0032,'kirmizi'),(.0032,'kumas')): ku((0,YR_-RR-.0055,ZR_+z-.001),(.30,.0006,.0064),ad,0);[G.ekle(boru([(s*.15,YR_-RR-.0055,ZR_+z-.001),(s*.160,Yy(960),ZR_+z-.012),(s*.150,Yy(935),Z(452)+.0075+z)],.0021,4),duz(ad)) for s in(-1,1)]
for y,z in((Yy(955),Z(456)),(Yy(972),Z(462))): bo([(-.19,y,z),(.19,y,z)],.0035,'celik',10)
# ön yüzün düğmeleri
for u,v,r in((203,503,.0085),(465,503,.008),(510,502,.013)): n_=Vector((0,-.88,.47));c=(X(u),Yy(846),Z(v)+.0);to(c,n_,[(0,r*1.25),(.003,r*1.25),(.003,r*.9),(.012,r*.85),(.016,r*.8),(.0162,.0005)],'celik' if r<.012 else 'yatak',22)
ku((X(162),Yy(849),Z(503)),(.013,.006,.034),'siyah',.001);ku((X(162),Yy(845),Z(499)),(.008,.012,.012),'celik',.001)
# bant okuyucu: sağ yan
kb=kutu(((X(563)+X(634))/2+.004,Yy(1000),Z(577)),(.088,Yy(1074)-Yy(926),Z(514)-Z(640)),.007,4);G.ekle(kb,lambda f,v:uv('kutu',(v.co.y/S+977-926)/148.,(1270-v.co.z/S-514)/126.) if f.normal.x>.5 else uv('gri',.5+v.co.y*1.5+v.co.x,.5-(v.co.z-.85)*2))
to((X(585),Yy(885),Z(582)),(1,0,0),[(0,.005),(.0,.022),(.004,.022),(.004,.012),(.028,.012),(.028,.022),(.032,.022),(.0325,.001)],'celik',28);to((X(585),Yy(911),Z(607)),(1,0,0),[(0,.011),(.03,.011),(.0305,.001)],'celik',20)
bt=bmesh.new();L_=[(885+13*math.cos(a),582-13*math.sin(a)) for a in np.linspace(-1.9,1.9,10)[::-1]]+[(905,540),(925,520),(950,507),(985,505),(1015,512)];V_=[[bt.verts.new((x,Yy(u),Z(v)+.0004)) for x in(X(585)+.005,X(585)+.027)] for u,v in L_]
for a_,c_ in zip(V_,V_[1:]): bt.faces.new((a_[0],a_[1],c_[1],c_[0])).smooth=True
tz=[v.co.y for v in bt.verts];G.ekle(bt,lambda f,v:uv('bant',(v.co.x-X(585)-.005)/.022,(v.co.y*3+v.co.z*3)%1))
# ayak: tabla, boru, dört döküm kol
to((0,0,Z(712)),(0,0,1),[(-.012,.032),(0,.042),(.012,.075),(.026,.16),(.040,.165)],'ayak' if 0 else 'gri',32);G.ekle(torna((0,0,Z(1172)),(0,0,1),[(0,.0385),(Z(712)-Z(1172),.0385)],36,False),lambda f,v:uv('kol',.5+.48*math.sin(math.atan2(v.co.x,-v.co.y)/2),(Z(712)-v.co.z)/(Z(712)-Z(1156))))
to((0,0,Z(1215)),(0,0,1),[(0,.040),(.02,.052),(.050,.050),(.062,.0405)],'yatak',32)
for a in(45,135,225,315):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));b=bmesh.new();H=[]
    for t in np.linspace(0,1,9): r=.03+.345*t;w=.034-.014*t;h=.030-.012*t;zz=Z(1186)+(Z(1238)-Z(1186))*(t**1.25);H.append([b.verts.new((c*r-s*o*w,s*r+c*o*w,zz+k*h)) for o,k in((-.55,-1),(-1,-.5),(-1,.35),(-.5,.95),(.5,.95),(1,.35),(1,-.5),(.55,-1))])
    for p,q in zip(H,H[1:]):
        for j in range(8): b.faces.new((p[j],p[(j+1)%8],q[(j+1)%8],q[j])).smooth=True
    b.faces.new(H[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);G.ekle(b,duz('yatak',1.2,1.2));to((c*.355,s*.355,0),(0,0,1),[(0,.018),(.004,.020),(.012,.020),(.014,.012),(.030,.010)],'celik',20)
# arkadaki tel sepet ve kordon
yb0,yb1,zb0,zb1=Yy(1150),Yy(1262),Z(802),Z(672)
for z,y1,k in((zb1,yb1,1.),(zb0,Yy(1238),.86)): bo([(-.180*k,yb0,z),(-.180*k,y1,z),(.180*k,y1,z),(.180*k,yb0,z)]+([(-.180*k,yb0,z)]),.0028,'tel',7)
for t in np.linspace(-1,1,7): bo([(.180*t,yb1,zb1),(.155*t,Yy(1238),zb0),(.155*t,yb0,zb0)],.0022,'tel',6)
for s in(-1,1): [bo([(s*.18,yb0+(yb1-yb0)*t,zb1),(s*.155,yb0+(Yy(1238)-yb0)*t,zb0)],.0022,'tel',6) for t in(0,.5)]
G.ekle(boru([(-.12,Yy(1168),Z(660)),(-.12,Yy(1200),Z(690)),(-.08,Yy(1180),Z(800)),(-.05,Yy(1120),Z(1000)),(-.06,Yy(1140),Z(1180)),(-.12,Yy(1230),.012),(-.30,Yy(1280),.010),(-.62,Yy(1284),.010)],.0065,8),lambda f,v:uv('kordon',(math.atan2(v.co.y,v.co.x)*2)%1,(v.co.z*5+v.co.x*5)%1))
# kapak menteşesi kolları (kalkık akrilik kapağın kendisi ayrı, saydam)
for s in(-1,1): bo([(s*.170,Yy(1070),Z(338)),(s*.170,Yy(1112),Z(205))],.0045,'krem',8);to((s*.170-.006,Yy(1080),Z(334)),(1,0,0),[(0,.007),(.012,.007)],'celik',16)
o=G.yaz('SM_TE_Govde')
# ---- tuşlar
T_=Pc();DIK=RT@Vector((0,0,1))
for i,(t,x,r,w) in enumerate(TUS):
    d=.0205 if r<4 else .0165;c0=Vector((x,.052-.0262*r-(.001 if r==4 else 0),0));b=bmesh.new();n=6;H=[]
    def halka(ww,dd,z,k):
        L=[]
        for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
            for j in range(4): a=math.radians(a0+30*j);L.append(b.verts.new(RT@(c0+Vector((sx*(ww/2-k)+k*math.cos(a),sy*(dd/2-k)+k*math.sin(a),z)))+dM))
        return L
    H=[halka(w+.0015,d+.0015,-.002,.0030),halka(w+.0010,d+.0010,.0050,.0032),halka(w-.0022,d-.0026,.0112,.0038),halka(w-.0040,d-.0044,.0122,.0036)]
    for p,q in zip(H,H[1:]):
        for j in range(16): b.faces.new((p[j],p[(j+1)%16],q[(j+1)%16],q[j])).smooth=True
    mc=b.verts.new(RT@(c0+Vector((0,0,.0108)))+dM);[setattr(b.faces.new((H[-1][j],H[-1][(j+1)%16],mc)),'smooth',True) for j in range(16)]
    RI=RT.inverted()
    def f_(f,v,c0=c0,w=w,d=d,i=i): l=RI@(v.co-dM)-c0;return uv('t%d'%i,.5+l.x/(w+.002)*.96,.5-l.y/(d+.002)*.96)
    T_.ekle(b,f_,None,(i+.5)/64.)
T_.yaz('SM_TE_Tus')
# ---- kafa: harf kollarının yelpazesi ve şerit çatalı; satır boyunca gezer (sıfırı baskı noktası)
Kf=Pc();kk=lambda c,b_,ad,p=.0008,rot=None:Kf.ekle(kutu(c,b_,p,1,rot),duz(ad,4,4))
kk((0,-.050,-.034),(.052,.034,.012),'celik',.002);kk((0,-.030,-.026),(.030,.006,.022),'siyah')
for i in range(15): a=math.radians(-62+124*i/14);Kf.ekle(boru([(.020*math.sin(a),-.055,-.026),(.036*math.sin(a),-.052+.010*math.cos(a),-.018+.004*math.cos(a)),(.050*math.sin(a),-.046,-.008-.006*abs(math.sin(a)))],.0009,4),duz('celik',4,4));kk((.050*math.sin(a),-.046,-.006-.006*abs(math.sin(a))),(.0026,.004,.006),'celik',.0004)
for s in(-1,1): Kf.ekle(boru([(s*.006,-.024,-.024),(s*.006,-.0068,-.010),(s*.006,-.0062,.007)],.0011,5),duz('celik',4,4))
Kf.yaz('SM_TE_Kafa')
Kv=Pc();Kv.ekle(boru([(0,-.055,-.024),(0,-.030,-.004),(0,-.010,.001)],[.0010,.0010,.0013],5),duz('celik',4,4));Kv.ekle(kutu((0,-.0095,.001),(.0036,.006,.0072),.0005,1),duz('celik',4,4));Kv.yaz('SM_TE_Vurucu')
# ---- kâğıt: baskı satırından yukarı; UV = (soldan 0-1, baskı satırından yukarı cm/25,4)
Kg=bmesh.new();ul=Kg.loops.layers.uv.new('UV0');k2=Kg.loops.layers.uv.new('UV2');yol=[]
for a in np.linspace(-1.35,0,7): yol.append((YR_-(RR+.0008)*math.cos(a),ZR_+(RR+.0008)*math.sin(a)))      # merdanenin önünden gelir; baskı satırı a=0
for a in np.linspace(0,.95,6)[1:]: yol.append((YR_-(RR+.0008)*math.cos(a),ZR_+(RR+.0008)*math.sin(a)))
p0=yol[-1]
for t in np.linspace(0,1,15)[1:]: yol.append((p0[0]+(Yy(1086)-p0[0])*(1-(1-t)**1.25)*1.0,p0[1]+(Z(258)-p0[1])*t))
yu=yol[-1]
for t in np.linspace(0,1,8)[1:]: a=t*1.5;yol.append((yu[0]+.050*(1-math.cos(a))+.006*t,yu[1]+.045*math.sin(a)))
uz=[0.]
for a,c in zip(yol,yol[1:]): uz.append(uz[-1]+math.dist(a,c))
s0=uz[6];GEN=.254;Vk=[[Kg.verts.new((x,y,z)) for x in np.linspace(-GEN/2,GEN/2,9)] for y,z in yol]
for i in range(len(yol)-1):
    for j in range(8):
        f=Kg.faces.new((Vk[i][j],Vk[i][j+1],Vk[i+1][j+1],Vk[i+1][j]));f.smooth=True
        for l,(a,c) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): l[ul].uv=(c/8.,(uz[a]-s0)/.254);l[k2].uv=(0,0)
me=bpy.data.meshes.new('SM_TE_Kagit');Kg.to_mesh(me);ok=bpy.data.objects.new('SM_TE_Kagit',me);sc.collection.objects.link(ok);kt=bpy.data.materials.new('M_TE_Kagit');kt.use_nodes=True;kt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.78,.72,.56,1);me.materials.append(kt);PAR['SM_TE_Kagit']=ok
# ---- akrilik: ön pencere, üstü ve kalkık kapak
Cm=Pc();cb=bmesh.new();cy=[(868,463),(888,392),(893,386),(1050,347)];V_=[[cb.verts.new((x,Yy(u)-.0015,Z(v)+.0012)) for x in(X(188),X(512))] for u,v in cy]
for a_,c_ in zip(V_,V_[1:]): cb.faces.new((a_[0],a_[1],c_[1],c_[0])).smooth=True
cy=[(1072,334),(1112,214),(1106,196),(1064,176)];V_=[[cb.verts.new((x,Yy(u),Z(v))) for x in(-.165,.165)] for u,v in cy]
for a_,c_ in zip(V_,V_[1:]): cb.faces.new((a_[0],a_[1],c_[1],c_[0])).smooth=True
Cm.ekle(cb,lambda f,v:(.5+v.co.x*2.8,(v.co.z-Z(463))/(Z(176)-Z(463))));Cm.yaz('SM_TE_Cam');cm_=bpy.data.materials.new('M_TE_Cam');cm_.use_nodes=True;PAR['SM_TE_Cam'].data.materials[0]=cm_;n_=cm_.node_tree;tr=n_.nodes.new('ShaderNodeBsdfTransparent');gl=n_.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.08;mx=n_.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.07;tr.inputs[0].default_value=(.95,.92,.80,1);n_.links.new(tr.outputs[0],mx.inputs[1]);n_.links.new(gl.outputs[0],mx.inputs[2]);n_.links.new(mx.outputs[0],n_.nodes['Material Output'].inputs[0])
for ad,o in PAR.items(): print(ad,'üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),[round(x,3) for x in o.dimensions])
YK=dict(baski=(0.,YR_-RR-.0008,ZR_),satir_sol=-.0914,harf=.00254,satir=.004233,tus_yon=tuple(-DIK),klavye=tuple(dM),kagit_ust=uz[-1]-s0,kagit_duz=uz[len(yol)-8]-s0,tuslar=[t[0] for t in TUS]);json.dump(YK,open('/tmp/t/te.json','w'));print(YK)
# ---------------------------------------------------------------- mürekkep harfleri: 2048x1024, 64x96 hücre, 32 sütun. Courier Prime (OFL); kenarı mürekkebin yayılmasıyla bozulur
if 1:
    HRF=''.join(chr(c) for c in range(33,127))+'ğĞşŞıİçÇöÖüÜæÆøØåÅéÉ’“”–£½§';F_=ImageFont.truetype('/tmp/font/CourierPrime-Bold.ttf',62);H_=np.zeros((960,2048),'f')
    for i,h in enumerate(HRF): J=Image.new('L',(64,96),0);ImageDraw.Draw(J).text((32,66),h,font=F_,fill=255,anchor='ms');H_[(i//32)*96:(i//32)*96+96,(i%32)*64:(i%32)*64+64]=np.asarray(J)/255.
    g=cv2.GaussianBlur(H_,(0,0),1.7);n1=cv2.GaussianBlur(rg.normal(0,1,H_.shape).astype('f'),(0,0),1.3);n1/=n1.std();n2=cv2.GaussianBlur(rg.normal(0,1,H_.shape).astype('f'),(0,0),6);n2/=n2.std();b=1/(1+np.exp(-(g-.46+.055*n1)*16));b*=np.clip(.90+.10*n2-.10*np.clip(n1-1.1,0,2),.35,1);iz=cv2.GaussianBlur(H_,(0,0),3.)*.10;cv2.imwrite(K+'T_TE_Harf.png',(np.clip(np.maximum(b,iz),0,1)*255).astype('uint8'));open(K+'harfler.txt','w',encoding='utf-8').write(HRF);print('harf',len(HRF))
# ---------------------------------------------------------------- ışık: odanın masa lambası sağdan, pencere soldan, tavan
def lamba(ad,yer,hedef,guc,boy,renk): l=bpy.data.lights.new(ad,'AREA');l.energy=guc;l.size=boy;l.color=renk;q=bpy.data.objects.new(ad,l);sc.collection.objects.link(q);q.location=yer;q.rotation_euler=(Vector(hedef)-Vector(yer)).to_track_quat('-Z','Y').to_euler()
lamba('a',(1.3,-1.0,1.9),(0,0,.95),26,.35,(1.,.84,.62));lamba('b',(-1.5,-.7,2.0),(0,0,.95),30,.9,(.86,.93,1.));lamba('c',(0,-.1,2.7),(0,0,.95),26,1.2,(1.,.96,.88))
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.56,.60,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.28
bpy.ops.mesh.primitive_plane_add(size=6);zm=bpy.context.object;zm.name='zemin';mz=bpy.data.materials.new('z');mz.use_nodes=True;mz.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.36,.30,.24,1);zm.data.materials.append(mz)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True
if 'bak' in sys.argv:
    PAR['SM_TE_Kafa'].location=(-.03,YR_-RR-.0008,ZR_);PAR['SM_TE_Vurucu'].location=(-.03,YR_-RR-.0008,ZR_-.0)
    sc.cycles.samples=40;sc.render.resolution_x=1000;sc.render.resolution_y=760;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.6;c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;Sn=[]
    for e,h,m_ in(((.95,-1.55,1.45),(.02,.02,.72),42),((0,-.62,1.42),(0,.0,1.04),36)): q.location=e;q.rotation_euler=(Vector(h)-Vector(e)).to_track_quat('-Z','Y').to_euler();c.lens=m_;sc.render.filepath='/tmp/t/te.png';bpy.ops.render.render(write_still=True);Sn.append(cv2.imread('/tmp/t/te.png'))
    cv2.imwrite('/tmp/te.jpg',np.hstack(Sn))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/te.blend')
if 'pisir' in sys.argv:                                                                # UV1: gövde ve tuş ayrı ışık dokusu (karekök/4); kağıt ve cam pişmez
    exec(open(R+'Tools/a9_oidn.py').read().split('if __name__')[0])
    for ad,B_,ck in(('SM_TE_Govde',2048,'G'),('SM_TE_Tus',1024,'T')):
        o=PAR[ad];PAR['SM_TE_Cam'].hide_render=True;PAR['SM_TE_Kagit'].hide_render=False;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;l=o.data.uv_layers.new(name='UV1');o.data.uv_layers.active=l
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0015,area_weight=.2);bpy.ops.object.mode_set(mode='OBJECT')
        li=bpy.data.images.new('L'+ck,B_,B_,float_buffer=True);li.colorspace_settings.name='Non-Color';i=nt.nodes.new('ShaderNodeTexImage');i.image=li;u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';nt.links.new(u.outputs[0],i.inputs[0]);nt.nodes.active=i;sc.cycles.samples=64;sc.render.bake.use_pass_color=False
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND');a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);a=a.reshape(B_,B_,4)[::-1,:,:3].copy();d=a.sum(2)>1e-6;f_=np.percentile(a[d].mean(1),[5,50,95]);print(ck,'ışık',f_,flush=True)
        a=oidn(np.minimum(a,10.));a=a/f_[1]*.85;cv2.imwrite(K+'T_TE_Isik%s.png'%ck,(np.sqrt(np.clip(a[:,:,::-1]/4,0,1))*255+.5).astype('uint8'))
if 'pisir' in sys.argv or 'yaz' in sys.argv:
    for ad,o in PAR.items():
        d=o.data;w={'UV0':0,'UV1':1,'UV2':2}
        if 'UV1' not in d.uv_layers: d.uv_layers.new(name='UV1')
        ver={k:np.empty(len(d.loops)*2,np.float32) for k in w};[d.uv_layers[k].data.foreach_get('uv',ver[k]) for k in w if k in d.uv_layers]
        for k in [l.name for l in d.uv_layers]: d.uv_layers.remove(d.uv_layers[k])
        for k in('UV0','UV1','UV2'): d.uv_layers.new(name=k).data.foreach_set('uv',ver[k])      # sıra Unreal'daki kanal sırasıdır
        o.location=(0,0,0);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;d.transform(Matrix.Scale(100,4))
        bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
    print('bitti')
