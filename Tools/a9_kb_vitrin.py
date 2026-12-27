# PORT HALCYON dükkânlarının içi: caddeden camın ardında görünen oda, Cycles ile hesaplanmış ışık (sahibin eleştirisi, 27 Aralık 2026: "dükkân pencereleri çok kötü").
# -> Paket/Kasaba/vitrin/{kumas,ayak,ilac,ber,tv}.jpg; a9_kb_carsi.py bunu vitrin sahnesinin arka duvarına koyar.   python3 Tools/a9_kb_vitrin.py [cins] [örnek]
import bpy,math,sys,random
from mathutils import Vector
R='/home/claude/aether9/Kaynak_Varliklar/Paket/Kasaba/vitrin/'
def mat(c,r=.6,m=0.,e=0.):
    k='%s%s%s%s'%(c,r,m,e)
    if k in bpy.data.materials: return bpy.data.materials[k]
    a=bpy.data.materials.new(k);a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];q=[(v/255)**2.2 for v in c]+[1];b.inputs['Base Color'].default_value=q;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=q;b.inputs['Emission Strength'].default_value=e
    return a
def ku(x,y,z,a,b,c,m,rz=0.,yuv=.008):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);o.rotation_euler[2]=rz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if yuv: v=o.modifiers.new('b','BEVEL');v.width=min(yuv,a*.3,b*.3,c*.3);v.segments=2
    o.data.materials.append(m);return o
def si(x,y,z,r,h,m,rot=(0,0,0),r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z),rotation=rot);o=bpy.context.object;[setattr(p,'use_smooth',True) for p in o.data.polygons];v=o.modifiers.new('e','EDGE_SPLIT');o.data.materials.append(m);return o
W,D,H=6.4,6.5,3.0;AH=(122,84,54)
KUM=((150,58,50),(206,186,146),(64,92,122),(216,208,192),(112,130,92),(186,126,70),(92,74,96),(222,200,170))
def mal(c,x,y,z,b,h,r):                                       # bir rafın malı: b genişlikte yer, h yükseklik
    if c=='kumas':
        if r.random()<.5: n=int(r.uniform(3,6));[ku(x,y,z+.022+i*.045,b*.92,.30,.042,mat(r.choice(KUM),.9)) for i in range(n)]
        else: [si(x-b*.4+.05+i*.105,y,z+h*.42,.047,h*.84,mat(r.choice(KUM),.9)) for i in range(int(b/.105))]
    elif c=='ayak':
        if r.random()<.62: [ku(x+r.uniform(-.01,.01),y,z+.055+i*.112,min(b*.9,.32),.20,.108,mat(r.choice(((196,176,142),(152,60,48),(70,88,102),(222,214,196))),.8)) for i in range(int(r.uniform(1,h/.112)))]
        else:
            m=mat(r.choice(((74,42,26),(34,28,26),(120,74,42))),.32)
            for s in(-.06,.06): ku(x+s,y,z+.035,.085,.27,.05,m,yuv=.02);si(x+s,y+.08,z+.09,.045,.09,m)
    elif c=='ilac':
        for i in range(int(b/.085)):
            X=x-b/2+.05+i*.085;t=r.random();k=r.choice(((222,220,210),(168,44,38),(58,104,122),(206,176,88),(88,132,98),(120,70,34)));hh=r.uniform(.10,min(.24,h*.8))
            if t<.6: si(X,y-.05,z+hh*.42,.034,hh*.84,mat(k,.25));si(X,y-.05,z+hh*.92,.017,hh*.18,mat((230,228,220),.4))
            else: ku(X,y-.05,z+hh*.5,.07,.05,hh,mat(k,.6),yuv=.003)
    elif c=='ber':
        for i in range(int(b/.10)):
            k=r.choice(((210,170,80),(70,130,140),(170,60,50),(220,216,204)));hh=r.uniform(.12,.22);si(x-b/2+.05+i*.10,y-.05,z+hh*.4,.032,hh*.8,mat(k,.15));si(x-b/2+.05+i*.10,y-.05,z+hh*.9,.012,hh*.25,mat((190,192,194),.25,1.))
    else:
        g_=b*.88;a=mat(r.choice(((110,74,44),(84,54,34),(188,180,160),(60,56,54))),.45)
        if r.random()<.5: ku(x,y,z+.19,g_,.34,.38,a,yuv=.02);ku(x-g_*.10,y-.18,z+.20,g_*.66,.02,.29,mat((70,84,80),.12),yuv=.03);[si(x+g_*.36,y-.18,z+.28-.10*i,.022,.03,mat((196,196,190),.3,1.),(math.pi/2,0,0)) for i in range(2)]
        else: ku(x,y,z+.12,g_*.8,.20,.24,a,yuv=.03);ku(x-g_*.12,y-.105,z+.12,g_*.42,.012,.17,mat((186,160,110),.8));si(x+g_*.24,y-.11,z+.12,.045,.02,mat((226,214,180),.4),(math.pi/2,0,0))
def raf(c,x0,x1,y,yon,r,kat,der=.34):                         # duvar rafı; yon 0 arka duvar, +-1 yan duvar (x0,x1 o zaman y)
    n0=len(bpy.data.objects);O=set(bpy.data.objects);m=mat(AH,.5);L=x1-x0
    hs=(2.3-.15)/kat
    ku((x0+x1)/2,y+der/2,1.2,L,.02,2.4,mat((150,122,88) if c!='ilac' else (206,210,200),.7),yuv=0)
    for i in range(kat+1): ku((x0+x1)/2,y,.12+i*hs,L,der,.028,m)
    for i in range(int(L/1.05)+1): ku(x0+L*i/int(L/1.05),y,1.24,.03,der,2.3,m)
    for i in range(kat):
        p=x0+.05
        while p<x1-.12:
            b=r.uniform(.30,.44) if c!='tv' else r.uniform(.5,.62);b=min(b,x1-p-.04)
            if r.random()<.93 and b>.2: mal(c,p+b/2,y-.02,.12+i*hs+.015,b,hs-.06,r)
            p+=b+.02
    if yon:
        for o in set(bpy.data.objects)-O: v=Vector((o.location.x,o.location.y,0));o.location.x,o.location.y=(-yon*-v.y if yon>0 else -v.y*-1,v.x);o.location.x=yon*abs(v.y);o.rotation_euler[2]+=-yon*math.pi/2
