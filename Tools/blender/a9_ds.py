# ALÇAK DORSE (ağır kurtarma, resim AgirKurtarma/sahip/05): kaz boynu, alçak tabla, üç çift tekerli dingil. Ölçü: çekiciyle aynı ölçek (47,7 piksel/m yan görünüş). Sıfır noktası kral pimi, +X ön, +Y sol, yer z=0.
# Yükü taşıyan iki beşik ayrı parçadır (Besik): F-1 kendi taşıma arabasıyla biner, beşik sonraki yük içindir.      python3 Tools/blender/a9_ds.py [bak] [cik]
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_k=open(_d+'/a9_ck.py',encoding='utf-8').read();exec(_k[:_k.index("\nif __name__=='__main__':")+1])
RT,RJ=.420,.192;EN_=1.30;DX=(-6.60,-7.75,-8.90);SK='CK_DorseBoya'      # 8.25-15 lastik 0,84 m; dingil aralığı 1,15 m
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ust=[(.62,1.70),(-1.55,1.76),(-1.86,1.71),(-2.08,1.58),(-2.22,1.36),(-2.32,1.10),(-2.40,1.04)];alt=[(.62,1.335),(-1.20,1.335),(-1.52,1.25),(-1.72,1.08),(-1.82,.86),(-1.90,.58),(-2.40,.56)]
    U=kavis(ust,[0,.3,.25,.3,.3,.12,0],8);A=kavis(alt,[0,.3,.25,.3,.2,.10,0],8);yp=[tuple(p) for p in U]+[tuple(p) for p in A[::-1]]
    for s,S in((1,'L'),(-1,'R')):
        y=s*.55;kesit('Boyun_Govde_'+S,yp,y-.012,y+.012,SK,'y')
        for ad,L_,w in(('Ust',U,.085),('Alt',A,.085)):      # kaz boynunun başlıkları: eğriyi izleyen lama
            P=[];F=[];n=len(L_)
            for p in L_: P+=[(p[0],y-w,p[1]-.010),(p[0],y+w,p[1]-.010),(p[0],y+w,p[1]+.010),(p[0],y-w,p[1]+.010)]
            for i in range(n-1): F+=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for j in range(4)]
            F+=[(0,1,2,3),tuple((n-1)*4+j for j in range(4))];bit('Boyun_%s_%s'%(ad,S),P,F,SK,aci=50)
        civ('Boyun_Civata_'+S,[((-1.92-.05*k,y+s*.013,1.40-.13*k),'y' if s>0 else '-y') for k in range(5)],.020)
        # yan kirişler: I kesit, tabladan arkaya
        kesit('Kiris_'+S,[(s*1.10,.56),(s*1.28,.56),(s*1.28,.585),(s*1.205,.585),(s*1.205,1.005),(s*1.28,1.005),(s*1.28,1.03),(s*1.10,1.03),(s*1.10,1.005),(s*1.175,1.005),(s*1.175,.585),(s*1.10,.585)],-6.05,-2.32,SK)
        q=[(-6.05,1.03),(-6.05,.56),(-6.18,.70),(-6.45,.88),(-9.35,.88),(-9.66,.98),(-9.66,1.10),(-6.35,1.10),(-6.20,1.05)];kesit('Arka_Kiris_'+S,q,s*1.17,s*1.215,SK,'y');kesit('Arka_Baslik_'+S,[(-9.66,1.10),(-6.33,1.10),(-6.33,1.115),(-9.66,1.115)],s*1.02,s*1.30,SK,'y')
        for k,x in enumerate(np.arange(-5.7,-2.4,.55)): kutu('Yan_Dikme%d_%s'%(k,S),(x-.010,min(s*1.205,s*1.278),.585),(x+.010,max(s*1.205,s*1.278),1.005),SK,0);boru('Bag_Halkasi%d_%s'%(k,S),kavis([(x+.20,s*1.275,.93),(x+.20,s*1.36,.93),(x+.32,s*1.36,.93),(x+.32,s*1.275,.93)],[0,.03,.03,0],4),.013,'MP_Pas',8)
        for k,x in enumerate((-2.65,-4.2,-5.8,-7.2,-9.5)): ayn(lambda ad:don(ad,[(1.216,.028),(1.232,.028),(1.244,.020),(1.248,0)],'MP_Turuncu' if k<4 else 'MP_Kirmizi',18,'y',(x,0,.80 if k<3 else 1.0)),'Yan_Isik%d'%k) if s>0 else None
        birles('Reflektor_'+S,[kutu('rf%d'%k,(x-.13,min(s*1.206,s*1.209),.90),(x+.13,max(s*1.206,s*1.209),.945),'MP_Kirmizi' if k%2 else 'CK_Beyaz',0) for k,x in enumerate((-2.55,-3.75,-4.95))])
        kesit('Ayak_'+S,kavis([(-1.99,.60),(-2.13,.60),(-2.13,.20),(-1.99,.20)],.01),s*.70-.05,s*.70+.05,'MP_Sase','y');kutu('Ayak_Taban_'+S,(-2.18,s*.70-.13,.165),(-1.94,s*.70+.13,.19),'MP_Sase',.004)
        # bayraklar: arkada iki kırmızı
        boru('Bayrak_Direk_'+S,[(-9.60,s*1.24,1.10),(-9.60,s*1.27,1.72)],.008,'MP_Pas',8);P=[];F=[]
        for i in range(9):
            for j in range(6): u=i/8;v=j/5;P.append((-9.60-.34*u,s*1.262+.022*math.sin(u*7+v*1.2)*u,1.70-.36*v-(.5-v)*.30*u*1.0-.03*u*u))
        for i in range(8): F+=[(i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j) for j in range(5)]
        bit('Bayrak_'+S,P,F,'CK_Bayrak',aci=80)
    birles('Boyun_Travers',[kutu('bt%d'%k,(x-.05,-.55,z0),(x+.05,.55,z1),SK,.006) for k,(x,z0,z1) in enumerate(((.57,1.36,1.68),(-.55,1.36,1.60),(-1.45,1.33,1.66),(-2.27,.62,1.05)))]+[kutu('bt9',(-.62,-.55,1.312),(.60,.55,1.335),SK,.003)])
    don('Kral_Pimi',[(1.312,.045),(1.29,.045),(1.285,.0365),(1.262,.0365),(1.258,.0445),(1.235,.0445),(1.23,.040),(1.23,0)],'CK_Gres',28,'z')
    birles('Boyun_Vinc',[don('bv0',[(-.24,0),(-.24,.14),(-.225,.145),(-.222,.075),(.222,.075),(.225,.145),(.24,.14),(.24,0)],'CK_Celik',36,'y',(-.95,0,1.62))]+[don('bvh%d'%k,[(-.215+.0215*k,.078),(-.211+.0215*k,.094),(-.204+.0215*k,.097),(-.197+.0215*k,.094),(-.1935+.0215*k,.078)],'CK_Halat',28,'y',(-.95,0,1.62)) for k in range(20)]+[kutu('bv%s'%s,(-1.05,s*.30-.02,1.45),(-.85,s*.30+.02,1.72),'CK_Celik',.006) for s in(-1,1)])
    birles('Hortum_Baglanti',[kutu('hb0',(.60,-.30,1.42),(.64,.30,1.60),'CK_Celik',.006)]+[don('hb%d'%(k+1),[(.64,.030),(.665,.030),(.668,.022),(.70,.020),(.70,0)],mt,20,'x',(0,-.18+.18*k,1.51)) for k,mt in enumerate(('MP_Kara','CK_KirmiziHortum','CK_MaviHortum'))])
    # tabla: enine traversler ve boyuna meşe kalaslar
    birles('Travers',[kesit('tr%d'%k,[(x-.05,.86),(x+.05,.86),(x+.05,.872),(x+.006,.872),(x+.006,.978),(x+.05,.978),(x+.05,.990),(x-.05,.990),(x-.05,.978),(x-.006,.978),(x-.006,.872),(x-.05,.872)],-1.175,1.175,'MP_Sase','y') for k,x in enumerate(np.arange(-5.95,-2.35,.40))])
    rg=np.random.default_rng(5);L=[]
    for k in range(9):
        y=-1.06+.265*k;L.append(kutu('kl%d'%k,(-6.02+rg.uniform(0,.03),y-.128,.990+rg.uniform(-.002,.003)),(-2.42-rg.uniform(0,.03),y+.128,1.036+rg.uniform(-.003,.003)),'CK_Mese',.005))
    birles('Kalaslar',L);birles('Kalas_Civata',[don('kc%d%d'%(i,j),[(1.034,.013),(1.0405,.012),(1.041,0)],'MP_Pas',10,'z',(x,-1.06+.265*j+.07*(-1)**(i+j),0)) for i,x in enumerate(np.arange(-5.95,-2.35,.80)) for j in range(9)])
    # arka tabla ve rampa: tekerlerin üstü kaburgalı sac
    levha('Arka_Tabla',[(-9.62,-1.02),(-6.34,-1.02),(-6.34,1.02),(-9.62,1.02)],lambda x,y:np.c_[x,y,1.118+.004*(np.sin(np.asarray(x)*2*math.pi/.09)>.55)],SK,e=.09,kiv=.012);kutu('Arka_Alin',(-9.70,-1.30,.93),(-9.655,1.30,1.115),SK,.006);L=[]
    for s in(-1,1):
        for k,(y,mt) in enumerate(((.62,'MP_Kirmizi'),(.80,'MP_Kirmizi'),(.98,'MP_Turuncu'))): L.append((s,k,y,mt))
    for s,k,y,mt in L: S='L' if s>0 else 'R';birles('Stop%d_%s'%(k,S),[don('s0',[(-9.70,0),(-9.70,.056),(-9.712,.056),(-9.714,.046)],'MP_Pas',24,'x',(0,s*y,1.02)),don('s1',[(-9.713,.050),(-9.722,.040),(-9.727,0)],mt,24,'x',(0,s*y,1.02))])
    birles('Arka_Reflektor',[kutu('ar%d'%k,(-9.7035,-.42+.17*k,.985),(-9.700,-.27+.17*k,1.03),'MP_Kirmizi' if k%2 else 'CK_Beyaz',0) for k in range(5)])
    for s,S in((1,'L'),(-1,'R')): kesit('Paspas_Dorse_'+S,[(-9.50,.28),(-9.49,.28),(-9.49,.90),(-9.50,.90)],s*.62,s*1.26,'MP_Kaucuk','y')
    # dingiller
    for i,x in enumerate(DX):
        boru('Dingil%d'%i,[(x,-1.02,RT),(x,1.02,RT)],.064,'MP_Sase',16)
        for s,S in((1,'L'),(-1,'R')):
            don('Dorse_Kampana%d_%s'%(i,S),[(s*.58,0),(s*.58,.165),(s*.60,.172),(s*.78,.172),(s*.79,.12),(s*.80,0)],'MP_Dokum',40,'y',(x,0,RT));Q=[]
            for k in range(7):
                l=.50*(1-.70*k/7);u=np.linspace(-l,l,11);P=[];F=[]
                for q in u: z0=.70-.10*(q/.5)**2*-1*-1-.012*k;P+=[(x+q,s*.46-.036,z0-.005),(x+q,s*.46+.036,z0-.005),(x+q,s*.46+.036,z0+.005),(x+q,s*.46-.036,z0+.005)]
                for j in range(10): F+=[(j*4+m,j*4+(m+1)%4,(j+1)*4+(m+1)%4,(j+1)*4+m) for m in range(4)]
                Q.append(bit('yy%d'%k,P,F+[(0,1,2,3),(40,41,42,43)],'MP_Sase',duz=True))
            Q+=[kutu('yz%d'%m,(x+m*.05-.008,s*.46-.05,.47),(x+m*.05+.008,s*.46+.05,.73),'MP_Pas',.003) for m in(-1,1)]+[kutu('yq%d'%m,(x+m*.555-.035,s*.46-.05,.58),(x+m*.555+.035,s*.46+.05,.89),SK,.008) for m in(-1,1)];birles('Dorse_Yay%d_%s'%(i,S),Q)
        birles('Dorse_Fren%d'%i,[don('df',[(-.07,0),(-.065,.055),(-.04,.072),(0,.085),(.04,.072),(.065,.05),(.07,0)],SK,24,'x',(x+.24,.25,RT+.13)),boru('dg',[(x+.17,.25,RT+.13),(x+.06,.25,RT+.10)],.009,'MP_Pas',8)])
    for s,S in((1,'L'),(-1,'R')): kutu('Orta_Boylam_'+S,(-9.60,s*.46-.045,.88),(-6.05,s*.46+.045,1.10),SK,.004)
    # küçük lastik: 11.00-20 kesiti 8.25-15'e indirgenir
    def lastik8(ad):
        n=150;yn=[(-.082,RJ-.003),(-.092,RJ+.010),(-.112,.255),(-.117,.300),(-.115,.318),(-.117,.324),(-.112,.352),(-.103,.390),(-.092,.408)];P=[];F=[]
        for k in range(n):
            a=2*math.pi*k/n;zz=.0040*(1 if k%6<3 else -1);pr=list(yn)
            for q in(-.046,0,.046): pr+=[(q-.0058+zz,RT-.009*(q/.092)**2),(q-.0036+zz,RT-.014),(q+.0036+zz,RT-.014),(q+.0058+zz,RT-.009*(q/.092)**2)]
            pr+=[(-h,r) for h,r in yn[::-1]];m=len(pr);P+=[(r*math.cos(a),h,r*math.sin(a)) for h,r in pr]
        for k in range(n): F+=[(k*m+j,k*m+j+1,((k+1)%n)*m+j+1,((k+1)%n)*m+j) for j in range(m-1)]
        return bit(ad,P,F,'MP_Lastik',aci=40)
    lastik8('l');L=[don('j0',[(-.084,RJ-.002),(-.095,RJ+.008),(-.088,RJ-.010),(-.04,RJ-.018),(.04,RJ-.018),(.084,RJ-.010),(.095,RJ+.008),(.090,RJ+.011),(.084,RJ-.001)],'CK_Jant',56),don('j1',[(.040,.176),(.040,.170),(-.010,.160),(-.030,.140),(-.034,.075)],'CK_Jant',56),don('j2',[(-.034,.078),(.060,.074),(.068,.066),(.085,.062),(.092,.050),(.094,0)],'MP_Pas',28)]
    for k in range(8): a=k*math.pi/4;L+=[don('jb%d'%k,[(-.034,.018),(-.016,.017),(-.013,.012),(.004,.011),(.005,0)],'MP_Pas',6,yer=(.112*math.cos(a),0,.112*math.sin(a)),duz=True)]
    birles('Teker_Dorse',['l']+L)
    # beşikler (ayrı): iki eğri yatak, tabanında kızak, köşesinde payanda ve zincir gözü
    L=[]
    for i,x in enumerate((-3.10,-5.30)):
        t=np.linspace(math.radians(205),math.radians(335),22);ic=[(1.12*math.cos(a)*1.0,2.10+1.05*math.sin(a)) for a in t];dis=[(-1.16,ic[0][1]+.06),(-1.16,1.16),(1.16,1.16),(1.16,ic[-1][1]+.06)]
        L+=[kesit('bs%d%d'%(i,j),[tuple(p) for p in ic]+dis[::-1],x+q-.010,x+q+.010,'CK_Celik') for j,q in enumerate((-.11,.11))];P=[];F=[];n=len(ic)
        for y,z in ic: P+=[(x-.15,y,z),(x+.15,y,z),(x+.15,y,z+.022),(x-.15,y,z+.022)]
        for j in range(n-1): F+=[(j*4+m,j*4+(m+1)%4,(j+1)*4+(m+1)%4,(j+1)*4+m) for m in range(4)]
        L+=[bit('by%d'%i,P,F+[(0,1,2,3),tuple((n-1)*4+m for m in range(4))],'MP_Kaucuk',aci=60),kutu('bt%d'%i,(x-.20,-1.20,1.040),(x+.20,1.20,1.165),'CK_Celik',.008)]+[kutu('bd%d%d'%(i,j),(x-.105,y-.012,1.16),(x+.105,y+.012,2.08-1.05*math.sqrt(1-(y/1.12)**2)),'CK_Celik',0) for j,y in enumerate((-1.02,-.62,.62,1.02))]
        for s in(-1,1): L.append(boru('bp%d%d'%(i,s),[(x,s*1.10,1.60),(x+(.75 if i==0 else -.75)*0+.62*(1 if i==0 else -1),s*1.10,1.07)],.030,'CK_Celik',10))
    birles('Besik',L)
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons));IC_=((1.115,1),(.855,0))
    if 'cik' in sys.argv:
        from a9_cikis import cikar
        CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/dorse/';os.makedirs(CK,exist_ok=True);yer=lambda k:tuple(sum((V(q) for q in PAR[k].bound_box),V((0,0,0)))/8);G=dict(Besik=(['Besik'],(0,0,0),'Govde'),Teker=(['Teker_Dorse'],(0,0,0),''))
        for S in 'LR': G['Bayrak_'+S]=(['Bayrak_'+S],(-9.60,(1.262 if S=='L' else -1.262),1.54),'Govde');G['Ayak_'+S]=(['Ayak_'+S,'Ayak_Taban_'+S],(0,0,0),'Govde');[G.update({'Stop%d_%s'%(k,S):(['Stop%d_%s'%(k,S)],yer('Stop%d_%s'%(k,S)),'Govde')}) for k in range(3)]
        al={q for v in G.values() for q in v[0]};G['Alt']=([k for k in PAR if k not in al and k.startswith(('Dingil','Dorse_','Travers'))],(0,0,0),'Govde');al|=set(G['Alt'][0]);G['Govde']=([k for k in PAR if k not in al],(0,0,0),'')
        cikar(PAR,G,[('Teker_Dorse',x,s*y,RT,s<0) for x in DX for s in(1,-1) for y,_ in IC_],'DS',CK,'A9_DS.json',dict(dingil=[x*100 for x in DX],iz=[111.5,85.5],yaricap=RT*100,tabla=[-602,-242,103.6]))
    if 'bak' in sys.argv:
        REN=dict(CK_DorseBoya=((.115,.115,.095),.6,.2),CK_Mese=((.17,.12,.075),.8,0),CK_Bayrak=((.45,.02,.02),.7,0),CK_Beyaz=((.6,.6,.57),.5,0),CK_Celik=((.115,.10,.085),.65,.3),CK_Halat=((.10,.09,.08),.6,.6),CK_Jant=((.30,.27,.23),.55,.3),CK_Gres=((.03,.028,.025),.35,.5),CK_KirmiziHortum=((.30,.02,.015),.5,0),CK_MaviHortum=((.02,.05,.20),.5,0),MP_Sase=((.050,.046,.042),.72,.3),MP_Dokum=((.085,.055,.042),.75,.4),MP_Lastik=((.022,.022,.022),.85,0),MP_Pas=((.10,.06,.04),.7,.4),MP_Kara=((.01,.01,.01),.8,0),MP_Kaucuk=((.015,.015,.015),.7,0),MP_Turuncu=((.55,.12,.01),.15,0),MP_Kirmizi=((.35,.01,.01),.15,0),MP_Yer=((.62,.62,.62),.9,0))
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.64,.66,1)
        for x in DX:
            for y in(1,-1):
                for iy,ds in IC_: q=PAR['Teker_Dorse'].copy();q.location=(x,y*iy,RT);q.rotation_euler=(0,.4*x,0 if (y>0) else math.pi);s.collection.objects.link(q)
        PAR['Teker_Dorse'].hide_render=True;bpy.ops.mesh.primitive_plane_add(size=80);bpy.context.object.data.materials.append(mal('MP_Yer'))
        for ad,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,r_,me_=REN.get(ad,((.8,0,.8),.5,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r_;q.inputs['Metallic'].default_value=me_
        for p,e,en in(((3,8,7),1800,5),((-9,-6,6),1000,6),((-13,6,6),1200,6)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((-4,0,1))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=480
        for k,p,h,f in(('arka',(-15.5,6.2,3.4),(-4.9,-.1,.95),52),('on',(6.2,7.5,3.2),(-3.7,0,1.0),46)): co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;s.render.filepath='/tmp/ds_%s.png'%k;bpy.ops.render.render(write_still=True)
