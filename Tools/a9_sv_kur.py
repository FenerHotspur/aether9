# Komuta gemisinin yeni servis modülü. Eski SM_ER_ServisModulu yerinde durur (kod bulamazsa ona döner). Rapor: Saved/A9_SV_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_SV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Vehicles/';K=P+'Kaynak_Varliklar/Servis/'
@adim('Servis modulu')
def _():
    T=unreal.TextureCompressionSettings;t={}
    for ad,c,sr in(('T_SV_Renk',T.TC_BC7,True),('T_SV_Normal',T.TC_NORMALMAP,False),('T_SV_Maske',T.TC_MASKS,False)):
        x=iceri(K+ad+'.png','Textures',ad)
        for k,v in dict(compression_settings=c,srgb=sr,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD,max_texture_size=4096,never_stream=False).items(): x.set_editor_property(k,v)
        if ad.endswith('Normal'): x.set_editor_property('flip_green_channel',False)
        eal.save_loaded_asset(x);t[ad]=x;R.setdefault('doku',[]).append([ad,x.blueprint_get_size_x()])
    m=Mat('M_SV_Servis','Materials');S=unreal.MaterialSamplerType
    c=m.n('TextureSample',texture=t['T_SV_Renk']);n=m.n('TextureSample',texture=t['T_SV_Normal'],sampler_type=S.SAMPLERTYPE_NORMAL);k=m.n('TextureSample',texture=t['T_SV_Maske'],sampler_type=S.SAMPLERTYPE_MASKS)
    m.cik(c,'MP_BASE_COLOR','RGB');m.cik(n,'MP_NORMAL','RGB');m.cik(k,'MP_AMBIENT_OCCLUSION','R');m.cik(k,'MP_ROUGHNESS','G');m.cik(k,'MP_METALLIC','B');m.bit()
    x=iceri(K+'SM_SV_Servis.fbx','Meshes','SM_SV_Servis');ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);x.set_material(0,eal.load_asset(G+'Materials/M_SV_Servis'))
    b=x.get_bounding_box();R.setdefault('mesh',[]).append([x.get_num_triangles(0),[round(v) for v in(b.min.x,b.min.z,b.max.x,b.max.z)]]);eal.save_loaded_asset(x)
    if abs(b.min.z+728)>12 or abs(b.max.z+4)>8: R['hata'].append('olcu yanlis: %s %s'%(b.min.z,b.max.z))
R['bitti']=True;kaydet()
