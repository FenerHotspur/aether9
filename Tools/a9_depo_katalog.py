# Depo projesinin görsel kataloğu: her model gerçek motorda, güneş altında, pafta pafta dizilir ve fotoğraflanır. Hiçbir varlık kaydedilmez.
#   UnrealEditor.exe <depo>.uproject -ExecutePythonScript="...a9_depo_katalog.py /Game/CityPark SM_ [en çok]"  ->  Saved/Katalog/<ad>_NN.png + <ad>.json
import unreal,json,os,sys,math,time
KOK=sys.argv[1] if len(sys.argv)>1 else '/Game';ON=(sys.argv[2] if len(sys.argv)>2 else '').replace('-','').lower();AD=KOK.strip('/').split('/')[-1]
S=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())+'Katalog/';os.makedirs(S,exist_ok=True)
R=dict(model=[],hata=[],pafta=[]);yaz=lambda: json.dump(R,open(S+AD+'.json','w',encoding='utf-8'),ensure_ascii=False)
ar=unreal.AssetRegistryHelpers.get_asset_registry();ar.search_all_assets(True);sm=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);ea=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);le=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cmd=lambda c: unreal.SystemLibrary.execute_console_command(None,c)
L=[]
for a in ar.get_assets_by_path(KOK,recursive=True):
    if str(a.asset_class_path.asset_name)!='StaticMesh': continue
    p=str(a.package_name)
    if ON and ON not in p.lower(): continue
    try:
        m=unreal.load_asset(p);b=m.get_bounding_box();k=sm.get_lod_count(m);d=[b.max.x-b.min.x,b.max.y-b.min.y,b.max.z-b.min.z]
        R['model'].append([p,[m.get_num_triangles(i) for i in range(k)],bool(m.get_editor_property('nanite_settings').enabled),[round(v) for v in d],[str(s.material_interface.get_name()) if s.material_interface else '-' for s in m.static_materials]]);L.append((max(d),p,b,d))
    except Exception as e: R['hata'].append([p,str(e)[:150]])
yaz();L.sort(key=lambda t:t[0]);NX,NY=6,4;P=[L[i:i+NX*NY] for i in range(0,len(L),NX*NY)]
le.new_level('/Game/_Katalog_Gecici') if False else None
w=unreal.EditorLevelLibrary.new_level if False else None
unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
g=ea.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,5000),unreal.Rotator(0,-48,38));gl=g.get_component_by_class(unreal.DirectionalLightComponent);gl.set_mobility(unreal.ComponentMobility.MOVABLE);gl.set_intensity(8.)
sk=ea.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,3000));sc=sk.get_component_by_class(unreal.SkyLightComponent);sc.set_mobility(unreal.ComponentMobility.MOVABLE);sc.set_editor_property('real_time_capture',True);sc.set_intensity(1.4)
ea.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector(0,0,0))
pl=ea.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Plane'),unreal.Vector(0,0,-1));pl.set_actor_scale3d(unreal.Vector(4000,4000,1));pl.static_mesh_component.set_material(0,unreal.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
kam=ea.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(0,0,0));kam.camera_component.set_field_of_view(38.);kam.camera_component.set_constraint_aspect_ratio(False)
for c in('r.Lumen.DiffuseIndirect.Allow 0','r.Lumen.Reflections.Allow 0','r.Nanite 1','r.EyeAdaptationQuality 0','r.Streaming.FullyLoadUsedTextures 1','r.Streaming.PoolSize 2200','t.MaxFPS 20'): cmd(c)
D=dict(i=-1,bek=0,A=[]);
def dik(k):
    for a in D['A']: ea.destroy_actor(a)
    D['A']=[];B=P[k];h=max(t[0] for t in B)*1.18+10;ad=[]
    for j,(e,p,b,d) in enumerate(B):
        x,y=(j%NX-(NX-1)/2)*h,(j//NX)*h;s=.92*h/max(e,1)*.85
        o=ea.spawn_actor_from_object(unreal.load_asset(p),unreal.Vector(0,0,0),unreal.Rotator(0,0,0),transient=True);o.set_actor_scale3d(unreal.Vector(s,s,s));c=((b.max.x+b.min.x)/2*s,(b.max.y+b.min.y)/2*s);o.set_actor_location(unreal.Vector(-y-c[0],x-c[1],-b.min.z*s),False,False);D['A'].append(o);ad.append([p.split('/')[-1],round(e)])
    R['pafta'].append(ad);W=NX*h;uz=W/2/math.tan(math.radians(19.))*1.12;c=unreal.Vector(-(NY-1)*h/2,0,h*.25);r=unreal.Rotator(0,-38,0);v=unreal.MathLibrary.get_forward_vector(r);kam.set_actor_location_and_rotation(unreal.Vector(c.x-v.x*uz,c.y-v.y*uz,c.z-v.z*uz),r,False,False);yaz()
def tik(dt):
    try:
        D['bek']-=dt
        if D['bek']>0: return
        if D.get('cek'): D['cek']=False;unreal.AutomationLibrary.take_high_res_screenshot(1920,1080,S+'%s_%02d.png'%(AD,D['i']),kam);D['bek']=3.;return
        D['i']+=1
        if D['i']>=len(P) or D['i']>=int(sys.argv[3] if len(sys.argv)>3 else 99): R['bitti']=True;yaz();unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor();return
        dik(D['i']);D['cek']=True;D['bek']=9. if D['i'] else 25.
    except Exception as e:
        import traceback;R['hata'].append(traceback.format_exc()[-600:]);yaz();unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tik)
