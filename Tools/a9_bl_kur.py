# BALIK TUTMA (Tools/a9_bl_takim.py, a9_bl_ses.py): malzemeler, modeller, sesler.  Rapor: Saved/A9_BL_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
_TN=_t;exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_BL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
UL=unreal.MaterialShadingModel.MSM_UNLIT;KD=P+'Kaynak_Varliklar/Paket/Balik/';_l=next(s for s in _TN.split('\n') if s.startswith("    CEV='"));exec(_l.strip())
@adim('Balik malzemeleri')
def _():
    T={}
    for n,b in(('Takim',4096),('Balik',2048),('Polis',1024)):
        t=iceri(KD+'T_BL_%s.png'%n,'Textures','T_BL_'+n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=b).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);T[n]=t
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    def yerel(m,o): tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);unreal.MaterialEditingLibrary.connect_material_expressions(o,'',tr,'');m.cik(tr,'MP_WORLD_POSITION_OFFSET')
    for ad in('Takim','Olta','Kucuk','Polis','Balik'):
        ek=dict(blend_mode=unreal.BlendMode.BLEND_MASKED) if ad=='Balik' else {}
        m=Mat('M_BL_'+ad,'Materials',two_sided=True,**ek);s=m.n('TextureSample',texture=T[ad if ad in T else 'Takim']);nw=m.n('PixelNormalWS')
        m.cik(m.h('return s.rgb*.95;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
        r=m.h('return .20;' if ad=='Balik' else 'return lerp(.08,.95,s.a);',M1,s=(s,'RGBA'));m.cik(r,'MP_ROUGHNESS')
        if ad in('Takim','Polis'):      # köşe rengi pişmiş ışıktır: R gök payı, G yerden seken güneş, B yakın köşe
            ORT='float3 is2=vc.rgb*vc.rgb;float3 am=(lerp(float3(.29,.40,.60),float3(.026,.036,.068),Safak.x)*(.10+.87*is2.r)+float3(.40,.345,.215)*is2.g*(1.-Safak.x))*lerp(.42,1.,is2.b);';g=dict(vc=m.n('VertexColor'));YA='cv*=lerp(.25,1.,is2.r);'
        else: ORT='float3 am=lerp(float3(.30,.40,.56),float3(.026,.036,.068),Safak.x)*(.42+.30*nw.z)*1.22+float3(.20,.18,.12)*(1.-nw.z)*.5*(1.-Safak.x);';g={};YA=''
        PAR='.05+.95*fz' if ad=='Balik' else 'lerp(.05+.95*fz,.008+.08*fz,s.a)'
        m.cik(m.h(ORT+CEV+YA+'return (s.rgb*am+cv*%s)*Nit.x;'%PAR,s=(s,'RGBA'),nw=nw,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak'),**g),'MP_EMISSIVE_COLOR')
        if ad=='Balik': m.cik(m.h('return s.a;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK');yerel(m,m.h('float k=saturate(.62-lp.x/max(Yari*2.,1.));return float3(0.,Vurus*k*k*sin(t*17.+lp.x*.09),0.);',lp=m.n('LocalPosition'),t=m.n('Time'),Vurus=par(m,'Vurus',0),Yari=par(m,'Yari',1,23.)))
        if ad=='Olta': yerel(m,m.h('float k=pow(saturate((lp.x-24.)/180.5),2.2);return float3(-.22*length(float2(BY,BZ))*k,BY*k,BZ*k);',lp=m.n('LocalPosition'),BY=par(m,'EgilY',0),BZ=par(m,'EgilZ',1)))
        m.bit()
    m=Mat('M_BL_Misina','Materials',shading_model=UL,used_with_instanced_static_meshes=True);m.cik(m.h('return lerp(float3(.74,.80,.86),float3(.10,.12,.17),Safak.x)*Nit.x;',mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Balik modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for f in sorted(os.listdir(KD)):
        if f[-4:]!='.fbx': continue
        n=f[:-4];x=iceri(KD+f,'Meshes',n)
        if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): R['mesh'].append([n,'ayni']);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/M_BL_'+('Balik' if 'Balik' in n else 'Takim' if n in('SM_BL_Takim','SM_BL_Tekne') else 'Olta' if n=='SM_BL_Olta' else 'Polis' if n=='SM_BL_Polis' else 'Kucuk'))
        for i in range(len(x.static_materials)): x.set_material(i,ma)
        if not ma: R['hata'].append('malzeme yok '+n)
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),sms.has_vertex_colors(x),str(b.min),str(b.max)])
@adim('Balik sesleri')
def _():
    at=unreal.AssetToolsHelpers.get_asset_tools()
    for f in('Makara','Fren','Savur','Plop','Kopma','Tik'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/SW_BL_%s.wav'%f,destination_path='/Game/Aether9/Expedition/Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);eal.does_asset_exist('/Game/Aether9/Expedition/Audio/SW_BL_'+f) or R['hata'].append('ses '+f)
R['bitti']=True;kaydet()
