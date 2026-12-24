# Aether9 UE5 Asset Pack: dört robot, iskeletli. python3 Tools/a9_bt_mesh.py [bak|yaz]. cm, +X ön, +Y sağ, pivot tabanda. Her parça tek kemiğe bağlıdır (sert makine).
import sys
_k=open('Tools/a9_pk_mesh.py',encoding='utf-8').read();_m=sys.argv[1] if len(sys.argv)>1 else 'bak';exec(_k.split("if __name__=='__main__':")[0].replace("[bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects)]",'pass') if 0 else _k.split("if __name__=='__main__':")[0])
class R_:
    """Kemik kemik kurulur: b(ad, ebeveyn, konum) -> o kemiğin geometrisi."""
    def __init__(s): s.B={};s.sira=[];s.s={};s.b('root',None,(0,0,0))
    def b(s,ad,eb,p): s.B[ad]=(eb,V(p),P());s.sira.append(ad);return s.B[ad][2]
def teker(p,o,r,w=5.,ic='CELIK'):                        # örgü jantlı tekerlek
    o=V(o);p.don(o-V((0,w/2,0)),(0,1,0),[(0,r*.80),(0,r*.95),(w*.12,r),(w*.88,r),(w,r*.95),(w,r*.80)],'LASTIK',28);p.don(o-V((0,w*.30,0)),(0,1,0),[(0,r*.80),(w*.6,r*.80)],ic,20);p.sil(o-V((0,w*.45,0)),o+V((0,w*.45,0)),r*.28,'KOYU',14)
    for k in range(6): t=pi*k/3;e=V((math.cos(t),0,math.sin(t)));p.boru([o+e*r*.22,o+e*r*.84],r*.055,ic,6)
    for k in range(14): t=2*pi*k/14;e=V((math.cos(t),0,math.sin(t)));p.kutu(o+e*r*1.0,(1.2,w*.92,1.0),'LASTIK',M.Rotation(-t,3,'Y'),.2)
