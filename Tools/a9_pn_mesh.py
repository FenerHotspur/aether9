# Seyir penceresi: sahibin A9-CAS-REF resmi gerçek derinlikli çerçeveye izdüşürülür. Önce Tools/pencere/hazir.py (dokular). python3 Tools/a9_pn_mesh.py
import os,sys,subprocess
K=os.getcwd()+'/';D=K+'Kaynak_Varliklar/Paket/Pencere/';os.makedirs(D,exist_ok=True)
s=open(K+'Tools/pencere/bak.py',encoding='utf-8').read();exec(s[:s.index('# dışarısı')].replace('/tmp/pen/','/tmp/pen/'))
# resmin dışına taşan yer: aynalanmış doku ile sürer (baş döndürülünce boşluk görünmesin)
V=[];U=[];F=[]
E_=1.0
X=[-E_*W,0,W,W+E_*W];Y=[-E_*H,0,H,H+E_*H]
for j in range(4):
    for i in range(4): q=(X[i],Y[j]);V.append(ray(q,Z0));U.append(uv(q))
F=[(j*4+i,j*4+i+1,(j+1)*4+i+1,(j+1)*4+i) for j in range(3) for i in range(3) if (i,j)!=(1,1)];nesne('taban',V,F,U,mc)
gr={'SM_PN_Cerceve':('pervaz','yanpervaz','taban'),'SM_PN_Tutamak':('boru','blok'),'SM_PN_Cam':('cam',)}
for ad,on in gr.items():
    L=[o for o in bpy.data.objects if o.type=='MESH' and o.name.split('.')[0] in on];bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        for v in o.data.vertices: x,y,z=v.co;v.co=(-z,-x,y)
        for sl in range(len(o.data.materials)): o.data.materials[sl]=bpy.data.materials.get('PN_'+ad[6:]) or bpy.data.materials.new('PN_'+ad[6:])
        o.data.uv_layers[0].name='UV0';o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.object;o.name=ad
    bpy.ops.export_scene.fbx(filepath=D+ad+'.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);print(ad,len(o.data.polygons),[round(v,1) for v in o.dimensions]);bpy.data.objects.remove(o)
for a,b,wh in(('cerceve','T_PN_Cerceve',(2048,1024)),('tam','T_PN_Tam',(2048,1024)),('ek','T_PN_Cam',(1024,512))):
    q=cv2.imread('/tmp/pen/%s.png'%a,cv2.IMREAD_UNCHANGED);q=q if a=='cerceve' else q[...,:3];cv2.imwrite(D+b+'.png',cv2.resize(q,wh,interpolation=cv2.INTER_AREA))