def oda(c,tohum,orn):
    r=random.Random(tohum);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    du={'kumas':(206,192,164),'ayak':(186,168,136),'ilac':(196,212,204),'ber':(206,214,214),'tv':(198,186,158)}[c]
    ku(0,D/2,-.05,W,D,.1,mat((148,116,82) if c!='ilac' and c!='ber' else (186,180,164),.35),yuv=0);ku(0,D/2,H+.05,W,D,.1,mat((232,228,216),.9),yuv=0);ku(0,D+.05,H/2,W,.1,H,mat(du,.85),yuv=0);[ku(s*(W/2+.05),D/2,H/2,.1,D,H,mat(du,.85),yuv=0) for s in(-1,1)]
    if c in('ilac','ber'):
        for i in range(int(W/.4)):
            for j in range(int(D/.4)):
                if (i+j)%2: ku(-W/2+.2+i*.4,.2+j*.4,.001,.398,.398,.004,mat((60,66,66),.3),yuv=0)
    kat={'kumas':5,'ayak':6,'ilac':7,'ber':3,'tv':4}[c]
    raf(c,-W/2+.4,W/2-1.3,D-.22,0,r,kat);ku(W/2-.7,D-.02,1.05,.84,.05,2.1,mat((96,66,44),.5))
    raf(c,.8,D-.6,W/2-.22,1,r,kat);raf(c,.8,D-.6,W/2-.22,-1,r,kat)
    if c=='ber':
        for x in(-1.4,.2,1.8):                                # üç berber koltuğu: krom ayak, bordo deri
            y=3.3;si(x,y,.05,.30,.08,mat((190,192,194),.2,1.));si(x,y,.30,.06,.5,mat((190,192,194),.2,1.));B=mat((126,34,30),.35);ku(x,y,.62,.56,.52,.14,B,yuv=.05);ku(x,y+.27,1.0,.52,.13,.66,B,yuv=.05);ku(x,y+.30,1.46,.28,.10,.18,B,yuv=.04)
            for s in(-1,1): ku(x+s*.31,y,.84,.07,.46,.06,mat((228,226,218),.25),yuv=.02);ku(x+s*.31,y,.72,.03,.05,.2,mat((190,192,194),.2,1.))
            ku(x,y-.42,.30,.40,.22,.03,mat((190,192,194),.2,1.))
    else:
        a=mat((132,92,58),.4);ku(-.4,3.6,.46,3.3,.62,.92,a);ku(-.4,3.6,.94,3.4,.70,.05,mat((206,196,170),.3));ku(-.4,3.275,.50,3.0,.02,.62,mat((160,176,176),.1))
        si(.8,3.6,1.10,.10,.28,mat((72,60,50),.4));ku(.8,3.6,1.12,.38,.36,.30,mat((92,82,70),.35),yuv=.05)          # yazar kasa
        for i in range(7): mal(c,-1.8+i*.36,3.55,.965,.34,.3,r)
        for x,y in((-1.9,2.1),(1.4,2.0)):                     # orta masa
            ku(x,y,.72,1.2,.7,.05,a);[ku(x+sx*.52,y+sy*.28,.36,.06,.06,.7,a) for sx in(-1,1) for sy in(-1,1)];[mal(c,x-.42+.42*i,y,.75,.38,.34,r) for i in range(3)]
    for x in(-1.6,1.6):
        for y in(1.6,3.6,5.4):
            si(x,y,2.72,.012,.55,mat((60,60,60)));si(x,y,2.44,.20,.16,mat((228,226,214),.4),r2=.07);l=bpy.data.lights.new('l','AREA');l.shape='DISK';l.size=.34;l.energy=46;l.color=(1,.86,.66) if c!='ilac' else (1,.96,.88);o=bpy.data.objects.new('l',l);o.location=(x,y,2.34);sc.collection.objects.link(o)
    g=bpy.data.lights.new('g','AREA');g.shape='RECTANGLE';g.size=W;g.size_y=2.4;g.energy=150;g.color=(.90,.95,1.);o=bpy.data.objects.new('g',g);o.location=(0,-.3,1.7);o.rotation_euler=(math.radians(90),0,0);sc.collection.objects.link(o)      # vitrinden giren gök ışığı
    k=bpy.data.cameras.new('c');k.sensor_width=36;k.lens=36*2.4/5.6;q=bpy.data.objects.new('c',k);q.location=(0,-1.45,1.62);q.rotation_euler=(math.radians(90),0,0);sc.collection.objects.link(q);sc.camera=q;k.lens=36*1.45*1.30/3.2*2.0;k.shift_y=.02
    sc.render.engine='CYCLES';sc.cycles.samples=orn;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.1;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;sc.render.filepath=R+c+'.jpg';bpy.ops.render.render(write_still=True)
hep=('kumas','ayak','ilac','ber','tv');ne=sys.argv[1] if len(sys.argv)>1 else 'hepsi'
for i,c in enumerate(hep):
    if ne in('hepsi',c): oda(c,70+i,int(sys.argv[2]) if len(sys.argv)>2 else 48);print(c,flush=True)
