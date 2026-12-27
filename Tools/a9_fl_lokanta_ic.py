# COUNTDOWN DINER'IN İÇİ, yeni harita: a9_ln_oda.py'nin (eski haritanın lokantası, korunur) aynısı; dokunulan parçaları ayrı -> Kaynak_Varliklar/Florida/Lokanta/T_LL_Esya.png, /tmp/t/ll.blend, parca.json
#   python3 Tools/a9_fl_lokanta_ic.py;  python3 Tools/a9_oda_pisir.py ll pisir 48
import json,os
R0='/home/claude/aether9/';S_=open(R0+'Tools/a9_ln_oda.py',encoding='utf-8').read();KL=R0+'Kaynak_Varliklar/Florida/Lokanta/'
def dg(a,b,n=1):
    global S_
    if a not in S_: raise SystemExit('YOK: '+a[:90])
    S_=S_.replace(a,b) if n==0 else S_.replace(a,b,n)
dg('.replace("Paket/Bar/","Paket/Lokanta/").replace("T_BA_Esya","T_LN_Esya")','.replace("Paket/Bar/","Florida/Lokanta/").replace("T_BA_Esya","T_LL_Esya")')
dg('"SM_LN_Oda").replace("M_AO_Esya","M_LN_Esya").replace("/tmp/t/ao.blend","/tmp/t/ln.blend")','"SM_LL_Oda").replace("M_AO_Esya","M_LL_Esya").replace("/tmp/t/ao.blend","/tmp/t/ll.blend").replace("l=me.uv_layers.new(name=\'UV0\')","at=me.attributes.new(\'parca\',\'INT\',\'FACE\');pn=np.zeros(len(F),np.int32);[pn.__setitem__(slice(*p[\'yuz\']),i+1) for i,p in enumerate(PR)];at.data.foreach_set(\'value\',pn);l=me.uv_layers.new(name=\'UV0\')")')
dg("K+'T_LN_Esya.png'","K+'T_LL_Esya.png'")
dg("/tmp/t/ln_isik.json","/tmp/t/ll_isik.json")
# hareketli parçalar (a9_ye_ev.py'deki düzen)
i=S_.index("# ---- kabuk: taban");S_=S_[:i]+open(R0+"Tools/a9_ll_ust.py",encoding="utf-8").read()+"""
PR=[]
def dunya(p,X,Y,Z,a): r=don(a)@np.array(p,float);return [float(r[0]+X),float(r[1]+Y),float(r[2]+Z)]
def par(ad,tur,X,Y,Z,a,m,e,mik,fn,**k):
    f0=len(F);yer(fn,X,Y,Z,a);PR.append(dict(ad=ad,tur=tur,yuz=[f0,len(F)],m=dunya(m,X,Y,Z,a),e=dunya(e,0,0,0,a),mik=mik,**k))
"""+S_[i:]
# kapı kanadı artık gerçekten açılır (SM_FL_LnKapi): odadaki durağan kanat çıkar, çıkış yazısı kalır
i=S_.index("for x_ in(-.44,.44): ku((DK+x_");j=S_.index("res('cikis'",i);S_=S_[:i]+S_[j:]
# ikinci sürüm: zemin 4 x 4 karo, duvar tek boy sıva (a9_ll_ust.py)
dg("dose_('karo',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,1.2,.6)","dose_('karo',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,1.2,1.2)")
i=S_.index("def duvar(o,u,L,z0=0,z1=ZT):\n    o=np.array(o,float)\n    for ad,a");j=S_.index("duvar((HX,HY,0),(-1,0,0)");S_=S_[:i]+S_[j:]
# tabureler: çan ayak, üç yivli krom halka, kubbeli minder; oturan tezgâha döner
i=S_.index("def tabure_():");j=S_.index("TB=[");S_=S_[:i]+"""def tabure_():
    tor((0,0,0),(0,0,1),[(0,.200),(.012,.200),(.018,.192),(.035,.150),(.060,.090),(.095,.058),(.14,.046),(.55,.046),(.57,.052),(.60,.085),(.625,.13)],'krom',32)
def minder_():
    tor((0,0,.625),(0,0,1),[(0,.150,'krom'),(.004,.176,'krom'),(.010,.183,'krom'),(.018,.183,'krom'),(.022,.177,'krom'),(.026,.183,'krom'),(.034,.183,'krom'),(.038,.177,'krom'),(.042,.183,'krom'),(.050,.183,'krom'),(.054,.176,'krom')],'krom',36)
    n0=len(U);tor((0,0,.679),(0,0,1),[(0,.176),(.004,.186),(.014,.190),(.026,.186),(.038,.170),(.048,.140),(.055,.10),(.059,.05),(.060,.004)],'deri_duz',36)
    for f_ in range(n0,len(U)): P=[V[k_] for k_ in F[f_]];U[f_]=[bol('deri_duz',.5+p[0]/.5,.5+p[1]/.5) for p in P]
"""+S_[j:]
dg("for x in TB: yer(tabure_,x,.20)","for i_,x in enumerate(TB): yer(tabure_,x,.20);par('Tabure%d'%i_,'Koltuk',x,.20,0,0.,(0,0,.64),(0,1,0),0,minder_)")
# bölmeler: yuvarlak minder ve sırt, turkuaz kama, dikişli kenar; masa yuvarlak köşeli
i=S_.index("def koltuk_(x,yon):");j=S_.index("    tor((x,-2.25,0)",i);S_=S_[:i]+"""def koltuk_(x,yon):
    y0,y1=-HY+.03,-1.80;ym=(y0+y1)/2;L=y1-y0
    ku((x,ym,.19),(.46,L-.04,.38),'siyah');ku((x+yon*.236,ym,.05),(.012,L-.04,.10),'krom')
    par('Bolme%d'%len([p for p in PR if p['ad'][:5]=='Bolme']),'Koltuk',x,ym,0,0.,(0,0,.44),(yon,0,0),0,lambda:(yas((yon*.03,0,.440),(.54,L,.150),.045,'deri',2,(0,0,.016),4),boru([(yon*.292,-L/2+.05,.470),(yon*.292,L/2-.05,.470)],.006,'deri_duz',6)))
    X=x-yon*.22;yas((X,ym,.80),(.135,L,.68),.050,'deri',2,(.007,0,0),4)
    for k_ in(1,-1):
        xs=lambda y,z:X+k_*(.0675+.007*(1-((y-ym)/(L/2-.05))**2)*(1-((z-.80)/.29)**2)+.0015);N_=5
        for a in range(N_):
            t0,t1=a/N_,(a+1)/N_;z0,z1=.60+.455*t0,.60+.455*t1;w0,w1=.13+.21*t0,.13+.21*t1
            for b in range(4): c0,c1=-1+b/2,-1+(b+1)/2;P=[(ym+w0*c0,z0),(ym+w0*c1,z0),(ym+w1*c1,z1),(ym+w1*c0,z1)];P3=[(xs(*p),*p) for p in P];uu=[bol('yesil_',.5+p[0]-ym,p[1]-.5) for p in P];q(P3 if k_>0 else P3[::-1],uu if k_>0 else uu[::-1])
        for s_ in(1,-1): boru([(xs(ym+s_*(.13+.21*t_),.60+.455*t_),ym+s_*(.13+.21*t_),.60+.455*t_) for t_ in(0,.33,.66,1)],.0045,'deri_duz',6)
        boru([(xs(ym-.13,.60),ym-.13,.60),(xs(ym+.13,.60),ym+.13,.60)],.0045,'deri_duz',6);boru([(X+k_*.055,y0+.05,1.118),(X+k_*.055,y1-.05,1.118)],.006,'deri_duz',6)
def bolme(x):
    koltuk_(x-.80,1);koltuk_(x+.80,-1);y0,y1=-HY+.05,-1.86
    tabla(x,(y0+y1)/2,.7515,.72,y1-y0,.040,.07,'tezgah')
"""+S_[j:]
# eşya: sahibin resimlerinden (a9_ll_esya.py). Eski kutu, kasa, kazan, karıştırıcı, tost makinesi çıkar.
def sil_(a,b):
    global S_
    i=S_.index(a);j=S_.index(b,i);S_=S_[:i]+S_[j:]
