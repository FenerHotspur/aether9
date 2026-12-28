# Üssün odalarının ışığı (Cycles, sekmeli, gürültüsü giderilmiş ışık haritası): gün = camdan güneş ve gök (rgb), lamba (alfa); karekök, aralık 4.
#   python3 Tools/a9_oda_pisir.py ym bak cikti.jpg gun|lamba|iki "x,y,z,yaw,egim,mm|..."      python3 Tools/a9_oda_pisir.py ym pisir [örnek]
# Girdi: /tmp/t/<oda>.blend (a9_ym_yemek.py gibi). Çıktı: Paket/<klasör>/SM_XX_Oda.fbx (UV0 doku, UV1 ışık) + T_XX_Isik.png.  Güneş yönü bütün odalarda aynı sabahtır (tünel ekseninde -0,69 -0,69 -0,21).
import bpy,math,sys,time,os,json,numpy as np
def yatak_ort():      # yatak örtüsü: her karesi yatağın içinden dışarı bakar (yarısı ters pişip kara çıkıyordu, 27 Aralık)
    if sys.argv[1]!='ye': return
    me=bpy.data.objects['SM_YE_Oda'].data;uv=me.uv_layers['UV0'].data;n=0;K_=json.load(open('/tmp/t/ye_ortu.json'));c=Vector((-5.8,2.25,.30));import bmesh;bm=bmesh.new();bm.from_mesh(me);ul=bm.loops.layers.uv['UV0'];L_=[f for f in bm.faces if K_[0]<=f.calc_center_median().x<=K_[1] and abs(f.calc_center_median().y-2.25)<.95 and all(K_[2]<=l[ul].uv.x<=K_[3] and K_[4]<=l[ul].uv.y<=K_[5] for l in f.loops) and (f.normal.z<0 if abs(f.normal.z)>.35 else f.normal.dot(f.calc_center_median()-c)<0)];bmesh.ops.reverse_faces(bm,faces=L_);bm.to_mesh(me);bm.free();print('örtü çevrilen',len(L_))
