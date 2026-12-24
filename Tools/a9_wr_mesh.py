# WORKS-11: üç bölmeli iç mekân (atölye, su ve hava, sera). Kabuk + makinelerin yerleri + pişmiş ışık.
# python3 Tools/a9_wr_mesh.py bak | pisir. Kabuğun ışığı dokuya, makinelerin ışığı altı yönlü örneğe (ambient cube) yazılır.
import sys,os,re,random,numpy as np
_a=sys.argv[:];sys.argv=['x'];exec(open('Tools/a9_pk_mesh.py').read().split("if __name__=='__main__':")[0]);sys.argv=_a
K='Kaynak_Varliklar/Atolye/';W,HH=290.,300.       # yarı genişlik, tavan
bpy.ops.wm.read_factory_settings(use_empty=True)
YER=[ # ad, x, y (duvar), yön, z, makine satırı
('WS_Workbench_Core',-215,-1,0,'MCH_WS_Workbench'),('WS_ElectronicsStation',0,-1,0,'MCH_WS_Electronics'),('WS_ToolDrawer_Stack',132,-1,0,''),('WS_SparePartsRack',252,-1,0,''),
('WS_MetalFab_Station',-245,1,0,'MCH_WS_MetalFab'),('WS_3DPrinter_Gen4',-96,1,0,'MCH_WS_3DPrinter'),('WS_RoboticsBay',52,1,0,'MCH_WS_RoboticsBay'),('WS_BatteryTester',190,1,0,''),('WS_Terminal_Blueprint',282,1,0,''),
('WT_StorageTank_Cyl',442,-1,0,''),('WT_RO_FiltrationSkid',592,-1,0,'MCH_WT_ROSkid'),('WT_CondensationUnit',738,-1,0,'MCH_WT_Condensation'),('WT_IceExtractor_Skid',930,-1,0,'MCH_WT_IceExtractor'),
('LS_ControlConsole',462,1,0,''),('LS_O2_Electrolysis',626,1,0,'MCH_LS_O2Electrolysis'),('LS_CO2_Scrubber',752,1,0,'MCH_LS_CO2Scrubber'),('LS_EmergencyO2_Rack',870,1,0,'MCH_LS_PressureReg'),('WT_Pump_Assembly',980,1,0,''),
('HY_VerticalRack_4Tier',1200,-1,0,'MCH_HY_VerticalRack'),('HY_VerticalRack_4Tier',1392,-1,0,''),('HY_VerticalRack_4Tier',1584,-1,0,''),('HY_NutrientTank',1722,-1,0,'MCH_HY_NutrientPump'),
('HY_SeedVault',1150,1,0,''),('HY_HarvestCounter',1290,1,0,''),('FD_Dehydrator',1420,1,0,'MCH_FD_Dehydrator'),('FD_Fridge_Freezer',1516,1,0,'MCH_FD_ColdStorage'),('FD_PrepCounter',1658,1,0,''),('FD_NutritionTerminal',1768,1,0,'')]
UST=[('WS_CRT_Diagnostic','WS_Workbench_Core',(-6,64,90),0),('WS_HandTools_Kit','WS_Workbench_Core',(14,14,90),90),('WS_SolderingRig','WS_ElectronicsStation',(12,-10,88),0),('HY_RootMonitor_Tray','HY_HarvestCounter',(4,-6,89),0),('FD_VacuumPacker','FD_PrepCounter',(2,56,89),0)]
kab=P()
def panel(x0,x1,s): # duvar panelleri: aralıklı levha, kaburga, alt koruma
    n=round((x1-x0)/120);d=(x1-x0)/n
    for i in range(n):
        c=x0+d*(i+.5);kab.kutu((c,s*(W+3),62),(d-2,6,118),'GRI',None,.9);kab.kutu((c,s*(W+3),182),(d-2,6,116),'BOYA',None,.9);[kab.viz((c+a*(d/2-5),s*W,z),(0,-s,0),1.1) for a in(-1,1) for z in(8,116,128,236)]
        m=M.Rotation(-s*.72,3,'X');kab.kutu((c,s*(W-20),266),(d-2,5,72),'BOYA',m,.9)
    for i in range(n+1): x=x0+d*i;kab.kutu((x,s*(W-3),122),(7,10,244),'KOYU',None,.8);kab.kutu((x,s*(W-27),268),(7,9,74),'KOYU',M.Rotation(-s*.72,3,'X'),.8)
