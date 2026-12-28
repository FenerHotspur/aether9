"""MEŞE YOLU, 2. adım: yolun kendisi. 10,5 m geniş asfalt, ortası kesik, kenarları düz beyaz çizgi (4,6 m çizgi, 7,6 m boşluk). 200 m'lik parçalar. Önce a9_my_hazir.py. python3 Tools/a9_my_yol.py
UV0.x yolun ortasından enine metre, UV1.x yarı genişlik: M_FL_Asfalt ve M_FL_Cizgi böyle okur."""
import bpy,numpy as np,os,glob,json
P=os.path.dirname(os.path.abspath(__file__))+'/../';O=P+'Kaynak_Varliklar/Florida/MeseYolu/yol/';os.makedirs(O,exist_ok=True);[os.remove(f) for f in glob.glob(O+'*.fbx')]
q=np.load('/tmp/my.npz');A,NR,zy,L=q['A'],q['NR'],q['zy'],float(q['L']);HW=5.25;n=len(A);yer={}
M=[bpy.data.materials.new(x) for x in('Asfalt','Toprak','Cizgi')];UU=np.array([-HW-.35,-HW+.2,-3.4,-1.7,0,1.7,3.4,HW-.2,HW+.35]);egim=.0165
def serit(k,us,dz):
    c=A[k][:,None]+NR[k][:,None]*us[None,:,None];z=zy[k][:,None]-egim*np.abs(us)[None]+dz;V=np.dstack([c,z]).reshape(-1,3);m,w=len(k),len(us);i=np.arange(m-1)[:,None]*w+np.arange(w-1)[None];i=i.ravel();F=np.c_[i,i+1,i+w+1,i+w];UV=np.c_[np.tile(us,m),np.repeat(k.astype(float),w),np.full(m*w,HW),np.zeros(m*w)];return V,F,UV
for a in range(0,n-1,200):
    b=min(a+200,n-1);K=np.unique(np.r_[np.arange(a,b,2),b]);par=[(0,*serit(K,UU,0.))]
    for y in(-1,1): par.append((2,*serit(K,np.array([y*(HW-.32)-.05,y*(HW-.32)+.05]),.012)))
    s=0.
    while s<n-6:
        if a<=s<b: par.append((2,*(lambda k:(lambda V,F,U:(V,F,U))(*serit(k,np.array([-.055,.055]),.012)))(np.arange(int(s),min(int(s)+6,n)))))
        s+=12.2
    V=[];F=[];Y=[];U=[];t=0
    for yu,v,f,u in par: V.append(v);F.append(f+t);Y+=[yu]*len(f);U.append(u);t+=len(v)
    V,F,U=map(np.concatenate,(V,F,U));o3=np.array([*A[(a+b)//2],zy[(a+b)//2]]);W=(V-o3)*[1,-1,1];nz=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]])[:,2];F=np.where((nz<0)[:,None],F[:,::-1],F);ad='SM_MY_Yol_%02d'%(a//200)
    me=bpy.data.meshes.new(ad);me.from_pydata((W*100).tolist(),[],F.tolist())
    for n_,k_ in(('UVMap',0),('UV1',2)): me.uv_layers.new(name=n_).data.foreach_set('uv',U[F.ravel()][:,k_:k_+2].astype('f4').ravel())
    for x in M: me.materials.append(x)
    me.polygons.foreach_set('material_index',Y);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();ob=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(ob)
    for x in bpy.context.selected_objects: x.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.export_scene.fbx(filepath=O+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');yer[ad]=[round(float(v),3) for v in o3]
json.dump(yer,open(O+'yer.json','w'));print(len(yer),'parça',sum(len(m.polygons) for m in bpy.data.meshes),'yüz')