from mathutils import Vector,Matrix
ODA=dict(**{'yv':dict(ad='YV',klasor='Vagon',yaw=90.,guc=13.,boy=(.20,.80),renk=(1.,.95,.84),z=3.5),'is':dict(ad='IS',klasor='Istasyon',yaw=90.,guc=30.,boy=(.30,.30),renk=(1.,.86,.66),z=2.7)},cv=dict(ad='CV',yansi=(-1.2,-1.9,1.5),yol='Florida/Ciftlik',yaw=0.,guc=26.,boy=(.25,.25),renk=(1,.86,.64),z=2.3,yeni=dict(dogu=(.766,0.,-.643),bati=(-.766,0.,-.643),kapi=((-4.0,.8,1.44,1.32,-3.62,0,1),(-2.3,.8,1.44,1.32,-3.62,0,1),(0.,.9,1.02,2.05,-3.62,0,1),(-1.77,.8,1.44,1.32,-5.17,1,1),(1.23,.74,1.44,1.32,-5.17,1,1),(2.07,.74,1.44,1.32,-5.17,1,1),(-3.5,.8,1.44,1.32,3.62,0,-1),(-.07,.8,1.59,1.02,3.62,0,-1),(1.4,.9,1.02,2.05,3.62,0,-1),(3.47,.7,1.72,.75,3.62,0,-1),(1.8,.7,1.72,.75,5.17,1,-1)),dis=())),ba=dict(ad='BA',yansi=(0.,-2.,2.2),yol='Florida/Bay3',yaw=0.,guc=420.,boy=(.6,.6),renk=(1,.90,.76),z=10.9,yeni=dict(dogu=(-.766,0.,-.643),bati=(.766,0.,-.643),kapi=((0.,26.,10.7,1.65,-11.95,1,1),(0.,26.,10.7,1.65,11.95,1,-1),(0.,8.4,4.1,8.2,-12.95,0,1),(0.,3.,13.7,25.6,0.,2,-1)),dis=())),hg=dict(ad='HG',yansi=(2.,-2.,1.6),yol='Florida/AgirGaraj',yaw=0.,guc=60.,boy=(.30,.30),renk=(1,.90,.74),z=4.4,yeni=dict(dogu=(.0,.766,-.643),bati=(.0,-.766,-.643),kapi=((-6.45,2.2,1.65,1.4,-8.0,0,1),(-5.75,2.3,1.65,1.4,-7.9,1,1),(-1.1,2.6,3.3,1.6,7.95,0,-1),(5.5,2.6,3.3,1.6,7.95,0,-1),(-4.3,2.6,3.3,1.6,7.95,1,-1),(2.7,2.6,3.3,1.6,7.95,1,-1),(-.7,4.4,2.2,4.4,-8.0,0,1),(5.3,4.4,2.2,4.4,-8.0,0,1)),dis=())),bk=dict(ad='BK',yansi=(-.2,-.5,1.55),yol='Florida/Bakkal',yaw=0.,guc=60.,boy=(.30,.30),renk=(1,.93,.80),z=2.6,yeni=dict(dogu=(.763,-.067,-.643),bati=(-.763,-.067,-.643),kapi=((-2.95,4.,1.66,2.08,-6.20,0,1),(2.95,4.,1.66,2.08,-6.20,0,1),(0.,1.1,1.1,2.2,-6.20,0,1)),dis=('SM_FL_BkEv','SM_FL_BkYol'))),so=dict(ad='SO',yansi=(0.,-.2,1.45),yol='Florida/SirenOda',yaw=0.,guc=30.,boy=(.12,1.1),renk=(1,.95,.84),z=2.45,yeni=dict(dogu=(-.067,-.763,-.643),bati=(-.067,.763,-.643),kapi=((.05,1.,1.525,1.15,-2.06,1,1),(1.15,.9,1.04,2.08,-1.76,0,1)),dis=('SM_FL_SoEv','SM_FL_SoYol'))),ll=dict(ad='LL',yansi=(0.,-.7,1.45),yol='Florida/Lokanta',yaw=0.,guc=30.,boy=(.12,.60),renk=(1,.95,.84),z=2.5,yeni=dict(dogu=(-.067,-.763,-.643),bati=(-.067,.763,-.643),kapi=((-2.65,5.,1.57,1.3,-3.14,0,1),(3.70,2.9,1.57,1.3,-3.14,0,1),(1.15,1.1,1.08,2.16,-3.16,0,1),(-1.825,1.85,1.57,1.3,-5.54,1,1)),dis=('SM_FL_LnEv','SM_FL_LnYol'))),mg=dict(ad='MG',klasor='MayGaraj',yaw=90.,guc=70.,boy=(.28,.28),renk=(1,.78,.50),z=3.3,gunes=(.69,.69,-.42)),fi=dict(ad='FI',klasor='FutureIc',yaw=90.,guc=30.,boy=(.24,.24),renk=(1,.80,.55),z=2.4,gunes=(.20,-.60,-.78)),ye=dict(ad='YE',klasor='OyuncuEvi',yaw=90.,guc=30.,boy=(.24,.24),renk=(1,.80,.55),z=2.4,gunes=(-.465,.065,-.883),kazanc=6.,yeni=dict(dogu=(-.763,.067,-.643),bati=(.763,.067,-.643),kapi=((1.365,2.75,1.325,1.85,.10,0,1),(-5.06,2.2,1.525,1.15,.10,0,1),(-1.31,1.2,1.05,1.9,7.95,0,-1),(-.06,1.2,1.05,1.9,7.95,0,-1)))),gm=dict(ad='GM',klasor='Merkez',yaw=90.,guc=24.,boy=(.55,.55),renk=(1.,.99,.93),z=3.0),la=dict(ad='LA',klasor='Laboratuvar',yaw=90.,guc=52.,boy=(.12,.60),renk=(1.,1.,.95),z=2.6),bi=dict(ad='BI',klasor='Bilgisayar',yaw=90.,guc=52.,boy=(.12,.60),renk=(.92,1.,.96),z=2.6),el=dict(ad='EL',klasor='Elektrik',yaw=90.,guc=58.,boy=(.12,.60),renk=(.93,1.,.95),z=2.7),ln=dict(ad='LN',klasor='Lokanta',yaw=90.,guc=30.,boy=(.12,.60),renk=(1,.95,.84),z=2.5),eu=dict(ad='EU',klasor='EvUst',yaw=90.,guc=26.,boy=(.24,.24),renk=(1,.80,.55),z=2.3),ei=dict(ad='EI',klasor='EvIci',yaw=90.,guc=34.,boy=(.24,.24),renk=(1,.80,.55),z=2.6),br=dict(ad='BA',klasor='Bar',yaw=0.,guc=26.,boy=(.24,.24),renk=(1,.76,.48),z=1.90),lb=dict(ad='LB',klasor='Lobi',yaw=-90.,guc=30.,boy=(.5,.5),renk=(1,.95,.86),z=3.77),of=dict(ad='OF',klasor='Arsiv',yaw=180.,guc=27.,boy=(1.2,.24),renk=(1,.92,.76),z=2.76),mh=dict(ad='MH',klasor='Garaj',yaw=0.,guc=78.,boy=(.30,2.4),renk=(1,.96,.86),z=3.90),ym=dict(ad='YM',klasor='Yemekhane',yaw=0.,guc=26.,boy=(1.2,.56),renk=(1,.95,.84),z=3.24),yk=dict(ad='YK',klasor='Yatakhane',yaw=0.,guc=17.,boy=(.24,1.12),renk=(1,.90,.70),z=2.62),ao=dict(ad='AO',klasor='Atesleme',yaw=-22.2,guc=21.,boy=(.26,3.2),renk=(1,.96,.86),z=5.14))
o_=ODA[sys.argv[1]];NE=sys.argv[2];R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/'+(o_['yol']+'/' if 'yol' in o_ else 'Paket/%s/'%o_['klasor']);AD=o_['ad'];YN='yeni' in o_;t0=time.time()
bpy.ops.wm.open_mainfile(filepath='/tmp/t/%s.blend'%sys.argv[1]);sc=bpy.context.scene;ob=bpy.data.objects['SM_%s_Oda'%AD];sys.path.insert(0,R+'Tools');import a9_yuz_yonu;LLN=[(-4.6,1.2,1.6),(-3.4,-.8,1.6),(0,-.6,1.6),(4.6,-1.9,1.6),(1.2,-1.,1.6),(3.4,.55,1.6),(2.,2.2,1.6),(-3.,2.2,1.6),(4.4,-.9,1.2),(-1.6,-1.9,1.2),(4.6,2.0,1.6)];print('yuz yonu',a9_yuz_yonu.duzelt(ob) if sys.argv[1]!='ll' else ('yalniz ince',a9_yuz_yonu.ince(ob,LLN,400000),a9_yuz_yonu.denetle(ob,LLN,60000)[0]),flush=True);yatak_ort();NK=dict(hg=((-5.9,-4.6,1.6),(-6.9,-6.6,1.5),(-4.6,-3.2,1.5),(-1.6,-3.,1.6),(5.6,-3.,1.6),(2.2,4.4,1.6)),cv=((-2.2,-1.9,1.4),(.3,.4,1.5),(.9,2.2,1.5),(-3.5,.6,1.5),(3.6,1.6,1.5)),mg=((0,2.,1.6),(0,5.5,1.6),(0,9.,1.6),(2.2,3.,1.6),(-2.,7.,1.6)),ye=((1.,2.,1.6),(-1.6,3.,1.6),(-.4,6.,1.6),(1.6,6.,1.6),(-4.4,2.2,1.6),(-3.7,6.2,1.6),(-6.1,5.9,1.6)),fi=((1.,2.,1.6),(-1.6,3.,1.6),(-.4,6.,1.6),(1.6,6.,1.6),(-4.4,2.2,1.6)),gm=((-4.8,0,1.6),(-2.4,0,1.6),(.2,0,1.6),(3.6,0,1.6),(3.6,3.,1.6)),la=((-2.6,0,1.6),(0,0,1.6),(2.6,.0,1.6)),bi=((-2.6,0,1.6),(0,0,1.6),(2.6,.4,1.6)),el=((-.5,.2,1.6),(1.6,0.,1.6),(-3.2,1.2,1.6)),ei=((1.,-1.,1.6),(6.,-.4,1.6),(9.4,-3.6,1.6),(3.6,2.,1.6)),eu=((1.5,0,1.6),(1.6,-2.4,1.6),(3.2,2.,1.6)),lb=((0,0,1.6),(-6.5,-3.,1.6),(6.,3.,1.6)),of=((0,0,1.6),(1.6,-2.4,1.6)),mh=((0,0,1.6),(6.,2.,1.6)),br=((-3.6,.4,1.6),(3.,.4,1.6))).get(sys.argv[1],((0,0,1.6),));print('ince',a9_yuz_yonu.ince(ob,NK),flush=True) if YN else None;AR=a9_yuz_yonu.denetle(ob,NK);print('ARKA YUZ %.3f'%AR[0],AR[1],flush=True);sys.exit('TERS DUVAR VAR, PISMEDI') if AR[0]>.02 else None;_V=__import__('mathutils').Vector;_T=__import__('mathutils.bvhtree',fromlist=['BVHTree']).BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get());_I=ob.matrix_world.inverted();sys.exit('TAVAN YOK, PISMEDI') if any(_T.ray_cast(_I@_V(q_),_V((0,0,1)),30.)[0] is None for q_ in NK) else print('tavan var',flush=True);sys.exit() if NE=='denetle' else None;m=ob.data.materials[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_%s_Esya.png'%AD);x.image.alpha_mode='CHANNEL_PACKED';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';L(u.outputs[0],x.inputs[0])
b=t.nodes.new('ShaderNodeBsdfPrincipled' if NE=='bak' else 'ShaderNodeBsdfDiffuse');L(x.outputs[0],b.inputs[0]);e=t.nodes.new('ShaderNodeEmission');L(x.outputs[0],e.inputs[0])
if NE=='bak': L(x.outputs[1],b.inputs['Roughness'])
KBR=K+'T_%s_Kabart.png'%AD
if NE in('bak','yansi') and os.path.exists(KBR):      # kabartı ve metal: oyundaki malzemenin karşılığı
    if NE=='yansi': b=t.nodes.new('ShaderNodeBsdfPrincipled');L(x.outputs[0],b.inputs[0]);L(x.outputs[1],b.inputs['Roughness'])
    k9=t.nodes.new('ShaderNodeTexImage');k9.image=bpy.data.images.load(KBR);k9.image.colorspace_settings.name='Non-Color';L(u.outputs[0],k9.inputs[0]);s9=t.nodes.new('ShaderNodeSeparateColor');L(k9.outputs[0],s9.inputs[0]);i9=t.nodes.new('ShaderNodeInvert');L(s9.outputs[1],i9.inputs[1]);c9=t.nodes.new('ShaderNodeCombineColor');L(s9.outputs[0],c9.inputs[0]);L(i9.outputs[0],c9.inputs[1]);c9.inputs[2].default_value=1.;n9=t.nodes.new('ShaderNodeNormalMap');n9.uv_map='UV0';L(c9.outputs[0],n9.inputs['Color']);L(n9.outputs[0],b.inputs['Normal'])
    m9=t.nodes.new('ShaderNodeMath');m9.operation='MULTIPLY';m9.inputs[1].default_value=2.;L(s9.outputs[2],m9.inputs[0]);m8=t.nodes.new('ShaderNodeMath');m8.operation='MULTIPLY';m8.use_clamp=True;L(m9.outputs[0],m8.inputs[0]);L(x.outputs[1],m8.inputs[1]);L(m8.outputs[0],b.inputs['Roughness'])
    q9=t.nodes.new('ShaderNodeMath');q9.operation='COMPARE';q9.inputs[1].default_value=.246;q9.inputs[2].default_value=.022;L(x.outputs[1],q9.inputs[0]);L(q9.outputs[0],b.inputs['Metallic']);bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
c=t.nodes.new('ShaderNodeMath');c.operation='LESS_THAN';L(x.outputs[1],c.inputs[0]);c.inputs[1].default_value=45/255;mx=t.nodes.new('ShaderNodeMixShader');L(c.outputs[0],mx.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(e.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
sun=bpy.data.lights.new('s','SUN');sun.angle=.012;sun.color=(1,.80,.56);so=bpy.data.objects.new('s',sun);sc.collection.objects.link(so);so.rotation_euler=(Vector(o_['gunes']) if 'gunes' in o_ else Matrix.Rotation(math.radians(-o_['yaw']),3,'Z')@Vector((-.69,-.69,-.21))).to_track_quat('-Z','Y').to_euler()
if AD=='MG': bpy.ops.mesh.primitive_plane_add(size=90,location=(0,0,-.06));gz=bpy.data.materials.new('g');gz.use_nodes=True;gz.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.10,.15,.05,1);bpy.context.object.data.materials.append(gz)
if AD in('FI','YE'): bpy.ops.mesh.primitive_plane_add(size=1,location=(.3,4.,2.62));bpy.context.object.scale=(16.1,10.1,1);bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.16));gz=bpy.data.materials.new('g');gz.use_nodes=True;gz.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.12,.17,.06,1);bpy.context.object.data.materials.append(gz)      # geniş saçak ve bahçe
LO=[]
for X,y,*ek in json.load(open('/tmp/t/%s_isik.json'%sys.argv[1])): l=bpy.data.lights.new('f','AREA');l.shape='RECTANGLE';l.size,l.size_y=o_['boy'][1],o_['boy'][0];l.color=o_['renk'];q=bpy.data.objects.new('f',l);sc.collection.objects.link(q);q.location=(X,y,ek[0] if ek else o_['z']);l['pay']=ek[1] if ek else 1.;LO.append(l)            # ek: kendi yüksekliği ve gücün payı
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;nt=sc.world.node_tree;W=nt.nodes['Background'];g_=nt.nodes.new('ShaderNodeTexCoord');s_=nt.nodes.new('ShaderNodeSeparateXYZ');r_=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(g_.outputs['Generated'],s_.inputs[0]);nt.links.new(s_.outputs[2],r_.inputs[0]);nt.links.new(r_.outputs[0],W.inputs[0]);r_.color_ramp.elements[0].position=0.;r_.color_ramp.elements[0].color=(.20,.23,.15,1);r_.color_ramp.elements[1].position=.02;r_.color_ramp.elements[1].color=(.95,.92,.86,1);q=r_.color_ramp.elements.new(.5);q.color=(.42,.60,.92,1)   # yer yeşili, ufuk, gök
def kur(g,la): sun.energy=(14. if AD in('EI','EU') else 9.)*g;W.inputs[1].default_value=(4.2 if AD in('EI','EU') else 1.5)*g;[setattr(l,'energy',o_['guc']*la*l['pay']) for l in LO];e.inputs[1].default_value=(1.6 if NE=='bak' else .4)*la
sc.render.engine='CYCLES';sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=6;sc.cycles.use_denoising=False;sc.cycles.sample_clamp_indirect=6.
if NE=='bak':
    import cv2;cik,mod,VW=sys.argv[3:6];kur(1. if mod!='lamba' else 0.,1. if mod!='gun' else 0.);c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.cycles.samples=int(os.environ.get('OR','32'));sc.cycles.use_denoising=True;sc.render.resolution_x=int(os.environ.get("EN","960"));sc.render.resolution_y=int(os.environ.get("EN","960"))*9//16;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=float(os.environ.get('EV','0'));sc.render.image_settings.file_format='PNG';S=[]
    for i,v in enumerate(VW.split('|')): x_,y_,z_,yaw,eg,mm=map(float,v.split(','));c.lens=mm;q.location=(x_,y_,z_);q.rotation_euler=(math.radians(90+eg),0,math.radians(yaw-90));sc.render.filepath='/tmp/t/_a%d.png'%i;bpy.ops.render.render(write_still=True);S.append(cv2.imread(sc.render.filepath))
    if len(S)%2: S.append(S[-1]*0)
    cv2.imwrite(cik,np.vstack([np.hstack(S[i:i+2]) for i in range(0,len(S),2)]));sys.exit()
