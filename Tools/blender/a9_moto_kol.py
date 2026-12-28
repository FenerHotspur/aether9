"""Sürücünün ceket kolları: SM_FL_UstKol (omuz -> dirsek, 31 cm) ve SM_FL_OnKol (dirsek -> bilek, 27 cm). Başlangıç noktası +X'in dibinde, X boyunca ölçeklenir. Köşe rengi: G kıvrım karanlığı.   python3 Tools/blender/a9_moto_kol.py"""
import bpy,numpy as np,os
O=os.path.dirname(os.path.abspath(__file__))+'/../../Kaynak_Varliklar/Florida/Motosiklet/'
def kol(L,r0,r1,tohum,manset,seg=40,hal=84,kub=10):
    g=np.random.default_rng(tohum);a=np.linspace(0,2*np.pi,seg,endpoint=False);t=np.linspace(0,1,hal);T,A=np.meshgrid(t,a,indexing='ij');R0=r0+(r1-r0)*T**.85+.35*np.sin(np.pi*T);k=np.zeros_like(T)
    for i in range(15):
        c=g.beta(.75,.75) if not manset else g.beta(.7,1.1)*.86;w=g.uniform(.014,.032);f=g.uniform(-.10,.10);fa=g.uniform(0,2*np.pi);k+=g.uniform(.14,.38)*np.exp(-((T-c-f*np.sin(A+fa))/w)**2)*(.55+.45*np.cos(A-fa))
    k+=.10*np.sin(3*A+T*7+tohum)*np.sin(np.pi*T);R=R0+k;G=np.clip(.45+k/.42,.25,1.)
    if manset: m=T>.90;R=np.where(m,r1+.30-.10*np.cos((T-.95)/.05*np.pi),R);G=np.where(abs(T-.90)<.012,.3,np.where(m,.9,G))
    V=[np.stack([T*L,R*np.cos(A),R*np.sin(A)*.94],-1).reshape(-1,3)];C=[G.ravel()];halka=hal
    # dip: yarım küre (dirsek ve omuz yuvarlak kapanır, bükülünce boşluk açılmaz); uç: içe kıvrılan ağız
    for i in range(1,kub): q=i/kub*np.pi/2;v=np.stack([np.full(seg,-r0*np.sin(q)),R[0]*np.cos(q)*np.cos(a),R[0]*np.cos(q)*np.sin(a)*.94],-1);V.insert(0,v);C.insert(0,G[0]);halka+=1
    for dx,s in((0.,.88),(-2.6,.86)): v=V[-1][-seg:].copy() if s==.88 else ag.copy();ag=V[-1][-seg:].copy() if s==.88 else ag;v=ag*[1,s,s]+[dx,0,0];V.append(v);C.append(np.full(seg,.2));halka+=1
    V=np.concatenate(V);C=np.concatenate(C);F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(halka-1) for j in range(seg)]+[tuple(range(seg-1,-1,-1))];return V,F,C
for ad,p in(('SM_FL_UstKol',(31.,6.7,5.6,3,False)),('SM_FL_OnKol',(27.,5.6,4.3,5,True))):
    bpy.ops.wm.read_factory_settings(use_empty=True);V,F,C=kol(*p);V=V*[1,-1,1];F=[f[::-1] for f in F]
    me=bpy.data.meshes.new(ad);me.from_pydata(V.tolist(),[],F);me.update();ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER');uv=me.uv_layers.new(name='UV')
    for l in me.loops: v=V[l.vertex_index];ca.data[l.index].color=(0,float(C[l.vertex_index]),float(v[2]>0),1);uv.data[l.index].uv=(v[0]*.04,float(np.arctan2(v[2],v[1]))/6.2832)
    for q in me.polygons: q.use_smooth=True
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);me.materials.append(bpy.data.materials.new('Ceket'));o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=O+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP',colors_type='LINEAR',use_tspace=False);print(ad,len(F),V.min(0).round(1),V.max(0).round(1))
