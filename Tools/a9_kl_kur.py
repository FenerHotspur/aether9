# Kokpitin önceden hesaplanmış sekme ışığı: sahne renginin üstüne yüzey rengi x ışınım ekleyen geçiş. Rapor: Saved/A9_KL_Kur.json
# Veri: Content/Data/A9_KokpitIsik.bin (Tools/isik/gi.c + isle.py). Hiçbir kokpit modeli ya da malzemesi değişmez.
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_KL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/_Project/Cockpit/'
@adim('Kokpit sekme isigi')
def _():
    m=Mat('M_A9_KokpitIsik','Isik',material_domain=unreal.MaterialDomain.MD_POST_PROCESS,blendable_location=unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF);I=unreal.SceneTextureId
    st=lambda k: m.n('SceneTexture',scene_texture_id=k)
    wp=m.n('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS);kok=m.vp('Kok',(0,0,0));sub=m.n('Subtract');mel.connect_material_expressions(wp,'',sub,'A');mel.connect_material_expressions(kok,'',sub,'B')
    kara=eal.load_asset('/Engine/EngineResources/Black');S=unreal.MaterialSamplerType
    T=m.n('TextureObjectParameter',parameter_name='Isinim',texture=kara,sampler_type=S.SAMPLERTYPE_COLOR if kara.get_editor_property('srgb') else S.SAMPLERTYPE_LINEAR_COLOR)
    m.cik(m.h('''float3 c=Renk.rgb;float3 p=float3(dot(d,Ax.xyz),dot(d,Ay.xyz),dot(d,Az.xyz));float3 q=(p-Alt.xyz)/(Ust.xyz-Alt.xyz);float3 k=min(q,1.-q);float ic=saturate(min(k.x,min(k.y,k.z))*24.+.6);
if(ic<=0.||Guc<=0.) return c;
float3 n=float3(dot(N.xyz,Ax.xyz),dot(N.xyz,Ay.xyz),dot(N.xyz,Az.xyz));q=saturate((p+n*5.-Alt.xyz)/(Ust.xyz-Alt.xyz));float3 g=float3(18.,18.,14.);float3 f=q*(g-1.);
float z=min(floor(f.z),g.z-2.),w=f.z-z;float2 a=float2((z*g.x+f.x+.5)/(g.x*g.z),(f.y+.5)/g.y);
float4 s=lerp(Isinim.SampleLevel(IsinimSampler,a,0.),Isinim.SampleLevel(IsinimSampler,a+float2(1./g.z,0.),0.),w);
float e=max(0.,.25*s.w+.5*dot(n,s.xyz));e=lerp(e,.25*s.w,.12);float3 y=BC.rgb*(1.-.65*M.r);
return c+y*e*.31831*float3(1.,.965,.90)*Guc*ic*ResolvedView.PreExposure;''',Renk=(st(I.PPI_POST_PROCESS_INPUT0),'Color'),BC=(st(I.PPI_BASE_COLOR),'Color'),N=(st(I.PPI_WORLD_NORMAL),'Color'),M=(st(I.PPI_METALLIC),'Color'),d=sub,Ax=m.vp('Ax',(1,0,0)),Ay=m.vp('Ay',(0,1,0)),Az=m.vp('Az',(0,0,1)),Alt=m.vp('Alt',(-74,-104,376)),Ust=m.vp('Ust',(138,104,556)),Guc=m.sp('Guc',0.),Isinim=T),'MP_EMISSIVE_COLOR');m.bit()
R['bitti']=True;kaydet()
