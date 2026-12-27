# Mürettebat bedenleri: Tools/a9_mh_yap.py çıktısını oyuna alır. Işık malzemede hesaplanır (odalar gibi), gerçek ışık gerekmez. Rapor: Saved/A9_MH_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_mh_kur.py      Kaynak: Kaynak_Varliklar/Ekip/Beden/{Modeller,Dokular}
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_MH_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Crew/';KI=P+'Kaynak_Varliklar/Ekip/Beden/';T=unreal.TextureCompressionSettings;MEL=unreal.MaterialEditingLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools()
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
KISI=sorted(f[3:-4] for f in os.listdir(KI+'Modeller') if f.endswith('.fbx'));BIR=P+'Saved/A9_MH_Yeni.txt';ISTE=open(BIR).read().split() if os.path.exists(BIR) else [];YENI=[k for k in KISI if k in ISTE or not eal.does_asset_exist(G+'Meshes/SK_'+k)];HEP=os.path.exists(P+'Saved/A9_MH_Hepsi.txt') or not YENI
if not HEP: KISI=sorted(set(YENI)|{'A9_63'})                                                      # yeni gelen varsa yalnız o alınır, malzemelere dokunulmaz
R['kisi']=KISI;YAKIN=[k for k in KISI if k in('A9_63',)]
@adim('Dokular')
def _():
    for f in sorted(x for x in os.listdir(KI+'Dokular') if x.endswith('.png') and(HEP or x[2:7] in KISI)):
        n=f[:-4];x=iceri(KI+'Dokular/'+f,'Textures',n);nr=n.endswith('_N');ms=n.endswith('SRMF') or n.endswith('_Hair')
        x.set_editor_property('srgb',not(nr or ms));x.set_editor_property('compression_settings',T.TC_NORMALMAP if nr else (T.TC_BC7 if ms else T.TC_DEFAULT));eal.save_loaded_asset(x)
