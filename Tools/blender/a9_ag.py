# AĞIR KURTARMA görevinin elle tutulan parçaları ve iki betonu (rıhtım sahası, teslim yeri). Metre; +X ileri, +Y sol, +Z yukarı.   python3 Tools/blender/a9_ag.py [cik] [bak]
# Zincir: 1/2 inç taşıma zinciri (tel 13 mm, iç boy 46 mm; KABUL). Gergi: kollu gergi (ratchet değil, dönemin düz kollu tipi). Takoz: 0,25 m yüksek ahşap.
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_k=open(_d+'/a9_ck.py',encoding='utf-8').read();exec(_k[:_k.index("\nif __name__=='__main__':")+1])
def halka(L_,W_,n=5):      # bakla ekseni (kapalı eğri), xy düzleminde
    r=W_/2;a=np.linspace(-math.pi/2,math.pi/2,n+1);return [(L_/2-r+r*math.cos(t),r*math.sin(t),0) for t in a]+[(-(L_/2-r)-r*math.cos(t),-r*math.sin(t),0) for t in a]
def tor(ad,Q,r,mt,m=6):      # kapalı eğri boyunca yuvarlak tel
    P=[];F=[];n=len(Q)
    for i,q in enumerate(Q):
        t=np.array(Q[(i+1)%n])-np.array(Q[i-1]);t/=np.linalg.norm(t);u=np.array([0,0,1.]);v=np.cross(t,u)
        P+=[tuple(np.array(q)+r*(math.cos(b)*u+math.sin(b)*v)) for b in np.arange(m)*2*math.pi/m]
    for i in range(n): F+=[(i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j) for j in range(m)]
    return bit(ad,P,F,mt,aci=70)
