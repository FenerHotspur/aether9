# UÇAN KUŞ: sahibin üstten ve alttan levhasından (28 Aralık 14:38). Üstten dış çizgi ağ olur; gövde şişer, kanat incelir; üst yüze üst resim, alt yüze alt resim. SM_KS2_<ad>_Ucan.fbx'in yerine geçer.
# +X ön, +Y sol, metre, sıfır omuz ortası. Köşe rengi: R omuzdan uca pay (malzeme çırpar), G köşe karanlığı. Malzeme KS_<ad>UcanResim (UV: sol yarı üst, sağ yarı alt).   python3 Tools/blender/a9_kus_ucan.py cik bak
import bpy,sys,os,math,numpy as np,cv2
from mathutils import Matrix as Mx,Vector as V
_d=os.path.dirname(os.path.abspath(__file__));K=_d+'/../../Kaynak_Varliklar/Florida/Kuslar/';bpy.ops.wm.read_factory_settings(use_empty=True);O={}
# açıklık m, gövde yarı eni m, gövde yarı kalınlığı m, omuz x payı (üstten, baştan kuyruğa), üçgen
AY=dict(Pelikan=dict(ac=2.05,ye=.125,yk=.115,omuz=.52,ucgen=3400,esik=9),Marti=dict(ac=1.02,ye=.062,yk=.046,omuz=.36,ucgen=2600,esik=3.2))
def maske(im,e):
    b=cv2.bilateralFilter(im,9,14,9);l=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype('f');bg=np.median(l[:200].reshape(-1,3),0);yan=cv2.GaussianBlur(np.linalg.norm(l-bg,axis=2),(0,0),1.6);m=(yan>e).astype('uint8');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(c,key=cv2.contourArea);o=np.zeros_like(m);cv2.drawContours(o,[c],-1,1,-1);return o
