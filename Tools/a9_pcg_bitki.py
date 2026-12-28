# PCG DENEMESİNİN modelleri ve malzemeleri: a9_fl_kur.py (-A9FLDeneme) çağırır. Asıl modeller değişmez: kopyaları /Game/Florida/Deneme/Bitki altındadır; hepsi Florida'nın tek göğünden ışık alır (isikla).
import json as j_
F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;SST=unreal.MaterialSamplerType;KLB='Bitki' if globals().get('ASIL') else 'Deneme/Bitki';DB='/Game/Florida/'+KLB+'/';CP='/Game/CityPark/';sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def orn(o):
    q=str(o.get_editor_property('compression_settings'));return SST.SAMPLERTYPE_COLOR if o.get_editor_property('srgb') else SST.SAMPLERTYPE_MASKS if 'MASKS' in q else SST.SAMPLERTYPE_GRAYSCALE if 'GRAYSCALE' in q else SST.SAMPLERTYPE_NORMAL if 'NORMALMAP' in q else SST.SAMPLERTYPE_LINEAR_COLOR
def yk_(y):
    o=eal.load_asset(y)
    if not o: raise RuntimeError('varlik yok '+y)
    return o
MB_={}
def yaprak(ad,renk,ton=(1.,1.,1.),kes='s.a*1.2',op=None,ic='saturate(.25+.75*lp.z/60.)',boy=200.,salla=5.,sari=0.,gec=.7,kod='',cesit=0.):      # iki yüzü ışık alan, kesik kenarlı yaprak; ic: gövdeye yakın yaprak gölgede
    if ad in MB_: return MB_[ad]
    m=MatF('M_FLD_'+ad,KLB,blend_mode=unreal.BlendMode.BLEND_MASKED,two_sided=True,shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,used_with_instanced_static_meshes=True,tangent_space_normal=False)
    t=yk_(renk);s=m.n('TextureSample',texture=t,sampler_type=orn(t));wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');lp=m.n('LocalPosition');tm=m.n('Time');ra=m.n('PerInstanceRandom');g=dict(s=(s,'RGBA'))
    if op: o=yk_(op);q=m.n('TextureSample',texture=o,sampler_type=orn(o));g['o']=(q,'RGB')
    c=m.h('float3 c=s.rgb*float3(%g,%g,%g);float l=dot(c,float3(.33,.45,.22));c=lerp(c,l*float3(1.10,1.02,.62),%g*(.5+ra));%sfloat r2=frac(ra*7.31);c*=lerp(float3(1.,1.,1.),r2<.33?float3(1.28,1.10,.62):(r2<.66?float3(1.02,1.16,.80):float3(.84,1.04,.92)),%g);return c*(.88+.26*ra);'%(*ton,sari,kod,cesit),s=(s,'RGBA'),ra=ra,**(dict(uv=m.n('TextureCoordinate')) if 'uv.' in kod else {}))
    m.cik(m.h('return float3(0.,0.,1.);'),'MP_NORMAL');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.7),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.16),'MP_SPECULAR');m.cik(m.h('return %s;'%kes,F1,**g),'MP_OPACITY_MASK')
    m.cik(m.h('return c*float3(1.05,1.08,.45)*%g*exp(-length(wp-cam)/bl2.z);'%gec,c=c,wp=wp,cam=cam),'MP_SUBSURFACE_COLOR')
    isikla(m,c,wp,cam,m.h('return float3(0.,0.,.8);'),yan='am*=lerp(.34,1.,%s);'%ic,lp=lp)
    m.cik(m.h('float h=saturate(lp.z/%g);float e=(.35+.45*sin(t*.23+p.x*.0004+p.y*.0003)+.30)*gr.w*1.5;float a=sin(t*.9+p.x*.002+p.y*.0016)*.6+sin(t*2.3+p.y*.006)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.14;return float3(a+ti,a*.6-ti,-abs(a)*.08)*h*h*%g*e;'%(boy,salla),t=tm,p=wp,lp=lp),'MP_WORLD_POSITION_OFFSET');m.bit();eal.save_loaded_asset(m.m,False);MB_[ad]=m.m;return m.m