def mafsal(p,o,r,l,eks=(0,1,0)): o,e=V(o),V(eks);p.sil(o-e*l/2,o+e*l/2,r,'KOYU',18,.4);[p.don(o+e*q*l/2,e*q,[(0,r*.8),(.5,r*.76),(.5,0)],'CELIK',14) for q in(-1,1)]
def kablo(p,L,r=.55): p.dirsek(L,r,'SIYAH',6)
def agri():                                               # bitki denetçisi: dört yönlenen tekerlek, teleskop direk, kamera başı, tutucu kol
    s=R_();r=s.B['root'][2]
    c=s.b('chassis','root',(0,0,22));c.kutu((0,0,24),(62,34,13),'BOYA',None,2.2);c.kutu((0,0,31.5),(54,28,2.4),'GRI',None,.8);c.kutu((0,0,17),(46,24,3),'KOYU',None,.6);c.res('AGRO-BAY 02',(0,17,25),(0,1,0),(0,0,1),24,4.6);c.res('AGRO-BAY 02',(0,-17,25),(0,-1,0),(0,0,1),24,4.6)
    c.izg((-31,0,24),(-1,0,0),(0,0,1),18,7);[c.lamba((31,y,28),(1,0,0),.9) for y in(-12,12)];c.kutu((-18,0,37),(20,24,9),'KOYU',None,1.2);c.res('LEVHA',(-18,0,41.5),(0,0,1),(1,0,0),14,10) if 'LEVHA' in DK.AT else 0
    c.sil((-31,9,19),(-34,9,19),2.4,'PIRINC',14);[c.boru([(x,y*15,31),(x,y*15,36),(x+16*(1 if x<0 else -1),y*15,36),(x+16*(1 if x<0 else -1),y*15,31)],.8,'SARI',8) for x in(-24,24) for y in(-1,1)]
    for a,x in(('f',23),('r',-23)):
        for b,y in(('l',-22),('r',22)):
            t=s.b('steer_%s%s'%(a,b),'chassis',(x,y,22));q=1 if y>0 else -1;t.sil((x,y-q*4,18),(x,y-q*4,29),3.0,'KOYU',14);t.kutu((x,y-q*4,29.4),(8,9,2),'CELIK',None,.4);t.kutu((x,y-q*.6,13),(4,2.4,14),'CELIK',None,.5);t.sil((x,y-q*2,10),(x,y+q*3,10),1.7,'CELIK',10);w=s.b('wheel_%s%s'%(a,b),'steer_%s%s'%(a,b),(x,y,10));teker(w,(x,y+q*4,10),10,6)
    m=s.b('mast_1','chassis',(8,0,33));m.sil((8,0,32),(8,0,36),7,'KOYU',20,.6);m.sil((8,0,35),(8,0,70),4.2,'BOYA',20,.3);m.bilezik((8,0,69),(0,0,1),4.2,'KOYU',3)
    m=s.b('mast_2','mast_1',(8,0,66));m.sil((8,0,40),(8,0,100),3.2,'ALU',18);m.bilezik((8,0,99),(0,0,1),3.2,'KOYU',3);m=s.b('mast_3','mast_2',(8,0,96));m.sil((8,0,70),(8,0,122),2.3,'CELIK',16)
    h=s.b('head_pan','mast_3',(8,0,122));h.sil((8,0,121),(8,0,126),4.4,'KOYU',20,.5);[h.kutu((8,y*8.6,131),(5,1.6,12),'KOYU',None,.4) for y in(-1,1)]
    h=s.b('head_tilt','head_pan',(8,0,132));mafsal(h,(8,0,132),2.6,19);h.kutu((9,0,132),(13,14,11),'BOYA',None,1.4);h.kutu((16,0,132),(1.6,12.6,9.4),'SIYAH',None,.4)
    for y,z,rr in((-3.4,133.6,2.4),(3.4,133.6,2.4),(0,129.2,1.2)): h.don((16.6,y,z),(1,0,0),[(0,rr+.6),(1.8,rr+.6),(1.8,rr),(1.0,rr*.9)],'CELIK',18);h.don((17.6,y,z),(1,0,0),[(0,rr*.92),(.35,rr*.5),(.45,0)],'SIYAH',16)
    h.lamba((9,0,137.6),(0,0,1),.9);s.s['Socket_Sensor_Head']=('head_tilt',V((18.4,0,132)));s.s['Socket_Charge_Port']=('chassis',V((-34,9,19)))
    A=(22,0,32);a=s.b('arm_shoulder','chassis',A);a.sil((22,0,31),(22,0,37),5.2,'KOYU',20,.5);[a.kutu((22,y*3.8,40),(6,1.4,8),'BOYA',None,.4) for y in(-1,1)]
    a=s.b('arm_upper','arm_shoulder',(22,0,41));mafsal(a,(22,0,41),2.7,8.6);a.boru([(22,0,41),(30,0,64)],2.0,'ALU',14);kablo(a,[(20.4,2,43),(25,2.6,54),(28.6,2,63)])
    a=s.b('arm_fore','arm_upper',(30,0,64));mafsal(a,(30,0,64),2.4,7);a.boru([(30,0,64),(50,0,58)],1.6,'ALU',14);a=s.b('arm_wrist','arm_fore',(50,0,58));mafsal(a,(50,0,58),1.9,5.4);a.sil((50,0,58),(56,0,56.2),1.8,'KOYU',14)
    for n,y in(('finger_l',-1),('finger_r',1)): f=s.b(n,'arm_wrist',(56,y*1.4,56.2));f.kutu((58.6,y*2.0,55.4),(6,.8,2.2),'CELIK',Ry(17),.2);f.kutu((62.4,y*1.6,54.2),(3.4,.9,2.4),'LASTIK',Ry(17),.3)
    t=s.b('antenna','chassis',(-26,-11,41));t.sil((-26,-11,40),(-26,-11,43),1.2,'KOYU',10);t.boru([(-26,-11,42),(-26,-11,74)],.28,'SIYAH',6);t.don((-26,-11,74),(0,0,1),[(0,.7),(1.2,.5),(1.4,0)],'SARI',8);return s
