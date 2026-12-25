# Hangar B'nin düzlüğü: büyük arazi ve çayır X 100-140, Y 10-60 dikdörtgeninde kesilir, yerine 1 m'lik ızgara konur -> Paket/Dis/SM_ED_ZeminGol.fbx (a9_dv_gol.py'den sonra), Paket/Hangar/isikli/SM_BH_Arazi.fbx.  python3 Tools/a9_bh_arazi.py
import bpy,bmesh,math,numpy as np,os
R='/home/claude/aether9/Kaynak_Varliklar/';s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index('def zem('):s_.index('def fbx(ad)')]);AX=(100,140,10,60)
def yaz(yol,ad,VV,FF,uv,mat,sm=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*float(c) for c in p) for p in VV],[],FF);me.materials.append(bpy.data.materials.new(mat));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([uv[i] for f in FF for i in f]).ravel());me.polygons.foreach_set('use_smooth',[sm]*len(FF));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=yol,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(f)-2 for f in FF))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'Paket/Dis/SM_ED_ZeminGol.fbx');o=bpy.context.selected_objects[0];bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);c,s=math.cos(math.radians(260)),math.sin(math.radians(260));D2=lambda x,y:(57+x*c+y*s,-(325+x*s-y*c))
KS=[D2(AX[0],AX[2]),D2(AX[1],AX[2]),D2(AX[1],AX[3]),D2(AX[0],AX[3])];mer=np.mean(KS,0);sg=1;ic=lambda p,e=1e-4:all(((KS[(i+1)%4][0]-KS[i][0])*(p[1]-KS[i][1])-(KS[(i+1)%4][1]-KS[i][1])*(p[0]-KS[i][0]))*sg>-e for i in range(4));sg=1 if ic(mer) else -1
def yakin(f): b=[v.co for v in f.verts];return min(p.x for p in b)<max(k[0] for k in KS) and max(p.x for p in b)>min(k[0] for k in KS) and min(p.y for p in b)<max(k[1] for k in KS) and max(p.y for p in b)>min(k[1] for k in KS)
n0=len(bm.faces)
for i in range(4):
    a,b=KS[i],KS[(i+1)%4];fs=[f for f in bm.faces if yakin(f)];g=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts};bmesh.ops.bisect_plane(bm,geom=list(g),dist=1e-5,plane_co=(a[0],a[1],0),plane_no=(b[1]-a[1],a[0]-b[0],0))
sil=[f for f in bm.faces if ic(f.calc_center_median())];al=sum(f.calc_area() for f in sil);print('kesilen',len(sil),round(al),'m2; beklenen 2000')
if al>100:
    bmesh.ops.delete(bm,geom=sil,context='FACES');bm.faces.ensure_lookup_table();bm.verts.index_update();yaz(R+'Paket/Dis/SM_ED_ZeminGol.fbx','SM_ED_ZeminGol',[tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],[(0,0)]*len(bm.verts),'ED_Zemin')
X=np.arange(AX[0],AX[1]+.5,1.);Y=np.arange(AX[2],AX[3]+.5,1.);n=len(X);CUKUR=lambda x,y:x in(110,111,112,113) and y in(11,12,13)      # asansör kuyusunun altında çimen olmaz
P=[(x,y,zem(x,y)-.06-(1.6 if CUKUR(x,y) else 0.)) for y in Y for x in X];F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(Y)-1) for i in range(n-1)]
os.makedirs(R+'Paket/Hangar/isikli',exist_ok=True);yaz(R+'Paket/Hangar/isikli/SM_BH_Arazi.fbx','SM_BH_Arazi',P,F,[(p[0]/10,p[1]/10) for p in P],'DV_Cayir')
