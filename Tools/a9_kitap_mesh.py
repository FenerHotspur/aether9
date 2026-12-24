# Kitaplık (sahibin gemi kitaplığı resmi): çelik gövde, beyaz paneller, iki raf, pleksi koruma kutuları, 19 kitap. Pivot tabanın arkada değil ortasında, ön -X, cm. python3 Tools/a9_kitap_mesh.py [önizleme.jpg]
import os,sys,json,random
_d=os.path.dirname(os.path.abspath(__file__));_o=sys.argv[-1] if sys.argv[-1].endswith('.jpg') else '';sys.argv=sys.argv[:1]
_s=open(_d+'/a9_lab_mesh.py',encoding='utf-8').read().split('# ---------------- ')[0].replace("json.load(open(L+'Doku/yer.json'))","{}");exec(_s)
J=json.load(open(L+'Doku/kitap.json'));Y={k:[c/2 for c in v] for k,v in J['yer'].items()};random.seed(4);O=[]
def alt(R,u0,v0,u1,v1): return [R[0]+R[2]*u0,R[1]+R[3]*v0,R[2]*(u1-u0),R[3]*(v1-v0)]
def don(P,c,a):                                            # y-z düzleminde yana yatma
    s,k=math.sin(a),math.cos(a);return [(x,c[0]+(y-c[0])*k-(z-c[1])*s,c[1]+(y-c[0])*s+(z-c[1])*k) for x,y,z in P]
def kut(m,x0,x1,y0,y1,z0,z1,on=None,ark=None,sol=None,sag=None,ust=None,alt_=None,T=lambda P:P):
    for R,P in((on,[(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),(x0,y0,z0)]),(ark,[(x1,y1,z1),(x1,y0,z1),(x1,y0,z0),(x1,y1,z0)]),(sol,[(x1,y0,z1),(x0,y0,z1),(x0,y0,z0),(x1,y0,z0)]),(sag,[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)]),(ust,[(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),(x0,y0,z1)]),(alt_,[(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)])):
        if R: lev(m,T(P),R)
def hep(m,b,R,**k): kut(m,*b,on=R,ark=R,sol=R,sag=R,ust=R,alt_=R,**k)
m,cm=M(),M();MT,IC,PN,KP=Y['metal'],Y['ic'],Y['panel'],Y['kulp'];W=66.;X0,X1=-18.,18.
R1,R2,OP=(72.,118.),(124.,170.),204.
# gövde: yan dikmeler, arka, raf tablaları
for s in(-1,1): kut(m,X0-1.5,X1,s*W-(3 if s>0 else 0),s*W+(0 if s>0 else 3),0,OP,on=alt(MT,0,0,.05,1),sol=MT,sag=MT,ust=alt(MT,0,0,.3,.1))
for a,b in(R1,R2):
    kut(m,X1-1,X1,-W+3,W-3,a,b,on=IC);kut(m,X0,X1-1,-W+3,-W+3.2,a,b,sag=alt(IC,0,0,.3,1));kut(m,X0,X1-1,W-3.2,W-3,a,b,sol=alt(IC,0,0,.3,1))
    kut(m,X0-1,X1,-W+3,W-3,a-6,a,on=alt(MT,0,0,1,.16),ust=alt(IC,0,0,1,.4));kut(m,X0,X1,-W+3,W-3,b,b+.4,alt_=alt(IC,0,.3,1,.7))
    for y in(-31,31):                                      # çubuk ışık: ince çelik yatak, ışıyan yüz aşağı bakar
        kut(m,-12.5,-7.5,y-24,y+24,b-1.2,b,on=alt(MT,0,0,1,.03),ark=alt(MT,0,0,1,.03),sol=alt(MT,0,0,.02,.03),sag=alt(MT,0,0,.02,.03));kut(m,-12,-8,y-23,y+23,b-1.35,b-1.2,on=Y['isik'],ark=Y['isik'],alt_=Y['isik'])
