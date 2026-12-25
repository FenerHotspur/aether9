# Cape Halcyon çıkış tüneli: dokular, malzemeler, model, sesler. Işık payı köşe rengindedir (kırmızı kanal, aralık 1,6). Rapor: Saved/A9_TN_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_TN_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
KT=P+'Kaynak_Varliklar/Paket/Tunel/';SLC=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR;TK={}
@adim('Malzemeler')
def _():
    for n,b in(('Sol',2048),('Sag',2048),('Yol',1024),('Tavan',1024),('Kapi',512)):
        t=iceri(KT+'T_TN_%s.png'%n,'Textures','T_TN_'+n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=b).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);TK[n]=t
    def ic(ad,t=None,renk=None,kaz=1.7,puruz='.78',metal=0.,ek=''):         # içerisi: gök girmez, ışık köşe renginde
        m=Mat(ad,'Materials',two_sided=ad in('M_TN_Sag','M_TN_Tavan'));v=m.n('VertexColor');lp=m.n('LocalPosition')
        g=dict(s=m.n('TextureSample',texture=t)) if t else {}
        c=m.h('return %s;'%('saturate(s.rgb*%s)'%kaz if t else 'float3(%s)'%renk),**g);m.cik(m.h('return c*.5;',c=c),'MP_BASE_COLOR');m.cik(m.h('return %s;'%metal,M1,c=c),'MP_METALLIC');m.cik(m.h('return %s;'%puruz,M1,c=c),'MP_ROUGHNESS')
        m.cik(m.h('float3 e=c*v.r*1.6*float3(.97,1.,.93);%sreturn e*Nit.x;'%ek,c=c,v=v,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    for n in('Sol','Sag','Tavan'): ic('M_TN_'+n,TK[n])
    ic('M_TN_Yol',TK['Yol'],puruz='lerp(.82,.55,saturate(dot(c,float3(.3,.6,.1))*2.))');ic('M_TN_Kapi',TK['Kapi'],kaz=1.25,puruz='.5',metal=.2)
    ic('M_TN_Sari',renk='.50,.33,.035',puruz='.5');ic('M_TN_Boya',renk='.34,.35,.31',puruz='.55');ic('M_TN_Koyu',renk='.035,.035,.032',puruz='.6');ic('M_TN_Tup',renk='.8,.85,.78',puruz='.3',ek='e=float3(.95,1.,.90)*3.4;')
    def dis(ad,kod,t):                                                      # dışarısı: a9_ex_kur.dunya ile aynı ışık
        m=Mat(ad,'Materials',two_sided=True);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate')
        k=m.h(GUR+kod,lp=lp,nw=nw,uv=uv,wp=wp,cam=cam,Y=m.n('TextureObject',texture=t,sampler_type=SLC))
        m.cik(m.h(HAVA+'return c*T;',c=k,wp=wp,cam=cam,nw=nw),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.82),'MP_ROUGHNESS')
        m.cik(m.h(ISK+HAVA+SAF(acik=1)+'return ((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,nw=nw,mp=ISM),'MP_EMISSIVE_COLOR');m.bit()
    S='Y.Sample(View.MaterialTextureBilinearWrapedSampler,'
    dis('M_TN_Dis','return saturate(%suv).rgb*2.4)*(.8+.35*q.b(lp*.004));'%S,TK['Sag']);dis('M_TN_YolDis','return saturate(%suv).rgb*2.0)*(.8+.3*q.b(lp*.006));'%S,TK['Yol'])
    dis('M_TN_Toprak','float a=q.b(lp*.011),b=q.b(lp*.0011),d=q.n(lp*.17);return lerp(float3(.070,.085,.030),float3(.165,.155,.080),smoothstep(.35,.68,b*.6+a*.4))*(.62+.62*d);',TK['Yol'])
@adim('Model')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);n='SM_TN_Tunel'
    x=iceri(KT+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
    [x.set_material(i,eal.load_asset(G+'Materials/M_'+str(q.material_slot_name).split('.')[0])) for i,q in enumerate(x.static_materials)]
    sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh']=[n,x.get_num_triangles(0),sms.has_vertex_colors(x),str(b.min),str(b.max)];R['yuva']=[(str(q.material_slot_name),str(q.material_interface and q.material_interface.get_name())) for q in x.static_materials]
@adim('Sesler')
def _():
    for f in['SW_TN_Adim_%d'%i for i in(1,2,3,4)]+['SW_TN_Ugultu']:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/%s.wav'%f,destination_path=EX+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);eal.does_asset_exist(EX+'Audio/'+f) or R['hata'].append('ses '+f)
    w=eal.load_asset(EX+'Audio/SW_TN_Ugultu');w.set_editor_property('looping',True);eal.save_loaded_asset(w)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
