# FUTURE CITY'nin ilk parseli, ayrı haritada: ev, kaldırım, bahçe (bizim model) + City Park'ın gerçek ağaç, çalı, çim, çit ve bankları. Harita /Game/FutureCity/L_FutureCity olarak kaydedilir, dört kare çekilir.
import unreal,json,os,sys,math,random,traceback
D='D:/Oyunlarim/CityParkDepo/';S=D+'Saved/FC/';os.makedirs(S,exist_ok=True);R=dict(hata=[],bilgi=[]);yaz=lambda: json.dump(R,open(S+'fc.json','w',encoding='utf-8'),ensure_ascii=False)
eal=unreal.EditorAssetLibrary;ea=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);mel=unreal.MaterialEditingLibrary;at=unreal.AssetToolsHelpers.get_asset_tools();cmd=lambda c: unreal.SystemLibrary.execute_console_command(None,c)
K='/Game/FutureCity/';CP='/Game/CityPark/Meshes/'
try:
    def al(f,yer):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=D+'fc/'+f,destination_path=K+yer,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        if f.endswith('.fbx'):
            o=unreal.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;o.static_mesh_import_data.generate_lightmap_u_vs=False;o.static_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS;t.options=o
        at.import_asset_tasks([t]);return unreal.load_asset(K+yer+'/'+f.split('.')[0])
    tx=al('T_FC_Ev.png','Doku');ev=al('SM_FC_Ev.fbx','Model');yol=al('SM_FC_Yol.fbx','Model')
    if not eal.does_asset_exist(K+'Doku/M_FC_Ev'):
        m=at.create_asset('M_FC_Ev',K+'Doku',unreal.Material,unreal.MaterialFactoryNew());s=mel.create_material_expression(m,unreal.MaterialExpressionTextureSample,-600,0);s.texture=tx
        mel.connect_material_property(s,'RGB',unreal.MaterialProperty.MP_BASE_COLOR);r=mel.create_material_expression(m,unreal.MaterialExpressionLinearInterpolate,-300,200);r.set_editor_property('const_a',.10);r.set_editor_property('const_b',.84);mel.connect_material_expressions(s,'A',r,'Alpha');mel.connect_material_property(r,'',unreal.MaterialProperty.MP_ROUGHNESS);mel.recompile_material(m);eal.save_loaded_asset(m)
    m=unreal.load_asset(K+'Doku/M_FC_Ev')
    for x in(ev,yol): [x.set_material(i,m) for i in range(len(x.static_materials))];eal.save_loaded_asset(x);b=x.get_bounding_box();R['bilgi'].append([x.get_name(),str(b.min),str(b.max)])
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    V=lambda x,y,z=0.: unreal.Vector(x*100,-y*100,z*100)                              # model ekseni (ön -Y) -> Unreal
    g=ea.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,3000),unreal.Rotator(0,-42,-128));gl=g.get_component_by_class(unreal.DirectionalLightComponent);gl.set_mobility(unreal.ComponentMobility.MOVABLE);gl.set_intensity(9.);gl.set_light_color(unreal.LinearColor(1,.94,.84));gl.set_editor_property('atmosphere_sun_light',True)
    for k,v in dict(dynamic_shadow_distance_movable_light=9000.,dynamic_shadow_cascades=3,light_source_angle=.6).items():
        try: gl.set_editor_property(k,v)
        except Exception as e: R['hata'].append(str(e)[:90])
    sk=ea.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,2000));sc=sk.get_component_by_class(unreal.SkyLightComponent);sc.set_mobility(unreal.ComponentMobility.MOVABLE);sc.set_editor_property('real_time_capture',True);sc.set_intensity(1.15)
    ea.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector(0,0,0));ea.spawn_actor_from_class(unreal.VolumetricCloud,unreal.Vector(0,0,0));f=ea.spawn_actor_from_class(unreal.ExponentialHeightFog,unreal.Vector(0,0,-200));f.component.set_editor_property('fog_density',.012)
    pp=ea.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector(0,0,0));pp.set_editor_property('unbound',True);P=pp.settings
    for k,v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL,auto_exposure_apply_physical_camera_exposure=False,auto_exposure_bias=.55,bloom_intensity=.25,vignette_intensity=.25,ambient_occlusion_intensity=.8,ambient_occlusion_radius=70.).items():
        try: P.set_editor_property('override_'+k,True);P.set_editor_property(k,v)
        except Exception as e: R['hata'].append(str(e)[:90])
    pp.settings=P
    n_=[0]
    def koy(p,x,y,z=-.15,yaw=0.,b=1.,golge=True):
        o=unreal.load_asset(p) if isinstance(p,str) else p
        if not o: R['hata'].append('yok '+str(p));return
        a=ea.spawn_actor_from_object(o,V(x,y,z),unreal.Rotator(0,0,yaw));a.set_actor_scale3d(unreal.Vector(b,b,b)) if not isinstance(b,tuple) else a.set_actor_scale3d(unreal.Vector(*b));c=a.static_mesh_component;c.set_editor_property('cast_shadow',golge);n_[0]+=1;return a
    koy(ev,0,0,0)
    for i in(-1,0,1): koy(yol,i*24,0,0) if i==0 else None
    z=koy('/Engine/BasicShapes/Plane',0,6,-.165,0,(220,200,1),False);zm=unreal.load_asset('/Game/CityPark/Materials/Flora/Grass/MI_Lawn01') or unreal.load_asset('/Game/CityPark/Materials/Ground/MI_Ground01');gm=unreal.load_asset('/Game/CityPark/Materials/Ground/MI_Ground01');z.static_mesh_component.set_material(0,gm)
    random.seed(1961)
    YS=[(-12,-2.4,-6.6,-1.0),(-1.0,3.3,-6.6,-.9),(3.3,4.1,-6.6,-1.2),(5.0,5.9,-6.6,-1.2),(6.8,12,-6.6,-1.2),(-12,-7.1,-1.0,9),(8.1,12,-1.2,9),(-12,3.7,-9.35,-8.15),(7.2,12,-9.35,-8.15)]
    ot=[CP+'Flora/Grass/SM_Grass10_%d'%i for i in(2,3)]+[CP+'Flora/Grass/SM_grass01_%d'%i for i in(1,2,3)];lw=unreal.load_asset(CP+'Flora/Grass/SM_Lawn01_1');b=lw.get_bounding_box();w_=(b.max.x-b.min.x)/100;d_=(b.max.y-b.min.y)/100;R['bilgi'].append(['lawn',w_,d_,(b.max.z-b.min.z)/100])
    for o in ot: q=unreal.load_asset(o);R['bilgi'].append([o.split('/')[-1],str(q.get_bounding_box().max) if q else None])
    say=0
    for(x0,x1,y0,y1) in YS:                                                          # çim halısı: paketin kendi çim yaması
        ad=max(.35,w_*.72);x=x0+ad/2
        while x<x1:
            y=y0+ad/2
            while y<y1 and say<2600: koy(lw,x+random.uniform(-.08,.08),y+random.uniform(-.08,.08),-.165,random.uniform(0,360),random.uniform(.85,1.1),False);say+=1;y+=ad
            x+=ad
    R['bilgi'].append(['cim',say])
    for x,y,a,p,s in((10.6,-4.2,40,'Flora/Trees/SM_Elm13',.9),(-10.8,4.0,200,'Flora/Trees/SM_AmurCork13',1.),(-3,15,90,'Flora/Trees/SM_Elm14',1.),(8,16,10,'Flora/Trees/SM_Maple12',1.),(-16,14,300,'Flora/Trees/SM_Elm12',1.),(18,9,130,'Flora/Trees/SM_AmurCork12',1.),(24,18,60,'Flora/Trees/SM_Elm13',1.),(-26,22,60,'Flora/Trees/SM_Elm15',1.)): koy(CP+p,x,y,-.2,a,s)
    for i,x in enumerate((-6.6,-5.9,-5.1,-4.4)): koy(CP+'Flora/Bushs/SM_Bush4_0%d'%(1+i%3),x,-.75,-.16,i*77,.8)
    for i in range(9): koy(CP+'Flora/Grass/SM_SmallBush%d_0%d'%(1+i%2,1+(i//2)%2),-.1+i*.36,-.40,.30,i*70,.55)
    for i in range(14): koy(CP+'Flora/Bushs/SM_Bush2_0%d'%(3+i%2),-24+i*3.7,24+random.uniform(-1,1),-.2,i*50,1.1)
    for i in range(7): koy(CP+'Ground/SM_DryLeaves0%d'%(1+i%5),random.uniform(-11,11),random.uniform(-9,-6.8),-.10,i*51,.7,False)
    unreal.EditorLoadingAndSavingUtils.save_map(unreal.EditorLevelLibrary.get_editor_world() if hasattr(unreal,'EditorLevelLibrary') else unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),K+'L_FutureCity')
    kam=ea.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(0,0,0));kam.camera_component.set_constraint_aspect_ratio(False)
    KM=[((-6.6,-12.0,1.6),(1.,-.5,1.25),72.),((-9.2,-7.3,1.6),(3.5,-5.,.6),70.),((1.2,-4.6,1.55),(1.35,2.,1.2),62.),((9.5,-12.5,1.6),(-1.,1.,1.4),72.)]
    for c in('r.EyeAdaptationQuality 1','r.Streaming.PoolSize 2400','t.MaxFPS 15','r.ScreenPercentage 100'): cmd(c)
except Exception: R['hata'].append(traceback.format_exc()[-900:]);yaz();KM=[]
yaz();T=dict(i=-1,b=60.,c=False)
def tik(dt):
    try:
        T['b']-=dt
        if T['b']>0: return
        if T['c']: T['c']=False;unreal.AutomationLibrary.take_high_res_screenshot(1920,1080,S+'FC_%02d.png'%T['i'],kam);T['b']=5.;return
        T['i']+=1
        if T['i']>=len(KM): R['bitti']=True;yaz();unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor();return
        a,b,fo=KM[T['i']];p=V(*a);kam.set_actor_location_and_rotation(p,unreal.MathLibrary.find_look_at_rotation(p,V(*b)),False,False);kam.camera_component.set_field_of_view(fo);unreal.EditorLevelLibrary.set_level_viewport_camera_info(p,unreal.MathLibrary.find_look_at_rotation(p,V(*b)));T['c']=True;T['b']=20. if T['i']==0 else 8.
    except Exception: R['hata'].append(traceback.format_exc()[-600:]);yaz();unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tik)
