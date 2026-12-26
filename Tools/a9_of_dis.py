# ARŞİV OFİSİNİN CEPHESİ: görev kontrol binasının batı yüzüne eklenmiş alçak kanat, caddeye bakar -> Paket/Arsiv/SM_OF_Dis.fbx, Paket/Dis/T_DV_Arsiv.png.   python3 Tools/a9_of_dis.py [bak]
# Eksen odanınkidir (a9_of_arsiv.py): +X cadde, sıfır odanın ortası; pencere ve kapı içeridekiyle aynı yerdedir. Oda dünyada (58,9; 104), 180 derece dönük; kulenin yüzü yerelde x=2,4.
import sys
BAK='bak' in sys.argv;k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("S_=4096","S_=1024").replace("Paket/Atesleme/","Paket/Arsiv/"))
S_=1024;Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(120,128,122,170);k1=open('/home/claude/aether9/Tools/a9_mh_garaj.py',encoding='utf-8').read();n1=lambda h,w,s:gur(h,w,s,1.)[...,0]
exec(k1[k1.index("def ncd("):k1.index("def damga(")]);exec(k0[k0.index("def yuzey(ad"):k0.index("n1=lambda")])
N=508;yy,xx=np.mgrid[:N,:N].astype('f')                                    # 1,6 m boyalı briket: krem, altı nane yeşili kuşaksız; saçak altında su izi
rw=np.floor(yy/N*8);d_=np.minimum(np.minimum((yy/N*8)%1,1-(yy/N*8)%1)*.2,np.minimum((xx/N*4+.5*(rw%2))%1,1-(xx/N*4+.5*(rw%2))%1)*.4);fu=np.exp(-(d_/.0075)**2)
t=np.float32((176,212,214))[None,None]*(1+.035*ncd(N,N,50)+.03*ncd(N,N,1.1)+.03*ncd(N,N,5)-.17*fu)[...,None];ak=np.clip(ncd(N,N,60,4)-1.3,0,2)*.16*np.clip(1.2-yy/N,0,1);t=t*(1-ak[...,None])+np.float32((86,112,120))*ak[...,None];yuzey('briket',2,2,N,N,t,165)
bt=np.float32((146,156,158))[None,None]*(1+.05*ncd(N,250,40)+.03*ncd(N,250,1.2)+.03*ncd(N,250,8))[...,None];yuzey('beton',514,2,250,N,bt,190)
def cam(d,e,k):                                                             # koyu cam, arkasında jaluzi, üstünde gök yansıması
    [d.rectangle([0,j,250,j+5],fill=(134,132,118)) for j in range(0,170,10)];d.rectangle([0,170,250,300],fill=(34,40,42));d.rectangle([150,196,214,206],fill=(96,176,110));d.polygon([(0,300),(150,0),(210,0),(60,300)],fill=(96,110,116))
