"""Gazeteci çocuğun kolları: SM_BK_OnKol (çıplak ön kol, dirsek -> bilek, 27 cm), SM_BK_UstKol (kısa kollu tişört ve altından çıkan kol, omuz -> dirsek, 31 cm); el dokusunun elden başka yeri düz tendir. Eksen ve ölçü a9_moto_kol.py ile aynı.
python3 Tools/blender/a9_cocuk_kol.py"""
import bpy,numpy as np,os,cv2
O=os.path.dirname(os.path.abspath(__file__))+'/../../Kaynak_Varliklar/Florida/Bisiklet/'
def boru(X,RY,RZ,seg=40,G=None,yoku=None):      # X boyunca kesitler: yarı en, yarı kalınlık
    a=np.linspace(0,2*np.pi,seg,endpoint=False);V=np.concatenate([np.stack([np.full(seg,x),(ry+(yoku(x,a) if yoku else 0))*np.cos(a),(rz+(yoku(x,a) if yoku else 0))*np.sin(a)],-1) for x,ry,rz in zip(X,RY,RZ)]);n=len(X);F=[(i*seg+j,(i+1)*seg+j,(i+1)*seg+(j+1)%seg,i*seg+(j+1)%seg) for i in range(n-1) for j in range(seg)];return V,F,np.repeat(np.ones(n) if G is None else G,seg)
def dip(r,n=9): q=np.linspace(np.pi/2*.98,0,n,endpoint=False);return -r*np.sin(q),np.cos(q)
def yaz(ad,parca):
    bpy.ops.wm.read_factory_settings(use_empty=True);V=[];F=[];C=[];M=[];n=0
    for i,(v,f,c) in enumerate(parca): V.append(v);F+=[tuple(q+n for q in g) for g in f];C.append(c);M+=[i]*len(f);n+=len(v)
    V=np.concatenate(V);C=np.concatenate(C);me=bpy.data.meshes.new(ad);me.from_pydata(V.tolist(),[],F);me.update();ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER');uv=me.uv_layers.new(name='UV')
    for l in me.loops: v=V[l.vertex_index];ca.data[l.index].color=(0,float(C[l.vertex_index]),0,1);uv.data[l.index].uv=(v[0]*.04,float(np.arctan2(v[2],v[1]))/6.2832)
    for i in range(len(parca)): me.materials.append(bpy.data.materials.new(('Ten','Tisort')[i]))
    for q in me.polygons: q.use_smooth=True;q.material_index=M[q.index]
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=O+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP',colors_type='LINEAR',use_tspace=False);print(ad,len(F),V.min(0).round(1),V.max(0).round(1))
# ön kol: dirsek kemiği, üst üçte birde kas, bileğe doğru yassılaşır (bilek 3,1 x 2,6 cm yarıçap: elin kendi kesitinden 3 mm içeride)
t=np.linspace(0,1,44);ry=np.interp(t,[0,.12,.30,.55,.80,.93,1],[3.75,4.15,4.35,3.85,3.25,3.15,3.12]);rz=np.interp(t,[0,.12,.30,.55,.80,.93,1],[3.75,3.95,4.0,3.45,2.75,2.6,2.58])
yum=lambda r:np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid');ry,rz=yum(ry),yum(rz);x,k=dip(3.75);yaz('SM_BK_OnKol',[boru(np.r_[x,t*27],np.r_[k*ry[0],ry],np.r_[k*rz[0],rz])])
# üst kol: ten omuzdan dirseğe; tişört kolu 15 cm, ağzı kıvrık dikişli, kolda bol durur
t=np.linspace(0,1,36);r=np.interp(t,[0,.35,.7,1],[4.9,4.75,4.15,3.8]);r=yum(r);x,k=dip(4.9);ten=boru(np.r_[x,t*31],np.r_[k*r[0],r],np.r_[k*r[0],r]*.96,G=np.r_[np.full(9,.3),np.clip((t*31-13)/6,.3,1)])
g=np.random.default_rng(7);kiv=[(g.uniform(0,14),g.uniform(0,6.28),g.uniform(.6,1.5),g.uniform(.15,.38)) for _ in range(9)]
def yk(x_,a): return sum(h*np.exp(-((x_-c-1.6*np.sin(a+f))/w)**2)*(.4+.6*np.cos(a-f)) for c,f,w,h in kiv)
s=np.linspace(0,1,34);rs=np.interp(s,[0,.6,1],[6.3,6.0,6.25]);x,k=dip(6.4);X=np.r_[x,s*15,15.1,14.9,12.5];R=np.r_[k*rs[0],rs,rs[-1]-.12,rs[-1]-.32,rs[-1]-.5];g_=np.where(abs(X-13.1)<.25,.45,1.)
yaz('SM_BK_UstKol',[ten,boru(X,R,R*.96,G=g_,yoku=yk)])
# doku: yalnız el kalır
z=np.load('/tmp/cocuk_el.npz',allow_pickle=True);import json;a,b=[np.array(q) for q in json.load(open('/tmp/cocuk_uv.json'))];w,h=2048,1024;m=np.zeros((h,w),'uint8')
for e in('_r','_l'):
    for f in z['U'+e]: q=(np.array([list(p_) for p_ in f],float)-a)/(b-a);q[:,1]=(1-q[:,1]);cv2.fillPoly(m,[np.round(q*[w,h]).astype('int32')],255)
m=cv2.dilate(m,np.ones((25,25)));print('el payı %.3f'%(m>0).mean())
for ad in('BC','N'):
    p=O+'T_BK_El_%s.png'%ad;i=cv2.imread(p);t_=np.array((86,107,160)) if ad=='BC' else np.array((255,128,128));t_=np.median(i[m>0],0) if ad=='BC' else t_;i[m==0]=t_;cv2.imwrite(p,i,[cv2.IMWRITE_PNG_COMPRESSION,9]);print(ad,t_)
cv2.imwrite('/tmp/bc.jpg',cv2.resize(cv2.imread(O+'T_BK_El_BC.png'),(1000,500)))