kut(m,X0-1,X1,-W+3,W-3,170.4,174,on=alt(MT,0,.2,1,.3))
for z0,z1,n in((8,65,2),(174.5,OP,2)):
    for i in range(n):
        y0=-W+3.4+i*(W-3.2);kut(m,X0-.6,X0+2,y0,y0+W-3.8,z0,z1,on=PN if z1<100 else alt(PN,0,0,1,.55),sol=alt(PN,.02,.1,.04,.3),sag=alt(PN,.02,.1,.04,.3),ust=alt(PN,.1,.1,.9,.12))
        kut(m,X0-.9,X0-.5,y0+20,y0+32,(z0+z1)/2+8,(z0+z1)/2+12,on=Y['etiket'])
        if z1<100:                                         # çekmece halkası
            c=V((X0-1.6,y0+31,28));m.sil((X0-.6,c.y,31),(X0-1.6,c.y,31),2.2,None,CELIK,14);m.yol([c+V((-.4,3.2*math.sin(t),3.2*math.cos(t))) for t in [q*math.pi/8 for q in range(17)]],.45,CELIK,6)
kut(m,X0,X1,-W+3,W-3,0,8,on=alt(Y['bez'],0,0,1,.3));kut(m,X0-1,X1,-W,W,OP-.2,OP,ust=alt(MT,0,0,1,.4))
for s in(-1,1):                                            # mavi tutamak
    y=s*(W+.0);m.sil((X0-1.5,y-s*1.5,150),(X0-6,y-s*1.5,150),1.6,None,CELIK,12);m.sil((X0-1.5,y-s*1.5,78),(X0-6,y-s*1.5,78),1.6,None,CELIK,12)
    u0,u1,v0,v1=rk(KP);m.sil((X0-6,y-s*1.5,74),(X0-6,y-s*1.5,154),1.7,None,uv=lambda p,n:(u0+(u1-u0)*(.5+.4*n.y),v1+(v0-v1)*(p.z-74)/80),n=14)
# koruma kutuları ve kitaplar
def kitap(i,y,z,w,h,d,egim=0.):
    R=Y['s%d'%i];c=(y+w if egim<0 else y,z);T=lambda P:don(P,c,egim);x0=-9.;q=.35
    kut(m,x0,x0+d,y,y+w,z,z+h,on=R,sol=Y['kapak%d'%(i%2)],sag=Y['kapak%d'%(i%2)],T=T)
    kut(m,x0+q*2,x0+d-q,y+q,y+w-q,z,z+h-q,ust=alt(Y['sayfa'],0,0,.4,.3),T=T);kut(m,x0+d-q,x0+d,y,y+w,z+h-.4,z+h,ark=R,T=T)
    for yy in(y,y+w-q): kut(m,x0,x0+d,yy,yy+q,z,z+h,ust=alt(Y['kapak%d'%(i%2)],.1,.1,.2,.2),T=T)
    kut(m,x0,x0+q*2,y,y+w,z,z+h,ust=alt(R,0,.02,1,.04),T=T)
