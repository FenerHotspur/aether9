# ITV-01'in içi: ışık haritası, malzemeler, modeller. Tekrar çalıştırılabilir. Rapor: Saved/A9_IV_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_iv_kur.py      Kaynak: Tools/a9_iv_mesh.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_IV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Itv/';KI=P+'Kaynak_Varliklar/Itv/Ic/';T=unreal.TextureCompressionSettings;UST='4.';D={}
@adim('Isik haritasi')
def _():
    x=iceri(KI+'Dokular/T_IV_Isik.png','Textures','T_IV_Isik')
    for k,v in dict(srgb=False,compression_settings=T.TC_BC7,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x);D['isik']=x
@adim('Ic malzemeler')
def _():
    LEKE='float k=q.n(lp*.035)*.6+q.n(lp*.4)*.4;'
    # ad: renk, pürüz, metal. Aşınma: el değen yerlerde (tutamak yüksekliği) hafif koyulaşma.
    M_={'Krem':(LEKE+'return float3(.74,.69,.58)*(.955+.06*k);','.50+.10*q.n(lp*.06)',0.),'Beyaz':(LEKE+'return float3(.80,.79,.75)*(.965+.045*k);','.38+.08*q.n(lp*.05)',0.),
        'Alu':('return float3(.50,.50,.49)*(.86+.18*q.n(float3(lp.x*.2,lp.y*9.,lp.z*9.)));','.36+.12*q.n(lp*.09)',.35),'Koyu':(LEKE+'return float3(.030,.030,.032)*(.85+.3*k);','.55',0.),
        'Mavi':('return float3(.035,.10,.26)*(.88+.2*q.n(lp*.3));','.40',0.),'Kumas':('float d=abs(frac(lp.y*.9)-.5)+abs(frac(lp.z*.9)-.5);return float3(.20,.17,.12)*(.78+.30*d+.14*q.n(lp*.6));','.90',0.),
        'Kirmizi':('return float3(.42,.025,.018)*(.9+.15*q.n(lp*.2));','.34',0.),'Ahsap':('float g=q.n(float3(lp.x*.03,lp.y*.55,lp.z*.55))*.65+q.n(float3(lp.x*.2,lp.y*3.,3.))*.35;return lerp(float3(.40,.215,.10),float3(.24,.115,.048),g);','.34+.14*q.n(lp*.12)',0.),
        'Turuncu':('return float3(.62,.20,.035)*(.92+.12*q.n(lp*.2));','.40',0.),'Foto':('float k=q.n(lp*.22)*.6+q.n(lp*.9)*.4;return lerp(float3(.06,.06,.065),float3(.42,.41,.39),k);','.30',0.),'Yaprak':('return float3(.07,.20,.05)*(.75+.5*q.n(lp*.5));','.55',0.)}
    for ad,(renk,puruz,metal) in M_.items():
        for ek in('','E'):
            m=Mat('M_IV_'+ad+ek,'Materials',two_sided=ad in('Yaprak','Foto'));lp=m.n('LocalPosition');u1=m.n('TextureCoordinate',coordinate_index=1);c=m.h(GUR+renk,lp=lp)
            if ek: i=m.h('float e=u1.x*u1.x*%s;float s=saturate(1.-u1.y);return e*float3(1.+.12*s,1.-.02*s,1.-.35*s);'%UST,u1=u1)
            else: i=m.h('float3 q=I.Sample(ISampler,uv).rgb;return q*q*%s;'%UST,uv=u1,I=m.n('TextureObjectParameter',parameter_name='Isik',texture=D['isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
            m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR+'return %s;'%puruz,M1,lp=lp),'MP_ROUGHNESS')
            m.cik(m.h('return c*i*Guc*Olcek'+PE+';',c=c,i=i,Guc=m.sp('Guc',1),Olcek=m.sp('Olcek',1.75)),'MP_EMISSIVE_COLOR');m.bit()
    for ad,renk,g in(('Isik','float3(1.,.93,.82)','1.15'),('Sicak','float3(1.,.62,.30)','1.6')):
        for ek in('','E'): m=Mat('M_IV_'+ad+ek,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);m.cik(m.h('return %s*(.02+Guc*%s)'%(renk,g)+PE+';',Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # ekranlar: yeşil fosfor, satırlar; içerik oyuncunun konsol satırındadır
    for ek in('','E'):
        m=Mat('M_IV_Ekran'+ek,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);lp=m.n('LocalPosition')
        m.cik(m.h(GUR+'float s=.65+.35*sin(lp.z*22.);float r=step(.48,frac(lp.z*.42))*step(.35,q.n(float3(floor(lp.y*1.1),floor(lp.z*.42),2.)));return float3(.10,.62,.24)*(.10+.75*r)*s*Guc*.55'+PE+';',lp=lp,Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_IV_Cam','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);n=m.n('VertexNormalWS');v=m.n('CameraVectorWS')
    m.cik(m.h('return float3(.55,.62,.60)*.05'+PE+';'),'MP_EMISSIVE_COLOR');m.cik(m.h('return .03+.35*pow(1.-saturate(abs(dot(n,v))),4.);',M1,n=n,v=v),'MP_OPACITY');m.bit()
@adim('Ic modeller')
def _(): modeller(KI+'Modeller/','M_','IV_')
R['bitti']=True;kaydet()
