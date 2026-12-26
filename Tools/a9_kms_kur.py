# Gerçek kumaş dokusu (Paketler_2512/kumas): çalışanların kıyafetine yakından görülen iplik. Resmin rengi değil yalnız iplik kabartısı alınır; kıyafetin rengi değişmez.
# T_KM_Kumas kanalları: R fitilli pamuk, G düz pamuk, B yün, A kot. Rapor: Saved/A9_KMS_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_mh=open(_p+'Tools/a9_mh_kur.py',encoding='utf-8').read()          # _e adı kullanılmaz: çalıştırılan bölüm onu değiştiriyor
exec(_mh.split("@adim('Dokular')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_KMS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
KISI=sorted(f[3:-4] for f in os.listdir(KI+'Modeller') if f.endswith('.fbx'));HEP=True;YUN={'33','35','36','41'};KOT={'37'};DUZ={'32','40','42'}
exec('ISIK='+_mh.split('\nISIK=',1)[1].split('\n',1)[0])
@adim('Rengi esitlenen kiyafet')       # Tools/a9_kadro_renk.py
def _():
    for n in('T_A9_41_Tulum_BC','T_A9_41_Yama'): x=iceri(KI+'Dokular/'+n+'.png','Textures',n);x.set_editor_property('srgb',True);x.set_editor_property('compression_settings',T.TC_DEFAULT);eal.save_loaded_asset(x)
@adim('Calisanlarin yuzu')              # Tools/a9_kadro_yuz.py: keskin yüz dokuları
def _():
    for i in range(31,43): n='T_A9_%d_Yuz_BC'%i;x=iceri(KI+'Dokular/'+n+'.png','Textures',n);x.set_editor_property('srgb',True);x.set_editor_property('compression_settings',T.TC_BC7);x.set_editor_property('max_texture_size',1024);eal.save_loaded_asset(x)
@adim('Kumas')
def _():
    t=iceri(P+'Kaynak_Varliklar/Ekip/T_KM_Kumas.png','Textures','T_KM_Kumas')
    for k,v in dict(srgb=False,compression_settings=T.TC_BC7,compression_no_alpha=False,max_texture_size=1024).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);S=unreal.MaterialSamplerType
    MI=[a.split('.')[0] for a in eal.list_assets(G+'Materials',False) if '/MI_' in a and a.split('.')[0].endswith(('_Tulum','_Yama'))]
    m=Mat('M_MH_Kumas','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);uv=m.n('TextureCoordinate')
    bc=m.n('TextureSampleParameter2D',parameter_name='BC',texture=eal.load_asset(G+'Textures/T_%s_Yuz_BC'%KISI[0]),sampler_type=S.SAMPLERTYPE_COLOR)
    nm=m.n('TextureSampleParameter2D',parameter_name='N',texture=eal.load_asset(G+'Textures/T_%s_Yuz_N'%KISI[0]),sampler_type=S.SAMPLERTYPE_NORMAL);tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);MEL.connect_material_expressions(nm,'RGB',tr,'')
    def ara(ad): a=m.n(ad);b=m.n('VertexInterpolator');MEL.connect_material_expressions(a,'',b,'');return b
    kod=ISIK+'''float uz=length(cam-wp);float yk=1.-smoothstep(90.,420.,uz);float3 w0=pow(abs(pn),4.);w0/=w0.x+w0.y+w0.z+1e-4;float3 k=pp/9.;
float4 d4=Km.SampleBias(KmSampler,k.yz,-.4)*w0.x+Km.SampleBias(KmSampler,k.xz,-.4)*w0.y+Km.SampleBias(KmSampler,k.xy,-.4)*w0.z;float dk=dot(d4,Tur)*2.;float ip=lerp(1.,pow(saturate(dk*.5)*2.,1.5),yk);
float w=saturate((nl+.15)/1.15);float3 i=.14+hm*float3(.50,.47,.42)+w*float3(1.0,.93,.82);float s=pow(1.-nv,3.)*.05*lerp(1.,dk,yk);return (T0.rgb*i*ip+s*float3(.7,.8,1.))*.52*Guc'''
    a=dict(T0=bc,N0=tr,V=m.n('CameraVectorWS'),Yuk=m.n('VectorParameter',parameter_name='Yuk',default_value=unreal.LinearColor(0,0,1,0)),Guc=m.sp('Guc',1.),cam=m.n('CameraPositionWS'),wp=m.n('WorldPosition'),pp=ara('PreSkinnedPosition'),pn=ara('PreSkinnedNormal'),Km=m.n('TextureObject',texture=t,sampler_type=S.SAMPLERTYPE_LINEAR_COLOR))
    a['Tur']=(m.n('VectorParameter',parameter_name='Tur',default_value=unreal.LinearColor(1,0,0,0)),'RGBA')
    m.cik(m.h(kod+PE+';',**a),'MP_EMISSIVE_COLOR');m.bit();m=eal.load_asset(G+'Materials/M_MH_Kumas');MEL.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH);MEL.recompile_material(m);eal.save_loaded_asset(m)
    for y in MI:
        n=y.split('MI_A9_')[1][:2];x=eal.load_asset(y);MEL.set_material_instance_parent(x,m)
        MEL.set_material_instance_vector_parameter_value(x,'Tur',unreal.LinearColor(0,0,1,0) if n in YUN else unreal.LinearColor(0,0,0,1) if n in KOT else unreal.LinearColor(0,1,0,0) if n in DUZ else unreal.LinearColor(1,0,0,0));MEL.update_material_instance(x);eal.save_loaded_asset(x)
    R['ornek']=len(MI)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
