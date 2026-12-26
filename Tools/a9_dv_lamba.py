# Üssün sokak lambaları: 1960'ların cıva buharlı "kobra başı" armatürü -> Paket/Dis/SM_DV_{Lamba,LambaKol}.fbx + T_DV_Lamba.png.   python3 Tools/a9_dv_lamba.py [bak]
# Eksen: sıfır direğin dibi, kol +X'e uzanır. Lamba: 7,6 m alüminyum direk; LambaKol: ahşap elektrik direğine takılan kol (z=6,9). Mercek merkezi (2,35; 7,52) ve (2,45; 7,28).
# Kumaş: dokunun alt beşte biri mercektir, gün ağarmadan önce yanar (a9_tn_kur.py). Gerçek ışık: A9ExpeditionStreet.cpp, yalnız yakındaki beş lamba.
import sys
BAK='bak' in sys.argv;k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("S_=4096","S_=1024").replace("Paket/Atesleme/","Paket/Dis/"))
S_=512;Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(150,154,152,150)
def yz(ad,x,y,w,h,t,p): A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
G=lambda h,w,s,g:gur(h,w,s,g)
t=np.float32((158,162,160))[None,None]*(1+.06*gur(400,250,9.,1.)+.05*gur(400,250,1.2,1.));m=np.clip(gur(400,250,22.,1.)[...,:1]-1.0,0,1)*.35;t=t*(1-m)+np.float32((96,112,122))*m;yz('direk',0,0,250,400,t,140)
for i,(ad,c,p) in enumerate((('bas',(150,156,152),120),('koyu',(64,68,70),160),('beyaz',(214,216,206),130),('kirmizi',(40,44,150),130))): yz(ad,256+(i%2)*126,(i//2)*202,122,198,np.float32(c)[None,None]*(1+.06*gur(198,122,8.,1.)+.03*gur(198,122,1.,1.)),p)
yy,xx=np.mgrid[:100,:512].astype('f');yz('mercek',0,412,512,100,np.float32((236,240,226))[None,None]*(1-.10*((np.sin(xx*.35)*.5+.5)**4)[...,None]),60);cv2.imwrite(K+'T_DV_Lamba.png',A)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/S_,(y+k+min(max(b,0),1)*(h-2*k))/S_)
def bas(x,z):                                                              # kobra başı: arkası ince, önü geniş, altında cam çanak
    n=12;K_=((-.42,.045,.05,.0),(-.30,.075,.075,.01),(-.10,.135,.095,.02),(.12,.165,.10,.02),(.28,.15,.085,.012),(.36,.09,.05,.0));R=[]
    for dx,hw,up,al in K_: R.append([(x+dx,hw*math.cos(a),z+.03+(up*math.sin(a) if math.sin(a)>0 else al*math.sin(a))) for a in np.arange(n)*2*math.pi/n])
    for r0,r1 in zip(R,R[1:]): [q([r0[i],r0[(i+1)%n],r1[(i+1)%n],r1[i]][::-1],[bol('bas',*t) for t in((0,0),(1,0),(1,1),(0,1))]) for i in range(n)]
    [q([(x+.36,0,z+.03),R[-1][i],R[-1][(i+1)%n],(x+.36,0,z+.03)][::-1][:3],[bol('bas',.5,.5)]*3) for i in range(n)] if 0 else None
    for r_,d_,r2,d2 in((.135,.0,.120,.055),(.120,.055,.075,.095),(.075,.095,.0,.108)):
        for i in range(14): a,b=2*math.pi*i/14,2*math.pi*(i+1)/14;f=lambda r,a_,d:(x+.10+1.35*r*math.cos(a_),r*math.sin(a_),z+.012-d);q([f(r_,a,d_),f(r2,a,d2),f(r2,b,d2),f(r_,b,d_)][::-1],[bol('mercek',*t) for t in((0,0),(0,1),(1,1),(1,0))])
    tor((x-.12,0,z+.12),(0,0,1),[(0,.035),(.05,.035),(.065,.028)],'koyu',10)        # ışıkölçer
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('DV_Lamba'))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.005);bmesh.ops.recalc_face_normals(b,faces=b.faces)
    for e_ in b.edges: e_.smooth=len(e_.link_faces)==2 and e_.calc_face_angle(0)<math.radians(38)
    for f in b.faces: f.smooth=True
    b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in F));V.clear();F.clear();U.clear()
ku((0,0,.02),(.34,.34,.05),'direk');[tor((sx*.12,sy*.12,.04),(0,0,1),[(0,.022),(.04,.022),(.05,.010)],'koyu',6) for sx in(1,-1) for sy in(1,-1)]
tor((0,0,.04),(0,0,1),[(0,.115),(.10,.100),(.35,.092),(3.8,.074),(7.4,.055),(7.46,.03)],'direk',12);ku((-.09,0,.62),(.03,.11,.22),'direk');ku((.098,0,1.55),(.012,.13,.16),'beyaz')
boru([(0,0,6.55),(.35,0,7.05),(.95,0,7.38),(1.55,0,7.52),(1.95,0,7.55)],.030,'direk',8);boru([(.03,0,7.42),(.95,0,7.40)],.014,'direk',6);bas(2.25,7.55);yaz('SM_DV_Lamba')
ku((.12,0,6.62),(.05,.10,.70),'koyu');boru([(.12,0,6.45),(.50,0,6.86),(1.2,0,7.16),(1.75,0,7.29),(2.05,0,7.31)],.030,'direk',8);boru([(.12,0,6.92),(1.1,0,7.12)],.012,'koyu',6);bas(2.35,7.31);yaz('SM_DV_LambaKol')
