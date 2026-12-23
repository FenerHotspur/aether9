# 1202 paniği: kalp sesi ve vizör malzemesi (M_A9_Panik). Rapor: Saved/A9_PANIK_Kur.json
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[]};mel=unreal.MaterialEditingLibrary;eal=unreal.EditorAssetLibrary
try:
    t=unreal.AssetImportTask()
    for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/SW_A9_Kalp.wav',destination_path='/Game/_Project/Audio/A9',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);R['ses']=[str(x) for x in t.imported_object_paths]
    D='/Game/Aether9/Cinematics';yol=D+'/M_A9_Panik'
    if eal.does_asset_exist(yol): m=eal.load_asset(yol);mel.delete_all_material_expressions(m)
    else: m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_A9_Panik',D,unreal.Material,unreal.MaterialFactoryNew())
    m.set_editor_property('material_domain',unreal.MaterialDomain.MD_POST_PROCESS)
    st=mel.create_material_expression(m,unreal.MaterialExpressionSceneTexture,-700,0);st.set_editor_property('scene_texture_id',unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    c=mel.create_material_expression(m,unreal.MaterialExpressionCustom,-300,0);c.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3);a=[]
    for n in('Renk','Guc','Nabiz','Bugu'): i=unreal.CustomInput();i.set_editor_property('input_name',n);a.append(i)
    c.set_editor_property('inputs',a)
    # tünel görüş, kenarda çift görme, kırmızı alarm ışığı (atımla kabarır), nefes buğusu
    c.set_editor_property('code','''struct G{float h(float2 p){return frac(sin(dot(p,float2(41.3,289.1)))*43758.5453);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1.),f.x),f.y);}
float b(float2 p){return n(p)*.55+n(p*2.3+7.)*.3+n(p*5.1+3.)*.15;}};G g;
float2 vp=GetViewportUV(Parameters);float2 d=vp-float2(.5,.47);float r=length(d*float2(1.45,1.));float e=smoothstep(.16,.72,r);
float j=frac(52.9829189*frac(dot(Parameters.SvPosition.xy,float2(.06711056,.00583715))));float a=Guc*e*(.050+.030*Nabiz);
float3 t=0;for(int i=0;i<8;i++){float2 u=vp-d*a*((i+j)/8.)+float2(.0065*Guc*e*(i&1?1.:-1.),0.);t+=SceneTextureLookup(ViewportUVToSceneTextureUV(clamp(u,.001,.999),14),14,false).rgb;}t/=8.;
float l=dot(t,float3(.30,.55,.15));float3 kz=float3(1.45,.085,.045)*(l*1.05+.010+.050*e*(1.-vp.y*.5));float k=saturate(Guc*(.58+.24*e+.14*Nabiz));t=lerp(t,kz,k);
float fog=saturate(Bugu*smoothstep(.40,.86,r+(g.b(vp*float2(9.,5.))-.5)*.34)*1.15);t=lerp(t,float3(.34,.060,.045)*(.35+l*1.4),fog*.75);
return t*lerp(1.,1.-smoothstep(.34,.98-.10*Nabiz,r),saturate(Guc*1.05));''')
    mel.connect_material_expressions(st,'Color',c,'Renk')
    for k,n in enumerate(('Guc','Nabiz','Bugu')):
        g=mel.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-700,250+120*k);g.set_editor_property('parameter_name',n);g.set_editor_property('default_value',0.);mel.connect_material_expressions(g,'',c,n)
    mel.connect_material_property(c,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR);mel.recompile_material(m);R['kayit']=eal.save_loaded_asset(m)
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_PANIK_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
