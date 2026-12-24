# Dış kamera hız etkisi: ortadan dışa bulanıklık (yalnız saat hızlı akarken açılır). Rapor: Saved/A9_HIZ_Kur.json
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[]};mel=unreal.MaterialEditingLibrary;eal=unreal.EditorAssetLibrary
try:
    yol='/Game/Aether9/Expedition/Materials/M_EX_HizBulanik'
    if eal.does_asset_exist(yol): m=eal.load_asset(yol);mel.delete_all_material_expressions(m)
    else: m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_EX_HizBulanik','/Game/Aether9/Expedition/Materials',unreal.Material,unreal.MaterialFactoryNew())
    m.set_editor_property('material_domain',unreal.MaterialDomain.MD_POST_PROCESS)
    st=mel.create_material_expression(m,unreal.MaterialExpressionSceneTexture,-700,0);st.set_editor_property('scene_texture_id',unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    g=mel.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-700,250);g.set_editor_property('parameter_name','Guc');g.set_editor_property('default_value',0.)
    c=mel.create_material_expression(m,unreal.MaterialExpressionCustom,-300,0)
    c.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    a=[]
    for n in('Renk','Guc'): i=unreal.CustomInput();i.set_editor_property('input_name',n);a.append(i)
    c.set_editor_property('inputs',a)
    c.set_editor_property('code','''float2 vp=GetViewportUV(Parameters);float2 d=vp-float2(.5,.46);float r=length(d*float2(1.78,1.));
float a=Guc*smoothstep(.20,.95,r)*.13;float n=frac(52.9829189*frac(dot(Parameters.SvPosition.xy,float2(.06711056,.00583715))));
float3 t=0;for(int i=0;i<8;i++){float2 u=vp-d*a*((i+n)/8.);t+=SceneTextureLookup(ViewportUVToSceneTextureUV(clamp(u,.001,.999),14),14,false).rgb;}
t/=8.;float k=Guc*smoothstep(.35,1.05,r);return lerp(t,t*float3(.72,.92,1.22)+float3(.0,.006,.022),k*.8);''')
    mel.connect_material_expressions(st,'Color',c,'Renk');mel.connect_material_expressions(g,'',c,'Guc');mel.connect_material_property(c,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m);R['kayit']=eal.save_loaded_asset(m)
    # Oda tozu: ışıksız malzeme. Oda lambaları 2. ışık kanalındadır, saydam ışık hacmine girmez; aydınlatılan toz görünmüyordu.
    yol='/Game/Aether9/Expedition/Materials/M_EX_OdaToz'
    if eal.does_asset_exist(yol): m=eal.load_asset(yol);mel.delete_all_material_expressions(m)
    else: m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_EX_OdaToz','/Game/Aether9/Expedition/Materials',unreal.Material,unreal.MaterialFactoryNew())
    for k,v in dict(blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True,used_with_instanced_static_meshes=True,shading_model=unreal.MaterialShadingModel.MSM_UNLIT).items(): m.set_editor_property(k,v)
    uv=mel.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-700,0);d=mel.create_material_expression(m,unreal.MaterialExpressionPerInstanceCustomData,-700,150);d.set_editor_property('data_index',0)
    c=mel.create_material_expression(m,unreal.MaterialExpressionCustom,-350,0);c.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT1);a=[]
    for n in('uv','d'): i=unreal.CustomInput();i.set_editor_property('input_name',n);a.append(i)
    c.set_editor_property('inputs',a);c.set_editor_property('code','float2 p=uv*2.-1.;float r=dot(p,p);return saturate(exp(-r*2.6)*saturate(1.-r)*d*.95);')
    mel.connect_material_expressions(uv,'',c,'uv');mel.connect_material_expressions(d,'',c,'d');mel.connect_material_property(c,'',unreal.MaterialProperty.MP_OPACITY)
    k=mel.create_material_expression(m,unreal.MaterialExpressionCustom,-350,300);k.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3);k.set_editor_property('inputs',[]);k.set_editor_property('code','return float3(1.,.92,.78)*2.1*ResolvedView.OneOverPreExposure;');mel.connect_material_property(k,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m);R['toz']=eal.save_loaded_asset(m)
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_HIZ_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
