# KENDİ KENDİNE UÇAN UÇAKLAR (Tools/a9_hv_ucak.py): doku, uzaklık pusu taşıyan gök malzemesi, modeller.  Rapor: Saved/A9_HV_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_HV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
UL=unreal.MaterialShadingModel.MSM_UNLIT
KD=P+'Kaynak_Varliklar/Paket/Hava/'
@adim('Ucak malzemeleri')
def _():
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    for f in sorted(os.listdir(KD)):
        if f[-4:]!='.png': continue
        n=f[:-4];t=iceri(KD+f,'Textures',n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_'+n[2:],'Materials',shading_model=UL,two_sided=True);s=m.n('TextureSample',texture=t);nw=m.n('PixelNormalWS');vc=m.n('VertexColor');a={k:par(m,k,i,v) for i,(k,v) in enumerate((('Pus',0.),('PR',.50),('PG',.61),('PB',.74)))}
        m.cik(m.h('float3 S=normalize(SunDir.xyz);float3 n=normalize(nw);float nd=saturate(dot(n,S));float is_=vc.r*vc.r;float3 V=normalize(wp-cam);float3 R=reflect(V,n);float3 gk=lerp(lerp(float3(.20,.22,.20),float3(.72,.80,.92),smoothstep(-.15,.05,R.z)),float3(.16,.30,.62),pow(saturate(R.z),.6));gk=lerp(gk,float3(.03,.036,.07),Safak.x);float fz=pow(1.-saturate(dot(-V,n)),5.);float3 am=lerp(float3(.34,.42,.55)*(.25+.75*is_)*(.62+.38*n.z)+float3(.20,.18,.14)*saturate(-n.z),float3(.035,.045,.075),Safak.x);float3 e=s.rgb*(am+nd*float3(1.35,1.20,.98)*(1.-Safak.x))+gk*(.05+.8*fz)*lerp(1.2,.25,s.a)+pow(saturate(dot(R,S)),lerp(180.,24.,s.a))*lerp(1.6,.25,s.a)*(1.-Safak.x);e=lerp(e,float3(PR,PG,PB),Pus);return e*Nit.x;',s=(s,'RGBA'),nw=nw,vc=vc,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak','SunDir'),**a),'MP_EMISSIVE_COLOR');m.bit()
@adim('Ucak modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for f in sorted(os.listdir(KD)):
        if f[-4:]!='.fbx': continue
        n=f[:-4];x=iceri(KD+f,'Meshes',n)
        if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): R['mesh'].append([n,'ayni']);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/M_'+n[3:].replace('Takim','').replace('Rotor','').replace('Kuyruk',''));ma or R['hata'].append('malzeme yok '+n)
        for i in range(len(x.static_materials)): x.set_material(i,ma)
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