sil_("def kutu_():","yer(kutu_,MX_,MY_");dg("yer(kutu_,MX_,MY_,0,math.pi/2)","yer(kutu3,MX_,MY_,0,math.pi/2);par('Plak','Plak',MX_,MY_,0,math.pi/2,(0,.22,.95),(0,1,0),0,kutu_sec)")
i=S_.index("ku((3.02,.95,1.14)");j=S_.index("tor((2.62,.80,1.03)",i);S_=S_[:i]+"kasa_govde(3.02,.93,1.03);par('Kasa','Cekmece',3.02,.93,1.103,0.,(0,0,0),(0,-1,0),.24,kasa_goz)\n"+S_[j:]
sil_("def kazan(x):","for x in(-3.15,-2.85)");dg("for x in(-3.15,-2.85)","for x in(-4.15,-3.72): donme('kazan_r',x,HY-.31,.935,.52,28,30,.135);[ku((x+s_*.158,HY-.31,.935+.375),(.05,.022,.02),'siyah') for s_ in(1,-1)]\nfor x in(-3.15,-2.85)")
i=S_.index("for x in(-2.35,-2.12): ku(");j=S_.index("for i in range(9): tor((-1.1",i);S_=S_[:i]+"for x in(-2.40,-2.10): mikser(x,HY-.31,.935)\nonden('tost_r',-1.60,HY-.43,.935,.24,[(0,.045),(.10,.012),(.16,.0),(.96,.0),(1.,.01)],.24)\n"+S_[j:]
i=S_.index("def pecelik(x,y,z");j=S_.index("for x in(-3.5,-1.45,.6,2.45)",i);S_=S_[:i]+S_[j:]
dg("tor((1.10,.84,1.03),(0,0,1),[(0,.05),(.010,.105),(.014,.105),(.007,.05)],'beyaz',20);ku((1.10,.84,1.05),(.09,.05,.02),'sari_')","tabak('turta_r',1.10,.86,1.03,.21,_turta,.4);tabak('yumurta_r',-3.0,.86,1.03,.26,_yum,0.);fincan(-2.72,.92,1.03,1.);dg_=0")
dg("bardak(-2.98,.80,1.03);","")
dg("tor((-1.75,-2.3,.752),(0,0,1),[(0,.05),(.010,.115),(.014,.115),(.007,.05)],'beyaz',20)","tabak('burger_r',-1.78,-2.25,.752,.26,_burger,1.4);fincan(-1.76,-2.55,.752,2.)")
i=S_.index("for x in(-3.15,-2.85): tor(");j=S_.index("\n",i);S_=S_[:i]+"for x in(-3.20,-2.90): demlik(x,HY-.34,.935)"+S_[j:]
i=S_.index("ku((4.25,HY-.36,.98)");j=S_.index("def dolapt(x,y,z)",i);S_=S_[:i]+"dolap3(4.25,HY-.36)\n"+S_[j:]
dg("(.64,.014,.72),'gri')","(.64,.014,.72),'celik')");dg("d.text((18+402*i,28+45*j),a,font=Fk(27)","d.text((18+402*i,28+45*j),a,font=Fk(27 if len(a)<17 else 21)")
# saydam cam ayrı modeldir (SM_LL_Cam): bardak, demlik, turta dolabı, dolap kapısı
CAMAYIR="""
def cam_ayir():
    x,y,w,h=Y['cam'];x0,x1,y0,y1=x/4096,(x+w)/4096,y/4096,(y+h)/4096;d=np.array([all(x0<=a<=x1 and y0<=b<=y1 for a,b in u) for u in U]);k=np.concatenate([[0],np.cumsum(~d)])
    for p in PR: p['yuz']=[int(k[p['yuz'][0]]),int(k[p['yuz'][1]])]
    CF=[[V[i] for i in F[n]] for n in np.where(d)[0]];F[:]=[f for f,e in zip(F,d) if not e];U[:]=[u for u,e in zip(U,d) if not e];return CF
CMF=cam_ayir();print('cam yüzü',len(CMF))
"""
# kumbaralı telefonun ahizesi
dg("boru([(.115,.19,1.47),(.115,.205,1.38),(.115,.19,1.29)],.018,'siyah',8);[tor((.115,.175,z),(0,1,0),[(0,.030),(.035,.028),(.036,.001)],'siyah',12) for z in(1.475,1.285)]","0")
dg("yer(ankes,HX,1.15,0,math.pi/2);","yer(ankes,HX,1.15,0,math.pi/2);par('Telefon','Telefon',HX,1.15,0,math.pi/2,(.115,.17,1.38),(1,0,0),-24,lambda:(boru([(.115,.19,1.47),(.115,.205,1.38),(.115,.19,1.29)],.018,'siyah',8),[tor((.115,.175,z),(0,1,0),[(0,.030),(.035,.028),(.036,.001)],'siyah',12) for z in(1.475,1.285)]));")
# ışık düğmesi: kapının içeriden sağında
i=S_.index("print('köşe'");S_=S_[:i]+"ku((1.90,-HY+.006,1.22),(.075,.012,.12),'beyaz');par('LmbSalon','Lamba',1.90,-HY+.012,1.22,0.,(0,0,0),(1,0,0),34,lambda:ku((0,.006,0),(.012,.016,.028),'beyaz'),oda=0)\nfor p_ in PR: p_['e']=[round(v,5) for v in p_['e']]\njson.dump(PR,open('%sparca.json','w'),indent=0)\n"%KL+CAMAYIR+S_[i:]
if 'import json' not in S_: S_='import json\n'+S_
S_=S_.replace("'celik',14);[boru([(2.02","'krom',14);[boru([(2.02")
exec(compile(S_,'ll','exec'))
me=bpy.data.meshes.new('SM_LL_Cam');me.from_pydata([v for f in CMF for v in f],[],[tuple(range(4*0+sum(0 for _ in())+a,a+len(f))) for f,a in zip(CMF,np.concatenate([[0],np.cumsum([len(f) for f in CMF])[:-1]]).astype(int).tolist())]);me.uv_layers.new(name='UV0');o=bpy.data.objects.new('SM_LL_Cam',me);bpy.context.scene.collection.objects.link(o);me.materials.append(bpy.data.materials.new('M_LL_Cam'))
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free();bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50));me.transform(__import__('mathutils').Matrix.Scale(100,4))
bpy.ops.export_scene.fbx(filepath=KL+'SM_LL_Cam.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
