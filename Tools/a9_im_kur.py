# Immersion varlik hatti: oval kask, kubbe vizor (sahne yansimali), dis kask, kokpit etiketleri, kabin tozu. Tekrar calistirilabilir.
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_im_kur.py      Rapor: Saved/A9_IM_Kur.json      Eski varliklara dokunmaz.
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_IM_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Immersion/';VE='/Game/Aether9/VisualEvolution/';K=P+'Kaynak_Varliklar/Immersion/'
@adim('Etiket dokusu')
def _():
    TC=unreal.TextureCompressionSettings;x=iceri(K+'Dokular/T_IM_Etiket.png','Textures','T_IM_Etiket')
    s={'srgb':False,'compression_settings':TC.TC_GRAYSCALE,'max_texture_size':2048,'lod_bias':0}
    for k,v in s.items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x);R['doku'].append({'ad':'T_IM_Etiket','boyut':[x.blueprint_get_size_x(),x.blueprint_get_size_y()]})
# Iki genis aci cekimden yone gore ornek: on ve arka kare, kenarda yumusak gecis. Deger gercek sahne parlakligidir.
ORNEK=r'''
struct FA9 { static float3 Al(Texture2D T,SamplerState S,float3 d,float3 F,float3 Rg,float3 U,float tn,float lod,inout float w)
{ float x=dot(d,F);if(x<.05)return 0.;float2 q=float2(dot(d,Rg),-dot(d,U))/(x*tn);float m=max(abs(q.x),abs(q.y));float k=saturate((1.-m)*5.);w+=k;return min(T.SampleLevel(S,.5+.5*q,lod).rgb,60000.)*k; } };
#define CEVRE(d,lod,o) {float _w=1e-4;float3 _a=FA9::Al(CekimOn,CekimOnSampler,d,OnF.xyz,OnR.xyz,OnU.xyz,CekimTan,lod,_w);_a+=FA9::Al(CekimArka,CekimArkaSampler,d,ArkaF.xyz,ArkaR.xyz,ArkaU.xyz,CekimTan,lod,_w);o=_a/max(_w,.35);}
'''
def cevre(m):
    kara=eal.load_asset('/Engine/EngineResources/Black') or eal.load_asset('/Engine/EngineResources/DefaultTexture')
    S=unreal.MaterialSamplerType
    d={k:m.n('TextureObjectParameter',parameter_name=k,texture=kara,sampler_type=S.SAMPLERTYPE_LINEAR_COLOR if not kara.get_editor_property('srgb') else S.SAMPLERTYPE_COLOR) for k in('CekimOn','CekimArka')}
    for k,v in(('OnF',(1,0,0)),('OnR',(0,1,0)),('OnU',(0,0,1)),('ArkaF',(-1,0,0)),('ArkaR',(0,-1,0)),('ArkaU',(0,0,1))): d[k]=m.vp(k,v)
    d['CekimTan']=m.sp('CekimTan',2.605);return d
