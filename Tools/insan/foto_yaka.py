import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/A9_64.blend')
for o in bpy.data.objects: print(o.type,o.name,len(o.data.vertices) if o.type=='MESH' else '',[m.type for m in o.modifiers],o.matrix_world.to_scale())
o=bpy.data.objects['SK_A9_64'];m=o.data;n=len(m.vertices);P=np.zeros(n*3);m.vertices.foreach_get('co',P);P=P.reshape(-1,3);print(P.min(0),P.max(0))
m.calc_loop_triangles();T=np.array([t.vertices[:] for t in m.loop_triangles]);mi=np.array([t.material_index for t in m.loop_triangles]);print([s.name for s in o.material_slots],m.shape_keys and len(m.shape_keys.key_blocks))
import scipy.sparse as sp,scipy.sparse.csgraph as cg
tu=[s.name for s in o.material_slots].index([s.name for s in o.material_slots if 'Tulum' in s.name][0]);K=np.round(P*200).astype(int);_,ku=np.unique(K,axis=0,return_inverse=True);ku=ku.ravel();Tt=ku[T[mi==tu]];N=ku.max()+1
g=sp.coo_matrix((np.ones(len(Tt)*2),(np.r_[Tt[:,0],Tt[:,1]],np.r_[Tt[:,1],Tt[:,2]])),shape=(N,N));c,l=cg.connected_components(g,directed=False);b=np.bincount(l[np.unique(Tt)],minlength=c)
for i in np.argsort(-b)[:12]:
    s=l[ku]==i;print(i,b[i],P[s].min(0).round(1),P[s].max(0).round(1))
L=l;big=np.argsort(-b);cid=big[1];S=np.where(L==cid)[0];rep=np.zeros((N,3));rep[ku]=P;Q=rep[S];ix={a:i for i,a in enumerate(S)};Tc=np.array([[ix[a] for a in t] for t in Tt if L[t[0]]==cid]);print('ucgen',len(Tc))
from collections import Counter
E=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in Tc for i in range(3));B=[e for e,c in E.items() if c==1];print('sinir',len(B),'kenar',len(E))
np.savez('/tmp/ek2/yk.npz',Q=Q,Tc=Tc,B=np.array(B),S=S)
from scipy.spatial import cKDTree
import open3d as o3d,shutil,os
M_=Q[:,:2]*0;bs=sorted({v for e in B for v in e});adj={}
for a_,b_ in E: adj.setdefault(a_,set()).add(b_);adj.setdefault(b_,set()).add(a_)
cx=np.array([0.,-1.]);r=np.linalg.norm(Q[:,:2]-cx,axis=1);ic=[v for v in bs if r[v]<9.6 or (Q[v,1]>5.5 and Q[v,1]<7.15 and abs(Q[v,0])<8 and Q[v,2]>162)]
ic=[v for v in ic if not(Q[v,2]<149)]
d=np.full(len(Q),99);d[ic]=0;fr=ic
while fr:
    ye=[]
    for v in fr:
        for w in adj[v]:
            if d[w]>d[v]+1: d[w]=d[v]+1;ye.append(w)
    fr=ye
print('ic',len(ic),'sira',np.bincount(d))
KAT=Q[d==2];kt=cKDTree(KAT);_,j=kt.query(Q);F0=KAT[j]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
uc=1-sm(3.5,8.5,np.abs(F0[:,0]));uc=uc*(F0[:,1]<-3);s=.52+.40*uc;Y=Q.copy();k=d>2;Y[k]=F0[k]+(Q[k]-F0[k])*s[k][:,None]
Y[k]+=np.c_[np.sign(F0[k,0])*uc[k]*.0,0*uc[k],-uc[k]*0.]
gt=Tt[L[Tt[:,0]]==big[0]];sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(rep.astype('f')),o3d.core.Tensor(gt.astype(np.uint32)))
def dis(q):
    c=sc.compute_closest_points(o3d.core.Tensor(q.astype('f')));p=c['points'].numpy();n=c['primitive_normals'].numpy();o_=np.c_[q[:,:2]-cx,np.full(len(q),6.)];n[(n*o_).sum(1)<0]*=-1;return ((q-p)*n).sum(1),n
u0,_=dis(Q)
for _ in range(3): u,nn=dis(Y);ek=np.clip(np.minimum(.30,np.maximum(u0,.12))-u,0,1.2);Y[k]+=nn[k]*ek[k][:,None]
u,_=dis(Y);print('once',np.percentile(u0[k],[0,10,50]).round(2),'sonra',np.percentile(u[k],[0,10,50]).round(2))
yer=np.full(N,-1);yer[S]=np.arange(len(S));sec=yer[ku]>=0;P2=P.copy();P2[sec]=Y[yer[ku[sec]]];print('tasinan',sec.sum(),np.linalg.norm(P2-P,axis=1).max())
m.vertices.foreach_set('co',P2.ravel());m.update()
bpy.ops.object.select_all(action='DESELECT');ar=bpy.data.objects['root'];o.select_set(True);ar.select_set(True);bpy.context.view_layer.objects.active=ar
os.makedirs('/tmp/ek2/m',exist_ok=True);bpy.ops.export_scene.fbx(filepath='/tmp/ek2/m/SK_A9_64.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_tspace=False,primary_bone_axis='Y',secondary_bone_axis='X',apply_unit_scale=True)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/ek2/m/A9_64.blend')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,a=plt.subplots(1,2,figsize=(12,5))
for x,q in zip(a,(Q,Y)): x.triplot(q[:,0],q[:,2],Tc,lw=.4);x.set_aspect('equal')
plt.savefig('/tmp/x.jpg',dpi=70)