def sizinti():                                            # sızıntı denetçisi: üç bacaklı, tekerlek ayaklı; ince boyun, koklama ucu
    s=R_();c=s.b('body','root',(0,0,44));c.don((0,0,36),(0,0,1),[(0,0),(0,13),(2,17),(12,18),(18,16),(20,12),(20,0)],'BOYA',32);c.don((0,0,42.5),(0,0,1),[(0,18.2),(0,19),(3,19),(3,18.2)],'KOYU',32);c.izg((-17.6,0,48.5),(-1,0,0),(0,0,1),9,4.4);c.res('ECLSS 03',(17.4,0,49),(1,0,0),(0,0,1),12,2.6);[c.lamba((math.cos(t)*18.6,math.sin(t)*18.6,44),(math.cos(t),math.sin(t),0),.7) for t in(.6,-.6,2.6,-2.6)]
    for i,a in enumerate((0,120,240)):
        t=math.radians(a+60);e=V((math.cos(t),math.sin(t),0));y=V((-e.y,e.x,0));o=e*15+V((0,0,40));k=e*36+V((0,0,47));u=e*46+V((0,0,8))
        h=s.b('hip_%d'%(i+1),'body',o);mafsal(h,o,3.6,9,y);[h.boru([o+y*q*2.6,k+y*q*2.6],1.3,'ALU',12) for q in(-1,1)];h.boru([o+V((0,0,3)),k-e*7+V((0,0,3))],.9,'CELIK',8)
        n=s.b('knee_%d'%(i+1),'hip_%d'%(i+1),k);mafsal(n,k,3.0,8,y);n.boru([k,u+V((0,0,5))],1.9,'BOYA',14);n.boru([k+e*2.4+V((0,0,-3)),u+e*2.2+V((0,0,8))],.7,'CELIK',8);[n.kutu(u+y*q*3.6+V((0,0,3)),(3,1,8),'KOYU',None,.3) for q in(-1,1)]
        w=s.b('foot_%d'%(i+1),'knee_%d'%(i+1),u);mm=M.Rotation(t,3,'Z');w.don(u-y*2.6,y,[(0,6),(0,7.4),(.7,8),(4.5,8),(5.2,7.4),(5.2,6)],'LASTIK',22);w.sil(u-y*2.8,u+y*2.8,6.1,'CELIK',18,.3);w.sil(u-y*4.4,u+y*4.4,1.1,'KOYU',10)
    a=s.b('neck_1','body',(8,0,56));a.sil((8,0,55),(8,0,59),4.6,'KOYU',18,.4);mafsal(a,(8,0,61),2.6,7);a.boru([(8,0,61),(4,0,86)],1.7,'ALU',14);kablo(a,[(9.4,2,63),(7.8,2.4,74),(5,2,85)]);a=s.b('neck_2','neck_1',(4,0,86));mafsal(a,(4,0,86),2.3,6.4);a.boru([(4,0,86),(28,0,96)],1.4,'ALU',12);kablo(a,[(6,1.6,88),(17,2.2,93.6),(27,1.6,96.6)],.45)
    a=s.b('scan_pan','neck_2',(28,0,96));a.sil((28,0,93),(28,0,99),2.6,'KOYU',16,.4);a=s.b('scan_tilt','scan_pan',(30,0,96));a.kutu((33,0,96),(9,8,7),'BOYA',None,1.);a.don((37.6,0,97.4),(1,0,0),[(0,1.5),(.4,.8),(.5,0)],'SIYAH',14);a.don((37.4,0,97.4),(1,0,0),[(0,2),(.9,2),(.9,1.5)],'CELIK',14);a.lamba((33,0,99.6),(0,0,1),.7)
    a=s.b('tip','scan_tilt',(37.5,0,94));a.boru([(37,0,94),(48,0,91.6),(56,0,90.6)],.75,'PIRINC',10);a.don((56,0,90.6),(1,0,-.1),[(0,.8),(1,1.5),(3.4,1.7),(3.8,1.2),(3.2,.8)],'KOYU',14);s.s['Socket_Scanner_Tip']=('tip',V((60,0,90.2)))
    a=s.b('lid','body',(-14,0,55.5));a.kutu((-6,0,56.6),(15,18,1.4),'GRI',None,.4);[a.viz((-6+x*6,y*7.4,57.2),(0,0,1),.6) for x in(-1,1) for y in(-1,1)];a=s.b('antenna','body',(-10,9,56));a.boru([(-10,9,55),(-10,9,82)],.25,'SIYAH',6);a.don((-10,9,82),(0,0,1),[(0,.6),(1,.4),(1.2,0)],'SARI',8);c.sil((-17,-6,41),(-20,-6,41),2.2,'PIRINC',12);s.s['Socket_Charge_Port']=('body',V((-20,-6,41)));return s