if NE=='yansi':      # odanın kendi yansıması: ortasından 360 derece iki resim (gök payı, lambalar); oyun krom, cila ve cam için bunu okur
    import cv2;w9,h9=512,256;nt.links.remove(W.inputs[0].links[0]);r2=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(s_.outputs[2],r2.inputs[0]);r2.color_ramp.elements[0].position=0.;r2.color_ramp.elements[0].color=(.22,.22,.20,1);r2.color_ramp.elements[1].position=.01;r2.color_ramp.elements[1].color=(1,1,1,1);nt.links.new(r2.outputs[0],W.inputs[0])
    c=bpy.data.cameras.new('c');c.type='PANO';c.panorama_type='EQUIRECTANGULAR';q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;q.location=o_['yansi'];q.rotation_euler=(math.radians(90),0,math.radians(-90));sc.render.resolution_x=w9;sc.render.resolution_y=h9;sc.cycles.samples=int(os.environ.get('OR','512'));sc.cycles.use_denoising=True;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sun.energy=0.
    for ad_ in('Gun','Lamba'):
        W.inputs[1].default_value=1. if ad_=='Gun' else 0.;[setattr(l,'energy',o_['guc']*l['pay'] if ad_=='Lamba' else 0.) for l in LO];e.inputs[1].default_value=.4 if ad_=='Lamba' else 0.;sc.render.filepath='/tmp/t/_y.exr';bpy.ops.render.render(write_still=True);im=bpy.data.images.load('/tmp/t/_y.exr',check_existing=False);im.colorspace_settings.name='Non-Color';z=np.empty(w9*h9*4,np.float32);im.pixels.foreach_get(z);z=z.reshape(h9,w9,4)[::-1,:,:3];bpy.data.images.remove(im)
        print('yansi',ad_,'ort %.4f'%z.mean(),'yuzdelik',np.round(np.percentile(z,[5,50,95,99.5]),4),flush=True);cv2.imwrite(K+'T_%s_Yansi%s.png'%(AD,ad_),(np.sqrt(np.clip(z[:,:,::-1]/2,0,1))*255+.5).astype('uint8'))
    sys.exit()
