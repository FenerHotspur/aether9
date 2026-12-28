# İSMÆND'İN DONDURMALARI: sahibin iki resminden (Florida/Ismaend/sahip/01, 02) altı çeşit, her biri ısırık ısırık -> Florida/Ismaend/SM_IS_<Ad><aşama>.fbx, T_IS_Dondurma.png, boy.json.   python3 Tools/a9_is_dondurma.py [bak]
# Biçim resmin kendi kenarından ölçülür (satır satır yarı genişlik), derinlik çeşide göre: külah ve kap yuvarlak, çubuklular yassı. Ölçü: top dondurma 6,6 cm (KABUL), 0,0228 cm/piksel.
import numpy as np,cv2,json,os,sys,math
R='/home/claude/aether9/Kaynak_Varliklar/Florida/Ismaend/';A=cv2.imread(R+'sahip/01_dondurmalar.jpg');B=cv2.imread(R+'sahip/02_yenme_asamalari.jpg');CM=.0228;H,W=A.shape[:2]
def maske(im,x0,x1,y0,y1,esik):      # zemin rengi üstten ve alttan okunur; en büyük parça kalır
    k=im[y0:y1,x0:x1].astype('f');z=cv2.GaussianBlur(im,(0,0),3)[y0:y1,[max(x0-6,0)]].astype('f');d=np.abs(k-z).max(2);s=k.max(2)-k.min(2);m=((d>esik)|(s>26)).astype('uint8');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,st,_=cv2.connectedComponentsWithStats(m)
    j=1+int(st[1:,4].argmax());m=(l==j).astype('uint8');o=np.zeros(im.shape[:2],'uint8');o[y0:y1,x0:x1]=m;return o
AT=[('Vanilya',110,505,440,1210,14),('Iki',515,910,385,1208,16),('Yumusak',935,1305,345,1208,14),('Cubuk',1355,1665,405,1208,30),('Buz',1725,1985,340,1208,22),('Kap',2025,2440,600,1216,14)]
PX={};SIL={}
for ad,x0,x1,y0,y1,e in AT: SIL[ad]=maske(A,x0,x1,y0,y1,e);PX[ad]=A
DOY=A.astype('i4');DOY=DOY.max(2)-DOY.min(2)
for ad in('Iki','Yumusak','Kap','Vanilya'):      # dibindeki gölge eşyadan sayılmaz: gölge renksizdir
    m=SIL[ad];g=(DOY>20).astype('uint8');yb=1000;m[yb:]&=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5)))[yb:]
for ad in('Iki','Yumusak'):      # sağdaki gölge sarı yansır: alt bölümde sağ yarı sol yarının eşidir
    m=SIL[ad];k0=np.flatnonzero(m[1000]);o0=(k0[0]+k0[-1])/2
    for y in range(1000,m.shape[0]):
        k=np.flatnonzero(m[y])
        if len(k): m[y,int(2*o0-k[0])+1:]=0
m=SIL['Buz'];Rw=[(y,*np.flatnonzero(m[y])[[0,-1]]) for y in range(360,966) if m[y].any()]      # beyaz bölüm beyaz zeminde kaybolur: kenarı üstteki kırmızıdan alttaki maviye düz iner
yk,ym=600,800;ku=[r for r in Rw if r[0]==yk][0];mv=[r for r in Rw if r[0]==ym][0]
for y in range(yk,ym): t=(y-yk)/(ym-yk);m[y]=0;m[y,int(ku[1]+(mv[1]-ku[1])*t):int(ku[2]+(mv[2]-ku[2])*t)+1]=1
# külahın altı aşaması: telin arkasındaki külah doldurulur (tel gri, külah sarıdır), tabandaki halka atılır
US=[(296,384),(702,384),(1092,486),(1488,585),(1882,545),(2285,545)];BT=B.copy();KS=[]
for k,(mx,ty) in enumerate(US):
    m=maske(B,mx-200,mx+200,ty-14,800,20);yy=np.arange(800,1212);yar=(1212-yy)/(1212-640)*140.
    for y,r in zip(yy,yar): m[y,int(mx+2-r):int(mx+2+r)+1]=1
    m[1212:]=0;hs=cv2.cvtColor(B,cv2.COLOR_BGR2HSV);tel=((hs[...,1]<70)&(hs[...,2]<(215 if k<5 else 196))&(m>0)).astype('uint8');tel[:798]=0;tel=cv2.dilate(tel,np.ones((9,9)))*m;kes=(slice(ty-20,1230),slice(mx-210,mx+210));BT[kes]=cv2.inpaint(BT[kes],tel[kes],7,cv2.INPAINT_TELEA);KS.append(m)
# atlas: üstte 01, altta 02; kenarın dışı eşyanın kendi rengiyle doldurulur, siluette zemin rengi görünmez
def doldur(im,m):
    m=cv2.erode(m,np.ones((7,7)));o=im.astype('f')*m[...,None];w=m.astype('f')
    for s in(4,12,40): bo=cv2.GaussianBlur(o,(0,0),s);bw=cv2.GaussianBlur(w,(0,0),s);e=(w<.5)&(bw>.002);o[e]=(bo/np.maximum(bw,1e-6)[...,None])[e];w[e]=1
    o[w<.5]=(150,190,220);return o.clip(0,255).astype('uint8')
