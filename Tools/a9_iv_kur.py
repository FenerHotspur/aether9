# ITV-01'in içi: ışık haritası, malzemeler, modeller. Tekrar çalıştırılabilir. Rapor: Saved/A9_IV_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_iv_kur.py      Kaynak: Tools/a9_iv_mesh.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_IV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Itv/';KI=P+'Kaynak_Varliklar/Itv/Ic/';T=unreal.TextureCompressionSettings;UST='4.';D={}
exec(open(_p+'Tools/a9_yuzey_kur.py',encoding='utf-8').read())
# sahibin yüzeyleri: malzeme -> (doku, ölçek cm, doğrusal ortalama renk, kabartma, yıpranma payı). Renk aynı kalır, yalnız yüzeyin dokusu eklenir.
YZ={'Krem':('eski_boya','118.',(.753,.699,.557),1.,.85),'Beyaz':('eski_boya','74.',(.753,.699,.557),.9,.9),'Alu':('fircali_aluminyum','96.',(.433,.427,.396),.7,1.),'Celik':('fircali_aluminyum','70.',(.433,.427,.396),.8,1.),
    'Koyu':('burusuk_boya','42.',(.017,.017,.017),1.1,.55),'Pano':('burusuk_boya','42.',(.017,.017,.017),1.1,.45),'Deri':('burusuk_boya','30.',(.017,.017,.017),1.3,.35),'Kumas':('kumas','46.',(.683,.626,.502),1.2,1.),'Kemer':('kumas','30.',(.683,.626,.502),1.2,1.)}
@adim('Isik haritasi')
def _():
    x=iceri(KI+'Dokular/T_IV_Isik.png','Textures','T_IV_Isik')
    for k,v in dict(srgb=False,compression_settings=T.TC_BC7,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x);D['isik']=x