import cv2;exec(open(R+'Tools/a9_oidn.py').read().split('if __name__')[0]);kk=lambda a:np.sqrt(np.clip(a/4,0,1));B_=2048;me=ob.data
sc.cycles.samples=int(sys.argv[3]) if len(sys.argv)>3 else 48;sc.render.bake.use_pass_color=False;bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
l=me.uv_layers.new(name='UV1');me.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0005);(bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0008,area_weight=.3,scale_to_bounds=False) if not YN else (bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=0.,area_weight=.3,correct_aspect=False,scale_to_bounds=False),bpy.ops.uv.select_all(action='SELECT'),bpy.ops.uv.average_islands_scale(),bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=.0011,shape_method='AABB')));bpy.ops.object.mode_set(mode='OBJECT');print('uv %.0f sn'%(time.time()-t0),flush=True)
if YN: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))      # yuvarlak eşya yuvarlak ışık alır
li=bpy.data.images.new('LM',B_,B_,float_buffer=True);li.colorspace_settings.name='Non-Color';i=t.nodes.new('ShaderNodeTexImage');i.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';L(u.outputs[0],i.inputs[0]);t.nodes.active=i;S=[]
# Hareketli parçalar (parca.json): ışık açılımı ortaktır; oda parçalar yokken, parçalar hem kapalı hem açık durumda pişer ve aydınlık olan alınır (çekmecenin içi kara kalmasın)
PJ=json.load(open(K+'parca.json')) if os.path.exists(K+'parca.json') else [];PO={}
if PJ:
    for n_,p_ in enumerate(PJ,1):
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;at=me.attributes['parca'];v_=np.zeros(len(me.polygons),np.int32);at.data.foreach_get('value',v_)
        me.polygons.foreach_set('select',v_==n_);me.vertices.foreach_set('select',np.zeros(len(me.vertices),bool));me.edges.foreach_set('select',np.zeros(len(me.edges),bool));me.polygons.foreach_set('select',v_==n_);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE');bpy.ops.mesh.separate(type='SELECTED');bpy.ops.object.mode_set(mode='OBJECT')
        y_=[o9 for o9 in bpy.context.selected_objects if o9 is not ob];y_[0].name='P_'+p_['ad'];PO[p_['ad']]=y_[0]
    print('parça',len(PO),'%.0f sn'%(time.time()-t0),flush=True)