def sert(ad,renk=None,ton=(1.,1.,1.),puruz=.85,dip=0.,boy=0.,salla=0.,kod=None,yan=''):      # gövde, taş, direk: opak
    if ad in MB_: return MB_[ad]
    m=MatF('M_FLD_'+ad,KLB,used_with_instanced_static_meshes=True,two_sided=bool(boy));wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition');ra=m.n('PerInstanceRandom');g=dict(ra=ra)
    if renk: t=yk_(renk);s=m.n('TextureSample',texture=t,sampler_type=orn(t));g['s']=(s,'RGBA')
    else: g['s']=(m.n('VertexColor'),'')
    c=m.h((kod or 'return s.rgb*float3(%g,%g,%g)*(.80+.40*ra);'%ton),**g)
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=puruz),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw,yan=('am*=lerp(.45,1.,smoothstep(0.,%g,lp.z));'%dip if dip else '')+yan,lp=lp)
    if boy: tm=m.n('Time');m.cik(m.h('float h=saturate(lp.z/%g);float e=(.35+.45*sin(t*.23+p.x*.0004+p.y*.0003)+.30)*gr.w*1.5;float a=sin(t*.9+p.x*.002+p.y*.0016)*.6+sin(t*2.3+p.y*.006)*.25;return float3(a,a*.6,-abs(a)*.08)*h*h*%g*e;'%(boy,salla),t=tm,p=wp,lp=lp),'MP_WORLD_POSITION_OFFSET')
    m.bit();eal.save_loaded_asset(m.m,False);MB_[ad]=m.m;return m.m
def model_d(ad,kaynak,mal,lod=None,fbx=False,carp=False,zorla=False):      # mal: malzeme ya da yuva adından malzemeye giden işlev; lod: ((oran, ekran), ...)
    y=DB+ad
    if fbx: o=iceri(kaynak,KLB,ad)
    else: o=eal.load_asset(y) if eal.does_asset_exist(y) else eal.duplicate_asset(kaynak,y)
    if not o: R['hata'].append('PCG model yok '+kaynak);return None
    z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
    for i,s_ in enumerate(o.get_editor_property('static_materials')):
        n=str(s_.get_editor_property('material_slot_name'));a=s_.get_editor_property('material_interface');n=(a.get_name() if a else n).replace('M_DP_','').replace('M_FLD_','')+'|'+n;x=mal(n) if callable(mal) else mal;o.set_material(i,x)
    if lod and (zorla or sms.get_lod_count(o)<=len(lod)): 
        try: sms.set_lods(o,unreal.EditorScriptingMeshReductionOptions(False,[unreal.EditorScriptingMeshReductionSettings(*q) for q in lod]))
        except Exception as e: R['hata'].append('LOD %s %s'%(ad,str(e)[:90]))
    if not carp: sms.remove_collisions(o)
    eal.save_loaded_asset(o,False);b=o.get_bounding_box();R.setdefault('pcg_model',[]).append([ad,[sms.get_number_verts(o,i) for i in range(sms.get_lod_count(o))],round(b.max.x-b.min.x),round(b.max.z-b.min.z)]);return o
PB={}
TB=j_.load(open(P+'Tools/a9_dp_tablo.json'))['SM_DP_Degirmen'][1]
def palm_mal(n):
    k=n.split('|')[0];k=k.replace('Palm_','MI_Windmill_Palm_') if k[:5]=='Palm_' else k
    if k not in TB: k=next((q for q in TB if q in n),k)
    if k not in TB: k='MI_Windmill_Palm_Trunk'
    r=TB[k][0];y='Leaves' in k;ad='Palm_'+k.replace('MI_Windmill_Palm_','')
    return yaprak(ad,r,ton=(1.15,1.2,1.05),ic='saturate(length(lp.xy)/260.)',boy=2000.,salla=34.) if y else sert(ad,r,ton=(1.,.97,.92),dip=0.,boy=2000.,salla=34.)