@adim('Kubbe vizor')
def _():
    m=Mat('M_IM_Vizor','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,two_sided=True)
    uv=m.n('TextureCoordinate');C=m.tp('Maske',eal.load_asset(VE+'Textures/T_VE_VizorMaske'),msk=True)
    c=m.h(ORNEK+r'''
float2 p=uv*2.-1.;float kn=length(p);float edge=smoothstep(.50,1.,kn);
float3 V=normalize(wp-cam);float3 N=normalize(nw);if(dot(N,V)<0.)N=-N;
float nv=saturate(dot(N,V));float F=.04+.96*pow(1.-nv,5.);
float3 mk=Maske.SampleLevel(MaskeSampler,uv,0.).rgb;
// 1) Ic yuzeyden yansima: pilotun arkasi ve yanlari, kubbe egrisine gore bukulmus
float3 Rf=reflect(V,-N);float3 e1;CEVRE(Rf,1.2+mk.b*1.5,e1)
// 2) Ic kubbe ile dis vizor arasindaki cift yansima: onundeki parlak seylerin kenara kayan soluk hayaleti (gostergeler, pencere, Dunya, Ay)
float3 yan=N-V*dot(N,V);float3 Gd=normalize(V-yan*2.6-normalize(yan+1e-5)*.10*edge);float3 e2;CEVRE(Gd,1.0,e2)
float3 col=(e1*F*(3.+8.*edge)+e2*(.018+.14*edge*edge))*Yansima;
// kaplama: kenara dogru hafif soguk-altin renk
col*=lerp(float3(1.,.96,.90),float3(1.,.86,.62),edge*.7);
float pe=ResolvedView.OneOverPreExposure;
// yansima gostergeleri ortmez: parlak yansima yumusakca sinirlanir
col/=1.+dot(col,float3(.3,.59,.11))/(.11*pe);
// 3) Gunes: gercek yonunde, yalniz pencereden geliyorsa
float3 S=normalize(GunesYon.xyz);
float g1=pow(saturate(dot(Rf,S)),1400.)*9.+pow(saturate(dot(Rf,S)),90.)*.22;
float g2=pow(saturate(dot(Gd,S)),2600.)*5.+pow(saturate(dot(Gd,S)),140.)*.12;
float onu=saturate(dot(V,S));float perde=pow(onu,6.)*.05+pow(onu,40.)*.10;
float3 gs=float3(1.,.95,.86)*GunesVar;
col+=gs*(g1+g2)*Yansima*pe;
// 4) Cizik ve toz yalniz isik gelince: gunese yakin yonde one sacilim
col+=(gs*(perde*(.25+mk.g*.6)+mk.r*(.05+.55*pow(onu,3.)))+Parilti.rgb*1.4*(mk.r*(.10+.25*edge)+mk.g*.010))*Etki*pe;
col+=Etki*mk.r*.0035*pe;
col+=Parilti.rgb*(.010+.075*edge*edge)*pe;
float dip=saturate((.65-uv.y)*1.5);dip=lerp(dip,1.,edge*.5);
float f=saturate(Bugu*dip*(.45+.75*mk.b));
col+=f*(float3(.045,.050,.055)+Parilti.rgb*.10)*pe;
return float4(col,saturate(f*.42+F*.5+edge*edge*.05));
''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,uv=uv,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),nw=m.n('VertexNormalWS'),Maske=C,Yansima=m.sp('Yansima',1.),Etki=m.sp('Etki',.75),Bugu=m.sp('Bugu',0),GunesVar=m.sp('GunesVar',0),GunesYon=m.vp('GunesYon',(0,0,1)),Parilti=m.vp('Parilti',(0,0,0)),**cevre(m))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR')
    a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
@adim('Altin vizor')
def _():
    m=Mat('M_IM_AltinVizor','Materials',two_sided=True);uv=m.n('TextureCoordinate');C=m.tp('Maske',eal.load_asset(VE+'Textures/T_VE_VizorMaske'),msk=True)
    m.cik(m.h('return float3(1.,.70,.27)*.9;',x=m.n('Constant',r=0.)),'MP_BASE_COLOR');m.cik(m.n('Constant',r=1.),'MP_METALLIC')
    m.cik(m.h('return .055+.16*Maske.SampleLevel(MaskeSampler,uv*2.,0.).b+.25*Maske.SampleLevel(MaskeSampler,uv*3.,0.).r;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,uv=uv,Maske=C),'MP_ROUGHNESS')
    m.cik(m.h(ORNEK+r'''
float3 V=normalize(wp-cam);float3 N=normalize(nw);if(dot(N,V)>0.)N=-N;float3 Rf=reflect(V,N);float3 e;CEVRE(Rf,.6,e)
float F=.72+.28*pow(1.-saturate(dot(-V,N)),5.);return e*float3(1.,.70,.27)*F*Hazir;
''',wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),nw=m.n('VertexNormalWS'),Hazir=m.sp('Hazir',0),**cevre(m)),'MP_EMISSIVE_COLOR');m.bit()
def duz(ad,renk,metal,puruz,isik=.010,asinma=0.,iki=False):
    m=Mat(ad,'Materials',two_sided=iki);uv=m.n('TextureCoordinate');C=m.tp('Maske',eal.load_asset(VE+'Textures/T_VE_VizorMaske'),msk=True);rk='float3(%f,%f,%f)'%renk
    m.cik(m.h('float3 k=Maske.SampleLevel(MaskeSampler,uv,0.).rgb;return %s*(1.-%f*(k.b*.35+k.r*.5));'%(rk,asinma),uv=uv,Maske=C),'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC')
    m.cik(m.h('float3 k=Maske.SampleLevel(MaskeSampler,uv,0.).rgb;return saturate(%f+%f*(k.b*.30+k.r*.35));'%(puruz,asinma),unreal.CustomMaterialOutputType.CMOT_FLOAT1,uv=uv,Maske=C),'MP_ROUGHNESS')
    m.cik(m.h('return %s*%f*ResolvedView.OneOverPreExposure;'%(rk,isik),x=m.n('Constant',r=0.)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Kask, raf ve kablo malzemeleri')
def _():
    duz('M_IM_KaskBeyaz',(.74,.74,.71),0.,.34,.004,.45);duz('M_IM_IcKabuk',(.20,.20,.19),0.,.72,.012,.2,True);duz('M_IM_CamKenar',(.09,.11,.12),0.,.10,.05,.0,True)
    duz('M_IM_Eloksal',(.30,.025,.02),.85,.36,.003,.3);duz('M_IM_RafAlu',(.36,.37,.37),.25,.46,.004,.5);duz('M_IM_KabloBeyaz',(.56,.55,.50),0.,.55,.004,.3)
@adim('Etiket ve kazima')
def _():
    m=Mat('M_IM_Etiket','Materials');uv=m.n('TextureCoordinate');T=m.n('TextureObjectParameter',parameter_name='Etiket',texture=eal.load_asset(G+'Textures/T_IM_Etiket'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    k='float t=smoothstep(.10,.80,Texture2DSample(Etiket,EtiketSampler,uv).r);'
    m.cik(m.h(k+'return lerp(float3(.016,.016,.018),float3(.72,.70,.62),t);',uv=uv,Etiket=T),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.48),'MP_ROUGHNESS')
    # donemin arkadan aydinlatmali panel yazilari: karanlikta zar zor okunur
    m.cik(m.h(k+'return t*float3(.95,1.,.80)*Aydinlatma*ResolvedView.OneOverPreExposure;',uv=uv,Etiket=T,Aydinlatma=m.sp('Aydinlatma',.035)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_IM_Kazima','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
    m.cik(m.h('return float3(.95,.93,.80)*.16*ResolvedView.OneOverPreExposure;',x=m.n('Constant',r=0.)),'MP_EMISSIVE_COLOR');m.cik(m.n('Constant',r=.55),'MP_OPACITY');m.bit()
@adim('Pencere camlari')
def _():
    # Guneste gri perde gibi gorunuyordu: ic ve dis camlar koyu tonlu, dusuk tozlu kokpit cami malzemesine baglanir. Eski degerler Tools/a9_im_onceki.json
    yol=P+'Tools/a9_im_onceki.json';D={}
    for y in('/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Cam','/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Dis_Pencere_Cami'):
        m=eal.load_asset(y)
        if not m: R['hata'].append('cam yok '+y);continue
        pr=m.get_editor_property('parent');D[y]={'ebeveyn':pr.get_path_name().split('.')[0],'skaler':{str(k):mel.get_material_instance_scalar_parameter_value(m,k) for k in mel.get_scalar_parameter_names(m)}}
        # Ucuz cam (a9_wk_kur.py) varsa o kalır: bu betik 25 Aralık'ta pahalısını geri bağlayıp her karede 2,9 ms yemişti
        hf='/Game/_Project/Art/Materials/Kokpit/M_A9_Cam_Hafif'
        mel.set_material_instance_parent(m,eal.load_asset(hf if y.endswith('MI_A9_Ic_Cam') and eal.does_asset_exist(hf) else '/Game/_Project/Art/Materials/Kokpit/M_A9_Cam'))
        mel.set_material_instance_texture_parameter_value(m,'WearTex',eal.load_asset('/Game/_Project/Art/Cockpit/Dokular/Asinma/T_A9_Asinma'))
        mel.set_material_instance_scalar_parameter_value(m,'BaseOpacity',.010);mel.set_material_instance_scalar_parameter_value(m,'GlassDust',.035)
        mel.set_material_instance_vector_parameter_value(m,'Tint',unreal.LinearColor(.020,.022,.024,1));mel.update_material_instance(m);eal.save_loaded_asset(m)
    if not os.path.exists(yol): json.dump(D,open(yol,'w'),indent=1)
    R['cam']=D
@adim('Kabin tozu')
def _():
    m=Mat('M_IM_Tanecik','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.m.set_editor_property('used_with_instanced_static_meshes',True)
    d=m.n('PerInstanceCustomData',data_index=0,const_default_value=0.)
    m.cik(m.h('float2 p=uv*2.-1.;float r=dot(p,p);return float3(1.,.95,.86)*exp(-r*3.2)*saturate(1.-r)*d*.85*ResolvedView.OneOverPreExposure;',uv=m.n('TextureCoordinate'),d=d),'MP_EMISSIVE_COLOR');m.bit()
@adim('Ay tozu')
def _():
    # Vakumda toz bulut olmaz: motor jeti ince taneleri yere yakin, dumduz ve isinsal iplikler hâlinde disari savurur (Apollo 11-17 inis filmleri).
    # Deger gercek parlakliktir: gunes 75000 lux x regolit yansitmasi ~0.12 / pi, gunese dogru bakinca one sacilim artar.
    G3=r'''
struct FT { static float h(float3 p){p=frac(p*.1031);p+=dot(p,p.yzx+33.33);return frac((p.x+p.y)*p.z);}
static float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);} };
'''
    m=Mat('M_IM_TozPerde','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
    c=m.h(G3+r'''