for k in range(3):
    x0,x1=720*k-356,720*k+356;[panel(x0,x1,s) for s in(-1,1)];nx,ny=8,6;dx,dy=(x1-x0)/nx,2*W/ny
    for i in range(nx):
        for j in range(ny):                                                                      # zemin: orta yürüyüş ızgara, yanlar levha
            c=(x0+dx*(i+.5),-W+dy*(j+.5));kab.kutu((c[0],c[1],-2),(dx-1,dy-1,4),'KOYU' if j in(2,3) else 'GRI',None,.5)
            if j in(2,3): kab.res('IZGARA',(c[0],c[1],0),(0,0,1),(1,0,0),dx-6,dy-6,.15)
    for i in range(4):
        c=x0+(x1-x0)/4*(i+.5);d=(x1-x0)/4-2
        if k==0 and i==1:                                                                          # sökük panel: açıklık, kenar, üstte karanlık boşluk
            [kab.kutu((c,s*(W+15)/2+s*7,HH+3),(d,W-75,6),'BOYA',None,.9) for s in(-1,1)];kab.kutu((c,0,HH+34),(d,150,4),'KOYU');[kab.kutu((c+a*d/2,0,HH+18),(4,150,34),'KOYU') for a in(-1,1)];[kab.kutu((c,a*76,HH+18),(d,4,34),'KOYU') for a in(-1,1)];[kab.kutu((c-60+q*40,0,HH+26),(5,150,9),'CELIK') for q in range(4)]
        else: kab.kutu((c,0,HH+3),(d,2*W-90,6),'BOYA',None,.9)
    LT={(0,-1):(.3,.1,.5),(0,1):(.5,.1,.3),(1,-1):(.7,.1,.7),(1,1):(.1,.7,.7),(2,-1):(.1,.1,.5),(2,1):(.5,.1,.1)}
    for s in(-1,1):                                                                                # tavan: kablo kanalı, boru, lamba
        kab.kutu(((x0+x1)/2,s*150,HH-14),(x1-x0,26,3),'CELIK',None,.3);[kab.sil((x0,s*150+q*5,HH-10),(x1,s*150+q*5,HH-10),1.6,('SIYAH','TURUNCU','SIYAH','MAVI')[q+1],8) for q in(-1,0,1,2)];[kab.kutu((x0+60+i*118,s*150,HH-6),(3,30,14),'KOYU') for i in range(6)]
        for i in range(3):
            c=x0+118+i*238;kab.kutu((c,s*74,HH-6),(150,26,8),'KOYU',None,1.2);kab.e.yuz([(c-70,s*74+10,HH-10.4),(c+70,s*74+10,HH-10.4),(c+70,s*74-10,HH-10.4),(c-70,s*74-10,HH-10.4)][::1],[(LT[k,s][i],.25)]*4);kab.yn.append((V((c,s*74,HH-10.4)),V((0,0,-1))))
for i,(u,s,y,z,r) in enumerate((('MAVI',-1,W-14,226,3.2),('MOR',-1,W-14,236,2.6),('YESIL',1,W-14,226,3.),('SARI',1,W-14,236,2.6))): kab.sil((350,s*y,z),(1800,s*y,z),r,u,12);[kab.kutu((x,s*y,z),(4,r*2.8,r*2.8),'KOYU',None,.4) for x in range(420,1800,120)]
def bolme(x,ad,kapi=True):                                                                         # bölme duvarı: geçit, çerçeve, tehlike şeridi, tabela
    for s in(-1,1): kab.kutu((x,s*(W+84)/2+s*0,HH/2),(12,W-84,HH),'BOYA',None,1.2);kab.kutu((x,s*88,108),(22,10,216),'KOYU',None,1.6);[kab.res('HAZ',(x+q*11.2,s*88,108),(q,0,0),(0,1,0),200,9,.2) for q in(-1,1)]
    kab.kutu((x,0,258),(12,176,84),'BOYA',None,1.2);kab.kutu((x,0,220),(22,186,10),'KOYU',None,1.6);kab.kutu((x,0,1),(26,168,2.4),'CELIK',None,.5)
    for q,a in((-1,ad[0]),(1,ad[1])): kab.res(a,(x+q*6.2,0,244),(q,0,0),(0,0,1),110,20.8,.4);[kab.lamba((x+q*6.2,y,244),(q,0,0),2.) for y in(-66,66)]
bolme(360,('ECLSS 03','WORKSHOP 01'));bolme(1080,('AGRO-BAY 02','ECLSS 03'))
for x,q in((-362,1),(1802,-1)):                                                                    # iki uç: yuvarlak kapak
    kab.kutu((x-q*4,0,HH/2),(8,2*W+12,HH),'BOYA',None,.8);n=28
    kab.don((x,0,112),(q,0,0),[(0,96),(6,96),(10,90),(10,84),(3,80),(3,0)],'KOYU',n);kab.don((x+q*3,0,112),(q,0,0),[(0,74),(5,72),(7,60),(7,0)],'GRI',n);kab.vana((x+q*18,0,112),(q,0,0),22,'SARI');[kab.kutu((x+q*8,math.cos(a)*78,112+math.sin(a)*78),(8,12,12),'CELIK',M.Rotation(a,3,'X'),1) for a in[pi/4*k for k in range(8)]]
    kab.res('LOCK OUT BEFORE SERVICE',(x+q*.3,0,228),(q,0,0),(0,0,1),90,17,.3)
