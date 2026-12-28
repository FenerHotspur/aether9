# AĞIR KURTARMA görevinin elle tutulan parçaları ve iki betonu (rıhtım sahası, teslim yeri). Metre; +X ileri, +Y sol, +Z yukarı.   python3 Tools/blender/a9_ag.py [cik] [bak]
# Zincir: 1/2 inç taşıma zinciri (tel 13 mm, iç boy 46 mm; KABUL). Gergi: cırcırlı, üç oynar parça. Takoz: 0,25 m yüksek ahşap.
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
    tor('Bakla',halka(.046+.026,.044,7),.0065,'CK_Celik',8)
    # Cırcırlı gergi (sahibin resmi baglama_sahip/02, 1. satır): üç oynar parça. Gövde döner, kol salınır, uçlar vidadan içeri çekilir. Eksen x: zincir boyu; kol +z.
    dis=[];Z_=16
    for k in range(Z_): a0=2*math.pi*k/Z_;dis+=[((.0315 if j in(0,3) else .0375)*math.cos(a0+f_),(.0315 if j in(0,3) else .0375)*math.sin(a0+f_)) for j,f_ in((0,0.),(1,.05),(2,.17),(3,.25))]
    L=[don('g0',[(-.118,0),(-.118,.0172),(-.114,.0190),(-.098,.0190),(-.094,.0165),(-.020,.0165),(-.018,.0250),(-.0085,.0250),(-.0085,0)],'AK_GergiBoya',28,'x'),don('g1',[(.118,0),(.118,.0172),(.114,.0190),(.098,.0190),(.094,.0165),(.020,.0165),(.018,.0250),(.0085,.0250),(.0085,0)],'AK_GergiBoya',28,'x'),kesit('g2',dis,-.0085,.0085,'CK_Celik','x')];birles('GergiGovde',L)
    def catal(x0,x1,ad): R=.0425;q=[(R*math.cos(t),R*math.sin(t)) for t in np.linspace(math.radians(122),math.radians(418),30)];q=kavis([*q,(.0165,.062),(.0150,.112),(-.0150,.112),(-.0165,.062)],0);return kesit(ad,q,x0,x1,'AK_GergiBoya','x')
    L=[catal(.0105,.0165,'k0'),catal(-.0165,-.0105,'k1'),kutu('k2',(-.0158,-.0143,.106),(.0158,.0143,.126),'AK_GergiBoya',.004),don('k3',[(-.024,0),(-.024,.0070),(-.0205,.0078),(-.0165,.0078),(.0165,.0078),(.0205,.0078),(.024,.0070),(.024,0)],'CK_Celik',6,'x',(0,0,.074)),kesit('k4',[(-.006,.0395),(.004,.0375),(.0100,.066),(.0075,.084),(-.0065,.084),(-.0085,.064)],-.0080,.0080,'CK_Celik','x')]
    # sap: iki yanı oluklu, uca doğru daralır; elin tuttuğu uç yuvarlak ve çıplak çelik
    H=[(.118,.0145,.0085),(.150,.0125,.0080),(.300,.0110,.0072),(.372,.0105,.0070)];P=[];F=[]
    for z,y,x in H: P+=[(x,-y,z),(x,y,z),(-x,y,z),(-x,-y,z)]
    for i in range(3): F+=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for j in range(4)]
    L+=[bit('k5',P,F,'AK_GergiBoya',aci=30)]+[kutu('k6%d'%s,(s*.0072,-.0128,.128),(s*.0112,-.0088,.366),'AK_GergiBoya',.0012) for s in(-1,1)]+[kutu('k7%d'%s,(s*.0072,.0088,.128),(s*.0112,.0128,.366),'AK_GergiBoya',.0012) for s in(-1,1)]+[don('k8',[(.362,0),(.362,.0108),(.368,.0126),(.398,.0126),(.406,.0100),(.409,0)],'CK_Celik',18,'z')];birles('GergiKol',L)
    # uç: vida, göz, ara bakla, tutma kancası. Kanca +x'e bakar; öteki uç oyunda 180 derece çevrilir
    vi=[(.085,0)]+[(.085+.0036*k+d_,r_) for k in range(18) for d_,r_ in((0,.0082),(.0009,.0100),(.0022,.0100),(.0031,.0082))]+[(.152,.0100),(.156,.0125),(.162,.0110),(.162,0)]
    goz=[(.176+.0160*math.cos(t),0,.0160*math.sin(t)) for t in np.linspace(0,2*math.pi,18,endpoint=False)];ara=[(x+.211,y,0) for x,y,_ in halka(.050,.030,5)]
    KY=[np.array((x,0,z)) for x,z in((.236,-.004),(.252,-.012),(.264,-.026),(.282,-.036),(.304,-.032),(.317,-.014),(.316,.006),(.306,.022),(.298,.036))];QQ=[2*KY[0]-KY[1]]+KY+[2*KY[-1]-KY[-2]]
    KY=[tuple(.5*(2*QQ[i]+(QQ[i+1]-QQ[i-1])*s_+(2*QQ[i-1]-5*QQ[i]+4*QQ[i+1]-QQ[i+2])*s_**2+(3*QQ[i]-QQ[i-1]-3*QQ[i+1]+QQ[i+2])*s_**3)) for i in range(1,len(QQ)-2) for s_ in np.linspace(0,1,4,endpoint=False)]+[tuple(KY[-1])];m=len(KY);rr=[np.interp(i/(m-1),(0,.12,.35,.62,.85,1),(.0085,.0092,.0125,.0125,.0085,.0025)) for i in range(m)]
    k_=boru('u3',KY,rr,'CK_Celik',12)
    for v in k_.data.vertices: v.co.y*=.78
    L=[don('u0',vi,'CK_Celik',18,'x'),tor('u1',goz,.0066,'AK_GergiBoya',10),tor('u2',ara,.0060,'CK_Celik',9),tor('u4',[(.232+.0135*math.cos(t),0,.0135*math.sin(t)) for t in np.linspace(0,2*math.pi,16,endpoint=False)],.0070,'CK_Celik',9),k_];birles('GergiUc',L)
    # takoz (baglama_sahip/03, 1. satır): çatlak sert ağaç kama, pahlı kenar, eğik yüzde cıvatalı demir tutamak; tekerlek izi yüzeyde
    q=kavis([(-.20,0),(.20,0),(.20,.030),(-.145,.250),(-.20,.250)],[.008,.008,.012,.012,.010],3);L=[kesit('t0',q,-.112,-.0012,'CK_Mese','y'),kesit('t1',q,.0012,.112,'CK_Mese','y')]
    e_=np.array((.345,0,-.220));e_/=np.linalg.norm(e_);n_=np.array((.220,0,.345));n_/=np.linalg.norm(n_);o_=np.array((.0275,0,.140));pt=lambda u,h:tuple(o_+e_*u+n_*h)
    S=kavis([pt(-.100,.003),pt(-.070,.004),pt(-.058,.040),pt(.058,.040),pt(.070,.004),pt(.100,.003)],[0,.012,.014,.014,.012,0],5);SP=[];SF=[]
    for i,p_ in enumerate(S):
        t_=np.array(S[min(i+1,len(S)-1)])-np.array(S[max(i-1,0)]);t_/=np.linalg.norm(t_);g_=np.array((t_[2],0,-t_[0]));SP+=[tuple(np.array(p_)+g_*a_*.0028+np.array((0,b_*.0135,0))) for a_,b_ in((-1,-1),(-1,1),(1,1),(1,-1))]
    for i in range(len(S)-1): SF+=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for j in range(4)]
    n4=len(SP);SF+=[(0,1,2,3),(n4-4,n4-3,n4-2,n4-1)];L.append(bit('t2',SP,SF,'MP_Pas',aci=30))
    for s in(-1,1): c_=o_+e_*s*.086+n_*.005;L.append(boru('t3%d'%s,[tuple(c_),tuple(c_+n_*.007)],.0085,'MP_Pas',6))
    birles('Takoz',L)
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
        for ad in('GergiGovde','GergiKol','GergiUc'): PAR[ad].location=(0,0,.05)
        u=PAR['GergiUc'].copy();s.collection.objects.link(u);u.rotation_euler=(0,0,math.pi);PAR['GergiKol'].rotation_euler=(math.radians(20),0,0);PAR['Takoz'].location=(.15,.42,0);PAR['Kelepce'].location=(.05,-.45,.08);PAR['Bakla'].hide_render=True
        for i in range(12):
            q=PAR['Bakla'].copy();q.hide_render=False;s.collection.objects.link(q);q.location=(.355+.046*i,0,.05);q.rotation_euler=(math.pi/2*(i%2),0,0)
        for ad,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,r_,me_=REN.get(ad,((.5,.5,.5),.8,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r_;q.inputs['Metallic'].default_value=me_
        bpy.ops.mesh.primitive_plane_add(size=8);l=bpy.data.lights.new('l','AREA');l.energy=60;l.size=1;q=bpy.data.objects.new('l',l);q.location=(1,-1.2,2);q.rotation_euler=(V((0,0,0))-V(q.location)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12;s.render.resolution_x=1000;s.render.resolution_y=620;co.location=(.45,-.80,.62);co.rotation_euler=(V((.12,.02,.07))-V(co.location)).to_track_quat('-Z','Y').to_euler();c.lens=48;s.render.filepath='/tmp/ag.png';bpy.ops.render.render(write_still=True)