ISIK='float3 n=normalize(N0);float3 v=normalize(V);float3 u=normalize(Yuk);float3 l=normalize(u*.85+v*.45);float nl=dot(n,l);float hm=.5+.5*dot(n,u);float nv=saturate(dot(n,v));float3 h=normalize(l+v);float nh=saturate(dot(n,h));'
def malzeme(ad,kod,maske=None,**k):
    m=Mat(ad,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,**k);uv=m.n('TextureCoordinate')
    S=unreal.MaterialSamplerType;bc=m.n('TextureSampleParameter2D',parameter_name='BC',texture=eal.load_asset(G+'Textures/T_%s_Yuz_BC'%KISI[0]),sampler_type=S.SAMPLERTYPE_COLOR)
    nm=m.n('TextureSampleParameter2D',parameter_name='N',texture=eal.load_asset(G+'Textures/T_%s_Yuz_N'%KISI[0]),sampler_type=S.SAMPLERTYPE_NORMAL);tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    MEL.connect_material_expressions(nm,'RGB',tr,'');vn=m.n('VertexNormalWS');cv=m.n('CameraVectorWS');yk=m.n('VectorParameter',parameter_name='Yuk',default_value=unreal.LinearColor(0,0,1,0));rk=m.n('VectorParameter',parameter_name='Renk',default_value=unreal.LinearColor(1,1,1,1))
    a=dict(T0=bc,N0=tr,Nv=vn,V=cv,Yuk=yk,Renk=rk,uv=uv,Guc=m.sp('Guc',1.))
    if maske:
        ms=m.n('TextureSampleParameter2D',parameter_name='Maske',texture=eal.load_asset(G+'Textures/T_%s_Hair'%KISI[0]),sampler_type=S.SAMPLERTYPE_LINEAR_COLOR);a['M0']=ms
        c=m.h('return a;',M1,a=ms) if False else ms;MEL.connect_material_property(ms,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
    m.cik(m.h(kod+PE+';',**a),'MP_EMISSIVE_COLOR');m.bit();return m
@adim('Malzemeler')
def _():
    if not HEP: return
    malzeme('M_MH_Deri',ISIK+'float w=saturate((nl+.42)/1.42);float3 k=float3(pow(w,1.),pow(w,1.16),pow(w,1.28));float3 i=.26+hm*float3(.72,.69,.64)+k*float3(1.02,.96,.88);float s=pow(nh,26.)*.10+pow(1.-nv,4.)*.10;return (T0.rgb*i+s*float3(1.,.95,.88))*.60*Guc')
    malzeme('M_MH_Kumas',ISIK+'float w=saturate((nl+.15)/1.15);float3 i=.14+hm*float3(.50,.47,.42)+w*float3(1.0,.93,.82);float s=pow(1.-nv,3.)*.05;return (T0.rgb*i+s*float3(.7,.8,1.))*.52*Guc',two_sided=True)      # kumaşın içi de görünür
    malzeme('M_MH_Goz',ISIK+'n=normalize(Nv);nl=dot(n,l);hm=.5+.5*dot(n,u);float3 i=.20+hm*.45+saturate(nl*.6+.4)*.75;i*=1.-.55*smoothstep(.15,.75,dot(n,u));float s=pow(saturate(dot(n,normalize(l+v))),520.)*2.6+pow(saturate(dot(n,normalize(u*.5+cross(u,v)*.6+v))),900.)*.9;return (T0.rgb*i+s)*.40*Guc')
    malzeme('M_MH_Dis',ISIK+'n=normalize(Nv);float3 i=.10+saturate(dot(n,v))*.75;return T0.rgb*i*.40*Guc')
    malzeme('M_MH_Sac',ISIK+'n=normalize(Nv);float f=M0.b;float3 t=normalize(cross(n,cross(u,n)));float th=dot(t,h);float sp=pow(sqrt(saturate(1.-th*th)),46.);float w=.35+.65*abs(dot(n,l));float3 i=.18+hm*.42+w*.75;return (Renk.rgb*(.65+.7*f)*i+sp*(.05+.10*f)*lerp(Renk.rgb,1.,.35))*.40*Guc',maske=True,two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.33)
    m=Mat('M_MH_Golge','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_MODULATE)      # ayağın yere değdiği yerdeki yumuşak gölge
    m.cik(m.h('float r=length(uv-.5)*2.;float a=saturate(1.-r);a=a*a*(3.-2.*a);return lerp(1.,.34,a*Guc).xxx;',uv=m.n('TextureCoordinate'),Guc=m.sp('Guc',1.)),'MP_EMISSIVE_COLOR');m.bit()
    for a in('Deri','Kumas','Goz','Dis','Sac'): m=eal.load_asset(G+'Materials/M_MH_'+a);MEL.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH);MEL.recompile_material(m);eal.save_loaded_asset(m)
@adim('Yakin yuz malzemeleri')                                                   # fotoğraftan yapılan kişiler (63 Connie): Tools/insan/oyuna.py; köşe rengi R saç gölgesi, saçta G kat, B kök-uç
def _():
    if not YAKIN: return
    L2='float3 n=normalize(N0);float3 v=normalize(V);float3 u=normalize(Yuk);float3 yn=normalize(cross(u,v)+1e-4);float3 l=normalize(u*.52+v*.62-yn*.55);float nl=dot(n,l);float hm=.5+.5*dot(n,u);float nv=saturate(dot(n,v));float3 h=normalize(l+v);float nh=saturate(dot(n,h));'
    def yap(ad,kod,maske=False,**k):
        m=Mat(ad,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,**k);uv=m.n('TextureCoordinate');S=unreal.MaterialSamplerType;vn=m.n('VertexNormalWS');vc=m.n('VertexColor');cv=m.n('CameraVectorWS');yk=m.n('VectorParameter',parameter_name='Yuk',default_value=unreal.LinearColor(0,0,1,0));rk=m.n('VectorParameter',parameter_name='Renk',default_value=unreal.LinearColor(.5,.3,.12,1));a=dict(V=cv,Yuk=yk,Renk=rk,C0=vc,Nv=vn,uv=uv,Guc=m.sp('Guc',1.))
        if maske:
            ms=m.n('TextureSampleParameter2D',parameter_name='Maske',texture=eal.load_asset(G+'Textures/T_A9_63_Hair'),sampler_type=S.SAMPLERTYPE_LINEAR_COLOR);a['M0']=ms;a['N0']=vn;a['Tg']=m.n('VertexTangentWS');MEL.connect_material_property(ms,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
        else:
            a['T0']=m.n('TextureSampleParameter2D',parameter_name='BC',texture=eal.load_asset(G+'Textures/T_A9_63_Yuz_BC'),sampler_type=S.SAMPLERTYPE_COLOR);nm=m.n('TextureSampleParameter2D',parameter_name='N',texture=eal.load_asset(G+'Textures/T_A9_63_Yuz_N'),sampler_type=S.SAMPLERTYPE_NORMAL);tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);MEL.connect_material_expressions(nm,'RGB',tr,'');a['N0']=tr
        m.cik(m.h(kod+PE+';',**a),'MP_EMISSIVE_COLOR');m.bit();m=eal.load_asset(G+'Materials/'+ad);MEL.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH);MEL.recompile_material(m);eal.save_loaded_asset(m)
    yap('M_MH2_Deri',L2+'float g=C0.r;float w=saturate((nl+.30)/1.30)*lerp(.45,1.,g);float3 k=float3(w,pow(w,1.20),pow(w,1.36));float a=lerp(.74,1.,g);float s=(pow(nh,22.)*.035+pow(nh,70.)*.035)*g+pow(1.-nv,5.)*.05;float du=saturate((T0.r-2.6*T0.g)*7.);s+=du*(pow(nh,55.)*.20+.010);float3 A=T0.rgb*lerp(1.,float3(.78,1.05,1.05),du);return (A*((.27+hm*float3(.38,.37,.36))*a+k*.92+saturate(dot(n,yn)*.6+.1)*.12)+s)*.62*Guc')
    yap('M_MH2_Sac',L2+'n=normalize(Nv);float f=M0.b;float3 t=normalize(cross(normalize(Nv),Tg));float gk=C0.r,kt=C0.g,ko=C0.b;float th=dot(t,h);float s1=pow(sqrt(saturate(1.-pow(th-.06+.10*(f-.5),2.))),70.),s2=pow(sqrt(saturate(1.-pow(th+.12+.12*(f-.5),2.))),18.);float sl=sqrt(saturate(1.-pow(dot(t,l),2.)));float w=saturate((dot(n,l)+.45)/1.45);float3 c=Renk.rgb*(.52+.30*saturate(ko*10.)+.42*saturate(ko-.25))*(.62+.60*f);float gl=(.62+.38*kt)*gk;return (c*((.22+.34*(.5+.5*dot(n,u)))*gl+w*sl*1.15*gl)+s1*.13*gl*step(.05,w)+c*s2*1.05*gl*w)*.70*Guc',maske=True,two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.42)
    for f in('Hair',):
        x=eal.load_asset(G+'Textures/T_A9_63_'+f)
        try: x.set_editor_property('do_scale_mips_for_alpha_coverage',True);x.set_editor_property('alpha_coverage_thresholds',unreal.Vector4(0,0,0,.42));x.set_editor_property('never_stream',True);x.set_editor_property('lod_group',unreal.TextureGroup.TEXTUREGROUP_UI);eal.save_loaded_asset(x)
        except Exception as e: R['kapsama']=str(e)[:200]
