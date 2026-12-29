# EDDIE (Unreal): MetaHuman'dan yapılan kişi, gerçek ışıkla aydınlanan malzemelerle.   Rapor: Saved/A9_ED_Kur.json
#   py Tools/a9_kos.py a9_ed_kur.py      Kaynak: Kaynak_Varliklar/Ekip/Beden/{Modeller,Dokular} (yalnız dizüstünde; gönderilmez)
# Ay üssünün mürettebat malzemelerine (M_MH_*) dokunmaz; yenileri /Game/Florida/Insan altındadır. Yalnız model, kodun aradığı yerde durur: /Game/Aether9/Crew/Meshes/SK_A9_64
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_ED_Kur'))
import json,os
KB=P+'Kaynak_Varliklar/Ekip/Beden/';FI='Insan';S=unreal.MaterialSamplerType;SM=unreal.MaterialShadingModel
KISI=('A9_64',)
SAC={'A9_64':(.098,.056,.031)}      # sahibin resmi: orta kahve
TC=unreal.TextureCompressionSettings
@adim('Dokular')
def _():
    for ad in KISI:
        for f in sorted(x for x in os.listdir(KB+'Dokular') if x.startswith('T_%s_'%ad) and x.endswith('.png')):
            n=f[:-4];t=iceri(KB+'Dokular/'+f,FI,n);nr=n.endswith('_N');lin=n.endswith(('SRMF','_Hair','_Kirpik'))
            for k,v in dict(srgb=not(nr or lin),compression_settings=TC.TC_NORMALMAP if nr else TC.TC_BC7 if lin else TC.TC_DEFAULT).items(): t.set_editor_property(k,v)
            if n.endswith(('_Hair','_Kirpik')):
                t.set_editor_property('do_scale_mips_for_alpha_coverage',True);t.set_editor_property('alpha_coverage_thresholds',unreal.Vector4(0,0,0,.4))
            eal.save_loaded_asset(t,False)
def dk(ad,e): return unreal.load_asset(G+FI+'/T_%s_%s'%(ad,e))
def tex(m,k,ad,e,tip): return m.n('TextureSampleParameter2D',parameter_name=k,texture=dk(ad,e),sampler_type=tip)
def ortak(ad_,**k):
    m=MatF(ad_,FI,used_with_skeletal_mesh=True,**k);return m,m.n('WorldPosition'),m.n('CameraPositionWS'),m.n('CameraVectorWS')
def son(m):
    m.bit();eal.save_loaded_asset(m.m,False);return m.m
