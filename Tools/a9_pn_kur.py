# Seyir penceresi (sahibin CASCADE-09 resmi). Rapor: Saved/A9_PN_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_PN_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Station/';H_=G+'Pencere/';S=P+'Kaynak_Varliklar/Paket/Pencere/'
@adim('Pencere')
def _():
    R['mesh']=[]
    def al(f,ops=None):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=H_[:-1],automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        if ops: t.set_editor_property('options',ops)
        at.import_asset_tasks([t]);return eal.load_asset(H_+f.split('.')[0])
    T={}
    for n in('T_PN_Cerceve','T_PN_Tam','T_PN_Cam','T_PN_Sac'):
        x=al(n+'.png');x.set_editor_property('srgb',True);AD=unreal.TextureAddress.TA_WRAP if n=='T_PN_Sac' else unreal.TextureAddress.TA_CLAMP;x.set_editor_property('address_x',AD);x.set_editor_property('address_y',AD);eal.save_loaded_asset(x);T[n]=x
    UL=unreal.MaterialShadingModel.MSM_UNLIT;BM=unreal.BlendMode
    # Resim zaten ekrana göre pozlanmış: dokulara oyunun ton eğrisinin ölçülmüş tersi işlendi (seyir denemesi, 25 Aralık), 2.2 = en parlak nokta. Gun 0 = Dünya'nın gölgesi: yalnız kabinin zayıf ışığı.
    RENK='float3 c=pow(max(t.rgb,0.),Us)*Guc;float3 g=dot(c,float3(.3,.55,.15))*float3(.62,.78,1.)*.17;return lerp(g,c,Gun)*ResolvedView.OneOverPreExposure;'
    m=Mat('M_PN_Cerceve','Pencere',shading_model=UL,blend_mode=BM.BLEND_MASKED,two_sided=True);t=m.tp('Doku',T['T_PN_Cerceve'])
    m.cik(m.h('float4 t=Texture2DSample(Doku,DokuSampler,uv);'+RENK,Doku=t,uv=m.n('TextureCoordinate'),Us=m.sp('Us',1.),Guc=m.sp('Guc',2.2),Gun=m.sp('Gun',1.)),'MP_EMISSIVE_COLOR')
    m.cik(m.h('return Texture2DSample(Doku,DokuSampler,uv).a;',M1,Doku=t,uv=m.n('TextureCoordinate')),'MP_OPACITY_MASK');m.bit()
    for ad_,do_ in(('M_PN_Tutamak','T_PN_Tam'),('M_PN_Sac','T_PN_Sac')):
     m=Mat(ad_,'Pencere',shading_model=UL,two_sided=True);t=m.tp('Doku',T[do_])
     m.cik(m.h('float4 t=Texture2DSample(Doku,DokuSampler,uv);'+RENK,Doku=t,uv=m.n('TextureCoordinate'),Us=m.sp('Us',1.),Guc=m.sp('Guc',2.2),Gun=m.sp('Gun',1.)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_PN_Cam','Pencere',shading_model=UL,blend_mode=BM.BLEND_ADDITIVE,two_sided=True);t=m.tp('Doku',T['T_PN_Cam'])
    m.cik(m.h('float4 t=Texture2DSample(Doku,DokuSampler,uv);'+RENK,Doku=t,uv=m.n('TextureCoordinate'),Us=m.sp('Us',1.),Guc=m.sp('Guc',2.2),Gun=m.sp('Gun',1.)),'MP_EMISSIVE_COLOR');m.bit()
    o=unreal.FbxImportUI();o.set_editor_property('import_materials',False);o.set_editor_property('import_textures',False);o.set_editor_property('import_as_skeletal',False);o.static_mesh_import_data.set_editor_property('combine_meshes',True);o.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    for n in('Cerceve','Tutamak','Cam','Sac'):
        x=al('SM_PN_%s.fbx'%n,o);x.set_material(0,eal.load_asset(H_+'M_PN_'+n));ns=x.get_editor_property('nanite_settings');ns.enabled=False;x.set_editor_property('nanite_settings',ns);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