exec(open('Tools/a9_wr_yasam.py').read())
def nes(g,ad,mat,yn=()):
    p=P();p.v,p.f,p.u=g.v,g.f,g.u;p.ph=set(g.__dict__.get('ph',()));p.yn=list(yn);A['_g']=lambda q:q.__dict__.update(p.__dict__);r,o,n=kur('_g');o.name=o.data.name=ad;o.data.materials.clear();o.data.materials.append(mat)
    a=np.empty(len(o.data.loops)*2,np.float32);o.data.uv_layers['UV1'].data.foreach_get('uv',a);l=o.data.uv_layers.new(name='UV2');l.data.foreach_set('uv',a);return o      # UV2: (kapanma, pah); UV1 ışık haritası olur
Mt=lambda n:bpy.data.materials.get(n) or bpy.data.materials.new(n)
kabuk=nes(kab,'SM_A9_WR_Kabuk',Mt('M_A9_WR_Kabuk'),kab.yn);lamb=nes(kab.e,'SM_A9_WR_Lamba',Mt('M_A9_WR_Lamba'),kab.yn)
exec(open('Tools/a9_wr_kagit.py').read())
# makineler
MOD={};Y=[];ur=json.load(open(D+'Belge/uretilen.json'))
def koy(ad,x,y,z,yaw,mch=''):
    f='SM_A9_'+ad
    if f not in MOD: p,o,n=kur(f);MOD[f]=o;o.hide_render=True;o.hide_set(True) if 0 else None
    o=MOD[f].copy();bpy.context.collection.objects.link(o);o.hide_render=False;o.location=(x,-y,z);o.rotation_euler=(0,0,-math.radians(yaw));Y.append(dict(ad=f,x=x,y=y,z=z,yaw=yaw,mch=mch));return o
for ad,x,s,z,mch in YER:
    b=[V(c) for c in ur['SM_A9_'+ad]['kutu'][0]];arka=max((-(V(k[0]).x-V(k[1]).x/2)) for k in ur['SM_A9_'+ad]['kutu']);koy(ad,x,s*(W-arka-(17 if 'HY_' in ad or 'WT_' in ad or 'LS_' in ad else 9)),z,90 if s<0 else -90,mch)
for ad,al,(a,b,c),yw in UST:
    q=next(q for q in Y if q['ad']=='SM_A9_'+al);r=math.radians(q['yaw']);koy(ad,q['x']+a*math.cos(r)-b*math.sin(r),q['y']+a*math.sin(r)+b*math.cos(r),q['z']+c,q['yaw']+yw)
for ad,al in(('WS_3DPrinter_Gen4_Kafa','WS_3DPrinter_Gen4'),('WS_MetalFab_Station_Baski','WS_MetalFab_Station'),('WS_ToolDrawer_Stack_Cekmece','WS_ToolDrawer_Stack')): q=next(q for q in Y if q['ad']=='SM_A9_'+al);koy(ad,q['x'],q['y'],q['z'],q['yaw'],'>'+al)
# bitkiler: ön izleme ve ışık için ekilir; oyunda örneklenmiş ağ çizer
BIT=[('Lettuce',4),('Spinach',4),('Tomato',3),('Herbs',4),('Strawberry',4),('Radish',4),('Pepper',3),('Lettuce',3),('Carrot',4),('Potato',4),('Cucumber',3),('Lettuce',4)]
n0=len(Y);t=0
for q in [q for q in Y if 'VerticalRack' in q['ad']]:
    for k in range(4):
        u,a=BIT[t%12];t+=1
        for i in range(6):
            for j in range(2):
                r=math.radians(q['yaw']);lx,ly=-13+j*26,-68+i*27.2;o=koy('Crop_%s_S%d'%(u,a),q['x']+lx*math.cos(r)-ly*math.sin(r),q['y']+lx*math.sin(r)+ly*math.cos(r),32+k*48+11.4,(i*77+j*40+k*13)%360);boy=o.dimensions.z;o.scale=[min(1,31/max(boy,1))]*3