MA={}
@adim('Malzemeler')
def _():
    ad=KISI[0];F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
    # DERİ: ön hesaplı saçılma (gölge sınırı kızarır), gözenek pürüzü SRMF dokusundan, dudak ve alın biraz daha parlak
    m,wp,cam,cv=ortak('M_ED_Deri',shading_model=SM.MSM_PREINTEGRATED_SKIN);bc=tex(m,'BC',ad,'Yuz_BC',S.SAMPLERTYPE_COLOR);nm=tex(m,'N',ad,'Yuz_N',S.SAMPLERTYPE_NORMAL);sr=tex(m,'SR',ad,'Yuz_SRMF',S.SAMPLERTYPE_LINEAR_COLOR);nw=m.n('PixelNormalWS')
    m.cik(nm,'MP_NORMAL','RGB');c=m.h('float3 a=T0.rgb;return max(lerp(dot(a,float3(.30,.59,.11)).xxx,a,.80)*float3(.95,1.01,1.06),0.);',T0=(bc,'RGB'))
    m.cik(m.h('return clamp(s.g*1.04+.02,.28,.78);',F1,s=(sr,'RGB')),'MP_ROUGHNESS');m.cik(m.h('return clamp(s.r,.2,.5);',F1,s=(sr,'RGB')),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    m.cik(m.h('return c*float3(.80,.34,.24);',c=c),'MP_SUBSURFACE_COLOR');m.cik(m.n('Constant',r=.50),'MP_OPACITY')
    isikla(m,c,wp,cam,nw,yan='float fr=pow(1.-saturate(dot(normalize(nw),normalize(cv))),4.);yan_=am*(.045*fr+c*float3(.10,.025,.012));',cv=cv);MA['Deri']=son(m)
    # KUMAŞ: mat pamuklu, kenarda hafif tüy
    m,wp,cam,cv=ortak('M_ED_Kumas',two_sided=True);bc=tex(m,'BC',ad,'Tulum_BC',S.SAMPLERTYPE_COLOR);nm=tex(m,'N',ad,'Tulum_N',S.SAMPLERTYPE_NORMAL);nw=m.n('PixelNormalWS');uv=m.n('TextureCoordinate')
    m.cik(m.h('float3 n=nm;float2 q=uv*620.;float2 d=float2(cos(q.x*6.2832)*step(.5,frac((floor(q.x)+floor(q.y))*.5)),cos(q.y*6.2832)*step(frac((floor(q.x)+floor(q.y))*.5),.49));float k=saturate(1.-max(length(ddx(q)),length(ddy(q)))*1.6);n.xy+=d*.16*k;return normalize(n);',nm=(nm,'RGB'),uv=uv),'MP_NORMAL')
    c=m.h('return T0.rgb;',T0=(bc,'RGB'));m.cik(m.h('return .94-.38*saturate((.16-dot(c,float3(.33,.34,.33)))*7.);',F1,c=c),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.22),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    isikla(m,c,wp,cam,nw,yan='float fr=pow(1.-saturate(abs(dot(normalize(nw),normalize(cv)))),3.);yan_=am*c*fr*.55;',cv=cv);MA['Kumas']=son(m)
    # GÖZ: ıslak; üst kapağın gölgesi üstte, gök yansıması gerçek göğün küçük haritasından
    m,wp,cam,cv=ortak('M_ED_Goz');bc=tex(m,'BC',ad,'GozL',S.SAMPLERTYPE_COLOR);nw=m.n('VertexNormalWS');c=m.h('return T0.rgb*(1.-.62*smoothstep(.12,.72,normalize(nw).z))*.86;',T0=(bc,'RGB'),nw=nw)
    m.cik(m.n('Constant',r=.07),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.42),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    isikla(m,c,wp,cam,nw,yan='float3 V=normalize(cv),N=normalize(nw),r=reflect(-V,N);float fr=.03+.6*pow(1.-saturate(dot(N,V)),5.);yan_=lt.SampleLevel(sm,H.uv(normalize(float3(r.x,r.y,max(r.z,.03)))),0.)*fr*smoothstep(-.1,.35,r.z)*(1.-.7*smoothstep(.45,.8,N.z));',cv=cv);MA['Goz']=son(m)
    m,wp,cam,cv=ortak('M_ED_Dis');bc=tex(m,'BC',ad,'Dis_BC',S.SAMPLERTYPE_COLOR);nw=m.n('VertexNormalWS');c=m.h('return T0.rgb*.42;',T0=(bc,'RGB'));m.cik(m.n('Constant',r=.3),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_METALLIC');isikla(m,c,wp,cam,nw);MA['Dis']=son(m)
    # SAÇ: gerçek saç ışığı (iki parıltı); yön, kartın boyudur. Küçük dokuda tel incelir: doluluk dokunun küçülmesine göre tamamlanır (ed5, 05:49: oyunda alnı açık görünüyordu; ed6, 06:41: yakında tel yerine boyalı parça gibiydi, yakında geçiş yumuşadı)
    m,wp,cam,cv=ortak('M_ED_Sac',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.36);ms=tex(m,'Maske',ad,'Hair',S.SAMPLERTYPE_LINEAR_COLOR);rk=m.n('VectorParameter',parameter_name='Renk',default_value=unreal.LinearColor(.05,.03,.017,1));nw=m.n('VertexNormalWS')
    m.cik(m.h('float2 p=Parameters.SvPosition.xy+float(View.StateFrameIndexMod8)*float2(32.665,11.815);float n=frac(52.9829189*frac(dot(p,float2(.06711056,.00583715))));float2 q=uv*2048.;float mp=max(0.,.5*log2(max(dot(ddx(q),ddx(q)),dot(ddy(q),ddy(q)))));return saturate((a*(1.+.26*max(0.,mp-1.))-.10)/.62)-n+.36;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,a=(ms,'A'),uv=m.n('TextureCoordinate')),'MP_OPACITY_MASK');m.cik(m.h('return normalize(float3((M0.b-.5)*1.5,0.,1.));',M0=(ms,'RGB')),'MP_NORMAL');      # saç ışığı modeli kenarı yumuşatılmamış basıyordu (ed8, 14:44): olağan ışık + kendi parıltısı
    c=m.h('float t=M0.b;float2 q=uv*float2(420.,2.5);float n=frac(sin(dot(floor(q),float2(12.99,78.23)))*43758.5);return R0.rgb*(.16+1.55*t*t+.45*t)*(.72+.56*n)*lerp(float3(1,1,1),float3(1.18,1.02,.86),smoothstep(.55,.95,t));',R0=rk,M0=(ms,'RGB'),uv=m.n('TextureCoordinate'))      # kök ve alt tel koyu, üstteki tel açık ve sıcak
    m.cik(m.n('Constant',r=.52),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.42),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    isikla(m,c,wp,cam,nw,yan='yan_=am*c*.18;');MA['Sac']=son(m)
def ornek(ad,y,ana):
    n='MI_ED_%s_%s'%(ad,y);yol=G+FI+'/'+n;mi=eal.load_asset(yol) if eal.does_asset_exist(yol) else at.create_asset(n,G+FI,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());mel.set_material_instance_parent(mi,MA[ana])
    d={'Deri':dict(BC='Yuz_BC',N='Yuz_N',SR='Yuz_SRMF'),'El':dict(BC='El_BC',N='El_N',SR='El_SRMF'),'Tulum':dict(BC='Tulum_BC',N='Tulum_N'),'Yama':dict(BC='Yama'),'GozL':dict(BC='GozL'),'GozR':dict(BC='GozR'),'Dis':dict(BC='Dis_BC')}.get(y)
    if d:
        for p_,e in d.items():
            t=dk(ad,e)
            if t: mel.set_material_instance_texture_parameter_value(mi,p_,t)
            else: R['hata'].append('doku yok %s %s'%(ad,e))
        if y=='Yama': mel.set_material_instance_texture_parameter_value(mi,'N',unreal.load_asset('/Engine/EngineMaterials/DefaultNormal'))
    else:
        t=dk(ad,y) or dk(ad,'Hair')
        if y!='Kirpik' and not dk(ad,y): R['hata'].append('maske yok %s %s'%(ad,y))
        mel.set_material_instance_texture_parameter_value(mi,'Maske',t);mel.set_material_instance_vector_parameter_value(mi,'Renk',unreal.LinearColor(*((.010,.007,.005) if y=='Kirpik' else [v*.8 for v in SAC[ad]] if y=='Eyebrows' else SAC[ad]),1))
    mel.update_material_instance(mi);eal.save_loaded_asset(mi,False);return mi
@adim('Model')
def _():
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0');Y='/Game/Aether9/Crew/Meshes'
    for ad in KISI:
        o=unreal.FbxImportUI();o.import_mesh=True;o.import_as_skeletal=True;o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH;o.import_materials=False;o.import_textures=False;o.import_animations=False;o.create_physics_asset=False;o.skeletal_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        o.skeletal_mesh_import_data.vertex_color_import_option=unreal.VertexColorImportOption.REPLACE;t=unreal.AssetImportTask();t.filename=KB+'Modeller/SK_%s.fbx'%ad;t.destination_path=Y;t.destination_name='SK_'+ad;t.automated=True;t.replace_existing=True;t.save=True;t.options=o;at.import_asset_tasks([t])
        x=eal.load_asset(Y+'/SK_'+ad);L=[]
        for s in x.get_editor_property('materials'):
            y=str(s.get_editor_property('imported_material_slot_name')).split('.')[0].replace('MH_','');ana={'Deri':'Deri','El':'Deri','Tulum':'Kumas','Yama':'Kumas','GozL':'Goz','GozR':'Goz','Dis':'Dis'}.get(y,'Sac');s.set_editor_property('material_interface',ornek(ad,y,ana));L.append(s);R.setdefault('yuva',{}).setdefault(ad,[]).append(y)
        x.set_editor_property('materials',L);eal.save_loaded_asset(x,False);b=x.get_bounds();R.setdefault('kutu',{})[ad]=[round(v,1) for v in(b.origin.x,b.origin.y,b.origin.z,b.box_extent.x,b.box_extent.y,b.box_extent.z)]
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