def poz(ac):
    for p_ in PJ:
        o9=PO[p_['ad']];m_=Vector(p_['m']);e_=Vector(p_['e']).normalized()
        if not ac or p_['tur'] not in('Kapi','Kapak','Firin','Kayan','Cekmece'): o9.matrix_world=Matrix.Identity(4)
        elif p_['tur'] in('Kayan','Cekmece'): o9.matrix_world=Matrix.Translation(e_*p_['mik'])
        else: o9.matrix_world=Matrix.Translation(m_)@Matrix.Rotation(math.radians(p_['mik']),4,e_)@Matrix.Translation(-m_)
    bpy.context.view_layer.update()
def pisir1(L_):
    bpy.ops.object.select_all(action='DESELECT');[o9.select_set(True) for o9 in L_];bpy.context.view_layer.objects.active=L_[0];sc.render.bake.use_clear=True;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=0);a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);return a.reshape(B_,B_,4)[::-1,:,:3].copy()
def yay(a,n=4):      # boş dokucukları komşularının ortalamasıyla doldurur
    for _ in range(n):
        d=(a.sum(2)>1e-6).astype(np.float32);t_=cv2.blur(a*d[...,None],(3,3));w=cv2.blur(d,(3,3));h=(d==0)&(w>0);a[h]=t_[h]/w[h][:,None]
    return a
