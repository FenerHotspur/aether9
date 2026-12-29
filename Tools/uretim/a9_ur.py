"""BAĞIMSIZ ASSET ÜRETİM ÇEKİRDEĞİ (sahibin isteği, 29 Aralık 10:37): her nesne kendi FBX'i, kendi PBR haritaları ve kendi kimlik kartıyla çıkar.
Birim metre. Her parçanın iki UV'si var: 'Atlas' (dokunun yeri), 'M' (metre; halat burgusu, dokuma ve dikiş buradan hesaplanır, pişince dokuya geçer).
Hareket eden parça ayrı nesnedir, orijini menteşesindedir. Çarpışma UCX_ kutularıyla gelir."""
import bpy,bmesh,os,sys,json,math,time
import numpy as np
from mathutils import Vector as V,Matrix
pi=math.pi;C=math.cos;S=math.sin
KOK=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')
def temizle(): bpy.ops.wm.read_factory_settings(use_empty=True)
class Parca:
    """Yüzleri, malzemesi ve metre UV'si olan tek ağ. yo: bu yüzlerin dokudaki yoğunluğu (küçük pirinç vana büyük balondan sık)."""
    def __init__(s,ad,orijin=(0,0,0)): s.ad=ad;s.o=V(orijin);s.v=[];s.f=[];s.uv=[];s.m=[];s.y=[];s.ada=[];s.na=0;s.sira=.45
    def ekle(s,v,f,uv,m,yo=1.,ada=None):
        b=len(s.v);s.v+=[V(q) for q in v];s.na+=1
        for i,(q,u) in enumerate(zip(f,uv)): s.f.append([b+k for k in q]);s.uv.append(u);s.m.append(m);s.y.append(yo);s.ada.append((s.na,0 if ada is None else ada[i]))
    def boru(s,P,r,m,n=10,kapali=False,uc=True,yo=1.,ez=1.,yan=None):
        P=[V(p) for p in P];N=len(P);R=[r]*N if not hasattr(r,'__len__') else list(r)
        T=[((P[(i+1)%N]-P[i-1]) if kapali else (P[min(i+1,N-1)]-P[max(i-1,0)])).normalized() for i in range(N)]
        a=V(yan).normalized() if yan is not None else T[0].orthogonal().normalized();a=(a-T[0]*a.dot(T[0])).normalized();A=[a]
        for i in range(1,N): a=T[i-1].rotation_difference(T[i])@A[-1];a=(a-T[i]*a.dot(T[i])).normalized();A.append(a)
        if kapali:      # burulma farkını halkaya yay
            son=T[-1].rotation_difference(T[0])@A[-1];d=math.atan2(son.cross(A[0]).dot(T[0]),son.dot(A[0]));A=[Matrix.Rotation(d*i/N,3,T[i])@A[i] for i in range(N)]
        v=[];[v.append(P[i]+(A[i]*C(2*pi*k/n)+T[i].cross(A[i])*S(2*pi*k/n)*ez)*R[i]) for i in range(N) for k in range(n)]
        L=[0.]
        for i in range(1,N+1): L.append(L[-1]+(P[i%N]-P[i-1]).length)
        c=2*pi*max(R);f=[];u=[];ad=[]
        for i in range(N if kapali else N-1):
            j=(i+1)%N
            for k in range(n): q=(k+1)%n;f.append((i*n+k,i*n+q,j*n+q,j*n+k));u.append([(L[i],c*k/n),(L[i],c*(k+1)/n),(L[i+1],c*(k+1)/n),(L[i+1],c*k/n)]);ad.append(int(L[i]/s.sira))
        s.ekle(v,f,u,m,yo,ad)      # uzun boru dokuda parçalara bölünür; metre UV'si kesilmez
        if uc and not kapali:
            for i,t in((0,1),(N-1,0)):
                if R[i]<1e-5: continue
                w=[v[i*n+k] for k in range(n)];o=list(range(n));o=o[::-1] if t else o;s.ekle(w,[o],[[(R[i]*C(2*pi*k/n),R[i]*S(2*pi*k/n)) for k in o]],m,yo)
    def torna(s,pr,m,n=32,o=(0,0,0),ek=(0,0,1),yo=1.,kose=0):
        """pr: (yarıçap, boy) listesi. ek: eksen. Sert köşeler için her halka ayrı ada olur."""
        o=V(o);e=V(ek).normalized();a=e.orthogonal().normalized();b=e.cross(a);al=0.
        for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
            h=math.hypot(r1-r0,z1-z0)
            if h<1e-7: continue
            v=[o+e*z+(a*C(2*pi*(k+kose)/n)+b*S(2*pi*(k+kose)/n))*r for r,z in((r0,z0),(r1,z1)) for k in range(n)];rm=max(r0,r1);duz=abs(z1-z0)<abs(r1-r0)*.4
            f=[];u=[]
            for k in range(n):
                q=(k+1)%n;g=[k,q,n+q,n+k];w=[(r0,k),(r0,k+1),(r1,k+1),(r1,k)]
                if r0<1e-7: g=[k,n+q,n+k];w=[(0,k+.5),(r1,k+1),(r1,k)]
                elif r1<1e-7: g=[k,q,n+k];w=[(r0,k),(r0,k+1),(0,k+.5)]
                f.append(g);u.append([(r*C(2*pi*t/n),r*S(2*pi*t/n)) for r,t in w] if duz else [(2*pi*rm*t/n,al+(0 if i<(2 if len(w)==4 else (1 if r0<1e-7 else 2)) else h)) for i,(r,t) in enumerate(w)])
            s.ekle(v,f,u,m,yo);al+=h
    def kutu(s,o,b,m,yo=1.,R=None,pah=.0015):
        x,y,z=[q/2 for q in b];p=min(pah,min(x,y,z)*.6);R=R or Matrix.Identity(3);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.)
        for q in bm.verts: q.co=V((q.co.x*2*x,q.co.y*2*y,q.co.z*2*z))
        if p>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=p,segments=1,affect='EDGES',profile=.7)
        s.bm(bm,m,yo,lambda q:R@q+V(o))
    def bm(s,bm,m,yo=1.,yer=lambda q:q):
        """hazır ağ: yüzler normaline göre altı yöne açılır"""
        bm.verts.ensure_lookup_table();bm.normal_update();bm.verts.index_update();f=[];u=[];ada=[]
        for q in bm.faces:
            n=q.normal;k=max(range(3),key=lambda i:abs(n[i]));i,j=((1,2),(0,2),(0,1))[k];f.append([w.index for w in q.verts]);u.append([(w.co[i],w.co[j]) for w in q.verts]);ada.append(k*2+(n[k]>0))
        s.ekle([yer(w.co) for w in bm.verts],f,u,m,yo,ada);bm.free()
    def levha(s,dis,delik,kal,m,yo=1.,yer=lambda q:q,pah=.0012):
        """düz çizimden levha: dış sınır ve delikler (x,y), kalınlık z"""
        c=bpy.data.curves.new('l','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=kal/2-pah;c.bevel_depth=pah;c.bevel_resolution=1;c.offset=-pah
        for L in [dis]+list(delik): q=c.splines.new('POLY');q.points.add(len(L)-1);[setattr(q.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(L)];q.use_cyclic_u=True
        o=bpy.data.objects.new('l',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);s.bm(bm,m,yo,yer);bpy.data.objects.remove(o)
    def yuzey(s,F,nu,nv,m,yo=1.,cift=0.):
        """F(u,v)->(nokta, (metre u, metre v)); cift: arka yüzü bu kadar içeride kapatır"""
        v=[];w=[]
        for j in range(nv+1):
            for i in range(nu+1): p,q=F(i/nu,j/nv);v.append(V(p));w.append(q)
        f=[];u=[]
        for j in range(nv):
            for i in range(nu): g=(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i);f.append(g);u.append([w[k] for k in g])
        s.ekle(v,f,u,m,yo)
        if cift: s.ekle(v,[g[::-1] for g in f],[q[::-1] for q in u],m,yo*.4)
    def nesne(s,mal):
        me=bpy.data.meshes.new(s.ad);me.from_pydata([q-s.o for q in s.v],[],s.f);ad=sorted(set(s.m));[me.materials.append(mal[k]) for k in ad]
        M=me.uv_layers.new(name='M');A=me.uv_layers.new(name='Atlas');i=0;mu=[];au=[]
        for f,u,y,a in zip(s.f,s.uv,s.y,s.ada):
            for q in u: mu+=q;au+=[q[0]*y+37.*a[1],q[1]*y]
        M.data.foreach_set('uv',mu);A.data.foreach_set('uv',au);me.polygons.foreach_set('material_index',[ad.index(k) for k in s.m]);me.validate(verbose=False);me.update()
        o=bpy.data.objects.new(s.ad,me);bpy.context.collection.objects.link(o);o.location=s.o;o['ada']=0;return o
# ---------------------------------------------------------------- malzemeler
def malzeme(ad,renk,puruz,metal=0.,kalip=None,oynak=.12,kir=(.10,.08,.06),kirk=.35,cizik=0.,olcek=1.,kab=1.,parlak_kenar=0.):
    """kalip: (tür, sayılar). Renk doğrusal. Üç ölçekte lekelenme: el izi, kullanım, ince doku."""
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
    uv=N('ShaderNodeUVMap');uv.uv_map='M';ge=N('ShaderNodeNewGeometry')
    def mt(op,a,b=None,c=None):
        n=N('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L(x,n.inputs[i])
        return n.outputs[0]
    def gur(sc,det=6,rough=.6,vec=None):
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;L(vec or ge.outputs['Position'],n.inputs['Vector']);return n.outputs['Fac' if 'Fac' in n.outputs else 0]
    def ara(x,a,b,c=0.,d=1.):
        n=N('ShaderNodeMapRange');n.inputs[1].default_value=a;n.inputs[2].default_value=b;n.inputs[3].default_value=c;n.inputs[4].default_value=d;L(x,n.inputs[0]);return n.outputs[0]
    def kar(f,a,b):
        n=N('ShaderNodeMix');n.data_type='RGBA'
        if isinstance(f,(int,float)): n.inputs[0].default_value=f
        else: L(f,n.inputs[0])
        for i,x in((6,a),(7,b)):
            if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: L(x,n.inputs[i])
        return n.outputs[2]
    sp=N('ShaderNodeSeparateXYZ');L(uv.outputs[0],sp.inputs[0]);u,v=sp.outputs[0],sp.outputs[1]
    g1=gur(3.*olcek);g2=gur(17.*olcek,8,.65);g3=gur(140.*olcek,4)
    col=kar(ara(g2,.32,.70),tuple(q*(1-oynak) for q in renk),tuple(min(1,q*(1+oynak)) for q in renk));lek=mt('MULTIPLY',ara(g1,.50,.72),ara(g2,.40,.66));col=kar(mt('MULTIPLY',lek,kirk),col,kir)
    pr=mt('ADD',puruz,mt('ADD',mt('MULTIPLY',mt('SUBTRACT',g2,.5),.22),mt('MULTIPLY',lek,.12)));h=mt('MULTIPLY',g3,.00004*kab*(1 if metal else 1.6));met=metal
    k=kalip[0] if kalip else None
    if k=='halat':      # üç kollu burma halat: kol, içinde ince iplik
        r,adim=kalip[1:];w=mt('DIVIDE',v,2*pi*r);f=mt('ADD',mt('MULTIPLY',w,3.),mt('DIVIDE',u,adim));a=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',f,pi)));ip=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',mt('SUBTRACT',mt('MULTIPLY',w,14.),mt('DIVIDE',u,adim*.42)),pi)))
        h=mt('ADD',mt('MULTIPLY',mt('POWER',a,.6),r*.34),mt('MULTIPLY',ip,r*.05));col=kar(ara(a,.0,.55,.75,0.),col,tuple(q*.30 for q in renk));col=kar(ara(ip,0.,.5,.22,0.),col,tuple(q*.55 for q in renk))
    if k=='dokuma':     # kolon: kalın çözgü, ince atkı, istenirse orta şerit
        a,b,ser,sr=kalip[1:];x=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',v,pi/a)));sat=mt('FLOOR',mt('DIVIDE',v,a));y=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',mt('ADD',mt('DIVIDE',u,b),mt('MULTIPLY',sat,.5)),pi)))
        if ser: col=kar(mt('LESS_THAN',mt('ABSOLUTE',v),ser),col,sr)
        q=mt('MULTIPLY',mt('POWER',x,.5),mt('POWER',y,.5));h=mt('MULTIPLY',q,a*.32);col=kar(ara(q,.1,.75,.62,0.),col,tuple(z*.25 for z in renk))
    if k=='bez':        # kauçuklu bez: ince dokuma, buruşuk
        a=kalip[1];x=mt('SINE',mt('MULTIPLY',u,2*pi/a));y=mt('SINE',mt('MULTIPLY',v,2*pi/a));n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=kalip[2];n.inputs['Detail'].default_value=3;n.inputs['Distortion'].default_value=.8;L(ge.outputs['Position'],n.inputs['Vector'])
        kr=mt('ABSOLUTE',mt('SUBTRACT',n.outputs[0],.5));h=mt('ADD',mt('MULTIPLY',mt('ADD',x,y),a*.035),mt('MULTIPLY',ara(kr,0.,.07,0.,1.),kalip[3]));col=kar(ara(kr,0.,.012,.28,0.),col,tuple(q*.55 for q in renk))
    if k=='firca':      # fırçalanmış çelik: tek yönde uzamış çizik; 'torna' halkalı
        c=N('ShaderNodeCombineXYZ');L(mt('MULTIPLY',u,kalip[1]),c.inputs[0]);L(mt('MULTIPLY',v,kalip[2]),c.inputs[1]);n=gur(1.,5,.7,c.outputs[0]);h=mt('ADD',h,mt('MULTIPLY',n,.00006*kab));pr=mt('ADD',pr,mt('MULTIPLY',mt('SUBTRACT',n,.5),.22));col=kar(ara(n,.35,.65,0.,.35),col,tuple(min(1,q*1.35) for q in renk))
    if k=='halka':
        v2=mt('ADD',v,kalip[2]);d=mt('SQRT',mt('ADD',mt('MULTIPLY',u,u),mt('MULTIPLY',v2,v2)));c=N('ShaderNodeCombineXYZ');L(mt('MULTIPLY',d,kalip[1]),c.inputs[0]);n=gur(1.,6,.75,c.outputs[0]);h=mt('ADD',h,mt('MULTIPLY',n,.00005));pr=mt('ADD',pr,mt('MULTIPLY',mt('SUBTRACT',n,.5),.24));col=kar(ara(n,.35,.65,0.,.4),col,tuple(min(1,q*1.4) for q in renk))
    if k=='tirtil':     # elmas tırtıl
        a=kalip[1];x=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',mt('ADD',u,v),pi/a)));y=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',mt('SUBTRACT',u,v),pi/a)));q=mt('MINIMUM',x,y);h=mt('MULTIPLY',q,a*.45);col=kar(ara(q,0.,.6,.7,0.),col,tuple(z*.3 for z in renk))
    if k=='teltel':     # çelik halat: altı kol
        r,adim=kalip[1:];w=mt('DIVIDE',v,2*pi*r);a=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',mt('ADD',mt('MULTIPLY',w,6.),mt('DIVIDE',u,adim)),pi)));t2=mt('ABSOLUTE',mt('SINE',mt('MULTIPLY',mt('ADD',mt('MULTIPLY',w,24.),mt('DIVIDE',u,adim*.6)),pi)));h=mt('ADD',mt('MULTIPLY',mt('POWER',a,.6),r*.30),mt('MULTIPLY',t2,r*.05));col=kar(ara(a,0.,.5,.8,0.),col,tuple(q*.12 for q in renk))
    if cizik:
        n=N('ShaderNodeTexVoronoi');n.feature='DISTANCE_TO_EDGE';n.inputs['Scale'].default_value=9*olcek;mv=N('ShaderNodeVectorMath');mv.operation='ADD';nn=N('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=2.;L(ge.outputs['Position'],nn.inputs['Vector']);L(ge.outputs['Position'],mv.inputs[0]);L(nn.outputs[1],mv.inputs[1]);L(mv.outputs[0],n.inputs['Vector']);q=mt('MULTIPLY',ara(n.outputs[0],0.,.010,1.,0.),ara(gur(5.,3),.52,.62));col=kar(mt('MULTIPLY',q,cizik),col,tuple(min(1,z*1.5+.05) for z in renk));pr=mt('ADD',pr,mt('MULTIPLY',q,.15))
    pr=mt('MINIMUM',mt('MAXIMUM',pr,.08),.97);bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=1.;bu.inputs['Distance'].default_value=1.;L(h,bu.inputs['Height']);b=N('ShaderNodeBsdfPrincipled');L(col,b.inputs['Base Color']);L(pr,b.inputs['Roughness']);b.inputs['Metallic'].default_value=met;L(bu.outputs[0],b.inputs['Normal']);e=N('ShaderNodeEmission');o=N('ShaderNodeOutputMaterial');L(b.outputs[0],o.inputs[0]);m['_']=1
    m['yol']=json.dumps(dict(b=b.name,e=e.name,o=o.name));PAS[ad]=(col,pr,met);return m
PAS={}
# ---------------------------------------------------------------- pişirme ve çıkış
def birles(nes,ust=38):
    for o in nes:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-6);bmesh.ops.dissolve_degenerate(bm,dist=1e-6,edges=bm.edges[:]);bm.to_mesh(o.data);bm.free();o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(ust))
