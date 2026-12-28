# 3 x 3 km halkasının yolları -> FBX (5_yol_fbx.py ile aynı makine)
# Yol parçaları -> 250 m'lik hücreler hâlinde FBX (SM_FL_Yol_xx_yy, yuvalar: Asfalt, Toprak, Cizgi) + yol_yer.json (hücre merkezi, metre, Unreal eksenleri)
import bpy,numpy as np,json,os,glob
C='/home/claude/aether9/Kaynak_Varliklar/Florida/';O=C+'Yol3/';os.makedirs(O,exist_ok=True);[os.remove(f) for f in glob.glob(O+'*.fbx')]
GEN={a:dict(ana=7.3,cadde=6.7,sokak=5.5,toprak=3.6)[k]/2 for a,k,_ in json.load(open(C+'yollar_3km.json'))['yollar']};q=np.load('/tmp/g3/yol_parca.npz',allow_pickle=True);H=250.;K={}
for a_,yu,V,F,UV in zip(q['ad'],q['yuva'],q['V'],q['F'],q['UV']):
    yar=99. if a_.startswith('kose') else GEN[a_.rsplit('_cizgi' if '_cizgi' in a_ else '_',1)[0]];UV=np.c_[UV.astype(float),np.full(len(UV),yar),np.zeros(len(UV))]
    if int(yu)==2:      # boya çizgisi: ikinci UV, dışa bakan yandır (Unreal eksenleri). Malzeme uzakta çizgiyi bir pikselden inceltmez; yoksa yürüdükçe belirir (sahip, 28 Aralık 22:10)
        yo=np.repeat(V[1::2,:2].astype(float)-V[::2,:2],2,0);yo/=np.linalg.norm(yo,axis=1)[:,None];yo[::2]*=-1;UV[:,2]=yo[:,0];UV[:,3]=1-yo[:,1]
    V=V.astype(float).copy();V[:,0]-=1150;V[:,1]-=1700;V[:,2]-=.29;F=F.astype(int);m=V[F].mean(1);h=np.floor(np.c_[(m[:,0]+1150)/H,(m[:,1]+1700)/H]).astype(int)
    for c in {tuple(x) for x in h}:
        f=F[(h==c).all(1)];i,inv=np.unique(f,return_inverse=True);K.setdefault(c,[]).append((int(yu),V[i],inv.reshape(-1,3),UV[i].astype(float)))
M=[bpy.data.materials.new(n) for n in('Asfalt','Toprak','Cizgi')];yer={}
for c in sorted(K):
    ox,oy=c[0]*H-1150+H/2,c[1]*H-1700+H/2;V=[];F=[];Y=[];U=[];n=0
    for yu,v,f,u in K[c]: V.append(v);F.append(f+n);Y+=[yu]*len(f);U.append(u);n+=len(v)
    V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U);oz=float(np.median(V[:,2]));W=np.c_[V[:,0]-ox,-(V[:,1]-oy),V[:,2]-oz];nz=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]])[:,2];F=np.where((nz<0)[:,None],F[:,[0,2,1]],F);ad='SM_FL3_Yol_%d_%d'%c
    me=bpy.data.meshes.new(ad);me.from_pydata((W*100).tolist(),[],F.tolist());
    for n_,k_ in(('UVMap',0),('UV1',2)): me.uv_layers.new(name=n_).data.foreach_set('uv',U[F.ravel()][:,k_:k_+2].astype('f4').ravel())
    for x in M: me.materials.append(x)
    me.polygons.foreach_set('material_index',Y);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();ob=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(ob)
    for x in bpy.context.selected_objects: x.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.export_scene.fbx(filepath=O+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');yer[ad]=[ox,oy,round(oz,3),len(F)]
json.dump(yer,open(C+'yol3_yer.json','w'));print(len(yer),'hücre',sum(v[3] for v in yer.values()),'üçgen')