def pisir():
    if not PJ: bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4,margin_type='EXTEND');a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);return a.reshape(B_,B_,4)[::-1,:,:3].copy()
    su=[PO[p_['ad']] for p_ in PJ if p_['tur']=='Su'];Q=[o9 for o9 in PO.values()];KP=[o9 for o9 in Q if o9 not in su]
    for o9 in Q: o9.hide_render=True
    a=pisir1([ob]);print('oda %.0f sn'%(time.time()-t0),flush=True)
    for o9 in KP: o9.hide_render=False
    def tek(ac):      # parçalar tek nesne olarak pişer (44 ayrı pişirme 160 saniye boşuna kurulumdu)
        poz(ac);Y9=[]
        for o9 in KP: k=o9.copy();k.data=o9.data.copy();sc.collection.objects.link(k);k.data.transform(o9.matrix_world);k.matrix_world=Matrix.Identity(4);k.parent=None;Y9.append(k);o9.hide_render=True
        bpy.ops.object.select_all(action='DESELECT');[k.select_set(True) for k in Y9];bpy.context.view_layer.objects.active=Y9[0];bpy.ops.object.join();j9=bpy.context.view_layer.objects.active;r9=pisir1([j9]);bpy.data.objects.remove(j9)
        for o9 in KP: o9.hide_render=False
        poz(False);return r9
    b=tek(False);c=tek(True);b=np.maximum(b,c);print('parçalar %.0f sn'%(time.time()-t0),flush=True)
    d=b.sum(2)>1e-6;a[d]=b[d];return yay(a)
