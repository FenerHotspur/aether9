# EARL'ÜN EVİNDEKİ ELDE TUTULAN EŞYALAR -> Florida/Ciftlik/SM_CV_E_*.fbx ve Content/Data/Florida/esya_ciftlik.json      python3 Tools/a9_cv_el.py
# Odanın aynı doku sayfasını kullanır (T_CV_Esya); model ortası kütle merkezidir. Ölçüler: beyzbol topu çevresi 9,0-9,25 inç, 1 numaralı konserve 7,6 x 11 cm, gerisi türünün olağan ölçüsü (KABUL).
import subprocess,os
s9=open('/home/claude/aether9/Tools/a9_cv_oda.py',encoding='utf-8').read();y9='/home/claude/aether9/Kaynak_Varliklar/Florida/Ciftlik/';ES={f:open(y9+f,'rb').read() for f in('T_CV_Esya.png','T_CV_Kabart.png')}
exec(s9[:s9.index('# ================ kabuk')])
for f,b in ES.items(): open(y9+f,'wb').write(b)      # doku sayfası değişmez: yalnız çizim araçları gerekir
import mathutils
OUT=[]
def esya(ad,f):
    global V,F,U
    del V[:],F[:],U[:];f();A=np.array(V);c=(A.min(0)+A.max(0))/2;A=A-c;bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_CV_E_'+ad);me.from_pydata([tuple(v) for v in A],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel())
    l1=me.uv_layers.new(name='UV1');l1.data.foreach_set('uv',np.float32([(.5,.5)]*len(me.loops)).ravel());me.materials.append(bpy.data.materials.new('M_CV_El'));me.transform(mathutils.Matrix.Scale(100,4));me.update()
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0025);bm.to_mesh(me);bm.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38))
    o=bpy.data.objects.new('SM_CV_E_'+ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=y9+'SM_CV_E_%s.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP')
    e=(A.max(0)-A.min(0))*100;OUT.append((ad,len(F),np.round(e,1).tolist()));bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/el_%s.blend'%ad);return e[2]/2
def kure(r,m,n=24,k=14): tor((0,0,-r),(0,0,1),[(r-r*math.cos(math.pi*i/k),max(r*math.sin(math.pi*i/k),0.)) for i in range(k+1)],m,n)
def top():
    kure(.0368,'kagit',28,16)      # dikiş: iki yarımı birleştiren tek kapalı eğri, 108 çift ilmek
    P=[];n=216
    for i in range(n+1): t=2*math.pi*i/n;a,b=.86,.36;p=np.array((a*math.cos(t)+.14*math.cos(3*t)*1.3,a*math.sin(t)-.14*math.sin(3*t)*1.3,.72*math.sin(2*t)));P.append(p/np.linalg.norm(p)*.0369)
    for i in range(0,n,2):
        p,q9=P[i],P[i+1];d=(q9-p)/np.linalg.norm(q9-p);y=np.cross(p/np.linalg.norm(p),d);boru([tuple(p+y*.0040),tuple(p*1.012+d*.0011),tuple(p-y*.0040)],.00055,'kirmizi',4)
def domates(): tor((0,0,0),(0,0,1),[(0,0),(.004,.018),(.016,.033),(.032,.037),(.046,.032),(.054,.018),(.052,.006),(.050,0)],'kirmizi',28);[q([(.004*math.cos(a+1.5),.004*math.sin(a+1.5),.0535),(.012*math.cos(a-.12),.012*math.sin(a-.12),.0560),(.026*math.cos(a),.026*math.sin(a),.0535),(.012*math.cos(a+.5),.012*math.sin(a+.5),.0565)],[bol('sise',.4,.4),bol('sise',.6,.4),bol('sise',.6,.6),bol('sise',.4,.6)]) for a in np.arange(5)*1.2566];boru([(0,0,.050),(.002,.001,.060),(.005,.002,.066)],.0018,'sise',6)
def tabak(): tor((0,0,0),(0,0,1),[(0,0),(.0005,.062),(.004,.074),(.016,.104),(.020,.124),(.0212,.126,'mavi'),(.0225,.124,'mavi'),(.0185,.103),(.0065,.073),(.0030,.060),(.0029,0)],'beyaz',44)
def catal():
    boru([(-.095,0,.003),(-.060,0,.004),(-.010,0,.0085),(.030,0,.006),(.046,0,.003)],.0036,'krom',8);ku((.050,0,.0030),(.020,.024,.0022),'krom',pah=.0008)
    for k in range(4): y=-.0096+.0064*k;boru([(.058,y,.0030),(.078,y,.0032),(.096,y,.0078)],.0014,'krom',6)
