# Fırlatma kulesi ve erişim kolu: (1) kolun girişinden geçen küçük çapraz demirler kaldırılır, (2) NASA modelinde düz levha olan korkuluklar gerçek boru korkuluğa çevrilir.
#   python3 Tools/a9_kule_kapi.py       SM_ED_Kule.fbx -> Yuruyus/SM_KS_Kule.fbx (kule asıl dosyada kalır); SM_KS_KolDis.fbx yerinde (a9_ks_mesh.py'den sonra, bir kez)
# Neden: oyuncu asansörden çıkınca demirler yolu görünürde kesiyor, levhalar köprüyü duvar gibi gösteriyordu (sahibin resmi, 25 Aralık 2026).
import bpy,bmesh,math,os,sys,numpy as np
from mathutils import Vector
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Kaynak_Varliklar','EarthSide');U=np.array((-.96623,.25769));N=np.array((-.25769,-.96623));P0=np.array((15.,-8.5));UST=124.53
def isle(gir,cik,at):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=gir);o=[q for q in bpy.context.selected_objects if q.type=='MESH'][0]
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);bm.verts.ensure_lookup_table();uv=bm.loops.layers.uv.active;par=list(range(len(bm.verts)));key={}
    def f(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    for v in bm.verts:
        k=tuple(round(c,3) for c in v.co)
        if k in key: par[f(v.index)]=f(key[k])
        else: key[k]=v.index
    for e in bm.edges: par[f(e.verts[0].index)]=f(e.verts[1].index)
    ad=[m.name.split('.')[0] for m in o.data.materials];kk=ad.index('ED_KuleKorkuluk');A=Vector(at)
    def ici(p):
        z=p[2]-UST
        if not .04<z<2.12: return False
        d=np.array((p[0],p[1]))-P0;s,a=d@U,d@N;return (-.55<s<9.6 and abs(a)<.72) or (12.55<p[0]<14.45 and -12.2<p[1]<-8.6)
    C={}
    for q in bm.faces: C.setdefault(f(q.verts[0].index),[]).append(q)
    sil=set();n1=0
    if 'Kule' in cik:
        for F in C.values():
            Q=np.array([(w.co+A)[:] for q in F for w in q.verts]);en=Q.max(0)-Q.min(0)
            if len(F)>60 or max(en)>6 or Q[:,2].min()<UST-.2: continue                       # yalnız kısa çaprazlar; taşıyıcılara dokunulmaz
            if any(ici(np.array(q.verts[i].co+A)*(1-t)+np.array(q.verts[(i+1)%len(q.verts)].co+A)*t) for q in F for i in range(len(q.verts)) for t in np.linspace(0,1,12)): sil|=set(F);n1+=1
    if 'KolDis' in cik:                                                                        # köprünün düz zemini gerçek ızgarayı örtüyordu: kaldırılır, ızgaradan aşağısı görünür
        for q in bm.faces:
            c=q.calc_center_median()+A;e=np.array((c.x,c.y))-P0;s,a=e@U,e@N
            if abs(q.normal.z)>.9 and -1.2<s<9.5 and abs(a)<1.1 and UST-.45<c.z<UST+.1: sil.add(q);n1+=1
    # levha korkuluklar: aynı düzlemdeki komşu yüzler birlikte
    LV=[q for q in bm.faces if q.material_index==kk and q not in sil and abs(q.normal.z)<.05];gr={}
    for q in LV: gr.setdefault((f(q.verts[0].index),round(abs(q.normal.x),2),round(q.normal.x*q.normal.y,2),round(abs(q.normal.dot(q.verts[0].co)),1)),[]).append(q)
    yeni=[];n2=0;al=0.
    for g in gr.values():
        P=[v.co.copy() for q in g for v in q.verts];z0,z1=min(p.z for p in P),max(p.z for p in P);h=z1-z0;n=g[0].normal;t=Vector((-n.y,n.x,0)).normalized();s=[p.dot(t) for p in P];L=max(s)-min(s)
        if not(.35<h<2.6 and L>.4): continue
        o0=P[0]-t*P[0].dot(t);o0.z=0;a,b=min(s),max(s);n2+=1;al+=L*h;sil|=set(g)
        for k in((z1-.03,z0+h*.5) if h<1.6 else (z0+1.07,z0+.55)): yeni.append((o0+t*a+Vector((0,0,k)),o0+t*b+Vector((0,0,k)),.022))
        m=max(1,round(L/1.6));[yeni.append((o0+t*(a+(b-a)*i/m)+Vector((0,0,z0)),o0+t*(a+(b-a)*i/m)+Vector((0,0,min(z1,z0+1.09))),.026)) for i in range(m+1)]
    bmesh.ops.delete(bm,geom=list(sil),context='FACES');SK=5;gor=set()
    for a,b,r in yeni:
        k=tuple(round(c,1) for c in (*((a+b)/2),(b-a).length))
        if k in gor: continue                                                                 # levhanın ön ve arka yüzü aynı boruyu verir
        gor.add(k);d=(b-a).normalized();x=d.orthogonal().normalized();y=d.cross(x);Vv=[[bm.verts.new(p+x*(r*math.cos(2*math.pi*i/SK))+y*(r*math.sin(2*math.pi*i/SK))) for i in range(SK)] for p in(a,b)]
        for i in range(SK):
            j=(i+1)%SK;q=bm.faces.new((Vv[0][i],Vv[0][j],Vv[1][j],Vv[1][i]));q.material_index=kk;q.smooth=True;L=(b-a).length
            for l,c in zip(q.loops,((i/SK*.2,0),((i+1)/SK*.2,0),((i+1)/SK*.2,L),(i/SK*.2,L))): l[uv].uv=c
    me=bpy.data.meshes.new(os.path.basename(cik)[:-4]);[me.materials.append(m) for m in o.data.materials];bm.to_mesh(me);o2=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o2);bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT');o2.select_set(True);bpy.context.view_layer.objects.active=o2;bpy.ops.export_scene.fbx(filepath=cik,use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
    print(os.path.basename(cik),'kaldırılan demir',n1,'levha',n2,'%.0f m2'%al,'boru',len(gor),'yüz',len(me.polygons))
isle(K+'/Modeller/SM_ED_Kule.fbx',K+'/Yuruyus/SM_KS_Kule.fbx',(0,0,12))
kd=K+'/Yuruyus/SM_KS_KolDis.fbx';isle(kd,kd,(13.72,-6.72,123.8))