if YN:      # her saatin ışığı: R göğün payı (açık ufukta 1), G ve B sabah ve ikindi güneşinin yalnız SEKEN payı (doğrudanını oyundaki güneş verir), A lambalar
    import re as _re;K1={}
    def gok1():
        nt.links.remove(W.inputs[0].links[0]);r2=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(s_.outputs[2],r2.inputs[0]);r2.color_ramp.elements[0].position=0.;r2.color_ramp.elements[0].color=(0,0,0,1);r2.color_ramp.elements[1].position=.004;r2.color_ramp.elements[1].color=(1,1,1,1);nt.links.new(r2.outputs[0],W.inputs[0])
    for (x_,w_,z_,h_,y_,yan_,d_) in o_['yeni']['kapi']:      # pencereler göğün girdiği kapılardır (portal): aynı örnekle çok daha az gürültü.  yan_: pencere yan duvarda (x_ ile y_ yer değiştirir)
        pl=bpy.data.lights.new('portal','AREA');pl.shape='RECTANGLE';pl.size=w_;pl.size_y=h_;pl.cycles.is_portal=True;po=bpy.data.objects.new('portal',pl);po.location=(y_,x_,z_) if yan_==1 else (x_,y_,z_);po.rotation_euler=Vector((d_,0,0) if yan_==1 else (0,d_,0)).to_track_quat('-Z','Z').to_euler() if yan_!=2 else (0,0,0);sc.collection.objects.link(po)
    for f_ in o_['yeni'].get('dis',()):      # binanın kendi kabuğu ve önündeki yer: saçak gölge verir, beton ışığı içeri sektirir
        b_=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+f_+'.fbx');d9=[x_ for x_ in bpy.data.objects if x_ not in b_ and x_.type=='MESH'][0];g9=bpy.data.materials.new('dis');g9.use_nodes=True;g9.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.42,.42,.40,1);d9.data.materials.clear();d9.data.materials.append(g9);d9.location.z-=.03;d9['dis']=1      # temelin üstü odanın zeminiyle aynı kottaydı: zemin simsiyah pişiyordu (28 Aralık 13:27)
    gok1();sun.color=(1,1,1);sun.angle=.03;_p0=pisir1
    def sekme(yon,ince=.09,kaba=.55,enc=420,enk=260):      # güneşin sekmesi: ışınların değdiği yerlere küçük yayıcı ışıklar konur. Rastgele ışınla aranınca lekelenen yama, burada her örnekte görülür
        rg9=np.random.default_rng(7);d=Vector(yon).normalized();u=d.cross(Vector((0,0,1))).normalized();v=u.cross(d);I9=(t.nodes[x.name].image);w9_,h9_=I9.size;px=np.empty(w9_*h9_*4,np.float32);I9.pixels.foreach_get(px);px=px.reshape(h9_,w9_,4);dg=bpy.context.evaluated_depsgraph_get()
        B9=[ob.matrix_world@Vector(c) for c in ob.bound_box];IC=[];DS=[]
        for ad9,adm,pay in(('ic',ince,0.),('dis',kaba,7.)):
            U_=[c.dot(u) for c in B9];V_=[c.dot(v) for c in B9];o0=min(c.dot(d) for c in B9)-30.
            for a in np.arange(min(U_)-pay,max(U_)+pay,adm):
                for b in np.arange(min(V_)-pay,max(V_)+pay,adm):
                    k=u*(a+rg9.uniform(0,adm))+v*(b+rg9.uniform(0,adm))+d*o0;hit,loc,nor,ix,o9,_=sc.ray_cast(dg,k,d)
                    if not hit: continue
                    ds='dis' in o9
                    if ds!=(ad9=='dis'): continue
                    if nor.dot(d)>0: nor=-nor
                    if ds: al=.42
                    else:
                        me9=o9.data;pl=me9.polygons[ix];uu=me9.uv_layers['UV0'].data;c=np.mean([uu[l].uv[:] for l in pl.loop_indices],0);X9,Y9=int(c[0]%1*(w9_-1)),int(c[1]%1*(h9_-1));q9=px[max(0,Y9-6):Y9+7,max(0,X9-6):X9+7,:3].mean((0,1));al=float((q9**2.2).dot([.33,.34,.33])) if I9.colorspace_settings.name=='sRGB' else float(q9.mean())
                    (DS if ds else IC).append((loc+nor*.02,nor,math.pi*adm*adm*al))
        LY=[]
        for L9,en,by in((IC,enc,.10),(DS,enk,.5)):
            if not L9: continue
            tp=sum(l[2] for l in L9);sc9=L9 if len(L9)<=en else [L9[i] for i in rg9.choice(len(L9),en,False)];cr=tp/max(sum(l[2] for l in sc9),1e-9)
            for loc,nor,gc in sc9: l=bpy.data.lights.new('sek','AREA');l.shape='DISK';l.size=by;l.energy=gc*cr;q=bpy.data.objects.new('sek',l);sc.collection.objects.link(q);q.location=loc;q.rotation_euler=nor.to_track_quat('Z','Y').to_euler();q.rotation_euler=(-nor).to_track_quat('-Z','Y').to_euler() if 0 else nor.to_track_quat('-Z','Y').to_euler();LY.append(q)
        print('sekme: iç %d, dış %d isabet, %d ışık'%(len(IC),len(DS),len(LY)),flush=True);return LY
    def pisir1(L_,yalniz=False):
        bpy.ops.object.select_all(action='DESELECT');[o9.select_set(True) for o9 in L_];bpy.context.view_layer.objects.active=L_[0];sc.render.bake.use_clear=True;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'INDIRECT'} if SEK else {'DIRECT','INDIRECT'},margin=0);a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);return a.reshape(B_,B_,4)[::-1,:,:3].copy()
    KN=[]
    for ad_,yon in(('gok',None),('dogu',o_['yeni']['dogu']),('bati',o_['yeni']['bati']),('lamba',None)):
        SEK=False;W.inputs[1].default_value=1. if ad_=='gok' else 0.;sun.energy=0.;LY=sekme(yon) if yon else [];[setattr(l,'energy',o_['guc']*l['pay'] if ad_=='lamba' else 0.) for l in LO];e.inputs[1].default_value=.4 if ad_=='lamba' else 0.
        a=pisir();[bpy.data.objects.remove(q) for q in LY];d=a.sum(2)>1e-7;v=a.dot([.33,.34,.33])[d];print(ad_,'yüzdelik',np.round(np.percentile(v,[2,20,50,80,98]),4),'dolu %.2f'%d.mean(),'%.0f sn'%(time.time()-t0),flush=True)
        KN.append(a.dot([.33,.34,.33]).astype('f'))
    kk1=lambda a,ust:np.sqrt(np.clip(a/ust,0,1));np.save('/tmp/t/%s_isik.npy'%sys.argv[1],np.stack(KN))
    YE_SON=True
