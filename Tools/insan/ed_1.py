# Eddie 1: taban kafa (A9_00, erkek) okunur; beş açıdan çizilir; MediaPipe noktaları tabanda ve sahibin resminde (Insanlar/sahip/11) bulunur.   cd /tmp/ced; python3 ed_1.py
import bpy,numpy as np,cv2,subprocess,sys,os
sys.path.insert(0,'/tmp/cn');from ciz import *
d='/tmp/disao/A9_00/'
if not os.path.exists('kafa.npz'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=d+'SKM_A9_00_FaceMesh.fbx',use_anim=False);print([(x.name,len(x.data.vertices)) for x in bpy.data.objects if x.type=='MESH'])
    o=[x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name][0];m=o.data;m.calc_loop_triangles();P=np.array([v.co[:] for v in m.vertices]);P=P*(1 if P[:,2].max()>10 else 100)
    T=np.array([t.vertices[:] for t in m.loop_triangles]);L=np.array([t.loops[:] for t in m.loop_triangles]);mi=np.array([t.material_index for t in m.loop_triangles]);uv=np.array([d_.uv[:] for d_ in m.uv_layers[0].data])[L];np.savez('kafa.npz',P=P,T=T,mi=mi,UV=uv);print(np.bincount(mi),P.min(0),P.max(0),[s.name for s in o.material_slots])
K=dict(np.load('kafa.npz'));P=K['P'];tp=P[:,2].max();MER=np.array([0,-2.,tp-14.])
def goz(s):
    a=cv2.imread(d+'T_EyeSclera%s_BC.png'%s);i=cv2.imread(d+'T_EyeIris%s_BC.png'%s);h=a.shape[0];y,x=np.mgrid[0:h,0:h];r=np.hypot(x-h/2,y-h/2)/h;R=.17;k=cv2.remap(i,((x-h/2)/(2*R)+h/2).astype('f'),((y-h/2)/(2*R)+h/2).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);w=np.clip((R-r)/.012,0,1)[...,None];return ((a*(1-w)+k*w)*(1-np.clip((.06-r)/.008,0,1))[...,None]).astype(np.uint8)
D={0:cv2.imread(d+'T_Head_LOD3_BC.png'),1:cv2.imread(d+'T_Teeth_BC.png'),2:goz('L'),3:goz('R')}
s=np.isin(K['mi'],(0,1,2,3));KG=dict(T=K['T'][s],UV=K['UV'][s],mi=K['mi'][s]);A=[]
for y in(-90,-55,-30,0,30,55): o,i,b=resim(KG,kam(P,y,0,34.,400,460,MER,150.),D,800,1040);cv2.imwrite('t_%d.png'%y,o);A.append(cv2.resize(o,(400,520)))
cv2.imwrite('taban.jpg',np.hstack(A));print(subprocess.run(['python3','/tmp/cn/yer.py']+['t_%d.png'%y for y in(-55,-30,0,30,55)]+['e_on.png','e_g.png','e_y.png','e_u.png'],capture_output=True,text=True))