cizim('cam',768,2,250,300,(38,44,46),cam,56)
def lev(d,e,k): d.rectangle([6,6,693,103],outline=(226,222,206),width=4);d.text((350,42),'RECORDS',font=Fk(58),fill=(232,228,212),anchor='mm');d.text((350,85),'CAPE HALCYON SPACE CENTER',font=Fk(18),fill=(222,176,70),anchor='mm')
cizim('levha',2,514,700,110,(38,78,72),lev,150)
def iade(d,e,k): [d.text((130,h),s,font=Fk(b),fill=(60,40,30),anchor='mm') for s,h,b in(('TAPE RETURNS',30,26),('REWOUND, PLEASE.',66,18),('IF NOT, KNOCK FIRST.',96,18))];d.rectangle([4,4,255,115],outline=(120,40,30),width=3)
cizim('iade',706,514,260,120,(214,208,188),iade,150)
def kapi(d,e,k): d.polygon([(0,150),(70,0),(100,0),(30,150)],fill=(58,68,72));d.text((60,30),'JOAN HALE',font=Fk(15),fill=(230,196,104),anchor='mm');d.text((60,52),'RECORDS',font=Fk(12),fill=(230,196,104),anchor='mm')
cizim('kapicam',768,306,120,150,(36,42,44),kapi,56)
for i,(ad,c,p,as_) in enumerate((('beyaz',(214,212,198),140,.3),('ahsap',(116,74,44),140,.1),('gri',(116,126,124),150,.3),('koyu',(48,52,52),160,0),('pirinc',(170,128,58),90,.1),('kirmizi',(166,60,40),170,.2),('yesil',(60,96,46),190,0),('sut',(236,226,196),110,0))): koy(ad,c,(i%4)*254,640+(i//4)*192,250,188,p,as_,.05,None)
cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/T_DV_Arsiv.png',A)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/1024,(y+k+min(max(b,0),1)*(h-2*k))/1024)
HX,HY,W0,W1,Z0,Z1,KY,KW=2.9,3.6,-1.55,2.75,.98,2.45,-2.7,.95;XF=HX+.18;ZT=3.02;res=lambda ad,p:q(p,[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
def duvar(o,u,L,z0,z1):                                                    # 1,6 m'lik parçalar; derz dünya yüksekliğine oturur
    o,u=np.float64(o),np.float64(u);a=0.
    while a<L-1e-6:
        b=min(a+1.6-(a%1.6),L);z=z0
        while z<z1-1e-6:
            c=min(z+1.6-(z%1.6),z1);P=[(*(o+u*s)[:2],h) for s,h in((a,z),(b,z),(b,c),(a,c))];uv=lambda s,h:bol('briket',(s-math.floor(a/1.6)*1.6)/1.6,1-(h-math.floor(z/1.6+1e-6)*1.6)/1.6);q(P,[uv(a,z),uv(b,z),uv(b,c),uv(a,c)]);z=c
        a=b
X1=1.25
for y0,y1,z0,z1 in((-HY,KY-KW/2,0,ZT),(KY-KW/2,KY+KW/2,2.12,ZT),(KY+KW/2,W0,0,ZT),(W0,W1,0,Z0),(W0,W1,Z1,ZT),(W1,HY,0,ZT)): duvar((XF,y0,0),(0,1,0),y1-y0,z0,z1)
duvar((X1,-HY,0),(1,0,0),XF-X1,0,ZT);duvar((XF,HY,0),(-1,0,0),XF-X1,0,ZT)
for (ay,by,az,bz) in((W0,W1,Z0,Z1),(KY-KW/2,KY+KW/2,0,2.12)):              # doğrama derinliği
    x=XF-.10;C=[(ay,az),(by,az),(by,bz),(ay,bz)]
    for (a,b),(c,d) in zip(C,C[1:]+C[:1]): res('beyaz',[(x,a,b),(XF,a,b),(XF,c,d),(x,c,d)][::-1])
for i in range(3):
    a=W0+(W1-W0)*i/3;b=a+(W1-W0)/3
    for j in range(2): m=(a+b)/2;res('cam',[(XF-.10,(a,m)[j],Z0),(XF-.10,(m,b)[j],Z0),(XF-.10,(m,b)[j],Z1),(XF-.10,(a,m)[j],Z1)])
    [ku((XF-.08,a+(b-a)*k/3,(Z0+Z1)/2),(.04,.028,Z1-Z0),'gri') for k in(1,2)];[ku((XF-.08,(a+b)/2,Z0+(Z1-Z0)*k/4),(.04,b-a,.028),'gri') for k in range(5)]
[ku((XF-.07,W0+(W1-W0)*i/3,(Z0+Z1)/2),(.08,.09,Z1-Z0),'beyaz') for i in range(4)];ku((XF+.05,(W0+W1)/2,Z0-.03),(.22,W1-W0+.20,.06),'beton')
x=XF-.09;[ku((x+.03,KY+s*(KW/2-.03),1.06),(.12,.06,2.12),'beyaz') for s in(1,-1)];ku((x+.03,KY,2.09),(.12,KW,.06),'beyaz');ku((x,KY,.50),(.045,KW-.12,.96),'ahsap');[ku((x,KY+s*.365,1.50),(.045,.10,1.06),'ahsap') for s in(1,-1)];ku((x,KY,2.00),(.045,.83,.10),'ahsap');res('kapicam',[(x+.01,KY-.32,.98),(x+.01,KY+.32,.98),(x+.01,KY+.32,1.95),(x+.01,KY-.32,1.95)])
tor((x+.02,KY+.36,1.0),(1,0,0),[(0,.032),(.03,.013),(.05,.030),(.075,.022)],'pirinc',14);ku((x+.03,KY,.12),(.01,KW-.18,.18),'pirinc')
# ince beton saçak, damlalık, iki ince direk, levha, opal lamba
ku((XF+.45,0,ZT+.02),(1.30,2*HY+.30,.14),'beton');ku((XF+1.11,0,ZT+.02),(.03,2*HY+.34,.20),'beyaz');ku((2.15,0,ZT+.10),(2.0,2*HY+.1,.05),'koyu');[boru([(XF+.95,y,-.05),(XF+.95,y,ZT-.04)],.028,'beyaz',10) for y in(-HY+.12,HY-.12)]
ku((XF+.03,KY+.02,2.62),(.05,1.62,.28),'koyu');res('levha',[(XF+.058,KY-.78,2.495),(XF+.058,KY+.82,2.495),(XF+.058,KY+.82,2.745),(XF+.058,KY-.78,2.745)]);tor((XF+.42,KY,ZT-.05),(0,0,-1),[(0,.07,'koyu'),(.04,.07,'koyu'),(.05,.10,'sut'),(.12,.13,'sut'),(.19,.10,'sut'),(.22,.02,'sut')],'sut',18)
# basamak, paspas, bant iade kutusu, bank, saksı
ku((XF+.55,0,-.03),(1.15,2*HY+.1,.10),'beton');ku((XF+.45,KY,.028),(.55,.80,.02),'koyu')
ku((XF+.11,KY+.82,1.08),(.22,.36,.34),'yesil');ku((XF+.115,KY+.82,1.27),(.25,.40,.03),'koyu');ku((XF+.222,KY+.82,1.18),(.006,.28,.035),'koyu');res('iade',[(XF+.226,KY+.67,.945),(XF+.226,KY+.97,.945),(XF+.226,KY+.97,1.08),(XF+.226,KY+.67,1.08)])
for i in range(4): ku((XF+.30+.10*i,.9,.47),(.085,1.70,.035),'ahsap')
for i in range(3): ku((XF+.225-.012*i,.9,.60+.11*i),(.03,1.70,.085),'ahsap')
[ku((XF+dx_,.9+s*.70,.23),(.05,.06,.46),'koyu') for s in(1,-1) for dx_ in(.28,.60)];[ku((XF+.42,.9+s*.70,.43),(.40,.05,.04),'koyu') for s in(1,-1)]
def saksi(y,r):
    tor((XF+.42,y,.02),(0,0,1),[(0,r*.70),(r*1.5,r),(r*1.62,r*1.08),(r*1.78,r*1.08),(r*1.78,r*.92),(r*1.6,r*.90,'koyu')],'kirmizi',18)
    for i in range(16): a=i*2.4;u=.32+.10*(i%3);z=.02+r*1.6;P=[(XF+.42+math.cos(a)*u*s,y+math.sin(a)*u*s,z+h) for s,h in((0,0),(.35,.26),(.75,.34),(1,.18))];boru(P,.012,'yesil',4)
saksi(-1.85+.08,.17);saksi(3.15,.20)
print('dış üçgen',sum(len(f)-2 for f in F));bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_OF_Dis');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('DV_Arsiv'))
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.005)
for e_ in b.edges: e_.smooth=len(e_.link_faces)==2 and e_.calc_face_angle(0)<math.radians(35)
for f in b.faces: f.smooth=True
b.to_mesh(me);b.free();o=bpy.data.objects.new('SM_OF_Dis',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_OF_Dis.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
if BAK:
    from mathutils import Vector
    sc=bpy.context.scene;o.scale=(.01,)*3;im=bpy.data.images.load('/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/T_DV_Arsiv.png');im.alpha_mode='CHANNEL_PACKED';m=me.materials[0];m.use_nodes=True;t=m.node_tree;x=t.nodes.new('ShaderNodeTexImage');x.image=im;b=t.nodes['Principled BSDF'];t.links.new(x.outputs[0],b.inputs[0]);t.links.new(x.outputs[1],b.inputs['Roughness'])
    l=bpy.data.lights.new('s','SUN');l.energy=3.;l.angle=.01;w=bpy.data.objects.new('s',l);sc.collection.objects.link(w);w.rotation_euler=(math.radians(48),0,math.radians(120));sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.45,.6,.85,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.7
    c=bpy.data.cameras.new('c');c.lens=26;w=bpy.data.objects.new('c',c);sc.collection.objects.link(w);sc.camera=w;w.location=(8.6,-3.4,1.65);w.rotation_euler=(Vector((3.,-.1,1.5))-w.location).to_track_quat('-Z','Y').to_euler();sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x=1200;sc.render.resolution_y=675;sc.view_settings.view_transform='Standard';sc.render.filepath='/tmp/ofd.png';bpy.ops.render.render(write_still=True)
