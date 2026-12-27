# ARAÇ ÇIKIŞI, ortak (Motor Pool 08'deki yöntemin fonksiyonu): menteşeli parçalar + köşe rengine pişmiş ışık (R dış köşe, G köşe karanlığı, B üstü açık) -> SM_<ön ek>_<parça>.fbx ve <json>
# G: {parça: ([nesne adları], menteşe (m), üstü)}; TEK: [(parça adı, x, y, z, ters)] yalnız gölge için konan tekerler.
import bpy,math,time,json,numpy as np
from mathutils import Vector as V,Matrix as Mx
from mathutils.bvhtree import BVHTree
def cikar(PAR,G,TEK,onek,CK,ad_json,ek,saydam=(),isin=20):
    t0=time.time();W=[];F=[];cam=lambda o:all(m.name in saydam for m in o.data.materials);tek={t[0] for t in TEK}
    for k,o in PAR.items():
        if cam(o) or k in tek: continue
        me=o.data;b0=len(W);W+=[v.co[:] for v in me.vertices];F+=[tuple(b0+i for i in p.vertices) for p in me.polygons]
    for ad,x,y,z,ters in TEK:
        me=PAR[ad].data;b0=len(W);s=-1 if ters else 1;W+=[(v.co.x*s+x,v.co.y*s+y,v.co.z+z) for v in me.vertices];F+=[tuple(b0+i for i in p.vertices) for p in me.polygons]
    b0=len(W);W+=[(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)];F.append((b0,b0+1,b0+2,b0+3));bv=BVHTree.FromPolygons(W,F);YN=[(math.sqrt((i+.5)/isin)*math.cos(i*2.39996),math.sqrt((i+.5)/isin)*math.sin(i*2.39996),math.sqrt(1-(i+.5)/isin)) for i in range(isin)]
    for ad,o in PAR.items():
        me=o.data;n=len(me.vertices);NV=[V((0,0,0)) for _ in range(n)];H={}
        for p in me.polygons:
            for i in p.vertices: NV[i]+=p.normal*max(p.area,1e-9);H.setdefault(tuple(round(c*2500) for c in me.vertices[i].co),[]).append((p.normal,p.center))
        R_=np.ones((n,3),np.float32)
        for i,v in enumerate(me.vertices):
            L=H.get(tuple(round(c*2500) for c in v.co),());m_=min((a[0].dot(b[0]) for a in L for b in L),default=1.);R_[i,0]=min(1,max(0,(.92-m_)*1.6)) if sum((c-v.co).dot(q) for q,c in L)<=0 else 0
            if ad in tek: continue
            N=NV[i].normalized() if NV[i].length>0 else V((0,0,1));t=N.orthogonal().normalized();u=N.cross(t);O=v.co+N*.004;vur=0.
            for a,b,c in YN:
                h=bv.ray_cast(O,(t*a+u*b+N*c),.9)
                if h[0] is not None: vur+=1-(h[3]/.9)**.6
            R_[i,1]=1-vur/isin;R_[i,2]=1. if bv.ray_cast(v.co+V((0,0,.012))+N*.004,V((.05,.02,1)),3.)[0] is None else 0.
        at=me.color_attributes.new('Renk','BYTE_COLOR','CORNER');li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);C_=np.ones((len(li),4),np.float32);C_[:,:3]=R_[li];at.data.foreach_set('color',C_.ravel());me.color_attributes.active_color=at
    print('pişti',round(time.time()-t0,1),'sn',flush=True);J={}
    for ad,(L,pv,ust) in G.items():
        for o in bpy.context.selected_objects: o.select_set(False)
        Q=[]
        for k in L: q=PAR[k].copy();q.data=PAR[k].data.copy();q.data.transform(Mx.Translation(-V(pv)));q.data.transform(Mx.Scale(100,4));bpy.context.collection.objects.link(q);Q.append(q)
        for q in Q: q.select_set(True)
        bpy.context.view_layer.objects.active=Q[0]
        if len(Q)>1: bpy.ops.object.join()
        o=Q[0];o.name=o.data.name='SM_%s_%s'%(onek,ad);bpy.ops.export_scene.fbx(filepath=CK+'SM_%s_%s.fbx'%(onek,ad),use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP',colors_type='LINEAR',use_tspace=False)
        J[ad]=dict(pv=[round(float(c)*100*(-1 if i==1 else 1),3) for i,c in enumerate(pv)],ust=ust,ucgen=sum(len(p.vertices)-2 for p in o.data.polygons),mal=[m.name for m in o.data.materials]);bpy.data.objects.remove(o)
    J['_']=dict(ek,mal=sorted({m for v in J.values() for m in v['mal']}));json.dump(J,open(CK+ad_json,'w'),indent=0);print('ÇIKTI',len(J)-1,'parça',sum(v.get('ucgen',0) for v in J.values()),'üçgen',round(time.time()-t0,1),'sn')