def beton(ad,LX,LY,mt,pah=.55):      # üstü z=0; kenarı yumuşak iner, eteği zemine gömülür
    X=np.linspace(-LX/2,LX/2,int(LX/2)+1);Y=np.linspace(-LY/2,LY/2,int(LY/2)+1);P=[(x,y,0) for x in X for y in Y];m=len(Y);F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(len(X)-1) for j in range(m-1)]
    b=len(P);K=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for e,z in((0,0),(pah,-.10),(pah+.02,-1.2)): P+=[(sx*(LX/2+e),sy*(LY/2+e),z) for sx,sy in K]
    for k in range(2): F+=[(b+k*4+j,b+(k+1)*4+j,b+(k+1)*4+(j+1)%4,b+k*4+(j+1)%4) for j in range(4)]
    return bit(ad,P,F,mt,duz=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tor('Bakla',halka(.046+.026,.044),.0065,'CK_Celik')
    # kollu gergi: ortada çatal, iki yanda dönen kanca, üstte uzun kol; kapalıyken kol zincire yatık
    L=[boru('g0',[(-.075,0,0),(.075,0,0)],.013,'AK_GergiBoya',10),kutu('g1',(-.045,-.022,-.018),(.045,-.012,.030),'AK_GergiBoya',.004),kutu('g2',(-.045,.012,-.018),(.045,.022,.030),'AK_GergiBoya',.004)]
    L+=[boru('g3',kavis([(.02,0,.016),(.06,0,.052),(.34,0,.060),(.40,0,.074)],[0,.04,.06,0],5),.0115,'AK_GergiBoya',10),don('g4',[(-.03,0),(-.03,.009),(.03,.009),(.03,0)],'MP_Pas',10,'y',(.0,0,.014))]
    for s in(-1,1):
        L+=[tor('gh%d'%s,[(s*(.115+x),0,z) for x,z in((-.030,0),(-.022,.012),(0,.016),(.022,.012),(.030,0),(.022,-.012),(0,-.016),(-.022,-.012))],.0068,'CK_Celik') if 0 else boru('gh%d'%s,[(s*.075,0,0),(s*.108,0,0)],.009,'CK_Celik',8),boru('gk%d'%s,kavis([(s*.105,0,.0),(s*.150,0,.026),(s*.186,0,.002),(s*.166,0,-.026),(s*.140,0,-.016)],[0,.02,.02,.012,0],5),.0095,'CK_Celik',8)]
    birles('Gergi',L)
    # takoz: tekere oturan kavisli yüz, tutma ipi
    q=[(-.20,0),(.20,0)]+[(.20-.36*t,.25*t**1.35) for t in np.linspace(.05,1,8)]+[(-.20,.25)];L=[kesit('t0',q,-.11,.11,'CK_Mese','y'),kutu('t1',(-.205,-.075,.06),(-.200,.075,.09),'MP_Pas',0),boru('t2',kavis([(-.203,-.05,.075),(-.27,-.045,.05),(-.27,.045,.05),(-.203,.05,.075)],[0,.03,.03,0],5),.008,'CK_Halat',8)];birles('Takoz',L)
    # üst su hortumu ve gevşek kelepçesi
    L=[boru('k0',kavis([(-.13,0,-.03),(0,0,0),(.12,0,.05)],[0,.09,0],8),.029,'MP_Kaucuk',18),don('k1',[(-.008,.0292),(-.008,.0312),(.008,.0312),(.008,.0292)],'CK_Celik',22,'x',(.0,0,.0)),kutu('k2',(-.010,-.010,.030),(.010,.016,.044),'CK_Celik',.002),don('k3',[(.014,0),(.014,.006),(.026,.006),(.027,.0)],'MP_Pas',6,'y',(0,.004,.037),duz=True)];birles('Kelepce',L)
    bit('Buhar',[(0,-.5,-.5),(0,.5,-.5),(0,.5,.5),(0,-.5,.5)],[(0,1,2,3)],'AK_Buhar',duz=True)
    bit('Damla',[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[(0,1,2,3)],'AK_Damla',duz=True)      # sızan suyun ıslak izi, 1 m
    beton('SahaR',64.,23.,'AK_BetonR');beton('SahaT',62.,33.,'AK_BetonT')
    print({k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in PAR.items()})
    if 'cik' in sys.argv:
        from a9_cikis import cikar
        CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/gorev/';J={}
        # parçalar birbirinin üstünde durduğundan her biri kendi başına pişer: ötekiler gölge düşürmesin
        import json
        for ad in list(PAR): cikar({ad:PAR[ad]},{ad:([ad],(0,0,0),'')},[],'AK',CK,'_%s.json'%ad,{});J.update({k:v for k,v in json.load(open(CK+'_%s.json'%ad)).items() if k!='_'});os.remove(CK+'_%s.json'%ad)
        J['_']=dict(mal=sorted({m for v in J.values() for m in v['mal']}));json.dump(J,open(CK+'A9_AG.json','w'),indent=0)
    if 'bak' in sys.argv:
        REN=dict(CK_Celik=((.115,.10,.085),.6,.4),AK_GergiBoya=((.42,.06,.03),.45,0),MP_Pas=((.10,.06,.04),.7,.4),CK_Mese=((.17,.12,.075),.8,0),CK_Halat=((.25,.2,.13),.9,0),MP_Kaucuk=((.015,.015,.015),.7,0))
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.64,.7,1)
        for ad,o in PAR.items(): o.hide_render=ad in('Buhar','Damla','SahaR','SahaT')
        PAR['Gergi'].location=(0,.0,.12);PAR['Takoz'].location=(0,.5,0);PAR['Kelepce'].location=(.05,-.35,.08);PAR['Bakla'].hide_render=True
        for i in range(24):
            q=PAR['Bakla'].copy();q.hide_render=False;s.collection.objects.link(q);sg=-1 if i%2 else 1;q.location=((.19+.046*(i//2))*sg,0,.12);q.rotation_euler=(math.pi/2*((i//2)%2),0,0)
        for ad,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,r_,me_=REN.get(ad,((.5,.5,.5),.8,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r_;q.inputs['Metallic'].default_value=me_
        bpy.ops.mesh.primitive_plane_add(size=8);l=bpy.data.lights.new('l','AREA');l.energy=60;l.size=1;q=bpy.data.objects.new('l',l);q.location=(1,-1.2,2);q.rotation_euler=(V((0,0,0))-V(q.location)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12;s.render.resolution_x=1000;s.render.resolution_y=620;co.location=(.55,-1.3,.95);co.rotation_euler=(V((0,.05,.08))-V(co.location)).to_track_quat('-Z','Y').to_euler();c.lens=48;s.render.filepath='/tmp/ag.png';bpy.ops.render.render(write_still=True)
