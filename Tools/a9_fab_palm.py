# Fab palmiyeleri (sahibin kütüphanesi; dosyalar GitHub'a gitmez): Date palm (Barsh), Chinese Fan Palm ve Alexandra Palm (Quixel) -> Kaynak_Varliklar/Fab/SM_FB_*.fbx + T_FB_*.png (renk + kesme, 1024).   python3 -I Tools/a9_fab_palm.py
import bpy,cv2,numpy as np,glob,os
from mathutils import Matrix,Vector
S='/mnt/user-data/uploads/D:--Oyunlarim/Fab_FBX/FabLibrary/';O='/home/claude/aether9/Kaynak_Varliklar/Fab/';bul=lambda p:sorted(glob.glob(S+'**/'+p,recursive=True))[0]
for ad,r,k in(('Hurma','MergedBake_Bake1_PBR_Diffuse.jpeg','MergedBake_Bake1_PBR_Alpha.png'),('Yelpaze','Chinese_Fan*2K_BaseColor.jpg','Chinese_Fan*2K_Opacity.jpg'),('Aleks','Alexandra*2K_BaseColor.jpg','Alexandra*2K_Opacity.jpg')):
    a=cv2.imread(bul(r));m=cv2.imread(bul(k),0);m=cv2.resize(m,(a.shape[1],a.shape[0]));u=np.percentile(m,99.7);m=np.clip(m.astype('f')*255/max(u,1),0,255).astype('uint8');f=a.astype('f');w=(m>140).astype('f');b=cv2.GaussianBlur(f*w[...,None],(0,0),12);g=cv2.GaussianBlur(w,(0,0),12)[...,None];d=np.where(g>.004,b/np.maximum(g,1e-3),f[m>140].mean(0));f=np.where(w[...,None]>0,f,d)      # kesik kenarı açık hale vermesin
    N=2048 if ad=='Hurma' else 1024;cv2.imwrite(O+'T_FB_%s.png'%ad,np.dstack([cv2.resize(f,(N,N),interpolation=cv2.INTER_AREA),cv2.resize(m.astype('f'),(N,N),interpolation=cv2.INTER_AREA)]).clip(0,255).astype('uint8'));print(ad,a.shape,m.mean())
def yaz(o,ad,mal):
    [x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;o.data.transform(o.matrix_world);o.parent=None;o.matrix_world=Matrix.Identity(4);V=np.array([v.co[:] for v in o.data.vertices]);z=V[:,2].min();t=V[V[:,2]<z+.35][:,:2].mean(0);o.data.transform(Matrix.Scale(100,4)@Matrix.Translation(Vector((-t[0],-t[1],-z-.04))))
    m=bpy.data.materials.new(mal);o.data.materials.clear();o.data.materials.append(m);o.data.uv_layers[0].name='UV0';o.name=ad
    bpy.ops.export_scene.fbx(filepath=O+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,len(o.data.polygons),(V.max(0)-V.min(0)).round(2))
def ac(p): bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=bul(p));return [o for o in bpy.data.objects if o.type=='MESH']
for i in(1,2,3): yaz([o for o in ac('DatePalm_Vegetation.fbx') if o.name=='SM_DatePalm_%d'%i][0],'SM_FB_Hurma%d'%i,'FB_Hurma')
yaz(ac('*Fan_Palm*VarA_LOD1.fbx')[0],'SM_FB_Yelpaze1','FB_Yelpaze');yaz(ac('*Fan_Palm*VarB_LOD1.fbx')[0],'SM_FB_Yelpaze2','FB_Yelpaze');yaz(ac('Alexandra*VarA_LOD1.fbx')[0],'SM_FB_Aleks1','FB_Aleks')