float2 q=(wp.xy-Center.xy)*.01;float r=length(q);float2 d=q/max(r,.01);
float ic=smoothstep(.6,3.2,r)*exp(-max(r-6.,0.)/(9.+17.*Intensity))*smoothstep(170.,60.,r);
if(ic*Intensity<.003)return 0.;
float k=Katman*7.3;float hiz=t*(1.4+.5*Katman);
float a=FT::n(float3(d*26.+k,log2(r+1.)*2.1-hiz*1.7));
float b=FT::n(float3(d*74.+k*2.,log2(r+1.)*3.6-hiz*3.1));
float c1=FT::n(float3(d*5.+k,log2(r+1.)*1.3-hiz*.7));
float ip=smoothstep(.30,.85,a*.62+b*.38);ip=ip*(.45+.9*c1)+.10;
float3 V=normalize(wp-cam);float yol=1./max(abs(V.z),.10);
float tau=Intensity*Yogunluk*ic*ip*min(yol,6.);
float f=saturate((sd-pd)/70.);
float op=(1.-exp(-tau))*f*saturate((pd-120.)/260.);
float faz=.75+1.6*pow(saturate(dot(V,normalize(GunesYon.xyz))),3.);
return float4(float3(1.,.985,.95)*Parlaklik*faz,op);
''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),sd=m.n('SceneDepth'),pd=m.n('PixelDepth'),t=m.n('Time'),Center=m.vp('Center',(0,0,0)),Intensity=m.sp('Intensity',0),Katman=m.sp('Katman',0),Yogunluk=m.sp('Yogunluk',1.),Parlaklik=m.sp('Parlaklik',2900),GunesYon=m.vp('GunesYon',(-.8,-.55,.2)))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR')
    a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
    m=Mat('M_IM_TozIzi','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);m.m.set_editor_property('used_with_instanced_static_meshes',True)
    c=m.h(r'''
float2 p=uv*2.-1.;float en=exp(-p.y*p.y*4.)*saturate(1.-p.y*p.y);float boy=saturate((1.-abs(p.x))*1.6)*(.55+.45*saturate(p.x*.5+.5));
float3 V=normalize(wp-cam);float faz=.8+2.2*pow(saturate(dot(V,normalize(GunesYon.xyz))),4.);
return float4(float3(1.,.985,.95)*Parlaklik*faz,saturate(en*boy*d)*saturate((pd-150.)/250.));
''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,uv=m.n('TextureCoordinate'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),pd=m.n('PixelDepth'),d=m.n('PerInstanceCustomData',data_index=0,const_default_value=0.),Parlaklik=m.sp('Parlaklik',3400),GunesYon=m.vp('GunesYon',(-.8,-.55,.2)))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR')
    a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
@adim('Sesler')
def _():
    d=P+'Kaynak_Varliklar/08_Ses/Immersion/'
    for f in sorted(os.listdir(d)):
        x=iceri(d+f,'Audio',f[:-4]);x.set_editor_property('looping',f.startswith('SW_IM_GiysiHava'));eal.save_loaded_asset(x)
@adim('Modeller')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in sorted(os.listdir(K+'Modeller')):
        ad=f[:-4];x=iceri(K+'Modeller/'+f,'Meshes',ad)
        ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);adl=[]
        for i,s in enumerate(x.get_editor_property('static_materials')):
            n=str(s.get_editor_property('imported_material_slot_name')).split('.')[0];mm=eal.load_asset((VE if n.startswith('VE_') else G)+'Materials/M_'+n);adl.append(n)
            if mm: x.set_material(i,mm)
            else: R['hata'].append('yuva %s.%s'%(ad,n))
        b=sms.get_lod_build_settings(x,0);b.set_editor_property('generate_lightmap_u_vs',False);b.set_editor_property('recompute_normals',False);sms.set_lod_build_settings(x,0,b)
        eal.save_loaded_asset(x);bb=x.get_bounding_box();R['mesh'].append({'ad':ad,'ucgen':x.get_num_triangles(0),'yuva':adl,'min':[round(v,1) for v in(bb.min.x,bb.min.y,bb.min.z)],'max':[round(v,1) for v in(bb.max.x,bb.max.y,bb.max.z)]})
R['bitti']=True;kaydet()