def egrelti_kur():      # eğrelti: güneşte sapsarı parlıyordu (28 Aralık 08:01, oyunda görüldü); gölge yeri bitkisidir, koyu yeşil
    ET_='/Game/Aether9/EarthSide/Textures/';m=yaprak('Egrelti',ET_+'T_KB_Bitki',ton=(.50,.62,.40),kes='s.a*1.25',ic='saturate(.25+lp.z/55.)',boy=60.,salla=3.,gec=.35)
    PB['Egrelti']=model_d('SM_FLD_Egrelti','/Game/Aether9/EarthSide/Meshes/SM_KB_Egrelti',m)
def modeller_kur():
    mb=yk_('/Game/Florida/Bitki/M_FL_Bitki');EM='/Game/Aether9/EarthSide/Meshes/';ET='/Game/Aether9/EarthSide/Textures/'
    AG=((1.,1.),(.45,.42),(.18,.20),(.06,.09),(.007,.035))
    # yo: İspanyol yosunu kendi kül rengi kalır (28 Aralık: açık yeşil isteği onu da neon yeşile boyuyordu)
    # sahibin isteği (27 Aralık 22:08): daha renkli, açık yeşil ağaçlar. Meşe aynı modelle açık yeşil; karaağaç ve kızıl akçaağaç (ikisi de Florida'da doğal yetişir) City Park paketinden
    ms=yaprak('MeseAcik',ET+'T_KB_Bitki',ton=(1.,1.,1.),kes='s.a*1.25',ic='saturate(.42+length(lp-float3(0.,0.,480.))/1100.)',boy=1000.,salla=7.,gec=.9,cesit=.8,kod='float yo=step(.39,uv.x)*step(uv.x,.597)*step(.745,uv.y);float ye=saturate((s.g/max(max(s.r*.94,s.b),.001)-1.)*8.)*(1.-yo);c=lerp(c,l*float3(0.73,1.33,0.26),ye);c=lerp(c,l*float3(.96,1.,.80),yo);')
    for i in(0,1): PB['Mese%d'%i]=model_d('SM_FLD_Mese%d'%i,EM+'SM_KB_Mese%d'%i,ms,AG,carp=True)
    TT=CP+'Textures/Flora/Trees/';ek_=yaprak('Karaagac',TT+'T_ElmBranch01_D',ton=(2.7,3.3,1.35),ic='saturate(.35+length(lp.xy)/420.)',boy=1100.,salla=16.,gec=.9,cesit=1.);mk_=yaprak('Akcaagac',TT+'T_MapleBranch01_D',ton=(2.8,3.2,1.25),ic='saturate(.35+length(lp.xy)/420.)',boy=1300.,salla=16.,gec=.9,cesit=1.)
    k1,k2=sert('Kabuk1',TT+'T_TreeBark01_D',ton=(1.15,1.1,1.05)),sert('Kabuk2',TT+'T_TreeBark02_D',ton=(1.15,1.1,1.05))
    ag_=lambda n:ek_ if 'Elm' in n or 'Karaagac' in n else mk_ if 'Maple' in n or 'Akcaagac' in n else k1 if 'Bark01' in n or 'Kabuk1' in n else k2
    for a_ in('Elm09','Elm10','Maple10','Maple11'): PB[a_]=model_d('SM_FLD_'+a_,CP+'Meshes/Flora/Trees/SM_'+a_,ag_,((.75,1.),(.34,.42),(.13,.20),(.045,.09),(.008,.035)),carp=True,zorla=True)
    FY='/Game/Downtown_West/Assets/foliage/flowers/flowers_textures/T_flowers_';ck_=yaprak('Cicek',FY+'albedo',ton=(1.7,1.55,1.4),kes='o.r*1.2',op=FY+'opacity',ic='saturate(.5+lp.z/30.)',boy=40.,salla=2.,gec=.5)
    for i in(1,2): PB['Cicek%d'%i]=model_d('SM_FLD_Cicek%d'%i,EM+'SM_DP_Cicek%d'%i,ck_)
    PB['Palm']=model_d('SM_FLD_Palmiye',EM+'SM_DP_Degirmen',palm_mal,((1.,1.),(.40,.30),(.14,.12),(.05,.05),(.010,.026)))
    pm=yaprak('Palmetto',ET+'T_FB_Yelpaze',ton=(9.5,10.5,8.5),kes='s.a*1.15',ic='saturate(.15+length(lp.xy)/90.)',boy=150.,salla=3.5,sari=.12)
    for i in(1,2): PB['Palmetto%d'%i]=model_d('SM_FLD_Palmetto%d'%i,EM+'SM_FB_Yelpaze%d'%i,pm,((1.,1.),(.45,.30),(.18,.12)))
    cl=yaprak('Cali',CP+'Textures/Flora/Bushs/T_Bush05_D',ton=(.62,.74,.52),ic='saturate(.1+length(lp.xy)/80.)',boy=150.,salla=3.,gec=.30);PB['Cali']=model_d('SM_FLD_Cali',CP+'Meshes/Flora/Bushs/SM_Bush5_01',cl)
    c2=yaprak('Cali2',CP+'Textures/Flora/Bushs/T_Bush01_D',ton=(.60,.74,.52),ic='saturate(.1+length(lp.xy)/80.)',boy=150.,salla=3.,gec=.30);PB['Cali2']=model_d('SM_FLD_Cali2',CP+'Meshes/Flora/Bushs/SM_Bush1_03',c2)
    for i in(2,3,4,5): PB['KumOt%d'%i]=yk_('/Game/Florida/Bitki/SM_FL_Yulaf%d'%(i-2))      # kumul otu: kendi deniz yulafımız (a9_fl_ot_ek.py ot_kur; 28 Aralık'a kadar paketin kaktüse benzeyen otuydu)
    egrelti_kur();PB['Ot']=yk_('/Game/Florida/Bitki/SM_FL_KirOt')      # 'Ot' eski haritanın sarı püskül kartıydı, yakından kaktüse benziyordu; kendi kır otumuz
    tas=sert('Cakil',CP+'Textures/Ground/T_Rock01_D2',puruz=.88,kod='float l=dot(s.rgb,float3(.3,.59,.11));float3 a=lerp(float3(1.02,.96,.86),float3(.80,.80,.82),step(.6,frac(ra*7.3)));return lerp(l.xxx,s.rgb,.35)*a*(.95+.75*ra)*1.35;')
    for i in(1,3): PB['Tas%d'%i]=model_d('SM_FLD_Tas%d'%i,CP+'Meshes/Ground/SM_Rock0%d'%i,tas)
    dl=yaprak('Dal',CP+'Textures/Ground/T_DryLeaves_D',ton=(1.1,1.02,.92),ic='1.',boy=100000.,salla=0.,gec=0.)
    for i in(2,3,4): PB['Dal%d'%i]=model_d('SM_FLD_Dal%d'%i,CP+'Meshes/Ground/SM_StickDebris0%d'%i,dl)
    kb=sert('Kabuk',puruz=.42,kod='return s.rgb*(.9+.2*ra);')
    for i in(0,1): PB['Kabuk%d'%i]=model_d('SM_FLD_Kabuk%d'%i,KF+'Pcg/SM_FL_Kabuk%d.fbx'%i,kb,((1.,1.),(.35,.10)),fbx=True)
    lm=sert('Lamba',CP+'Textures/Props/T_LampPost02_D',puruz=.55,dip=30.,yan='yan_=float3(1.,.80,.52)*6.*step(960.,lp.z)*saturate(-nw.z*3.-1.5)*ev.z;');PB['Lamba']=model_d('SM_FLD_Lamba',CP+'Meshes/Props/SM_LampPost02_1',lm,carp=True)
