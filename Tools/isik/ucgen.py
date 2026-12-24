import bpy,numpy as np,sys,glob,os
K='/home/claude/aether9/Kaynak_Varliklar/Blender/Aether9_Kokpit/UE/';T=[];M=[];ad=[]
for n in "K01_Yapi_Kabuk K02_Pencereler K03_On_Paneller K04_DSKY_Demo K05_FDAI_Gostergeler K06_CRT K07_Sol_Duvar_CDR K08_Sag_Duvar_LMP K09_Tavan K10_Ayakta_Duzen K11_Orta_Bolum K12_Kablolama".split():
    f=K+'SM_A9_K_%s.fbx'%n
    if not os.path.exists(f): print('YOK',n);continue
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f)
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        m=o.data;m.calc_loop_triangles();v=np.array([o.matrix_world@x.co for x in m.vertices])*100;v[:,1]*=-1
        t=np.array([x.vertices for x in m.loop_triangles]);mi=np.array([x.material_index for x in m.loop_triangles])
        sl=[s.material.name.split('.')[0] if s.material else '-' for s in o.material_slots] or ['-']
        for s in sl:
            if s not in ad: ad.append(s)
        T.append(v[t].astype(np.float32));M.append(np.array([ad.index(sl[i]) for i in mi]));print(n,len(t),v.min(0).round(),v.max(0).round(),sl)
T=np.concatenate(T);M=np.concatenate(M);np.savez('/tmp/kok.npz',T=T,M=M,ad=np.array(ad));print(T.shape,ad)