sira=[[10,11,12,13,14],[15,16,17,18],[0,1,2,3,4],[5,6,7,8,9]];n=0
KH=[31,30.5,27,25,24.5,26,26,24.5,23.5,21.5,31,29,29.5,27.5,26.5,28,24,23.5,23.5];KW=[6.2,5.8,5.6,5.2,4.2,3.8,3.8,4,3.9,3.4,6.6,4.8,6.4,5.8,4.9,5.4,3.8,3.9,4.1]
for k,L_ in enumerate(sira):
    z=(R1 if k<2 else R2)[0];y0=-61 if k%2==0 else 3;y1=y0+58;zb=z+2.2;zu=z+37
    for (a,b) in((-15.5,-13.5),(13.5,15.5)): hep(m,(a,b,y0,y1,z+.2,zb),alt(MT,0,.4,1,.46))
    kut(m,-14,14,y0,y1,z+1,zb-.6,ust=alt(Y['bez'],0,0,1,.5),on=alt(MT,0,.5,1,.52))
    for a in(-15.7,13.5):
        for b in(y0-.2,y1-2.2):
            for c in(z+.2,zu-2.4): hep(m,(a,a+2.2,b,b+2.4,c,c+2.6),alt(MT,.1,.5,.16,.62));m.sil((a-.05,b+1.2,c+1.3),(a-.25,b+1.2,c+1.3),.5,None,BAK,8)
    for P in([(-15,y0,zu),(-15,y1,zu),(-15,y1,zb),(-15,y0,zb)],[(-15,y0,zu),(15,y0,zu),(15,y0,zb),(-15,y0,zb)],[(-15,y1,zu),(15,y1,zu),(15,y1,zb),(-15,y1,zb)],[(-15,y0,zu),(-15,y1,zu),(15,y1,zu),(15,y0,zu)]):
        f=cm.b.faces.new([cm.b.verts.new(V(p)) for p in P])
        for l,uv in zip(f.loops,((0,1),(1,1),(1,0),(0,0))): l[cm.uv].uv=uv
    y=y0+3
    for i in L_: kitap(i,y,zb,KW[i],KH[i],random.uniform(17,20));y+=KW[i]+.25
    # kitap desteği ve yaslanmış kitap: kapağı görünür
    kut(m,-6,6,y+.1,y+.4,zb,zb+15,sag=alt(MT,.2,.5,.4,1),on=alt(MT,.2,.5,.21,1),ust=alt(MT,.2,.5,.21,.6))
    c=(k*7)%19;h,g=(25.5,17.) if k%3 else (23.,15.5);T=lambda P,z=zb:[(x+.30*(q-z),y_,z+(q-z)*.954) for x,y_,q in P];yk=min(y+4+random.uniform(0,3),y1-g-3)
    kut(m,-9,-5.4,yk,yk+g,zb,zb+h,on=Y['kapak%d'%(k%2)],sag=alt(Y['sayfa'],0,0,.2,1),sol=alt(Y['s%d'%c],0,0,1,1),ust=alt(Y['sayfa'],0,0,1,.2),ark=Y['kapak%d'%(k%2)],T=T)
    kut(m,X0-1.5,X0-.9,(y0+y1)/2-7,(y0+y1)/2+7,z-5,z-1,on=Y['levha'])
ciz('Kitaplik',m,cm);print(sum(len(f.vertices)-2 for f in O[0].data.polygons),'üçgen')
for o in O:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.export_scene.fbx(filepath=L+'Modeller/%s.fbx'%o.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if _o:
    for a in bpy.data.materials:
        a.use_nodes=True;N=a.node_tree;B=N.nodes.get('Principled BSDF')
        if a.name=='M_IV_Cam': B.inputs['Alpha'].default_value=.10;B.inputs['Roughness'].default_value=.05
        if a.name=='M_LB_Kitaplik':
            t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(L+'Doku/T_LB_Kitaplik.png');t.image.alpha_mode='CHANNEL_PACKED';N.links.new(t.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.6
            e=N.nodes.new('ShaderNodeMath');e.operation='COMPARE';e.inputs[1].default_value=.5;e.inputs[2].default_value=.1;N.links.new(t.outputs[1],e.inputs[0]);N.links.new(t.outputs[0],B.inputs['Emission Color']);k=N.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=30;N.links.new(e.outputs[0],k.inputs[0]);N.links.new(k.outputs[0],B.inputs['Emission Strength'])
    S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.6,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
    c=bpy.data.cameras.new('c');c.lens=30;c.clip_end=9999;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=False;S.render.resolution_x=1100;S.render.resolution_y=1100;S.view_settings.view_transform='Standard'
    p,h=V((-190,70,135)),V((0,0,112));co.location=p;co.rotation_euler=(h-p).to_track_quat('-Z','Y').to_euler();S.render.image_settings.file_format='JPEG';S.render.filepath=_o;bpy.ops.render.render(write_still=True)
