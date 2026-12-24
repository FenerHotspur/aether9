# Kokpitteki aile fotoğrafları. Rapor: Saved/A9_FOTO_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_FOTO_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Immersion/';K=P+'Kaynak_Varliklar/Immersion/Foto/'
@adim('Fotograf')
def _():
    t=iceri(K+'T_IM_Foto.png','Textures','T_IM_Foto')
    for k,v in dict(compression_settings=unreal.TextureCompressionSettings.TC_BC7,srgb=True,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);R['doku'].append([t.blueprint_get_size_x(),t.blueprint_get_size_y()])
    m=Mat('M_IM_Foto','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED,two_sided=True);s=m.n('TextureSample',texture=t);lp=m.n('LocalPosition');F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
    m.cik(s,'MP_BASE_COLOR','RGB');m.cik(s,'MP_OPACITY_MASK','A');m.cik(m.h('return .34+.22*frac(sin(dot(floor(p.xz*9.),float2(12.9,78.2)))*43758.5)*.4+.12*sin(p.x*1.1+p.z*.7);',F1,p=lp),'MP_ROUGHNESS')

    # bantsız kalkık köşe hafifçe kıpırdar
    d=m.h('float w=saturate((p.y-.42)/.9);return float3(0.,w*(.10*sin(t*1.27)+.05*sin(t*2.9+1.)),0.);',p=lp,t=m.n('Time'));w=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);mel.connect_material_expressions(d,'',w,'');m.cik(w,'MP_WORLD_POSITION_OFFSET');m.bit()
    x=iceri(K+'SM_IM_Foto.fbx','Meshes','SM_IM_Foto');ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);x.set_material(0,eal.load_asset(G+'Materials/M_IM_Foto'))
    eal.save_loaded_asset(x);bb=x.get_bounding_box();R['mesh'].append([x.get_num_triangles(0),str(bb.min),str(bb.max)])
R['bitti']=True;kaydet()
