# RIHTIMIN KUŞLARI: kahverengi pelikan (boy 1,20 m, kanat açıklığı 2,05 m) ve kara başlı martı (Leucophaeus atricilla: 0,40 m, 1,02 m). Ölçüler türün bilinen aralığından. İki duruş: konuk (kanat kapalı) ve uçan (kanat açık; çırpışı malzeme yapar).
# +X ön, +Y sol, metre; konukta sıfır noktası ayak tabanı, uçanda omuz ortası. Köşe rengi: R kanatta omuzdan uca pay, G köşe karanlığı, B tüy sırası için serbest.   python3 Tools/blender/a9_kus.py [cik] [bak]
import bpy,sys,os,math,numpy as np
from mathutils import Vector as V
_d=os.path.dirname(os.path.abspath(__file__));K=_d+'/../../Kaynak_Varliklar/Florida/Kuslar/';os.makedirs(K,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
MB={}
def mal(n):
    if n not in MB: MB[n]=bpy.data.materials.new(n)
    return MB[n]
def egri(P,n):      # Catmull-Rom
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for t in np.linspace(0,len(P)-1-1e-9,n):
        i=int(t);u=t-i;a,b,c,d=Q[i:i+4];o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
class Kus:
    def __init__(s): s.P=[];s.F=[];s.M=[];s.R=[];s.mt=[]
    def ekle(s,P,F,m,R=None):
        b=len(s.P);s.P+=[tuple(p) for p in P];s.R+=list(R) if R is not None else [0.]*len(P)
        if m not in s.mt: s.mt.append(m)
        k=s.mt.index(m);s.F+=[tuple(b+i for i in f) for f in F];s.M+=[k]*len(F)
    def govde(s,L,n,m,seg=14,renk=None):      # L: (x,y,z,yarı en,yarı boy); renk(i oran, açı) -> malzeme
        C=egri(L,n);P=[];A=np.arange(seg)*2*math.pi/seg
        for i,c in enumerate(C):
            t=C[min(i+1,n-1),:3]-C[max(i-1,0),:3];t/=np.linalg.norm(t)+1e-9;y=np.array([0,1.,0]);u=np.cross(t,y);u/=np.linalg.norm(u)+1e-9
            if u[2]<0: u=-u
            P+=[c[:3]+y*max(c[3],1e-4)*math.sin(a)+u*max(c[4],1e-4)*math.cos(a) for a in A]
        F=[((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j),(i+.5)/n,A[j]+math.pi/seg) for i in range(n-1) for j in range(seg)]
        G={}
        for f,o,a in F: G.setdefault(renk(o,a) if renk else m,[]).append(f)
        b=len(s.P);s.P+=[tuple(p) for p in P];s.R+=[0.]*len(P)
        for q,H in G.items():
            if q not in s.mt: s.mt.append(q)
            s.F+=[tuple(b+i for i in f) for f in H];s.M+=[s.mt.index(q)]*len(H)
    def kanat(s,yan,H,n,ust,uc,kal=.018,renkler=None):      # H: omuzdan uca (y, ön x, arka x, z); tüy uçları arka kenarda dişli
        C=egri(H,n);P=[];R=[];m=9;yb,ys=C[0,0],C[-1,0]
        for i,(y,xo,xa,z) in enumerate(C):
            o=(y-yb)/(ys-yb);dis=(.012+.05*max(0,o-.45))*(1 if i%2 else -.4)*(0 if i==0 else 1)
            for yz in(1,-1):
                for k in range(m):
                    u=k/(m-1);x=xo+(xa-dis-xo)*u;kl=kal*(1-.75*o)*(2.6*math.sqrt(max(u,0))*(1-u)**1.1);kam=.07*(xo-xa)*math.sin(math.pi*min(u*1.15,1))*(1-.4*o);P.append((x,yan*y,z+kam+yz*kl));R.append(o)
        G={}
        for i in range(n-1):
            for yz in range(2):
                for k in range(m-1):
                    a=(i*2+yz)*m+k;b=((i+1)*2+yz)*m+k;f=(a,b,b+1,a+1) if (yz==0)==(yan>0) else (a,a+1,b+1,b);o=(i+.5)/n;G.setdefault(renkler(o,(k+.5)/(m-1),yz==0),[]).append(f)
        b0=len(s.P);s.P+=P;s.R+=R
        for q,Hh in G.items():
            if q not in s.mt: s.mt.append(q)
            s.F+=[tuple(b0+i for i in f) for f in Hh];s.M+=[s.mt.index(q)]*len(Hh)
    def nes(s,ad,ref=(0,0,0)):
        me=bpy.data.meshes.new(ad);me.from_pydata([tuple(np.array(p)-np.array(ref)) for p in s.P],[],s.F)
        for m in s.mt: me.materials.append(mal(m))
        for p,m in zip(me.polygons,s.M): p.material_index=m;p.use_smooth=True
        me.update();N=np.array([v.normal[:] for v in me.vertices]);at=me.color_attributes.new('Renk','BYTE_COLOR','CORNER');li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);Cc=np.ones((len(li),4),np.float32);Cc[:,0]=np.array(s.R)[li];Cc[:,1]=(.62+.38*np.clip(N[:,2]*.7+.55,0,1))[li];Cc[:,2]=0;at.data.foreach_set('color',Cc.ravel())
        o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);uv=me.uv_layers.new(name='UVMap');L=np.array([v.co[:] for v in me.vertices])[li];uv.data.foreach_set('uv',np.c_[L[:,0],L[:,1]].astype('f').ravel());return o