MA=np.zeros((H,W),'uint8');MB=MA.copy()
for ad in SIL: MA|=SIL[ad]
for m in KS: MB|=m
T=np.vstack([doldur(A,MA),doldur(BT,MB)]);TW,TH=2048,2304;cv2.imwrite(R+'T_IS_Dondurma.png',cv2.resize(T,(TW,TH),interpolation=cv2.INTER_AREA))
uvp=lambda x,y,alt:(x/W,1-(y+(H if alt else 0))/(2*H))
def kenar(m,y0,y1):
    o=[]
    for y in range(y0,y1+1):
        k=np.flatnonzero(m[y]);o.append((k[0],k[-1]) if len(k) else (o[-1] if o else (0,0)))
    a=np.array(o,'f');return cv2.GaussianBlur(a,(1,0),0,sigmaY=2.2) if len(a)>9 else a
M={}
def govde(m,alt,mx,der=1.,us=2.,kesim=None,n=30,adim=9,alt_y=None,tohum=0):
    """resmin siluetinden kapalı gövde. der: derinliğin genişliğe oranı, us: 2 daire, 4 köşeli. kesim: 0-1, yukarıdan ısırılan pay"""
    ys=np.flatnonzero(m.any(1));y0,y1=int(ys[0]),int(ys[-1]);y1=min(y1,alt_y or y1);E=kenar(m,y0,y1);Y=np.unique(np.r_[np.arange(y0,y1,adim),y1]);V=[];U=[];F=[];rg=np.random.default_rng(tohum)
    fz=rg.uniform(0,6.28,4);yk=None if kesim is None else y0+(y1-y0)*kesim;dis=lambda a:(np.sin(3*a+fz[0])*.55+np.sin(5*a+fz[1])*.30+np.abs(np.sin(4*a+fz[2]))*.6-.3)*15.
    for y in Y:
        l,r=E[y-y0];cx,h=(l+r)/2,max((r-l)/2,.4)
        for j in range(n):
            a=2*math.pi*j/n;c,s=math.cos(a),math.sin(a);ro=(abs(c)**us+abs(s)**us)**(-1/us);px_,py_=c*ro*h,s*ro*h*der;yy,u,v=y,cx+px_*.985,y
            if yk is not None:
                sn=yk+dis(a)
                if y<sn: t=(sn-y)/max(sn-y0,1);ic=max(0.,1-t*1.9);l2,r2=E[int(min(max(sn,y0),y1))-y0];h2=(r2-l2)/2;cx2=(l2+r2)/2;px_,py_=c*ro*h2*ic,s*ro*h2*der*ic;yy=sn+10*math.sin(min(1,t*2)*math.pi)*.5-6*(1-ic);u=cx2+px_*.6;v=min(sn+16+10*ic,y1);cx=cx2      # ısırığın yüzü: dolgunun kendi rengi
            V.append(((cx+px_-mx)*CM,py_*CM,(1212-yy)*CM));U.append(uvp(u,v,alt))
    for i in range(len(Y)-1):
        for j in range(n): a_,b_=i*n+j,i*n+(j+1)%n;F.append((a_,a_+n,b_+n,b_))
    F.append(tuple(range(n)));F.append(tuple(range((len(Y)-1)*n,len(Y)*n))[::-1]);return V,U,F
def ekle(L):
    V,U,F=[],[],[]
    for v,u,f in L: k=len(V);V+=v;U+=u;F+=[tuple(i+k for i in q) for q in f]
    return V,U,F
