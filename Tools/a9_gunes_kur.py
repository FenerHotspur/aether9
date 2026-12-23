# Görünen güneş: M_A9_Gunes (ışıksız, toplamalı). Rapor: Saved/A9_GUNES_Kur.json
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[]};mel=unreal.MaterialEditingLibrary;eal=unreal.EditorAssetLibrary
try:
    D='/Game/_Project/Orbit';yol=D+'/M_A9_Gunes'
    if eal.does_asset_exist(yol): m=eal.load_asset(yol);mel.delete_all_material_expressions(m)
    else: m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_A9_Gunes',D,unreal.Material,unreal.MaterialFactoryNew())
    for k,v in dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True).items(): m.set_editor_property(k,v)
    uv=mel.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-700,0);c=mel.create_material_expression(m,unreal.MaterialExpressionCustom,-350,0);c.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    i=unreal.CustomInput();i.set_editor_property('input_name','uv');c.set_editor_property('inputs',[i])
    # d: derece. Disk 0,2665 derece yarıçap, kenarı hafif kararır. Kamaşma gözün/objektifin saçılmasıdır: ~1/d^2, altı çok soluk ışın.
    c.set_editor_property('code','''float2 p=uv*2.-1.;float r=length(p);float d=r*16.;float a=atan2(p.y,p.x);
float disk=smoothstep(.275,.258,d)*(1.-.35*pow(saturate(d/.2665),4.));
float son=pow(saturate(1.-r),2.);float hale=.85/(1.+pow(d/.55,2.))+.050/(1.+pow(d/4.,2.));
float isin=pow(saturate(cos(a*3.+.4)),90.)*.55/(1.+pow(d/1.6,1.6))+pow(saturate(cos(a*3.+1.7)),240.)*.30/(1.+pow(d/2.4,1.6));
return (float3(1.,.965,.90)*disk*70.+float3(1.,.93,.82)*(hale+isin)*son)*ResolvedView.OneOverPreExposure;''')
    mel.connect_material_expressions(uv,'',c,'uv');mel.connect_material_property(c,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR);mel.recompile_material(m);R['kayit']=eal.save_loaded_asset(m)
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_GUNES_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
