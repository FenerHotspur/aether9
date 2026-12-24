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
// eldiven: gözün hemen önünde, bulanık; avuç, dört parmak, bilek
float2 g=(u-Eldiven.xy)*float2(16./9.,1.);g.x*=Yon;float ka=length(g/float2(.135,.17));float el=1.-smoothstep(.70,1.12,ka);
for(int i=0;i<4;i++){float2 f=g-float2(-.080+.054*i,-.20+.022*abs(i-1.5));el=max(el,1.-smoothstep(.60,1.15,length(f/float2(.034,.125))));}
float2 b=g-float2(-.150,.035);b=float2(b.x*.77-b.y*.64,b.x*.64+b.y*.77);el=max(el,1.-smoothstep(.60,1.15,length(b/float2(.095,.040))));
el=max(el,(1.-smoothstep(.105,.150,abs(g.x-.02*g.y)))*smoothstep(.10,.16,g.y));el*=Eldiven.z;
float3 ec=float3(.30,.30,.29)*(.35+.65*saturate(.6-g.y*1.4+g.x*.8))*(Isik*.55+.03);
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
R['bitti']=True;kaydet()