def kutu(x0,x1,z0,z1,d,u,egim=0.,cx=0.,cz=0.):
    c=[(x,y,z) for z in(z0,z1) for x,y in((x0,-d),(x1,-d),(x1,d),(x0,d))];s,k=math.sin(egim),math.cos(egim);c=[(cx+x*k+z*s,y,cz-x*s+z*k) for x,y,z in c];return c,[u((x-x0)/(x1-x0),(z-z0)/(z1-z0)) for z in(z0,z1) for x in(x0,x1,x1,x0)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
for k,(mx,ty) in enumerate(US): M['Vanilya%d'%k if k<5 else 'VanilyaErimis']=govde(KS[k],1,mx+2,n=32,adim=8)
for ad,der,us in(('Iki',1.,2.),('Yumusak',1.,2.)):
    m=SIL[ad];xs=np.flatnonzero(m[1150]);mx=(xs[0]+xs[-1])/2
    for i,k in enumerate((None,.17,.38,.60,.82)): M['%s%d'%(ad,i)]=govde(m,0,mx,der,us,k,32,8,tohum=i)
for ad,der,us,ys_ in(('Cubuk',.36,3.4,936),('Buz',.62,2.6,968)):
    m=SIL[ad];xs=np.flatnonzero(m[1120]);mx=(xs[0]+xs[-1])/2;g=(xs[-1]-xs[0])/2*CM;ust=m.copy();ust[ys_:]=0;y0=int(np.flatnonzero(ust.any(1))[0])
    cb=lambda bas:kutu(-g,g,(1212-1203)*CM,(1212-bas)*CM,.11,lambda a,b:uvp(xs[0]+4+a*(xs[-1]-xs[0]-8),1195-b*(1195-1010),0))
    for i,k in enumerate((None,.24,.48,.74)): M['%s%d'%(ad,i)]=ekle([govde(ust,0,mx,der,us,k,28,8,tohum=i+7),cb(y0+(ys_-y0)*(.45 if k is None else max(.45,k-.12)))])
    M[ad+'4']=cb(y0+(ys_-y0)*.45)
# kap: karton duvar, içinde seviyesi inen dondurma, tahta kaşık
mx=2232;ru,ra,yu,ya=196*CM,163*CM,(1212-905)*CM,(1212-1212)*CM
def kap(sev):
    n=36;V=[];U=[];F=[];P=[(0.,ya+.05,2230,1190),(ra*.98,ya,2230,1190),(ra,ya+.05,None,1205),(ru*.985,yu-.25,None,930),(ru,yu,None,908),(ru*.965,yu,None,905),(ru*.955,yu-.3,2300,960)]+([(ra+(ru-ra)*sev-.12,yu*sev,2300,940),(.6*ru*sev,yu*sev+.22,2150,928),(0.,yu*sev+.10,2160,930)] if sev>.12 else [(ra-.12,ya+.2,2230,1180),(0.,ya+.2,2230,1180)])
    for r,z,u,v in P:
        for j in range(n): a=2*math.pi*j/n;x,y=r*math.cos(a),r*math.sin(a);V.append((x,y,z));U.append(uvp(mx+x/CM*.93 if u is None else u+18*math.cos(a),v+(0 if u is None else 8*math.sin(a)),0))
    for i in range(len(P)-1):
        for j in range(n): a_,b_=i*n+j,i*n+(j+1)%n;F.append((a_,b_,b_+n,a_+n))
    return V,U,F
for i,s in enumerate((.96,.74,.50,.28,.06)): M['Kap%d'%i]=ekle([kap(s),kutu(-.62,.62,0,8.6,.08,lambda a,b:uvp(2330+a*50,860-b*180,0),.42,-.4,max(yu*s-1.6,.4))])
import bpy
json.dump({k:dict(boy=round(float(max(v[2] for v in V)),2),en=round(float(max(v[0] for v in V)-min(v[0] for v in V)),2),ucgen=sum(len(f)-2 for f in F)) for k,(V,U,F) in M.items()},open(R+'boy.json','w'),indent=0)
for ad,(V,U,F) in M.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([(float(x)*.01,float(y)*.01,float(z)*.01) for x,y,z in V],[],F);uv=me.uv_layers.new(name='UV0');[setattr(uv.data[l.index],'uv',[float(q) for q in U[l.vertex_index]]) for l in me.loops]
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.polygons.foreach_set('use_smooth',[len(p.vertices)<5 for p in me.polygons]);me.materials.append(bpy.data.materials.new('IS_Dondurma'));o=bpy.data.objects.new('SM_IS_'+ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=R+'SM_IS_%s.fbx'%ad,use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',use_tspace=False,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_anim=False)
if 'bak' in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(R+'T_IS_Dondurma.png');nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs[0]);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45
    S=[['Vanilya0','Vanilya1','Vanilya2','Vanilya3','Vanilya4','VanilyaErimis'],['Iki0','Iki1','Iki2','Iki3','Iki4','Kap0'],['Yumusak0','Yumusak1','Yumusak2','Yumusak3','Yumusak4','Kap2'],['Cubuk0','Cubuk1','Cubuk2','Buz0','Buz1','Buz2']]
    for r,L in enumerate(S):
        for c,ad in enumerate(L):
            V,U,F=M[ad];me=bpy.data.meshes.new(ad);me.from_pydata([(float(x+c*11.5+1.5*r),float(y),float(z-r*22)) for x,y,z in V],[],F);uv=me.uv_layers.new();[setattr(uv.data[l.index],'uv',[float(q) for q in U[l.vertex_index]]) for l in me.loops];b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.polygons.foreach_set('use_smooth',[len(p.vertices)<5 for p in me.polygons]);me.materials.append(mt);sc.collection.objects.link(bpy.data.objects.new(ad,me))
    from mathutils import Vector
    cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=92;co=bpy.data.objects.new('c',cd);co.location=(30,-95,14);co.rotation_euler=(Vector((30,0,-24))-Vector(co.location)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(co);sc.camera=co
    for v,e in(((.4,-1,.8),3.),((-1,-.5,.3),1.2)): l=bpy.data.lights.new('s','SUN');l.energy=e;lo=bpy.data.objects.new('s',l);lo.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(lo)
    sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.55,1);sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=1300,1250;sc.view_settings.view_transform='Standard';sc.render.filepath='/tmp/is_d.png';bpy.ops.render.render(write_still=True)
print(open(R+'boy.json').read()[:400])