@adim('Modeller')
def _():
    RENK=json.load(open(KI+'renk.json',encoding='utf-8'));sk=None
    for ad in KISI:
        o=unreal.FbxImportUI();o.import_mesh=True;o.import_as_skeletal=True;o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH;o.import_materials=False;o.import_textures=False;o.import_animations=False;o.create_physics_asset=False;o.skeletal_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        o.skeletal_mesh_import_data.vertex_color_import_option=unreal.VertexColorImportOption.REPLACE;t=unreal.AssetImportTask();t.filename=KI+'Modeller/SK_%s.fbx'%ad;t.destination_path=G+'Meshes';t.destination_name='SK_'+ad;t.automated=True;t.replace_existing=True;t.save=True;t.options=o;AT.import_asset_tasks([t])
        x=eal.load_asset(G+'Meshes/SK_'+ad);M=x.get_editor_property('materials');Y=[]
        for s in M:
            y=str(s.get_editor_property('imported_material_slot_name')).split('.')[0].replace('MH_','');ana={'Deri':'Deri','El':'Deri','Tulum':'Kumas','Yama':'Kumas','GozL':'Goz','GozR':'Goz','Dis':'Dis'}.get(y,'Sac');n='MI_%s_%s'%(ad,y);yol=G+'Materials/'+n
            mi=eal.load_asset(yol) if eal.does_asset_exist(yol) else AT.create_asset(n,G+'Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());MEL.set_material_instance_parent(mi,eal.load_asset(G+'Materials/'+('M_MH2_' if ad in YAKIN and y in('Deri','El','Hair') else 'M_MH_')+ana))
            d={'Deri':('Yuz_BC','Yuz_N'),'El':('El_BC','El_N'),'Tulum':('Tulum_BC','Tulum_N'),'Yama':('Yama',None),'GozL':('GozL',None),'GozR':('GozR',None),'Dis':('Dis_BC',None)}.get(y)
            if d:
                for p_,q in zip(('BC','N'),d):
                    if q: MEL.set_material_instance_texture_parameter_value(mi,p_,eal.load_asset(G+'Textures/T_%s_%s'%(ad,q)))
            else:
                MEL.set_material_instance_texture_parameter_value(mi,'Maske',eal.load_asset(G+'Textures/T_%s_%s'%(ad,y)));MEL.set_material_instance_vector_parameter_value(mi,'Renk',unreal.LinearColor(*([.012,.008,.006] if y=='Kirpik' else RENK.get(ad,[.02,.012,.008])),1))
            MEL.update_material_instance(mi);eal.save_loaded_asset(mi);q=unreal.SkeletalMaterial();s.set_editor_property('material_interface',mi);Y.append(s);R.setdefault('yuva',{}).setdefault(ad,[]).append(y)
        x.set_editor_property('materials',Y);eal.save_loaded_asset(x);b=x.get_bounds();R.setdefault('kutu',{})[ad]=[round(v,1) for v in(b.origin.x,b.origin.y,b.origin.z,b.box_extent.x,b.box_extent.y,b.box_extent.z)]
if ISTE: os.remove(BIR)      # yeniden alınması istenenler alındı
R['bitti']=True;kaydet()
