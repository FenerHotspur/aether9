# YAŞAYAN GÖK (Tools/a9_gk_gok.py, a9_gk_ses.py): malzemeler, modeller, sesler.  Rapor: Saved/A9_GK_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_GK_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
UL=unreal.MaterialShadingModel.MSM_UNLIT
@adim('Gok malzemeleri')
def _():
    PAL='float3 pl[10]={float3(.78,.78,.76),float3(.025,.026,.028),float3(.82,.20,.035),float3(.09,.11,.05),float3(.42,.44,.46),float3(.05,.075,.10),float3(.55,.05,.03),float3(.15,.115,.085),float3(.62,.54,.38),float3(1.,.74,.36)};float3 c=pl[clamp((int)(uv.x*16.),0,9)];'
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    for ad in('Cisim','Pelikan'):
        m=Mat('M_GK_'+ad,'Materials',shading_model=UL,two_sided=True);uv=m.n('TextureCoordinate');nw=m.n('PixelNormalWS');a={k:par(m,k,i,v) for i,(k,v) in enumerate((('Pus',0.),('PR',.50),('PG',.61),('PB',.74),('Cirp',0.),('Evre',0.),('Isi',1.)))}
        # güneş ve gök ışığı, sonra uzaklığın pusu; uv.y kendi ışığıdır (alev, lamba)
        m.cik(m.h(PAL+'float3 S=normalize(SunDir.xyz);float nd=saturate(dot(nw,S));float3 am=lerp(float3(.34,.42,.55)*(.62+.38*nw.z)+float3(.10,.09,.07)*saturate(-nw.z),float3(.035,.045,.075),Safak.x);float3 e=c*(am+nd*float3(1.35,1.20,.98)*(1.-Safak.x));e=lerp(e,float3(PR,PG,PB),Pus);%sreturn e*Nit.x;'%('' if ad=='Pelikan' else 'if(uv.y>.02){float g=uv.y;e=lerp(e,lerp(float3(9.,3.2,.7),float3(34.,27.,17.),g)*g*Isi,saturate(g*3.));}'),uv=uv,nw=nw,mp=('Nit','Safak','SunDir'),**a),'MP_EMISSIVE_COLOR')
        if ad=='Pelikan':
            lp=m.n('LocalPosition');vn=m.n('Time');o=m.h('float k=uv.y;float w=sin(t*8.2-Evre*6.283);float s2=sin(t*8.2-Evre*6.283-.9);float g=(w*.62*k+s2*.55*k*k)*Cirp+(1.-Cirp)*(.10*k+.05*k*sin(t*.9+Evre*4.));return float3(0.,-sign(lp.y)*abs(g)*k*22.,g*92.);',uv=uv,t=vn,lp=lp,Cirp=a['Cirp'],Evre=a['Evre'])
            tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);unreal.MaterialEditingLibrary.connect_material_expressions(o,'',tr,'');m.cik(tr,'MP_WORLD_POSITION_OFFSET')
        m.bit()
    # duman ve iz: örnek verisi 0 örtme, 1 sıcaklık (alevin aydınlattığı duman), 2 tohum, 3 biçim (0 öbek, 1 şerit), 4 pus
    m=Mat('M_GK_Duman','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True,used_with_instanced_static_meshes=True);uv=m.n('TextureCoordinate');d=[m.n('PerInstanceCustomData',data_index=i) for i in range(5)]
    GR='struct D_{float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y);}float b(float2 p){return n(p)*.52+n(p*2.03+3.1)*.27+n(p*4.1+7.7)*.14+n(p*8.3+1.3)*.07;}};D_ q;float2 p=uv*2.-1.;float2 w=p*float2(sd3>.5?.9:1.7,1.7)+sd2*17.3;float n=q.b(w*1.6);'
    al=m.h(GR+'float r=sd3>.5?abs(p.y):length(p);float a=1.-smoothstep(.18,.98,r+(n-.5)*1.05);if(sd3>.5)a*=smoothstep(1.,.72,abs(p.x));return saturate(a*sd0);',M1,uv=uv,sd0=d[0],sd2=d[2],sd3=d[3]);m.cik(al,'MP_OPACITY')
    m.cik(m.h(GR+'float l=saturate(.55+.55*(n-.5)*2.+.28*p.y);float3 g=lerp(float3(.40,.45,.54),float3(1.06,1.02,.95),l)*lerp(1.,.13,Safak.x);g=lerp(g,float3(1.5,.95,.55)*(.6+.7*l),Safak.x*.35*sd3);g+=float3(6.,2.6,.8)*sd1*saturate(1.2-length(p));return lerp(g,float3(.60,.68,.78)*lerp(1.,.16,Safak.x),sd4)*Nit.x;',uv=uv,sd1=d[1],sd2=d[2],sd3=d[3],sd4=d[4],mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Gok modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[];KD=P+'Kaynak_Varliklar/Paket/Gok2/'
    for f in sorted(os.listdir(KD)):
        n=f[:-4];x=iceri(KD+f,'Meshes',n)
        if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): R['mesh'].append([n,'ayni']);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/'+{'SM_GK_Pelikan':'M_GK_Pelikan','SM_GK_Levha':'M_GK_Duman'}.get(n,'M_GK_Cisim'))
        for i in range(len(x.static_materials)): x.set_material(i,ma)
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
@adim('Gok sesleri')
def _():
    at=unreal.AssetToolsHelpers.get_asset_tools()
    for f in('GK_Jet','GK_Heli','GK_Huey','GK_Roket','HY_Devir','HY_Kule_0','HY_Kap_0','HY_Kule_1','HY_Vinc_0','HY_Vinc_1','HY_Vinc_2','HY_Dalgic_0','HY_Vinc_3','HY_Vinc_4','HY_Vinc_5','HY_Kap_1','HY_Vinc_6','HY_Kap_2','HY_Vinc_7','HY_Kap_3','HY_Vinc_8','HY_Gemi_0','HY_Kap_4'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/SW_%s.wav'%f,destination_path='/Game/Aether9/Expedition/Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);eal.does_asset_exist('/Game/Aether9/Expedition/Audio/SW_'+f) or R['hata'].append('ses '+f)
R['bitti']=True;kaydet()