def ayak(k,x,y,z0,m,perde,r): 
    k.govde([(x-.02,y,z0,r*1.2,r*1.2),(x-.01,y,z0*.5,r,r),(x,y,.012,r,r)],5,m,7)
    P=[(x-.01,y,.014)]+[(x+perde*math.cos(a),y+perde*math.sin(a),.004) for a in(-.5,-.25,0,.25,.5)];k.ekle(P+[(p[0],p[1],0.) for p in P],[(0,i,i+1) for i in range(1,5)]+[(6,i+7,i+6) for i in range(1,5)]+[(i,i+6,i+7,i+1) for i in range(1,5)],m)
def goz(k,x,y,z,r,m):
    for s in(1,-1):
        P=[(x+r*math.cos(a)*math.cos(b),s*(y+r*.6*math.sin(b)),z+r*math.sin(a)*math.cos(b)) for b in(0,.6,1.2) for a in np.arange(8)*math.pi/4]+[(x,s*(y+r*.62),z)];F=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(2) for j in range(8)]+[(16+j,16+(j+1)%8,24) for j in range(8)];k.ekle(P,F if s<0 else [f[::-1] for f in F],m)
O={}
# ---------------- pelikan
def p_renk(o,a): return 'KS_PelikanKarin' if abs((a+math.pi)%(2*math.pi)-math.pi)>2.2 else 'KS_PelikanGovde'
def p_bas(o,a): return 'KS_PelikanBas' if o>.30 else 'KS_PelikanEnse'
k=Kus()      # konuk: dik gövde, boyun S, gaga göğse yaslanır
k.govde([(-.50,0,.20,.004,.010),(-.40,0,.24,.055,.022),(-.24,0,.31,.105,.095),(-.05,0,.38,.130,.135),(.10,0,.46,.110,.120),(.18,0,.55,.066,.075)],16,'KS_PelikanGovde',16,p_renk)
k.govde([(.14,0,.52,.062,.070),(.20,0,.60,.045,.050),(.185,0,.70,.036,.040),(.15,0,.80,.033,.037),(.165,0,.885,.040,.043),(.225,0,.915,.044,.044),(.285,0,.905,.030,.030)],18,'KS_PelikanEnse',12,p_bas)
k.govde([(.265,0,.908,.024,.024),(.33,0,.845,.021,.016),(.42,0,.74,.018,.011),(.50,0,.645,.017,.008),(.535,0,.60,.010,.007),(.532,0,.585,.003,.004)],12,'KS_PelikanGaga',8)
k.govde([(.250,0,.878,.020,.022),(.305,0,.80,.019,.040),(.385,0,.71,.015,.034),(.47,0,.635,.012,.014),(.515,0,.60,.006,.005)],10,'KS_PelikanKese',8)
for s in(1,-1): k.govde([(.12,s*.095,.47,.030,.075),(.0,s*.128,.40,.030,.110),(-.16,s*.112,.33,.026,.090),(-.34,s*.070,.265,.018,.050),(-.47,s*.028,.225,.008,.018)],14,'KS_PelikanKanat',10);ayak(k,.0,s*.065,.27,'KS_PelikanAyak',.085,.013)
goz(k,.235,.036,.925,.009,'KS_Goz');O['Pelikan_Konuk']=k.nes('Pelikan_Konuk')
k=Kus()      # uçan: boyun çekik, gaga önde
k.govde([(-.52,0,.00,.004,.006),(-.44,0,.005,.075,.012),(-.30,0,.0,.080,.055),(-.12,0,-.015,.115,.105),(.06,0,-.02,.120,.112),(.20,0,.0,.075,.080)],16,'KS_PelikanGovde',16,p_renk)
k.govde([(.14,0,-.01,.070,.075),(.23,0,.045,.052,.058),(.255,0,.115,.042,.048),(.30,0,.150,.044,.046),(.355,0,.145,.030,.030)],12,'KS_PelikanEnse',12,p_bas)
k.govde([(.335,0,.148,.024,.022),(.42,0,.130,.021,.014),(.53,0,.105,.018,.009),(.62,0,.085,.016,.007),(.665,0,.072,.009,.006),(.668,0,.060,.003,.004)],12,'KS_PelikanGaga',8)
k.govde([(.325,0,.118,.020,.020),(.39,0,.085,.018,.036),(.48,0,.075,.014,.026),(.60,0,.075,.008,.008)],9,'KS_PelikanKese',8)
def p_kn(o,u,ust): return 'KS_PelikanTelek' if (o>.52 and u>.28) or u>.62 else ('KS_PelikanKanat' if ust else 'KS_PelikanAlt')
for s in(1,-1): k.kanat(s,[(.06,.15,-.18,.055),(.30,.205,-.16,.085),(.52,.185,-.15,.085),(.74,.12,-.17,.065),(.92,.03,-.17,.045),(1.025,-.085,-.155,.035)],22,None,None,.020,p_kn)
goz(k,.310,.037,.160,.009,'KS_Goz');O['Pelikan_Ucan']=k.nes('Pelikan_Ucan')
# ---------------- martı
def m_renk(o,a): return 'KS_MartiBeyaz'
k=Kus()
k.govde([(-.215,0,.118,.003,.004),(-.17,0,.122,.022,.007),(-.10,0,.130,.036,.034),(-.01,0,.145,.046,.050),(.055,0,.170,.036,.042),(.085,0,.205,.024,.026)],14,'KS_MartiBeyaz',12)
k.govde([(.075,0,.190,.025,.029),(.092,0,.225,.024,.026),(.112,0,.243,.024,.024),(.138,0,.238,.013,.013)],10,'KS_MartiBas',12)
k.govde([(.132,0,.237,.008,.008),(.160,0,.231,.005,.0065),(.180,0,.220,.0015,.002)],6,'KS_MartiGaga',7)
for s in(1,-1): k.govde([(.050,s*.034,.172,.010,.026),(-.02,s*.047,.155,.011,.036),(-.11,s*.034,.138,.009,.026),(-.19,s*.014,.126,.005,.012)],10,'KS_MartiSirt',8);k.govde([(-.14,s*.026,.134,.006,.014),(-.22,s*.010,.122,.004,.008),(-.262,s*.004,.118,.001,.002)],5,'KS_MartiKara',7);ayak(k,.0,s*.020,.105,'KS_MartiGaga',.030,.0035)
goz(k,.116,.0205,.249,.0042,'KS_Goz');O['Marti_Konuk']=k.nes('Marti_Konuk')
k=Kus()
k.govde([(-.205,0,.0,.003,.003),(-.165,0,.002,.045,.005),(-.10,0,.0,.032,.026),(-.01,0,-.004,.042,.042),(.065,0,.0,.032,.034),(.10,0,.008,.022,.023)],14,'KS_MartiBeyaz',12)
k.govde([(.088,0,.004,.024,.026),(.118,0,.015,.025,.025),(.145,0,.012,.013,.013)],8,'KS_MartiBas',12);k.govde([(.140,0,.012,.008,.008),(.168,0,.007,.005,.006),(.187,0,-.002,.0015,.002)],6,'KS_MartiGaga',7)
def m_kn(o,u,ust): return 'KS_MartiKara' if o>.78 else ('KS_MartiSirt' if ust and u<.86 else 'KS_MartiBeyaz')
for s in(1,-1): k.kanat(s,[(.022,.066,-.060,.018),(.15,.092,-.045,.042),(.24,.080,-.048,.045),(.36,.030,-.062,.032),(.46,-.030,-.085,.018),(.512,-.090,-.105,.010)],20,None,None,.008,m_kn)
goz(k,.122,.0215,.021,.0042,'KS_Goz');O['Marti_Ucan']=k.nes('Marti_Ucan')
# ---------------- bağlama kazığı: mavnanın halatı buna bağlanır; üstünde kuşlar oturur (tepe z=0, boy 11 m, çap 0,36 m; iki halat izi)
k=Kus();r_=lambda a,z:.18*(1+.035*math.sin(3*a+z)+.02*math.sin(7*a+2*z))
Z=[0,-.02,-.06,-.30,-.34,-.40,-.46,-.50,-1.,-2.,-3.2,-5.,-11.];sg=18;P=[(0,0,0.)]+[((r_(a,z)-(.03 if i==0 else 0)-(.014 if z in(-.34,-.40,-.46) else 0))*math.cos(a),(r_(a,z)-(.03 if i==0 else 0)-(.014 if z in(-.34,-.40,-.46) else 0))*math.sin(a),z) for i,z in enumerate(Z) for a in np.arange(sg)*2*math.pi/sg]
k.ekle(P,[(0,1+j,1+(j+1)%sg) for j in range(sg)]+[(1+i*sg+j,1+(i+1)*sg+j,1+(i+1)*sg+(j+1)%sg,1+i*sg+(j+1)%sg) for i in range(len(Z)-1) for j in range(sg)],'KS_Kazik');O['Kazik']=k.nes('Kazik')
print({a:len(o.data.polygons)*2 for a,o in O.items()})
if 'cik' in sys.argv:
    import json
    from mathutils import Matrix as Mx
    for ad,o in O.items():
        for q in bpy.context.selected_objects: q.select_set(False)
        o.data.transform(Mx.Scale(100,4));o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.color_attributes.active_color=o.data.color_attributes['Renk'];bpy.ops.export_scene.fbx(filepath=K+'SM_KS2_%s.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,object_types={'MESH'});o.data.transform(Mx.Scale(.01,4))
if 'bak' in sys.argv:
    REN=dict(KS_PelikanGovde=(.14,.12,.105),KS_PelikanKarin=(.075,.06,.05),KS_PelikanEnse=(.10,.045,.025),KS_PelikanBas=(.62,.55,.36),KS_PelikanGaga=(.30,.27,.22),KS_PelikanKese=(.10,.085,.07),KS_PelikanKanat=(.20,.18,.16),KS_PelikanTelek=(.04,.036,.034),KS_PelikanAlt=(.16,.145,.13),KS_PelikanAyak=(.03,.03,.03),KS_Goz=(.01,.01,.01),KS_Kazik=(.12,.10,.08),KS_MartiBeyaz=(.75,.75,.73),KS_MartiBas=(.03,.028,.028),KS_MartiGaga=(.16,.02,.015),KS_MartiSirt=(.16,.17,.185),KS_MartiKara=(.02,.02,.02))
    for a,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(*REN[a],1);q.inputs['Roughness'].default_value=.6
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.72,1)
    O['Pelikan_Konuk'].location=(0,-.75,0);O['Pelikan_Ucan'].location=(-.2,.75,.75);O['Marti_Konuk'].location=(.55,-.25,0);O['Marti_Ucan'].location=(.7,.25,.85);O['Pelikan_Konuk'].rotation_euler[2]=-1.0;O['Marti_Konuk'].rotation_euler[2]=-1.2
    l=bpy.data.lights.new('l','SUN');l.energy=3;q=bpy.data.objects.new('l',l);q.rotation_euler=(.6,.3,.5);s.collection.objects.link(q);bpy.ops.mesh.primitive_plane_add(size=20);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.location=(3.0,-1.6,1.35);co.rotation_euler=(V((.1,.05,.5))-V(co.location)).to_track_quat('-Z','Y').to_euler();c.lens=42;s.render.engine='CYCLES';s.cycles.samples=12;s.render.resolution_x=1200;s.render.resolution_y=700;s.render.filepath='/tmp/kus.png';bpy.ops.render.render(write_still=True)