def konserve9():
    P=[(0,0),(.0005,.036),(.0015,.0385),(.004,.0385),(.005,.0372)];[P.extend([(.030+.006*k,.0372),(.033+.006*k,.0362)]) for k in range(9)];P+=[(.105,.0372),(.106,.0385),(.1085,.0385),(.1095,.036),(.1070,.0345),(.1068,0)]
    tor((0,0,0),(0,0,1),P,'galvaniz',30);tor((0,0,.018),(0,0,1),[(0,.0374),(.0001,.0376),(.076,.0376),(.0761,.0374)],'krem',30);tor((0,0,.030),(0,0,1),[(0,.0377),(.0001,.0379),(.034,.0379),(.0341,.0377)],'mercan',30)
def tuzluk(): tor((0,0,0),(0,0,1),[(0,0),(.001,.021),(.045,.017),(.046,.018,'krom'),(.058,.0165,'krom'),(.066,.009,'krom'),(.067,0,'krom')],'beyaz',20)
def cekic():
    n=12;P=[(-.165+.30*i/n,0,0) for i in range(n+1)];boru(P,.0135,'mese',12);boru([(-.166,0,0),(-.120,0,0)],.0150,'mese',12);x=.148
    boru([(.125,0,0),(.163,0,0)],.0125,'celik',10);ku((x,0,.0),(.030,.028,.034),'celik',pah=.005);tor((x,0,.010),(0,0,1),[(0,.012),(.018,.0115),(.024,.015),(.044,.015),(.0465,.0135),(.047,0)],'celik',20)      # baş: +z
    for s in(-1,1): boru([(x,s*.005,-.012),(x-.004,s*.009,-.034),(x-.018,s*.013,-.054),(x-.036,s*.015,-.066)],.0065,'celik',8)
def odun():      # yarılmış çam: bir yanı kabuk, iki yanı taze yüz
    L9=.36;n=8;R9=.062;pr=[(R9*math.cos(a),R9*math.sin(a)*.95) for a in np.linspace(.25,math.pi-.25,n)]+[(0.,-.030)];m=len(pr)
    for i in range(m):
        (y0,z0),(y1,z1)=pr[i],pr[(i+1)%m];kb=i<n-1;q([(-L9/2,y0,z0),(-L9/2,y1,z1),(L9/2,y1,z1),(L9/2,y0,z0)],[bol('kir' if kb else 'mese',*u) for u in((0,0),(0,1),(1,1),(1,0))] if kb else [bol('mese',*u) for u in T4])
    for s in(-1,1):      # kesik uç: iç noktadan bütün çevreye yelpaze
        for i in range(m): (y0,z0),(y1,z1)=pr[i],pr[(i+1)%m];T9=[(s*L9/2,0,.014),(s*L9/2,y0,z0),(s*L9/2,(y0+y1)/2,(z0+z1)/2),(s*L9/2,y1,z1)];q(T9 if s<0 else T9[::-1],[bol('kutu',*u) for u in T4])
YK={k:esya(k,f) for k,f in(('Top',top),('Domates',domates),('Tabak',tabak),('Catal',catal),('Konserve',konserve9),('Tuzluk',tuzluk),('Cekic',cekic),('Odun',odun))}
MSX,MSY,OY=.10,1.00,-.25;MZ=76.1
# yer: oda ekseni m -> UE cm (y ters). Masa üstü .761, dolap üstü .892, sandalye oturağı .488
L=[('Tabak',MSX+.34,MSY-.20,76.1,0,20,0),('Catal',MSX+.34,MSY-.045,76.1,0,4,0),('Konserve',MSX-.42,MSY+.24,76.1,0,35,0),('Tuzluk',MSX-.06,MSY+.25,76.1,0,0,0),('Tuzluk',MSX+.00,MSY+.27,76.1,0,50,0),('Domates',MSX+.36,MSY+.17,76.1,0,70,0),('Domates',MSX+.43,MSY+.09,76.1,0,200,0),
   ('Top',-1.36,OY-.20,89.2,20,40,10),('Cekic',MSX+.80,MSY+.05,49.0,0,-60,90),('Odun',1.71,-1.18,.3,0,82,0),('Odun',1.62,-1.36,.3,0,60,0)]
os.makedirs('/home/claude/aether9/Content/Data/Florida',exist_ok=True);J=[]
for ad,x,y,z,p_,yw,ro in L: J.append(['SM_CV_E_'+ad,round(x*100,1),round(-y*100,1),round(z+(1.7 if ad=='Cekic' else YK[ad])+.15,2),p_,yw,ro])
json.dump(J,open('/home/claude/aether9/Content/Data/Florida/esya_ciftlik.json','w'));[print(*o) for o in OUT];print(len(J),'esya')
