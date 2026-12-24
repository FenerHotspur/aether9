# Vizör tozu (sahibin dokusu). Rapor: Saved/A9_TOZ_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_TOZ_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Immersion/'
@adim('Vizor tozu')
def _():
    t=iceri(P+'Kaynak_Varliklar/Alet/Doku/T_TZ_Vizor.png','Textures','T_TZ_Vizor')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,never_stream=True).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4
    m=Mat('M_TZ_Vizor','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,two_sided=True,disable_depth_test=True)
    c=m.h('''float2 u=uv;float3 d=D.Sample(DSampler,u).rgb;float o=O.Sample(OSampler,u).r;
float tane=d.r,cz=d.g,bul=d.b;float k=saturate(o*1.15-.10*bul);
float toz=k*(.16+.84*bul)*.75+smoothstep(.95-o*.95,1.02-o*.62,tane)*saturate(o*3.);toz=saturate(toz);
float ciz=saturate(cz*(.10+1.1*Cizik));
float3 c=float3(.58,.565,.54)*toz*Isik*.62+float3(.9,.92,.95)*ciz*Isik*.45;float a=saturate(toz*.50);
// eldiven: gözün 11 cm önünde, odak dışı ve büyük; avuç, dört parmak, başparmak, aşağıdan çapraz gelen kol
float2 g=(u-Eldiven.xy)*float2(16./9.,1.);g.x*=Yon;g/=1.75;g.x+=max(g.y-.05,0.)*.62;float ka=length(g/float2(.135,.17));float el=1.-smoothstep(.62,1.20,ka);float ucu=0.;
for(int i=0;i<4;i++){float2 f=g-float2(-.078+.052*i+.010*(i-1.5)*(-g.y*4.),-.185+.020*abs(i-1.5));float q=1.-smoothstep(.45,1.30,length(f/float2(.036,.120)));el=max(el,q);ucu=max(ucu,q*smoothstep(-.16,-.27,g.y));}
float2 b=g-float2(-.150,.030);b=float2(b.x*.77-b.y*.64,b.x*.64+b.y*.77);el=max(el,1.-smoothstep(.45,1.25,length(b/float2(.095,.042))));
el=max(el,(1.-smoothstep(.085,.150,abs(g.x)))*smoothstep(.08,.18,g.y));el*=Eldiven.z;
float yan=saturate(.62-g.y*.9+g.x*2.2);float kat=.88+.12*sin(g.y*62.+sin(g.x*21.)*1.4);
float3 ec=lerp(float3(.60,.585,.555)*kat,float3(.20,.21,.22),ucu)*(.22+.78*yan)*(min(Isik,1.6)*.42+.012);ec=lerp(ec,ec*.55,smoothstep(.10,.16,g.y)*(1.-smoothstep(.16,.20,g.y)));
c=lerp(c,ec,el);a=lerp(a,1.,el);return float4(c*ResolvedView.OneOverPreExposure,a);''',F4,uv=m.n('TextureCoordinate'),D=m.n('TextureObjectParameter',parameter_name='Doku',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),O=m.n('TextureObjectParameter',parameter_name='Orten',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),Isik=m.sp('Isik',0),Cizik=m.sp('Cizik',0),Eldiven=m.vp('Eldiven',(-1,.5,0)),Yon=m.sp('Yon',1))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR')
    a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
@adim('Buz taneleri')
def _():
    t=iceri(P+'Kaynak_Varliklar/Alet/Doku/T_TZ_Buz.png','Textures','T_TZ_Buz')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_TZ_Buz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    c=m.h('''float x=uv.x;float y=(uv.y-.5)/(.015+.46*x);if(abs(y)>1.)return 0.;float a=0.;
for(int i=0;i<3;i++){float v=.55+.35*i;a+=T0.Sample(T0Sampler,float2(x*.42-T*v,y*.22*(1.-.2*i)+.31*i)).r*(.5+.2*i);}
float f=(1.-smoothstep(.55,1.,abs(y)))*pow(1.-x,1.4)*smoothstep(0.,.03,x)*(.75+.25*sin(T*31.)*sin(T*7.3));
return (float3(.86,.93,1.)*a*1.6+.05*(1.-x)*(1.-x))*f*Guc*ResolvedView.OneOverPreExposure;''',uv=m.n('TextureCoordinate'),T=m.n('Time'),T0=m.n('TextureObjectParameter',parameter_name='Doku',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),Guc=m.sp('Guc',1));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
@adim('Elektrik arizasi')
def _():
    AD=unreal.BlendMode.BLEND_ADDITIVE;UL=unreal.MaterialShadingModel.MSM_UNLIT;LC=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;W=dict()
    for a in('Duman','Ark','Kivilcim'):
        t=W[a]=iceri(P+'Kaynak_Varliklar/Alet/Doku/T_TZ_%s.png'%a,'Textures','T_TZ_'+a)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t)
    GOZ='float2 h=float2(fmod(Goz+.01,2.)-.01,floor((Goz+.01)/2.));float s,c;sincos(Don,s,c);float2 q=uv-.5;q=float2(q.x*c-q.y*s,q.x*s+q.y*c);if(any(abs(q)>.492))return %s;float2 u=(q+.5+floor(h))*.5;'
    # yerçekimsiz duman: yuvarlak bulut; kare kenarı görünmez
    m=Mat('M_TZ_Duman','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,two_sided=True)
    c=m.h(GOZ%'0.'+'''float2 u2=clamp(u,floor(h)*.5+.03,floor(h)*.5+.47);float t=.72*D.SampleLevel(DSampler,u2,4.6).r+.28*D.SampleLevel(DSampler,u2,2.2).r;float r=length(q)*2.;float y=1.-smoothstep(.12,1.,r);float g=saturate(t*1.5*y+.42*y*y);return float4(float3(.40,.385,.37)*g*Isik*Guc*ResolvedView.OneOverPreExposure,g*Guc*.80);''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,uv=m.n('TextureCoordinate'),D=m.n('TextureObjectParameter',parameter_name='Doku',texture=W['Duman'],sampler_type=LC),Goz=m.sp('Goz',0),Don=m.sp('Don',0),Guc=m.sp('Guc',0),Isik=m.sp('Isik',.26))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR');a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
    for ad in('Ark','Kivilcim'):
        m=Mat('M_TZ_'+ad,'Materials',shading_model=UL,blend_mode=AD,two_sided=True)
        c=m.h(GOZ%'0.'+'float3 t=D.SampleGrad(DSampler,u,ddx(uv)*.5,ddy(uv)*.5).rgb;t=t*t*(1.-smoothstep(.86,1.,length(q)*2.));return t*Guc*ResolvedView.OneOverPreExposure;',uv=m.n('TextureCoordinate'),D=m.n('TextureObjectParameter',parameter_name='Doku',texture=W[ad],sampler_type=LC),Goz=m.sp('Goz',0),Don=m.sp('Don',0),Guc=m.sp('Guc',0));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
    # yerçekimsiz alev: yuvarlak, soluk mavi kabuk, içi az sarı
    m=Mat('M_TZ_Alev','Materials',shading_model=UL,blend_mode=AD,two_sided=True)
    c=m.h('float r=length(uv-.5)*2.;float d=r+.05*sin(atan2(uv.y-.5,uv.x-.5)*3.+T*2.1)+.03*sin(T*7.);float k=exp(-pow((d-.62)/.13,2.));float i=1.-smoothstep(.0,.62,d);return (float3(.16,.38,1.)*k+float3(1.,.62,.20)*i*.55)*Guc*ResolvedView.OneOverPreExposure*(1.-smoothstep(.86,1.,r));',uv=m.n('TextureCoordinate'),T=m.n('Time'),Guc=m.sp('Guc',0));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
@adim('Teyp bantlari')
def _():
    D='/Game/Aether9/Itv/Audio'
    for i in(1,2,3,4,5,'Lokma'):
        f='SW_A9_TB_%s'%i;t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Teyp/'+f+'.wav',destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        if not eal.does_asset_exist(D+'/'+f): R['hata'].append(f)
R['bitti']=True;kaydet()
