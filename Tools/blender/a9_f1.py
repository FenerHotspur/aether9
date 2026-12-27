# F-1 MOTORU, nozul uzantısı sökülmüş (yol hâli), ve yatay taşıma arabası. Biçim: AgirKurtarma/sahip/08; ölçü: NOT.md (ağız 2,88 m, boy ~3,9 m, araba 4,64 x 3,61 m).
# Motor önce dik kurulur (z: ağız 0, tepe 3,9), sonra yatırılır: ağız arkaya (-X), kardan öne (+X). Sıfır: arabanın ortası, tekerlerin altı.      python3 Tools/blender/a9_f1.py [bak] [cik]
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_k=open(_d+'/a9_ck.py',encoding='utf-8').read();exec(_k[:_k.index("\nif __name__=='__main__':")+1])
from mathutils import Matrix as Mx
IN,CE,KO,PA='F1_Inconel','F1_Celik','F1_Koyu','F1_Boru'
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PR=[(0,1.440),(.06,1.436),(.30,1.372),(.62,1.255),(.95,1.090),(1.25,.910),(1.50,.735),(1.68,.605),(1.82,.530),(1.95,.505),(2.08,.520),(2.22,.548),(2.50,.560)]
    ry=lambda z:float(egri(PR,[z])[0])
    # yanma odası ve çan: 178 birincil boru, 3:1'den sonra 356 (geçiş z 0,95'te)
    def can(ad,z0,z1,nb,m):
        k=6;n=nb*k;zz=np.linspace(z0,z1,m);P=[];F=[]
        for z in zz:
            r=ry(z);w=math.pi*r/nb
            for i in range(n): a=2*math.pi*i/n;u=(i%k)/k*2-1;P.append((( r+w*math.sqrt(max(0,1-u*u*.94)))*math.cos(a),(r+w*math.sqrt(max(0,1-u*u*.94)))*math.sin(a),z))
        for j in range(m-1): F+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
        return bit(ad,P,F,IN,aci=70)
    L=[can('c0',.05,.96,178,9),can('c1',.95,2.32,89,12)]
    for i,z in enumerate(list(np.arange(.17,.95,.115))+list(np.arange(1.02,1.75,.10))+[1.84,1.95,2.06,2.17]): r=ry(z)+.020;h=.017 if z<1.7 else .022;L.append(don('b%d'%i,[(z-h,r-.012),(z-h,r+.012),(z-h*.6,r+.018),(z+h*.6,r+.018),(z+h,r+.012),(z+h,r-.012)],CE,96,'z'))
    L.append(don('b_ic',[(0.0,1.425),(.3,1.345),(.62,1.225),(.95,1.06),(1.25,.88),(1.5,.70),(1.70,.56),(1.85,.46),(2.0,.4445),(2.2,.50),(2.45,.50),(2.45,0)],KO,96,'z'));birles('Can',L)
    don('Agiz_Flans',[(-.020,1.415),(-.020,1.520),(.022,1.520),(.022,1.445)],CE,128,'z');civ('Agiz_Civata',[((1.49*math.cos(a),1.49*math.sin(a),.022),'z') for a in np.linspace(0,2*math.pi,72,endpoint=False)],.017,'MP_Celik')
    # egzoz halkası: çanın çevresinde, girişte kalın, karşıda ince
    def halka(ad,R,z,r0,r1,mt,n=80,m=20,a0=0.):
        P=[];F=[]
        for i in range(n):
            a=2*math.pi*i/n;r=r1+(r0-r1)*(.5+.5*math.cos(a-a0))**.8
            for j in range(m): b=2*math.pi*j/m;P.append(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),z+r*math.sin(b)))
        for i in range(n): F+=[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for j in range(m)]
        return bit(ad,P,F,mt,aci=60)
    L=[halka('h0',1.560,.30,.205,.115,PA)]
    for i in range(24):
        a=2*math.pi*(i+.5)/24;r=.115+.09*(.5+.5*math.cos(a))**.8+.010;t=np.linspace(0,2*math.pi,25);L.append(boru('hk%d'%i,[((1.560+r*math.cos(b))*math.cos(a),(1.560+r*math.cos(b))*math.sin(a),.30+r*math.sin(b)) for b in t],.010,CE,6,False))
    birles('Egzoz_Halka',L)
    # enjektör, oksijen kubbesi, kardan
    birles('Kubbe',[don('k0',[(2.30,.55),(2.30,.665),(2.345,.672),(2.36,.672),(2.36,.655),(2.43,.655),(2.43,.675),(2.49,.675),(2.49,.62),(2.60,.60),(2.72,.52),(2.80,.38),(2.83,.24),(2.86,.235),(2.95,.235),(2.95,0)],CE,72,'z')]+[don('kc%d'%i,[(2.49,.019),(2.515,.018),(2.516,.011),(2.535,.011),(2.536,0)],'MP_Celik',6,'z',(.645*math.cos(a),.645*math.sin(a),0),duz=True) for i,a in enumerate(np.linspace(0,2*math.pi,44,endpoint=False))])
    birles('Kardan',[kutu('g0',(-.21,-.21,2.95),(.21,.21,3.00),CE,.012),kutu('g1',(-.075,-.20,3.00),(.075,.20,3.11),CE,.03,3),kutu('g2',(-.20,-.075,3.08),(.20,.075,3.19),CE,.03,3),don('g3',[(3.19,0),(3.19,.255),(3.235,.260),(3.24,.250),(3.24,0)],CE,48,'z')]+[don('gc%d'%i,[(3.24,.016),(3.262,.015),(3.263,0)],'MP_Celik',6,'z',(.20*math.cos(a),.20*math.sin(a),0),duz=True) for i,a in enumerate(np.linspace(0,2*math.pi,8,endpoint=False))])
    # ---- turbopompa: odanın yanında, dik eksen (x=1,02)
    TX=1.02;q=lambda ad,pr,mt,n=56:don(ad,pr,mt,n,'z',(TX,0,0))
    birles('Turbopompa',[q('t0',[(3.62,.345),(3.62,.415),(3.585,.415),(3.585,.355),(3.40,.345),(3.32,.36)],CE),q('t1',[(3.34,.30),(3.32,.44),(3.27,.50),(3.18,.515),(3.10,.50),(3.05,.44),(3.03,.36)],CE),q('t2',[(3.04,.36),(3.02,.40),(2.98,.40),(2.96,.355),(2.86,.345),(2.84,.40),(2.80,.40)],CE),q('t3',[(2.81,.38),(2.77,.50),(2.70,.545),(2.60,.545),(2.53,.50),(2.50,.40)],CE),q('t4',[(2.51,.36),(2.44,.35),(2.42,.40),(2.38,.40),(2.36,.34),(2.28,.34)],CE),q('t5',[(2.30,.33),(2.27,.47),(2.22,.50),(2.10,.50),(2.05,.47),(2.02,.41),(1.98,.40)],KO)]+
        [don('tc%d'%i,[(3.585,.016),(3.560,.015),(3.559,0)],'MP_Celik',6,'z',(TX+.385*math.cos(a),.385*math.sin(a),0),duz=True) for i,a in enumerate(np.linspace(0,2*math.pi,30,endpoint=False))]+[don('td%d'%i,[(2.02,.02),(2.0,.019),(1.985,.012),(1.984,0)],'MP_Celik',6,'z',(TX+.445*math.cos(a),.445*math.sin(a),0),duz=True) for i,a in enumerate(np.linspace(0,2*math.pi,26,endpoint=False))]+
        [kutu('tk%d'%i,(-.022,.36,2.84),(.022,.42,3.05),CE,.004) for i in range(0)])
    don('Oksijen_Kapak',[(3.622,0),(3.622,.420),(3.650,.420),(3.660,.40),(3.662,0)],'F1_KapakKirmizi',56,'z',(TX,0,0))
    # ısı eşanjörü: türbinden egzoz halkasına, körüklü
    kr=[]
    for k in range(9): kr+=[(1.10-.034*k,.300),(1.092-.034*k,.335),(1.080-.034*k,.335),(1.072-.034*k,.300)]
    birles('Isi_Esanjoru',[q('e0',[(1.99,.40),(1.93,.38),(1.88,.42),(1.80,.44),(1.40,.44),(1.32,.42),(1.24,.36),(1.18,.31),(1.16,.36),(1.12,.36),(1.10,.31)],PA),q('e1',kr,PA)]+[q('ek%d'%k,[(z-.018,.440),(z-.018,.456),(z+.018,.456),(z+.018,.440)],CE) for k,z in enumerate((1.45,1.60,1.75))]+[boru('e2',[(TX,0,.80),(TX+.02,0,.68),(TX+.10,0,.56),(TX+.24,0,.44),(TX+.42,0,.35),(TX+.54,0,.30)],[.30,.30,.29,.27,.24,.21],PA,28,False)])
    # ---- iki oksijen hattı (pompadan kubbeye) ve iki yakıt hattı
    def flans(ad,p,e,r,n=14):      # iki yüzlü flanş, cıvatalı
        p=np.array(p,float);e=np.array(e,float);e/=np.linalg.norm(e);u=np.cross(e,(0,0,1.) if abs(e[2])<.9 else (1.,0,0));u/=np.linalg.norm(u);w=np.cross(e,u);L=[boru(ad+'a',[p-e*.028,p+e*.028],r+.045,CE,32),boru(ad+'b',[p-e*.003,p+e*.003],r+.048,KO,32)]
        for i in range(n): a=2*math.pi*i/n;c=p+(u*math.cos(a)+w*math.sin(a))*(r+.026);L.append(boru(ad+'c%d'%i,[c-e*.050,c+e*.050],.0125,'MP_Celik',6))
        return birles(ad,L)
    for s,S in((1,'L'),(-1,'R')):
        y=kavis([(TX,s*.40,3.18),(TX-.02,s*.86,3.18),(.10,s*.92,3.12),(-.02,s*.80,2.72),(-.02,s*.50,2.66)],[0,.26,.30,.22,0],10);boru('Ok_Hat_'+S,[tuple(p) for p in y],.135,PA,22);flans('Ok_Flans1_'+S,(TX-.42,s*.873,3.166),(-.92,s*.06,-.06),.135);flans('Ok_Flans2_'+S,(-.02,s*.62,2.69),(0,s*-1,-.2),.135)
        birles('Ok_Vana_'+S,[boru('v0',[(TX-.62,s*.88,3.16),(TX-.90,s*.905,3.13)],.185,CE,26),boru('v1',[(TX-.76,s*.89,3.14),(TX-.76,s*1.20,3.24)],.085,CE,20),boru('v2',[(TX-.76,s*1.20,3.24),(TX-.76,s*1.27,3.262)],.105,CE,20)])
        y=kavis([(TX+.02,s*.46,2.65),(TX-.10,s*.90,2.60),(.36,s*.98,2.42),(.10,s*.88,2.16),(.04,s*.62,2.33)],[0,.22,.30,.20,0],10);boru('Ya_Hat_'+S,[tuple(p) for p in y],.110,PA,20);flans('Ya_Flans1_'+S,(.58,s*.945,2.50),(-.9,s*.08,-.30),.110,12)
        birles('Ya_Vana_'+S,[boru('w0',[(.50,s*.955,2.475),(.28,s*.965,2.375)],.150,CE,24),boru('w1',[(.39,s*.96,2.42),(.39,s*1.22,2.46)],.070,CE,18)])
        # yakıt giriş dirsekleri (dıştan pompaya) ve kapakları
        y=kavis([(TX+.10,s*.40,2.66),(TX+.42,s*.50,2.66),(TX+.46,s*.52,3.02)],[0,.20,0],10);boru('Ya_Giris_'+S,[tuple(p) for p in y],.150,CE,24);boru('Ya_Giris_Kapak_'+S,[(TX+.46,s*.52,3.02),(TX+.46,s*.52,3.05)],.195,'F1_KapakKirmizi',28)
        # yönlendirme kolu ve hidrolik itici
        a=(-.02,s*.66,2.40);b_=(-.62,s*.62,2.62);birles('Itici_'+S,[boru('i0',[(-.42,s*.40,2.36),(-.98,s*.42,2.52)],[.055,.045],CE,14),boru('i1',[(-.40,s*.40,2.12),(-.98,s*.42,2.52)],[.045,.045],CE,14),don('i2',[(-.05,.0),(-.05,.075),(.05,.075),(.05,0)],CE,22,'y',(-1.0,s*.42,2.53)),boru('i3',[(-1.0,s*.42,2.56),(-.86,s*.40,2.90)],.052,'MP_Krom',16),boru('i4',[(-.89,s*.405,2.83),(-.74,s*.385,3.20)],.082,CE,20),boru('i5',[(-.74,s*.385,3.20),(-.69,s*.38,3.32)],.045,CE,14)])
    # gaz üreteci: türbinin yanında küre ve borusu
    birles('Gaz_Ureteci',[don('gu0',[(-.20,0),(-.19,.08),(-.14,.15),(0,.20),(.14,.15),(.19,.08),(.20,0)],CE,32,'z',(TX+.62,0,2.42)),boru('gu1',kavis([(TX+.62,0,2.26),(TX+.62,0,2.13),(TX+.36,0,2.13)],[0,.10,0],6),.125,PA,20),boru('gu2',[(TX+.62,-.0,2.60),(TX+.62,0,2.78)],.075,CE,18),kutu('gu3',(TX+.52,-.11,2.74),(TX+.72,.11,2.92),CE,.02)])
    # ince borular ve kablolar: belirli uçlardan belirli uçlara, çanı izleyen
    rg=np.random.default_rng(69);L=[]
    def iz(a,z0,z1,d,r,mt,n=14): return boru('n%d'%len(L),[((ry(max(z,0))+d)*math.cos(a+.04*math.sin(z*5)),(ry(max(z,0))+d)*math.sin(a+.04*math.sin(z*5)),z) for z in np.linspace(z0,z1,n)],r,mt,8)
    for a,z0,z1,d,r,mt in((2.2,.10,2.35,.075,.020,CE),(2.26,.10,2.35,.075,.014,CE),(-2.3,.42,2.30,.07,.024,CE),(3.14,.50,2.30,.085,.030,PA),(1.45,.55,2.20,.07,.014,'MP_Kaucuk'),(-1.5,.55,2.25,.07,.018,CE),(-1.56,.55,2.25,.07,.010,'MP_Kaucuk'),(2.75,.50,2.30,.07,.012,CE)): L.append(iz(a,z0,z1,d,r,mt))
    for k in range(14):
        a=rg.uniform(0,2*math.pi);r0,r1=rg.uniform(.68,.80,2);z0,z1=rg.uniform(2.05,2.9,2);am=a+rg.uniform(.5,1.4);t=np.linspace(0,1,12);L.append(boru('m%d'%k,[((r0+(r1-r0)*u+.05*math.sin(u*math.pi))*math.cos(a+(am-a)*u),(r0+(r1-r0)*u+.05*math.sin(u*math.pi))*math.sin(a+(am-a)*u),z0+(z1-z0)*u*u*(3-2*u)) for u in t],float(rg.choice([.010,.014,.018])),str(rg.choice([CE,CE,'MP_Kaucuk','MP_Pas'])),8))
    birles('Ince_Borular',L)
    birles('Agiz_Kapak',[don('ak',[(-.060,0),(-.060,1.50),(-.052,1.525),(-.022,1.525)],'F1_KapakKirmizi',96,'z')]+[boru('akt%d'%i,kavis([(.95*math.cos(a)-.12*math.sin(a),.95*math.sin(a)+.12*math.cos(a),-.055),(.95*math.cos(a)-.12*math.sin(a),.95*math.sin(a)+.12*math.cos(a),-.13),(.95*math.cos(a)+.12*math.sin(a),.95*math.sin(a)-.12*math.cos(a),-.13),(.95*math.cos(a)+.12*math.sin(a),.95*math.sin(a)-.12*math.cos(a),-.055)],[0,.03,.03,0],4),.013,'MP_Pas',8) for i,a in enumerate((0,1.57,3.14,4.71))])
    # yatır: ağız -X'e; pompa yukarıda kalsın (x -> z)
    ZM=2.18;M_=Mx(((0,0,1,-1.95),(0,1,0,0),(1,0,0,ZM),(0,0,0,1)))      # dik (x,y,z) -> yatık (z-1.95, y, x+ZM): pompa üstte; el kuralı için y ters
    M_=Mx(((0,0,1,-1.95),(0,-1,0,0),(1,0,0,ZM),(0,0,0,1)));F1=list(PAR)
    for k in F1: PAR[k].data.transform(M_);PAR[k].data.update()
    # ================= TAŞIMA ARABASI: sarı boyalı çelik çerçeve, önde kardan sehpası, arkada halka yatağı, dört döner teker
    SA='F1_ArabaBoya';X0,X1,Y0=-2.32,2.32,1.74
    kr_=lambda ad,a,b_:kutu(ad,a,b_,SA,.010)
    L=[kr_('a%d'%k,*q) for k,q in enumerate((((X0,Y0-.16,.34),(X1,Y0,.56)),((X0,-Y0,.34),(X1,-Y0+.16,.56)),((X0+.012,-Y0+.10,.35),(X0+.18,Y0-.10,.55)),((X1-.18,-Y0+.10,.35),(X1-.012,Y0-.10,.55)),((-1.92,-Y0+.10,.35),(-1.74,Y0-.10,.55)),((.55,-Y0+.10,.35),(.72,Y0-.10,.55))))]
    t=np.linspace(math.radians(208),math.radians(332),30);ic=[(1.535*math.cos(a),ZM+1.535*math.sin(a)) for a in t]
    for j,x in enumerate((-1.99,-1.86)): L.append(kesit('ah%d'%j,[tuple(p) for p in ic]+[(1.62,ic[-1][1]),(1.62,.55),(-1.62,.55),(-1.62,ic[0][1])],x-.010,x+.010,SA))
    P=[];F=[];n=len(ic)
    for y,z in ic: P+=[(-2.03,y,z-.0),(-1.82,y,z-.0),(-1.82,y,z+.018),(-2.03,y,z+.018)]
    for j in range(n-1): F+=[(j*4+m,j*4+(m+1)%4,(j+1)*4+(m+1)%4,(j+1)*4+m) for m in range(4)]
    L.append(bit('ay',P,F+[(0,1,2,3),tuple((n-1)*4+m for m in range(4))],'MP_Kaucuk',aci=60))
    for s in(-1,1): L+=[boru('ad%d'%s,[(1.36,s*.16,ZM-.02),(1.62,s*1.58,.50)],.055,SA,14),boru('ae%d'%s,[(1.36,s*.16,ZM-.02),(.64,s*1.58,.50)],.055,SA,14),boru('af%d'%s,[(1.36,s*.16,ZM+.02),(2.23,s*.70,.50)],.050,SA,14)]
    L+=[don('ag',[(1.30,0),(1.30,.30),(1.345,.30),(1.345,0)],SA,36,'x',(0,0,ZM))];birles('Araba',L)
    birles('Araba_Kemer',[boru('k%d'%i,[(x,(R_+.02)*math.cos(a),ZM+(R_+.02)*math.sin(a)) for a in np.linspace(math.radians(-28),math.radians(208),40)],.016,'F1_Kemer',6) for i,(x,R_) in enumerate(((-1.93,1.52),))]+[kutu('kt%d'%s,(-1.98,s*1.60-.05,1.36),(-1.88,s*1.60+.05,1.50),'MP_Pas',.006) for s in(-1,1)])
    for i,(x,s) in enumerate(((X0+.25,1),(X0+.25,-1),(X1-.25,1),(X1-.25,-1))): y=s*(Y0-.08);birles('Araba_Teker%d'%i,[don('q0',[(.30,.09),(.345,.09)],'MP_Pas',20,'z',(x,y,0)),kutu('q1',(x-.05,y-.085,.13),(x+.05,y-.070,.31),SA,.004),kutu('q2',(x-.05,y+.070,.13),(x+.05,y+.085,.31),SA,.004),don('q3',[(-.062,.05),(-.062,.140),(-.050,.150),(.050,.150),(.062,.140),(.062,.05)],'MP_Lastik',32,'y',(x,y,.150)),don('q4',[(-.066,0),(-.066,.07),(.066,.07),(.066,0)],'MP_Pas',24,'y',(x,y,.150))])
    birles('Araba_Kulak',[boru('ku%d%d'%(i,s),kavis([(x-.07,s*(Y0-.08),.55),(x-.07,s*(Y0-.08),.74),(x+.07,s*(Y0-.08),.74),(x+.07,s*(Y0-.08),.55)],[0,.06,.06,0],5),.022,'MP_Pas',10) for i,x in enumerate((-1.83,1.15)) for s in(-1,1)])
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons));b_=[c for k in F1 for c in PAR[k].bound_box];print('motor x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%tuple(f(c[i] for c in b_) for i in range(3) for f in(min,max)))
    if 'cik' in sys.argv:
        from a9_cikis import cikar
        CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/f1/';os.makedirs(CK,exist_ok=True);kp=['Agiz_Kapak'];cikar(PAR,dict(Motor=([k for k in F1 if k not in kp],(0,0,0),''),Agiz_Kapak=(kp,(0,0,0),'Motor'),Araba=([k for k in PAR if k not in F1],(0,0,0),'')),[],'F1',CK,'A9_F1.json',dict(kulak=[[-183,166,74],[-183,-166,74],[115,166,74],[115,-166,74]]),(),14)
    if 'bak' in sys.argv:
        REN=dict(F1_Inconel=((.36,.31,.26),.42,.9),F1_Celik=((.33,.31,.28),.42,.9),F1_Koyu=((.05,.045,.04),.6,.6),F1_Boru=((.27,.215,.17),.45,.85),F1_KapakKirmizi=((.40,.03,.02),.5,0),F1_ArabaBoya=((.55,.36,.03),.5,0),F1_Kemer=((.35,.30,.18),.8,0),MP_Celik=((.35,.35,.34),.4,.9),MP_Krom=((.6,.6,.58),.2,1),MP_Pas=((.10,.06,.04),.7,.4),MP_Lastik=((.022,.022,.022),.85,0),MP_Kaucuk=((.015,.015,.015),.7,0),MP_Yer=((.62,.62,.62),.9,0))
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.64,.66,1);bpy.ops.mesh.primitive_plane_add(size=80);bpy.context.object.data.materials.append(mal('MP_Yer'))
        for ad,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,r_,me_=REN.get(ad,((.8,0,.8),.5,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r_;q.inputs['Metallic'].default_value=me_
        for p,e,en in(((5,7,7),1500,4),((-6,-6,6),1000,5),((-7,6,5),900,4)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((0,0,1.8))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=620
        for k,p,h,f in(('on',(6.8,6.2,3.6),(0,0,1.75),48),('yan',(-1.5,9.5,2.6),(-.2,0,1.8),48)): co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;s.render.filepath='/tmp/f1_%s.png'%k;bpy.ops.render.render(write_still=True)