def yuk():                                                # yük taşıyıcı: alçak şasi, makaslı kaldırıcı, kasa tutucular
    s=R_();c=s.b('chassis','root',(0,0,20));c.kutu((0,0,20),(98,50,12),'BOYA',None,2.);c.kutu((0,0,26.6),(84,42,1.6),'KOYU',None,.4);[c.kutu((x*49.6,0,20),(1.6,40,8),'KOYU',None,.5) for x in(-1,1)];[c.res('HAZ',(x*50.4,0,20),(x,0,0),(0,0,1),34,5) for x in(-1,1)];[c.res('WORKSHOP 01',(0,y*25,20.6),(0,y,0),(0,0,1),32,6) for y in(-1,1)]
    [c.lamba((50.6,y,24.6),(1,0,0),1.1) for y in(-19,19)];c.sil((-50,14,16),(-53,14,16),2.8,'PIRINC',14);s.s['Socket_Charge_Port']=('chassis',V((-53,14,16)))
    for a,x in(('f',34),('r',-34)):
        for b,y in(('l',-29),('r',29)):
            q=1 if y>0 else -1;t=s.b('steer_%s%s'%(a,b),'chassis',(x,y,18));t.kutu((x,y-q*5.6,19),(9,4,9),'KOYU',None,.8);t.sil((x,y-q*5,11),(x,y+q*2,11),2.1,'CELIK',12);w=s.b('wheel_%s%s'%(a,b),'steer_%s%s'%(a,b),(x,y,11));teker(w,(x,y+q*2,11),11,9)
    for n,y in(('l',-14),('r',14)):
        a=s.b('lift_lower_'+n,'chassis',(-30,y,29));a.kutu(V((0,y,34)),(62,2.6,3.6),'CELIK',Ry(-9),.5);mafsal(a,(-30,y,29.4),2.2,4.4);mafsal(a,(30,y,38.6),1.8,4.4)
        a=s.b('lift_upper_'+n,'lift_lower_'+n,(30,y,38.6));a.kutu(V((0,y*1.22,34)),(62,2.6,3.6),'CELIK',Ry(9),.5);mafsal(a,(0,y*1.1,34),2.4,8)
    p=s.b('platform','chassis',(0,0,41));p.kutu((0,0,42),(88,46,3.4),'GRI',None,.8);p.res('IZGARA',(0,0,43.7),(0,0,1),(1,0,0),40,80) if 0 else None;[p.kutu((x,0,44),(3,42,.8),'LASTIK',None,.2) for x in range(-36,37,12)];[p.kutu((0,y*23.4,43.4),(88,1.4,5),'SARI',None,.4) for y in(-1,1)]
    for n,q in(('clamp_l',-1),('clamp_r',1)): a=s.b(n,'platform',(0,q*21,44));a.kutu((0,q*21.6,48.5),(26,1.6,9),'KOYU',None,.5);a.kutu((0,q*20.2,50),(22,1.2,5),'LASTIK',None,.3);mafsal(a,(0,q*22,44.4),1.4,20,(1,0,0))
    s.s['Socket_Cargo_Mount']=('platform',V((0,0,44.4)));a=s.b('sensor_pan','chassis',(44,0,26));a.sil((44,0,26),(44,0,30),4.2,'KOYU',20,.5);a.sil((44,0,30),(44,0,34),4.6,'SIYAH',24,.5);a.don((44,0,34),(0,0,1),[(0,4.4),(1.4,3.6),(1.8,0)],'BOYA',22)
    for n,x in(('bumper_f',1),('bumper_r',-1)): a=s.b(n,'chassis',(x*50,0,14));a.kutu((x*53,0,13),(3,52,5),'LASTIK',None,1.2);[a.kutu((x*51,y,14),(4,3,3),'CELIK') for y in(-16,16)]
    return s