Y=Y[:n0]
import cv2
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.view_settings.view_transform='Standard'
im=bpy.data.images.load(os.path.abspath(D+'Doku/T_A9_PK_Atlas.png'));im.alpha_mode='CHANNEL_PACKED';ya=bpy.data.images.load(os.path.abspath(D+'Doku/T_A9_PK_Yaprak.png'));ekr=bpy.data.images.load(os.path.abspath(D+'Doku/T_A9_PK_Ekran.png'))
kgi=bpy.data.images.load(os.path.abspath(K+'Doku/T_A9_KG_Sayfa.png'))
def mal(m,isik=False):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');uv=t.nodes.new('ShaderNodeUVMap');uv.uv_map='UV0'
    if isik: 
        e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=19.;x=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';el=r.color_ramp.elements;el[0].position=0;el[0].color=(.004,.004,.004,1);el[1].position=.2;el[1].color=(1,.74,.46,1)
        for p_,c_ in((.4,(1,.90,.78,1)),(.6,(.74,.90,1.,1))): el.new(p_).color=c_
        t.links.new(uv.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);return
    i=t.nodes.new('ShaderNodeTexImage');t.links.new(uv.outputs[0],i.inputs[0]);b=t.nodes.new('ShaderNodeBsdfPrincipled');t.links.new(b.outputs[0],o.inputs[0]);b.inputs['Roughness'].default_value=.55
    if 'Glass' in m.name: t.nodes.remove(i);b.inputs['Base Color'].default_value=(.8,.9,.9,1);b.inputs['Alpha'].default_value=.12;return
    i.image=kgi if 'WR_K' in m.name and 'Kabuk' not in m.name else ya if 'Foliage' in m.name else ekr if 'Screen' in m.name else im;t.links.new(i.outputs[0],b.inputs['Base Color'])
    if 'Foliage' in m.name or 'Kagit' in m.name or 'Kir' in m.name: t.links.new(i.outputs[1],b.inputs['Alpha'])
    if 'Screen' in m.name: t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.
for m in bpy.data.materials: mal(m,'Lamba' in m.name)
S.world=bpy.data.worlds.new('k');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[1].default_value=.0
# sera lambaları: rafın ışık çubukları gerçekten aydınlatır (beyaz-pembe LED)
for q in [q for q in Y if 'VerticalRack' in q['ad']]:
    for k in range(4): L=bpy.data.lights.new('B','AREA');L.shape='RECTANGLE';L.size=150;L.size_y=30;L.energy=14000;L.color=(1.,.80,.88);o=bpy.data.objects.new('B',L);S.collection.objects.link(o);o.location=(q['x'],-q['y'],32+k*48+42)
def isikci(p,h,b,e,r): L=bpy.data.lights.new('I','AREA');L.shape='RECTANGLE';L.size,L.size_y=b;L.energy=e;L.color=r;o=bpy.data.objects.new('I',L);S.collection.objects.link(o);o.location=(p[0],-p[1],p[2]);o.rotation_euler=(V((h[0]-p[0],p[1]-h[1],h[2]-p[2]))).to_track_quat('-Z','Y').to_euler()
isikci((-215,-262,177),(-215,-236,90),(170,8),90000,(1.,.70,.42));isikci((0,-262,170),(0,-236,90),(120,8),42000,(1.,.82,.62));isikci((328,-172,193),(322,-172,40),(12,12),70000,(1.,.62,.32))      # tezgâh altı şeritler, okuma lambası
isikci((52,215,238),(52,190,40),(90,20),50000,(.86,.93,1.));isikci((752,262,236),(752,200,60),(60,10),32000,(.70,.90,1.))
mod=sys.argv[1] if len(sys.argv)>1 else 'bak'
if mod=='bak':
    ca=bpy.data.cameras.new('K');co=bpy.data.objects.new('K',ca);S.collection.objects.link(co);S.camera=co;ca.clip_start=2;ca.clip_end=5000;S.cycles.samples=int(os.environ.get('OR','32'));S.render.resolution_x=int(os.environ.get('GEN','1200'));S.render.resolution_y=S.render.resolution_x*9//16;S.view_settings.exposure=float(os.environ.get('POZ','0'))
    for i,(p_,h,f) in enumerate([((150,-60,150),(353,-175,120),70),((60,30,160),(330,-190,110),80),((-330,20,165),(200,-20,110),86),((395,0,168),(1000,0,105),86),((1115,60,168),(1700,-90,110),84)][:int(os.environ.get('KAC','9'))]):
        co.location=(p_[0],-p_[1],p_[2]);co.rotation_euler=(V((h[0],-h[1],h[2]))-co.location).to_track_quat('-Z','Y').to_euler();ca.angle=math.radians(f);S.render.filepath='/tmp/wr_%d.png'%i;bpy.ops.render.render(write_still=True)
else: exec(open('Tools/a9_wr_pisir.py').read())