def paketle(nes):
    bpy.ops.object.select_all(action='DESELECT')
    for o in nes: o.select_set(True);o.data.uv_layers.active=o.data.uv_layers['Atlas'];o.data.uv_layers['Atlas'].active_render=True
    bpy.context.view_layer.objects.active=nes[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0012,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
def pisir(nes,yol,ad,px=4096,ao=1536):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=False;sc.render.bake.margin=10 if px>2048 else 5;sc.render.bake.margin_type='EXTEND'
    ms={m.name:m for o in nes for m in o.data.materials};out={}
    def bag(i):      # i None: gerçek yüzey; 0 renk, 1 pürüz, 2 metal
        for n,m in ms.items():
            t=m.node_tree;y=json.loads(m['yol']);b,e,o=(t.nodes[y[k]] for k in 'beo')
            if i is None: t.links.new(b.outputs[0],o.inputs[0]);continue
            x=PAS[n][i]
            for l in list(e.inputs[0].links): t.links.remove(l)
            if isinstance(x,float): e.inputs[0].default_value=(x,x,x,1)
            else: t.links.new(x,e.inputs[0])
            t.links.new(e.outputs[0],o.inputs[0])
    def bak(tur,p,veri,ornek):
        im=bpy.data.images.new('b_'+tur+str(p)+str(len(out)),p,p,float_buffer=False);im.colorspace_settings.name='Non-Color' if veri else 'sRGB'
        for m in ms.values(): t=m.node_tree;n=t.nodes.get('HEDEF') or t.nodes.new('ShaderNodeTexImage');n.name='HEDEF';n.image=im;t.nodes.active=n
        sc.cycles.samples=ornek;ilk=True
        for o in nes:
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type=tur,use_clear=ilk);ilk=False
        a=np.empty(p*p*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(p,p,4)[::-1,:,:3]
    import cv2;os.makedirs(yol,exist_ok=True);z=time.time()
    bag(0);r=bak('EMIT',px,False,1);bag(1);p=bak('EMIT',px,True,1)[...,0];bag(2);mt=bak('EMIT',px,True,1)[...,0];bag(None);n=bak('NORMAL',px,True,2);ao=min(ao,px//2);a=cv2.resize(cv2.GaussianBlur(bak('AO',ao,True,24)[...,0],(0,0),.8),(px,px),interpolation=cv2.INTER_LINEAR)
    # köşelerde biriken kir ve tuz: gölgelikten
    k=np.clip((.62-a)/.5,0,1)[...,None]*.45*(1-.4*mt[...,None]);r=r*(1-k)+np.array([.20,.175,.15],np.float32)*r.clip(.15,1)*k;p=np.clip(p+k[...,0]*.25,0,1)
    n[...,1]=1-n[...,1]      # Unreal: yeşil aşağı
    def y(e,x): f=f'{yol}/T_{ad}_{e}.png';cv2.imwrite(f,(np.clip(x[...,::-1] if x.ndim==3 else x,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,7]);out[e]=f
    y('BaseColor',r);y('Normal',n);y('Roughness',p);y('Metallic',mt);y('AO',a);print('pişti',round(time.time()-z),'sn',flush=True);return out
def ucx(ana,say,V8):
    me=bpy.data.meshes.new('c');me.from_pydata([V(q)-ana.location for q in V8],[],[]);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.convex_hull(bm,input=bm.verts[:]);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(f'UCX_{ana.name}_{say:02d}',me);bpy.context.collection.objects.link(o);o.location=ana.location;return o
def kutu8(o,b,R=None): R=R or Matrix.Identity(3);return [V(o)+R@V((x*b[0]/2,y*b[1]/2,z*b[2]/2)) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
def hacim(o):
    bm=bmesh.new();bm.from_mesh(o.data);v=abs(bm.calc_volume());bm.free();return v
def disari(nes,cx,yol,ad):
    for o in nes:
        M=o.data.uv_layers['M'];o.data.uv_layers.remove(M);o.data.materials.clear();m=bpy.data.materials.get('MI_'+ad) or bpy.data.materials.new('MI_'+ad);o.data.materials.append(m)
        o.modifiers.new('u','TRIANGULATE')
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in nes+cx];f=f'{yol}/SM_{ad}.fbx'
    bpy.ops.export_scene.fbx(filepath=f,use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=True,axis_forward='-Y',axis_up='Z');return f
def dogrula(yol,ad,h,nes_ad,olcu):
    """çıkan dosyayı yeniden açar ve sayar: açılmayan dosya teslim edilmez"""
    import cv2;temizle();bpy.ops.import_scene.fbx(filepath=f'{yol}/SM_{ad}.fbx');ob=[o for o in bpy.data.objects if o.type=='MESH'];g=[o for o in ob if not o.name.startswith('UCX')];hata=[]
    if sorted(o.name for o in g)!=sorted(nes_ad): hata.append('parça adları '+str([o.name for o in g]))
    uc=0;p=[];tas=0;top=np.zeros((1024,1024),np.uint8);alan=0.
    for o in g:
        me=o.data;me.calc_loop_triangles();uc+=len(me.loop_triangles);p+=[o.matrix_world@w.co for w in me.vertices];u=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2);tas+=int(((u<-1e-4)|(u>1.0001)).any());t=np.array([q.loops[:] for q in me.loop_triangles]);w=u[t];alan+=float(np.abs((w[:,1,0]-w[:,0,0])*(w[:,2,1]-w[:,0,1])-(w[:,1,1]-w[:,0,1])*(w[:,2,0]-w[:,0,0])).sum()/2)
        for q in w: cv2.fillConvexPoly(top,np.round(q*1023).astype(np.int32),1)
    p=np.array(p);b=(p.max(0)-p.min(0))
    if tas: hata.append('UV dışarı taşıyor')
    if np.abs(b-np.array(olcu)).max()>.01: hata.append(f'ölçü {b} != {olcu}')
    bin_=alan/ max(top.mean(),1e-6)
    if bin_>1.12: hata.append(f'UV üst üste {bin_:.2f}')
    for k,f in h.items():
        im=cv2.imread(f,-1)
        if im is None or im.shape[0]!=im.shape[1]: hata.append(k+' okunmuyor')
    return dict(ucgen=uc,parca=len(g),carpisma=len(ob)-len(g),olcu_m=[round(float(q),3) for q in b],uv_doluluk=round(alan,3),hata=hata)
def resim(yol,ad,h,cikis,gorus,px=(1500,1000),ornek=48):
    """teslim edilen FBX + teslim edilen haritalarla çekim (iç malzeme değil)"""
    temizle();sc=bpy.context.scene;bpy.ops.import_scene.fbx(filepath=f'{yol}/SM_{ad}.fbx')
    m=bpy.data.materials.new('x');m.use_nodes=True;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def tx(k,v): n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(h[k]);n.image.colorspace_settings.name='Non-Color' if v else 'sRGB';return n.outputs[0]
    t.links.new(tx('BaseColor',0),b.inputs['Base Color']);t.links.new(tx('Roughness',1),b.inputs['Roughness']);t.links.new(tx('Metallic',1),b.inputs['Metallic']);sp=t.nodes.new('ShaderNodeSeparateColor');t.links.new(tx('Normal',1),sp.inputs[0]);iv=t.nodes.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;t.links.new(sp.outputs[1],iv.inputs[1]);cm=t.nodes.new('ShaderNodeCombineColor');t.links.new(sp.outputs[0],cm.inputs[0]);t.links.new(iv.outputs[0],cm.inputs[1]);t.links.new(sp.outputs[2],cm.inputs[2]);nm=t.nodes.new('ShaderNodeNormalMap');t.links.new(cm.outputs[0],nm.inputs['Color']);t.links.new(nm.outputs[0],b.inputs['Normal'])
    P=[]
    for o in list(bpy.data.objects):
        if o.name.startswith('UCX'): bpy.data.objects.remove(o);continue
        if o.type=='MESH': o.data.materials.clear();o.data.materials.append(m);P+=[o.matrix_world@V(q) for q in o.bound_box]
    P=np.array(P);a,c=P.min(0),P.max(0);o=(a+c)/2;R=float(np.linalg.norm(c-a)/2)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.81,.82,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    bpy.ops.mesh.primitive_plane_add(size=R*60,location=(o[0],o[1],a[2]));z=bpy.context.object;q=bpy.data.materials.new('z');q.use_nodes=True;q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.72,.72,.71,1);q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;z.data.materials.append(q)
    for d,e,s in(((-.7,-1.,1.3),900,1.6),((1.2,-.5,.8),280,1.2),((.3,1.2,1.1),500,.8)):
        l=bpy.data.lights.new('l','AREA');l.size=R*s;l.energy=e*R*R*.42;k=bpy.data.objects.new('l',l);sc.collection.objects.link(k);k.location=V(o)+V(d)*R*2.4;k.rotation_euler=(V(o)-k.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=ornek;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.55;sc.render.resolution_x,sc.render.resolution_y=px;f=[]
    for i,(yon,dik,hed,uz,mm) in enumerate(gorus):
        cd=bpy.data.cameras.new('c');cd.lens=mm;cd.clip_start=.005;k=bpy.data.objects.new('c',cd);sc.collection.objects.link(k);T=V(o)+V(hed)*R if len(hed)==3 else V(hed[:3]);A,B=math.radians(yon),math.radians(dik);k.location=T+V((S(A)*C(B),-C(A)*C(B),S(B)))*R*uz;k.rotation_euler=(T-k.location).to_track_quat('-Z','Y').to_euler();sc.camera=k;sc.render.filepath=f'{cikis}_{i}.png';bpy.ops.render.render(write_still=True);f.append(sc.render.filepath)
    return f
def calis(ad,kur,yol,kart,gorus,px=4096):
    temizle();PAS.clear();nes,cx,mal=kur();birles(nes);P=np.array([o.matrix_world@w.co if 0 else o.location+w.co for o in nes for w in o.data.vertices]);olcu=[float(q) for q in P.max(0)-P.min(0)];paketle(nes);kg=kart.pop('agirlik_hesabi',None);h=pisir(nes,yol,ad,px)
    adl=[o.name for o in nes];hc={o.name:hacim(o) for o in nes};disari(nes,cx,yol,ad);d=dogrula(yol,ad,h,adl,olcu);kart.update(dogrulama=d,parcalar=adl,haritalar={k:f'{px}x{px}' for k in h},govde_hacmi_l={k:round(v*1000,3) for k,v in hc.items()});json.dump(kart,open(f'{yol}/{ad}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print(ad,d,flush=True)
    if '--resimsiz' not in sys.argv: os.makedirs('/tmp/ur',exist_ok=True);resim(yol,ad,h,'/tmp/ur/'+ad,gorus)
    return d