for gu,la in((1,0),(0,1)) if not YN else ():
    kur(gu,la);a=pisir();d=a.sum(2)>1e-6
    if gu and 'kazanc' in o_: a=4.*(1.-np.exp(-a*o_['kazanc']/4.))      # göz içeriye alışır: gündüz odası karanlık görünmez, güneş lekesi yumuşak doyar
    if not d.any(): S.append(kk(a));print('gün girmeyen oda',flush=True);continue
    print('yüzdelik',np.round(np.percentile(a[d].mean(1),[2,20,50,80,98]),3),'dolu %.2f'%d.mean(),'%.0f sn'%(time.time()-t0),flush=True)
    a=oidn(np.minimum(a,12.));h=(~d).astype('uint8');a8=np.dstack([cv2.inpaint((kk(a[...,k])*255).astype('uint8'),cv2.dilate(h,None)*0+h,3,cv2.INPAINT_TELEA) for k in range(3)]) if 0 else kk(a);S.append(a8)
if not YN: cv2.imwrite(K+'T_%s_Isik.png'%AD,(np.dstack([S[0][:,:,::-1],(S[1]**2).dot([.33,.34,.33])**.5])*255+.5).astype('uint8'))
for ad_,o9 in PO.items():
    p_=next(p for p in PJ if p['ad']==ad_);o9.data.transform(Matrix.Scale(100,4)@Matrix.Translation(-Vector(p_['m'])));bpy.ops.object.select_all(action='DESELECT');o9.select_set(True);bpy.context.view_layer.objects.active=o9
    bpy.ops.export_scene.fbx(filepath=K+'SM_%s_%s.fbx'%(AD,ad_),use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
me.transform(Matrix.Scale(100,4));bpy.ops.export_scene.fbx(filepath=K+'SM_%s_Oda.fbx'%AD,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti %.0f sn'%(time.time()-t0))
if YN: import subprocess;subprocess.run(['python3',R+'Tools/a9_isik_duzelt.py',K,'/tmp/t/%s_isik.npy'%sys.argv[1],K+'T_%s_Isik.png'%AD,'SM_%s_'%AD],check=True)