for ad,A in AY.items():
    im=cv2.imread(K+'sahip/%s_ucan.jpg'%ad.lower());W2=im.shape[1]//2;P2=[]
    for yari in(im[:,:W2],im[:,W2:]):
        m=maske(yari,A['esik']);ys=np.nonzero(m.any(1))[0];xs=np.nonzero(m.any(0))[0];x0,x1,y0,y1=xs[0],xs[-1]+1,ys[0],ys[-1]+1;print(ad,(x0,x1,y0,y1));q=yari[y0:y1,x0:x1];n=m[y0:y1,x0:x1];e=cv2.erode(n,np.ones((5,5)));k_=cv2.resize(q,(1024,512),interpolation=cv2.INTER_AREA);ek=cv2.resize(e,(1024,512),interpolation=cv2.INTER_NEAREST);P2.append((np.where(ek[...,None]>0,k_,cv2.inpaint(k_,255*(1-ek),4,cv2.INPAINT_TELEA)),n))
    cv2.imwrite(K+'T_KS_%sUcan.png'%ad,np.vstack([P2[0][0],P2[1][0]]));n=P2[0][1];h,w=n.shape;px=A['ac']/w;NX=300;f=NX/w;S=cv2.resize(n.astype('f'),(NX,int(h*f)),interpolation=cv2.INTER_AREA)>.45;S=S|S[:,::-1];S=np.pad(S,2);u=np.zeros(S.shape,'f')
    for i in range(5000): u=np.where(S,.25*(np.roll(u,1,0)+np.roll(u,-1,0)+np.roll(u,1,1)+np.roll(u,-1,1))+.5,0)
    pp=px/f;H,W=S.shape;X=np.arange(W);yc=np.abs(X-(W-1)/2)*pp;sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));kan=sm(A['ye']*.75,A['ye']*1.7,yc);kok=np.sqrt(np.maximum(u,0))*pp
    g=np.sqrt(np.maximum(0,1-(yc/A['ye'])**2));go=np.minimum(kok,np.maximum(kok[:,(W-1)//2],0)[:,None]*g*1.05);go*=A['yk']/go.max();ince=np.minimum(kok*.16,.016 if ad=='Pelikan' else .007)*(1-.6*sm(.2,1.,yc/(A['ac']/2)));t=np.maximum(go,ince)*(S>0);t=cv2.GaussianBlur(t,(0,0),1.)*(S>0)
    zy0=A['omuz']*(H-4)+2;q=S[:-1,:-1]&S[1:,:-1]&S[:-1,1:]&S[1:,1:];kul=np.zeros_like(S);kul[:-1,:-1]|=q;kul[1:,:-1]|=q;kul[:-1,1:]|=q;kul[1:,1:]|=q;ic=np.zeros_like(S);ic[1:-1,1:-1]=q[:-1,:-1]&q[1:,:-1]&q[:-1,1:]&q[1:,1:];I=-np.ones((2,H,W),int);P=[]
    ko=lambda r,c,s:((zy0-r)*pp,((W-1)/2-c)*pp,s+(.10*A['yk']*kan[c]+.55*A['yk']*kan[c]*(1-.35*sm(.4,1.,yc[c]/(A['ac']/2)))))
    for r,c in zip(*np.nonzero(kul)):
        if ic[r,c]:
            for yz,s in((0,1),(1,-1)): I[yz,r,c]=len(P);P.append(ko(r,c,s*max(t[r,c],.0005)))
        else: I[:,r,c]=len(P);P.append(ko(r,c,0.))
    F=[];ust=[]
    for r,c in zip(*np.nonzero(q)):
        for yz in(0,1): a=(I[yz,r,c],I[yz,r+1,c],I[yz,r+1,c+1],I[yz,r,c+1]);F.append(a if yz==0 else a[::-1])
    me=bpy.data.meshes.new(ad);me.from_pydata(P,[],F);me.validate();o=bpy.data.objects.new(ad+'_Ucan',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;d=o.modifiers.new('d','DECIMATE');d.ratio=A['ucgen']/(len(F)*2);d.use_symmetry=True;d.symmetry_axis='Y';bpy.ops.object.modifier_apply(modifier='d')
    me=o.data;R=bpy.data.materials.new('KS_%sUcanResim'%ad);me.materials.append(R);me.update();C=np.array([v.co[:] for v in me.vertices]);N=np.array([v.normal[:] for v in me.vertices]);ul=me.uv_layers.new(name='UVMap').data;ca=me.color_attributes.new('Renk','BYTE_COLOR','CORNER').data;ys=A['ac']/2;om=A['ye']*.8
    for p in me.polygons:
        p.use_smooth=True;alt=p.normal.z<0
        for l in p.loop_indices:
            i=me.loops[l].vertex_index;cu=((W-1)/2-C[i,1]/pp-2)/(W-4);rv=(zy0-C[i,0]/pp-2)/(H-4);cu=1-cu if alt else cu;ul[l].uv=(cu,1-(rv*.5+(.5 if alt else 0)));w_=min(max((abs(C[i,1])-om)/(ys-om),0),1);ca[l].color=(w_,.72+.28*min(max(N[i][2]*.6+.6,0),1),0,1)
    O[ad]=o;print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons),C.min(0).round(2),C.max(0).round(2));R.use_nodes=True;b=R.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.7;x=R.node_tree.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(os.path.abspath(K+'T_KS_%sUcan.png'%ad));R.node_tree.links.new(x.outputs[0],b.inputs['Base Color'])
if 'cik' in sys.argv:
    for ad,o in O.items():
        for q in bpy.context.selected_objects: q.select_set(False)
        o.data.transform(Mx.Scale(100,4));o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.color_attributes.active_color=o.data.color_attributes['Renk'];bpy.ops.export_scene.fbx(filepath=K+'SM_KS2_%s_Ucan.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,object_types={'MESH'});o.data.transform(Mx.Scale(.01,4))
if 'bak' in sys.argv:
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.58,.78,1)
    def kir(o,a):      # malzemedeki çırpışın aynısı, resim için
        n=o.copy();n.data=o.data.copy();s.collection.objects.link(n);yb=o.dimensions.y/2
        for v in n.data.vertices: y=abs(v.co.y);k=min(max(y/yb,0),1);d=(a+a*.5*k)*min(k/.12,1);v.co=(v.co.x,math.copysign(y*math.cos(d)-v.co.z*math.sin(d),v.co.y),y*math.sin(d)+v.co.z*math.cos(d))
        return n
    p,m=O['Pelikan'],O['Marti'];a=kir(p,.35);a.location=(0,-1.5,.9);a.rotation_euler=(.25,-.15,-.9);b=kir(p,-.12);b.location=(.3,.9,1.35);b.rotation_euler=(-.35,-.1,.7);c1=kir(m,.4);c1.location=(1.4,.1,.75);c1.rotation_euler=(.3,-.2,-.5);c2=kir(m,.1);c2.location=(1.3,1.15,.35);c2.rotation_euler=(-.5,0,1.2);p.location=m.location=(0,0,-90)
    l=bpy.data.lights.new('l','SUN');l.energy=3;q=bpy.data.objects.new('l',l);q.rotation_euler=(.6,.3,.5);s.collection.objects.link(q);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.location=(4.4,-.1,.9);co.rotation_euler=(V((0,-.1,.95))-V(co.location)).to_track_quat('-Z','Y').to_euler();c.lens=42;s.render.engine='CYCLES';s.cycles.samples=16;s.view_settings.view_transform='Standard';s.render.resolution_x=1200;s.render.resolution_y=700;s.render.filepath='/tmp/kus2.png';bpy.ops.render.render(write_still=True)
