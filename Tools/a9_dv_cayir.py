# Üssün çayırı: tünel ağzındaki çimenliğin devamı, bütün mahallelerin altında -> Paket/Dis/SM_DV_Cayir.fbx (tünel ekseni, metre; z -6 cm).  python3 Tools/a9_dv_cayir.py
import bpy
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';X=list(range(-40,241,10));Y=list(range(-110,231,10))
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index('def zem('):s_.index('def fbx(ad)')])
V=[(100*x,100*y,-6.+100*zem(x,y)) for y in Y for x in X];n=len(X);F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(Y)-1) for i in range(n-1) if not (40<=X[i]<130 and -140<=Y[j]<-70) and not (100<=X[i]<140 and 10<=Y[j]<60)]   # göl çukuru: Tools/a9_dv_gol.py
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_DV_Cayir');me.from_pydata(V,[],F);me.materials.append(bpy.data.materials.new('DV_Cayir'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',[c for f in F for i in f for c in(V[i][0]/1000,V[i][1]/1000)])
o=bpy.data.objects.new('SM_DV_Cayir',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_Cayir.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('üçgen',2*len(F))
