# ITV-01 varlık hattı: dış malzemeler ve modeller. Tekrar çalıştırılabilir. Rapor: Saved/A9_ITV_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_itv_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_ITV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Itv/';KV=P+'Kaynak_Varliklar/Itv/';IS='/Game/Aether9/Station/Materials/'
OZEL=['Dis','DisAlu','DisBeyaz','Radyator','Pencere','KumasDis','Meme','Seramik','Kalkan','Reaktor','Turuncu','Sari','Koyu','Alu','Zirh','Yazi']
@adim('ITV malzemeleri')
def _():
    # Ay yörüngesi: havasız, dolgu ışığı yalnız Ay'dan (alttan, gri) ve çok zayıf. Taban renk ölçülü, güneş sert kalsın.
    global HAVA
    HAVA='float T=1.;float3 am=float3(.105,.10,.092)*(.22+.55*saturate(-nw.z*.75+.25));float3 pus=float3(0.,0.,0.);'
    # Yörüngede yaşlanma: güneş sarartır, küçük göktaşları çukur açar, montaj kolları çizer. Boşlukta pas ve su izi olmaz.
    YAS='float y1=q.b(lp*.0042),y2=q.n(lp*.021),y3=q.n(lp*.11),y4=q.n(lp*.47);c=lerp(c,c*float3(.93,.81,.60),smoothstep(.42,.78,y1)*.80);c*=1.-.32*smoothstep(.50,.80,y2*.6+y3*.4);c=lerp(c,c*.50,smoothstep(.86,.90,y4)*.75);float cz=smoothstep(.86,.92,q.n(float3(lp.x*.02,lp.y*.33,lp.z*.33)));c=lerp(c,c*1.35+.02,cz*.35);'
    # panel çizgisi: gövde çevresi ve boyu (cm). Perçin sırası çizginin iki yanında; panelden panele hafif ton farkı
    PN='float a=atan2(lp.y,lp.z)*%s;float2 g=float2(lp.x/%s,a);float2 f=abs(frac(g)-.5);float s=smoothstep(.486,.494,max(f.x,f.y));float ton=q.n(float3(floor(g),4.));float leke=q.b(lp*.006)*.5+q.n(lp*.05)*.5;'
    dunya('M_IS_Dis',PN%('3.82','145.')+'float3 c=float3(.55,.535,.50)*(.86+.16*ton)*(.90+.16*leke);'+YAS+'c=lerp(c,c*float3(.62,.56,.48),smoothstep(.36,.486,max(f.x,f.y))*.40*(.5+leke));return lerp(c,float3(.09,.09,.09),s*.85);',0.,'.48+.14*q.n(lp*.03)',two=True)
    dunya('M_IS_DisBeyaz','float k=q.n(lp*.02)*.6+q.n(lp*.12)*.4;float3 c=float3(.60,.585,.545)*(.84+.20*k);'+YAS+'return c;',0.,'.44+.12*q.n(lp*.05)')
    dunya('M_IS_DisAlu','return float3(.52,.52,.53)*(.78+.30*q.n(lp*.05));',.85,'.34+.16*q.n(lp*.08)')
    dunya('M_IS_Alu','return float3(.50,.50,.50)*(.85+.2*q.n(lp*.09));',.88,'.38')
    # radyatör: siyaha yakın gri kaplama, boru yönünde ince iz
    dunya('M_IS_Radyator','float b=smoothstep(.40,.5,abs(frac(lp.x/92.+.5)-.5));float bo=abs(frac(lp.x/7.6)-.5)*2.;float3 c=float3(.43,.405,.32)*(.86+.20*q.n(lp*.012));c=lerp(c,float3(.37,.325,.21),smoothstep(.55,.85,q.b(lp*.006))*.5);c*=1.-.34*smoothstep(.62,.80,bo)*(1.-smoothstep(.86,.98,bo));return lerp(c,float3(.42,.415,.39),b*.6);',0.,'.72')
    dunya('M_IS_Pencere','return float3(.010,.014,.018);',.0,'.08',isik='e+=float3(1.,.74,.42)*.035*Nit.x;')
    dunya('M_IS_KumasDis','float3 c=float3(.55,.525,.46)*(.68+.46*q.b(lp*.03));'+YAS+'return c;',0.,'.88')
    dunya('M_IS_Meme','float t=saturate(q.b(lp*.012));return lerp(float3(.20,.165,.14),float3(.30,.27,.25),t);',.75,'.42',two=True)
    dunya('M_IS_Seramik','return float3(.64,.60,.52)*(.9+.12*q.n(lp*.4));',0.,'.7')
    dunya('M_IS_Kalkan','float c=smoothstep(.47,.49,abs(frac(atan2(lp.y,lp.z)*2.546)-.5));return lerp(float3(.21,.215,.20),float3(.06,.06,.06),c)*(.85+.25*q.n(lp*.03));',.25,'.55')
    dunya('M_IS_Reaktor','return float3(.17,.165,.16)*(.75+.4*q.n(lp*.05));',.7,'.45')
    dunya('M_IS_Turuncu','return float3(.52,.16,.022)*(.85+.2*q.n(lp*.06));',0.,'.5');dunya('M_IS_Sari','return float3(.58,.36,.04)*(.85+.2*q.n(lp*.06));',0.,'.45');dunya('M_IS_Koyu','return float3(.035,.035,.037)*(.8+.4*q.n(lp*.06));',0.,'.6')
    # Göktaşı kalkanı levhaları. UV0 levha içi 0..1, UV1 = (sıra*10+boy, tür*10+en) metre. Her levhanın kendi boyası, yaşı, cıvatası, çizik ve çukuru vardır.
    zr='float2 b=float2(fmod(ub.y,10.),fmod(ub.x,10.));float sd=floor(ub.x/10.);float tur=floor(ub.y/10.+.001);float2 m=uv*b;float2 k2=min(m,b-m);float kd=min(k2.x,k2.y);float3 lpp=lp;float s1=frac(sin(sd*12.989)*43758.5),s2=frac(sin(sd*78.233+3.)*24634.6),s3=frac(sin(sd*37.719+7.)*14375.3);float n1=q.b(lp*.013+sd),n2=q.n(lp*.11),n3=q.n(lp*.52),n4=q.n(lp*2.1);float ort=step(.5,tur)*step(tur,1.5);'
    zr+='float2 cv=abs(frac(m/.17)-.5)*.17;float ci=1.-smoothstep(.0085,.0110,length(float2(kd-.040,(k2.x<k2.y?cv.y:cv.x))));ci*=step(b.x*b.y*0.+.10,min(b.x,b.y))*(1.-ort);float dik=ort*(1.-smoothstep(.002,.006,abs(frac(m.x/.30+.5)-.5)*.30))+ort*(1.-smoothstep(.002,.006,abs(frac(m.y/.30+.5)-.5)*.30));'
    zr+='float3 cu=float3(floor(m/.09),sd);float cr=frac(sin(dot(cu,float3(12.9,78.2,37.7)))*43758.5);float2 cp=(frac(m/.09)-.5)*.09;float cy=length(cp);float cuk=step(.945,cr);float rad=.003+.010*frac(cr*57.);'
    zm='float al=step(.86,s1)*(1.-ort);'                                                             # her yedi levhadan biri boyasız alaşım
    renk=zr+zm+'float3 c=lerp(float3(.475,.462,.430),float3(.565,.555,.530),s2);c=lerp(c,float3(.355,.350,.335),step(.80,s3)*(1.-ort));c=lerp(c,float3(.500,.470,.400),step(s3,.13));c=lerp(c,float3(.60,.590,.565),ort);c=lerp(c,float3(.40,.40,.41),al);'
    renk+='c*=.80+.30*n1;c=lerp(c,c*float3(.88,.74,.52),smoothstep(.56,.84,n1*.75+n2*.25)*(.12+.45*step(.70,s2)));c*=1.-.42*smoothstep(.12,.0,kd)*(.5+.9*n2);c*=1.-.08*smoothstep(.45,.85,n2*.5+n3*.5);'
    renk+='float bo=smoothstep(.76,.772,n3*.55+n4*.35+.26*smoothstep(.06,.0,kd))*(1.-ort)*(1.-al);c=lerp(c,float3(.40,.395,.38),bo);'                                  # kenarda dökülen boya
    renk+='float cz=smoothstep(.885,.93,q.n(float3(lp.x*.012,lp.y*.55,lp.z*.55)+sd))+smoothstep(.90,.94,q.n(float3(lp.x*.6,lp.y*.03,lp.z*.03)+sd*2.));c=lerp(c,c*1.30+.015,saturate(cz)*.45);c*=1.-.55*ci;c=lerp(c,float3(.34,.34,.34),(1.-smoothstep(.003,.005,length(float2(kd-.040,(k2.x<k2.y?cv.y:cv.x)))))*step(.01,ci));c*=1.-.35*saturate(dik);'
    renk+='float halk=cuk*(1.-smoothstep(rad,rad*2.6,cy));c=lerp(c,float3(.62,.61,.58),halk*.55);c=lerp(c,float3(.035,.033,.030),cuk*(1.-smoothstep(rad*.55,rad*.75,cy)));return c;'
    m=Mat('M_IS_Zirh','Materials',two_sided=False);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate');ub=m.n('TextureCoordinate',coordinate_index=1);g=dict(lp=lp,uv=uv,ub=ub)
    k=m.h(GUR+renk,**g);m.cik(m.h(HAVA+'return c*T;',c=k,wp=wp,cam=cam,nw=nw),'MP_BASE_COLOR');m.cik(m.h(GUR+zr+zm+'return al*.85;',M1,**g),'MP_METALLIC')
    m.cik(m.h(GUR+zr+zm+'return lerp(.40+.26*s3+.16*(n2-.5)+.12*(n3-.5),.80,ort)-al*.10-ci*.1;',M1,**g),'MP_ROUGHNESS');m.cik(m.h(HAVA+'return (c*am*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,nw=nw,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    dunya('M_IS_Yazi','float n=q.n(lp*.09)*.45+q.n(lp*.45)*.35+q.n(lp*1.7)*.20;return lerp(float3(.040,.041,.045),float3(.42,.41,.385),smoothstep(.585,.605,n));',0.,'.55')   # şablonla boyanmış yazı, yer yer kalkmış
    # Hall iticisi: çıkış halkasında soluk mavi-mor parıltı; alev yoktur
    m=Mat('M_IS_Iyon','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);uv=m.n('TextureCoordinate')
    m.cik(m.h('return float3(.34,.42,1.)*(.35+.65*sin(uv.y*3.14159))*.30*Nit.x;',uv=uv,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    for a in OZEL+['Iyon']:
        x=eal.load_asset(G+'Materials/M_IS_'+a)
        x.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(x);eal.save_loaded_asset(x)
    R['malzeme']=len(OZEL)+1
@adim('ITV modelleri')
def _():
    Y={'IS_Folyo':eal.load_asset('/Game/Aether9/Moonbase/Materials/MI_KP_Folyo_Istasyon') or eal.load_asset(EX+'Materials/M_EX_Folyo'),'IS_Isik':eal.load_asset(IS+'M_IS_Isik')}
    f=Y['IS_Folyo'];b=f.get_base_material() if f else None                     # ksenon tankları örneklenmiş çizilir
    if b and not b.get_editor_property('used_with_instanced_static_meshes'): b.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(b);eal.save_loaded_asset(b);R['folyo_kullanim']=b.get_name()
    modeller(KV+'Modeller/','M_','IS_',Y)
@adim('Levha UV hassasiyeti')
def _():
    # UV1 levha ölçüsünü taşır: yarım hassasiyet 1 cm yutar
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for a in ('1_Komuta','2_Yasam','3_Lab','4_Kilit','5_Kimya'):
        x=eal.load_asset(G+'Meshes/SM_ITV_'+a);b=sms.get_lod_build_settings(x,0);b.set_editor_property('use_full_precision_u_vs',True);b.set_editor_property('generate_lightmap_u_vs',False);sms.set_lod_build_settings(x,0,b);eal.save_loaded_asset(x)
R['bitti']=True;kaydet()