YANSI_GUC=1.8;exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_yansima.py',encoding='utf-8').read())   # odaların lamba ve oda yansıması
@adim('Ic malzemeler')
def _():
    global T;TC=T;SAK=T;T={}
    globals()['TC']=TC
    [yuzey_doku(n,1024) for n in sorted({v[0] for v in YZ.values()})];DK=T;T=SAK      # atölyenin 2048'lik dokularına dokunmaz: geminin kendi kopyası (Itv/Surface)
    LEKE='float k=q.n(lp*.035)*.6+q.n(lp*.4)*.4;'
    # ad: renk, pürüz, metal. Aşınma: el değen yerlerde (tutamak yüksekliği) hafif koyulaşma.
    M_={'Krem':(LEKE+'return float3(.74,.69,.58)*(.955+.06*k);','.50+.10*q.n(lp*.06)',0.),'Beyaz':(LEKE+'return float3(.80,.79,.75)*(.965+.045*k);','.38+.08*q.n(lp*.05)',0.),
        'Alu':('return float3(.50,.50,.49)*(.86+.18*q.n(float3(lp.x*.2,lp.y*9.,lp.z*9.)));','.36+.12*q.n(lp*.09)',.35),'Koyu':(LEKE+'return float3(.030,.030,.032)*(.85+.3*k);','.55',0.),
        'Mavi':('return float3(.035,.10,.26)*(.88+.2*q.n(lp*.3));','.40',0.),'Kumas':('float d=abs(frac(lp.y*.9)-.5)+abs(frac(lp.z*.9)-.5);return float3(.20,.17,.12)*(.78+.30*d+.14*q.n(lp*.6));','.90',0.),
        'Kirmizi':('return float3(.42,.025,.018)*(.9+.15*q.n(lp*.2));','.34',0.),'Ahsap':('float g=q.n(float3(lp.x*.03,lp.y*.55,lp.z*.55))*.65+q.n(float3(lp.x*.2,lp.y*3.,3.))*.35;return lerp(float3(.40,.215,.10),float3(.24,.115,.048),g);','.34+.14*q.n(lp*.12)',0.),
        'Pano':(LEKE+'return float3(.075,.088,.100)*(.85+.3*k);','.52+.10*q.n(lp*.2)',0.),'Deri':('float k=q.n(lp*.9)*.5+q.n(lp*3.)*.5;return float3(.018,.018,.020)*(.8+.5*k);','.30+.20*q.n(lp*1.6)+.10*q.n(lp*.12)',0.),'Celik':('return float3(.135,.150,.165)*(.93+.10*q.n(lp*.7))*(.93+.12*q.n(lp*9.));','.40+.08*q.n(lp*.5)+.10*q.n(lp*7.)',.55),'Kemer':('return float3(.045,.040,.036)*(.75+.5*abs(frac(lp.z*2.2)-.5));','.88',0.),
        'Turuncu':('return float3(.62,.20,.035)*(.92+.12*q.n(lp*.2));','.40',0.),'Foto':('float k=q.n(lp*.22)*.6+q.n(lp*.9)*.4;return lerp(float3(.06,.06,.065),float3(.42,.41,.39),k);','.30',0.),'Yaprak':('return float3(.07,.20,.05)*(.75+.5*q.n(lp*.5));','.55',0.)}
    for ad,(renk,puruz,metal) in M_.items():
        for ek in('','E'):
            y=YZ.get(ad);m=Mat('M_IV_'+ad+ek,'Materials',two_sided=ad in('Yaprak','Foto'),tangent_space_normal=not y);lp=m.n('LocalPosition');u1=m.n('TextureCoordinate',coordinate_index=1);c=m.h(GUR+renk,lp=lp);kb=None;pz=m.h(GUR+'return %s;'%puruz,M1,lp=lp)
            if y:
                VS_=unreal.MaterialVectorCoordTransformSource;VT_=unreal.MaterialVectorCoordTransform;nl=m.n('Transform',transform_source_type=VS_.TRANSFORMSOURCE_WORLD,transform_type=VT_.TRANSFORM_LOCAL);mel.connect_material_expressions(m.n('VertexNormalWS'),'',nl,'')
                yc=ornek(m,DK[y[0]+'C'],y[1],lp,nl,lin=False);yn=ornek(m,DK[y[0]+'N'],y[1],lp,nl,lin=True);n2=normal(m,nl,yn_=(yn,'%.2f'%y[3]))
                w=m.n('Transform',transform_source_type=VS_.TRANSFORMSOURCE_LOCAL,transform_type=VT_.TRANSFORM_WORLD);mel.connect_material_expressions(n2,'',w,'');m.cik(w,'MP_NORMAL')
                # el ve ayak izi: büyük lekeler, yukarıdan aşağı akan kir; ince doku rengi değil parlaklığı değiştirir
                c=m.h(GUR+'float3 o=clamp(t.rgb/float3(%.3f,%.3f,%.3f),.12,2.6);float bl=q.b(lp*.021);float ak=q.n(float3(lp.x*.16,lp.y*.16,lp.z*.012));return c*lerp(1.,o,%.2f)*lerp(.72,1.05,smoothstep(.30,.62,bl))*lerp(1.,.80,smoothstep(.62,.86,ak));'%(y[2]+(y[4],)),c=c,t=yc,lp=lp)
                pz=m.h('return clamp(lerp(p,t.a,.6),.14,1.);',M1,p=pz,t=yc)
                kb=m.h('return clamp(1.+(n.z-normalize(v).z)*1.3+(n.y-normalize(v).y)*.35,.45,1.7);',M1,n=n2,v=nl)
            if ek: i=m.h('float e=u1.x*u1.x*%s;float s=saturate(1.-u1.y);return e*float3(1.+.12*s,1.-.02*s,1.-.35*s);'%UST,u1=u1)
            else: i=m.h('float3 q=I.Sample(ISampler,uv).rgb;return q*q*%s;'%UST,uv=u1,I=m.n('TextureObjectParameter',parameter_name='Isik',texture=D['isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
            if kb is not None: i=m.h('return i*k;',i=i,k=kb)
            m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(pz,'MP_ROUGHNESS')
            m.cik(m.h('return c*i*Guc*Olcek'+PE+';',c=c,i=i,Guc=m.sp('Guc',1),Olcek=m.sp('Olcek',.40)),'MP_EMISSIVE_COLOR');m.bit()
    for ad,renk,g in(('Isik','float3(1.,.93,.82)','1.15'),('Sicak','float3(1.,.62,.30)','1.6')):
        for ek in('','E'): m=Mat('M_IV_'+ad+ek,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);m.cik(m.h('return %s*(.02+Guc*%s)'%(renk,g)+PE+';',Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # sahibin ARES panoları: boya, aşınma, yazı atlasta; alfa 0 = çıplak metal
    a_=iceri(KI+'Dokular/T_IV_Ares.png','Textures','T_IV_Ares')
    for k_,v_ in dict(srgb=True,compression_settings=T.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): a_.set_editor_property(k_,v_)
    eal.save_loaded_asset(a_)
    for ek in('','E'):
        m=Mat('M_IV_Ares'+ek,'Materials');a=m.n('TextureSample',texture=a_);u1=m.n('TextureCoordinate',coordinate_index=1);lp=m.n('LocalPosition')
        if ek: i=m.h('float e=u1.x*u1.x*%s;float s=saturate(1.-u1.y);return e*float3(1.+.12*s,1.-.02*s,1.-.35*s);'%UST,u1=u1)
        else: i=m.h('float3 q=I.Sample(ISampler,uv).rgb;return q*q*%s;'%UST,uv=u1,I=m.n('TextureObjectParameter',parameter_name='Isik',texture=D['isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
        m.cik(a,'MP_BASE_COLOR');m.cik(m.h('return (1.-al)*.8;',M1,al=(a,'A')),'MP_METALLIC');m.cik(m.h(GUR+'return lerp(.34,.52,al)+.10*(q.n(lp*.6)-.5);',M1,al=(a,'A'),lp=lp),'MP_ROUGHNESS')
        m.cik(m.h('return c*i*Guc*Olcek'+PE+';',c=a,i=i,Guc=m.sp('Guc',1),Olcek=m.sp('Olcek',.40)),'MP_EMISSIVE_COLOR');m.bit()
        # canlı yüzey: köprünün çizim yüzeyi (A9ItvDesk.cpp); tüpte ışıma ve satır, lambada düz ışık
        m=Mat('M_IV_Canli'+ek,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);uv=m.n('TextureCoordinate')
        m.cik(m.h('float3 c=S.SampleLevel(SSampler,uv,0.).rgb;float2 px=1./float2(1024.,512.);float3 b=0.;for(int k=0;k<8;k++){float a=k*.785;b+=S.SampleLevel(SSampler,uv+float2(cos(a),sin(a))*px*3.,0.).rgb;}float t=step(uv.y,.60);c=c*1.1+b/8.*.4*t;c*=1.-.14*t*(.5+.5*sin(uv.y*512.*3.14159));return (c+float3(.006,.010,.008)*t)*lerp(.15,1.,Guc)*.95'+PE+';',uv=uv,Guc=m.sp('Guc',1),S=m.n('TextureObjectParameter',parameter_name='Goruntu',texture=eal.load_asset('/Engine/EngineResources/Black'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)),'MP_EMISSIVE_COLOR');m.bit()
    # ekranlar: yeşil fosfor, satırlar; içerik oyuncunun konsol satırındadır
    for ek in('','E'):
        m=Mat('M_IV_Ekran'+ek,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);lp=m.n('LocalPosition')
        m.cik(m.h(GUR+'float s=.65+.35*sin(lp.z*22.);float r=step(.48,frac(lp.z*.42))*step(.35,q.n(float3(floor(lp.y*1.1),floor(lp.z*.42),2.)));return float3(.10,.62,.24)*(.10+.75*r)*s*Guc*.55'+PE+';',lp=lp,Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_IV_Cam','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);n=m.n('VertexNormalWS');v=m.n('CameraVectorWS')
    m.cik(m.h('return float3(.55,.62,.60)*.05'+PE+';'),'MP_EMISSIVE_COLOR');m.cik(m.h('return .03+.35*pow(1.-saturate(abs(dot(n,v))),4.);',M1,n=n,v=v),'MP_OPACITY');m.bit()
@adim('Ic modeller')
def _(): modeller(KI+'Modeller/','M_','IV_')
R['bitti']=True;kaydet()