def kol():                                                # bakım kolu: tabanı vidalı, altı eksen, uçta tutucu
    s=R_();c=s.B['root'][2];c.kutu((0,0,1.2),(44,44,2.4),'KOYU',None,.6);[c.viz((x*18,y*18,2.4),(0,0,1),1.5) for x in(-1,1) for y in(-1,1)];c.don((0,0,2.4),(0,0,1),[(0,17),(3,16),(12,13.5),(16,13.5)],'BOYA',30);c.res('WORKSHOP 01',(0,0,0),(0,0,-1),(1,0,0),8,2);s.s['Socket_Base_Mount']=('root',V((0,0,0)))
    a=s.b('base_yaw','root',(0,0,18.4));a.sil((0,0,18.4),(0,0,30),13,'BOYA',30,1.2);a.don((0,0,22),(0,0,1),[(0,13.1),(0,13.8),(1.4,13.8),(1.4,13.1)],'SARI',30);[a.kutu((0,y*9.4,38),(16,3.4,20),'BOYA',None,1.) for y in(-1,1)]
    a=s.b('shoulder','base_yaw',(0,0,42));mafsal(a,(0,0,42),7.4,24);a.kutu((0,0,50),(12,13,16),'BOYA',None,1.6);a=s.b('upper','shoulder',(0,0,54));a.boru([(0,0,54),(0,0,100)],5.2,'ALU',22);[a.bilezik((0,0,z),(0,0,1),5.2,'KOYU',3) for z in(57,97)];kablo(a,[(-6,3,50),(-7,3,76),(-6,3,102)],.9);kablo(a,[(-6,-2,50),(-7.4,-2,76),(-6,-2,102)],.9)
    a=s.b('elbow','upper',(0,0,106));mafsal(a,(0,0,106),6.2,19);a.kutu((6,0,106),(14,11,11),'BOYA',None,1.4);a=s.b('fore','elbow',(12,0,106));a.boru([(12,0,106),(52,0,106)],4.0,'ALU',20);a.bilezik((49,0,106),(1,0,0),4.,'KOYU',3);kablo(a,[(6,3,113),(28,3,112.4),(52,3,111.4)],.7)
    a=s.b('wrist_1','fore',(54,0,106));a.sil((52,0,106),(60,0,106),4.8,'KOYU',20,.5);a=s.b('wrist_2','wrist_1',(63,0,106));mafsal(a,(63,0,106),4.0,11);a.kutu((67,0,106),(7,7,7),'BOYA',None,1.);a=s.b('tool','wrist_2',(71,0,106));a.sil((70,0,106),(76,0,106),4.4,'CELIK',20,.4);a.lamba((73,0,110.4),(0,0,1),.8);a.kutu((78,0,106),(4,13,5),'KOYU',None,.6);s.s['Socket_Tool_End']=('tool',V((90,0,106)))
    for n,q in(('grip_l',-1),('grip_r',1)): f=s.b(n,'tool',(79,q*4,106));f.kutu((83,q*4.4,106),(8,1.8,3.6),'CELIK',None,.3);f.kutu((88.6,q*3.4,106),(6,2.2,3.4),'LASTIK',None,.4)
    c=s.b('cable','base_yaw',(-12,0,30));kablo(c,[(-10,2,24),(-17,2.4,34),(-13,3,46),(-7,3,50)],1.1);kablo(c,[(-10,-2,24),(-17,-2.4,34),(-13,-3,46),(-7,-2,50)],1.1);return s
BOT=dict(SK_A9_BT_AgriMonitor=(agri,22,16000),SK_A9_BT_LeakInspector=(sizinti,18,14500),SK_A9_BT_CargoHauler=(yuk,20,18500),SK_A9_BT_MaintArm=(kol,12,12500))
def birlestir(ad,f):
    global A
    s=f();parca=[]
    for b in s.sira:
        p=s.B[b][2]
        if not(p.f or p.e.f or p.c.f): continue
        A['_t']=lambda q,p=p:q.__dict__.update(p.__dict__);_,o,n=kur('_t');g=o.vertex_groups.new(name=b);g.add(range(len(o.data.vertices)),1.,'REPLACE');parca.append(o)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in parca];bpy.context.view_layer.objects.active=parca[0];bpy.ops.object.join();o=bpy.context.object;o.name=ad;o.data.name=ad
    ar=bpy.data.armatures.new('Armature');ao=bpy.data.objects.new(ad+'_Rig',ar);bpy.context.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT');E={}
    for b in s.sira: eb,p,_=s.B[b];e=ar.edit_bones.new(b);q=V((p.x,-p.y,p.z));e.head=q;e.tail=q+V((0,0,6));e.parent=E.get(eb);E[b]=e
    bpy.ops.object.mode_set(mode='OBJECT');o.parent=ao;m=o.modifiers.new('A','ARMATURE');m.object=ao;return s,o,ao
if __name__=='__main__':
    [bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects)];J={};X=[];y=0
    for ad,(f,nk,but) in BOT.items():
        s,o,ao=birlestir(ad,f);n=sum(len(q.vertices)-2 for q in o.data.polygons);print(ad,'kemik',len(s.sira),'/',nk,'üçgen',n,'/',but,'yuva',[m.name for m in o.data.materials]);assert len(s.sira)==nk and n<=but
        J[ad]=dict(kemik={b:[s.B[b][0],list(s.B[b][1])] for b in s.sira},soket={k:[b,list(p)] for k,(b,p) in s.s.items()},ucgen=n)
        if _m=='yaz':
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);ao.select_set(True);bpy.context.view_layer.objects.active=ao
            bpy.ops.export_scene.fbx(filepath=D+'Modeller/%s.fbx'%ad,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False,add_leaf_bones=False,object_types={'ARMATURE','MESH'})
        X.append((ad,o))
    json.dump(J,open(D+'Belge/robotlar.json','w'),indent=0)
    if _m=='bak': OB=X;exec(open('Tools/a9_pk_bak.py').read())
