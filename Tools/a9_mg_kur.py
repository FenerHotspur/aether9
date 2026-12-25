# Ay mağarası: kaya malzemesi (köşe renginde pişmiş güneş sekmesi), eşyalar, ağız. Rapor: Saved/A9_MG_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
G='/Game/Aether9/Cave/';K=P+'Kaynak_Varliklar/Magara/';PR='/Game/Aether9/Production/Materials/'
def kaydet(): json.dump(R,open(P+'Saved/A9_MG_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec(open(P+'Tools/a9_yuzey_kur.py',encoding='utf-8').read())
SME=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
@adim('Kaya')
def _():
    t=iceri(K+'Doku/T_MG_Bazalt.png','Textures','T_MG_Bazalt');W=unreal.TextureAddress
    for a,v in dict(srgb=False,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=1024,address_x=W.TA_WRAP,address_y=W.TA_WRAP).items(): t.set_editor_property(a,v)
    eal.save_loaded_asset(t)
    for ad,isik in(('M_MG_Kaya',1),('M_MG_Set',0)):
        m=Mat(ad,'Materials',tangent_space_normal=False);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS')
        a=ornek(m,t,'330.',lp,vn);b=ornek(m,t,'71.',lp,vn,kay='13.');d=ornek(m,t,'1490.',lp,vn,kay='90.')
        nn=normal(m,vn,a=(a,.62 if isik else .40),b=(b,.24 if isik else .16),e=(d,1.05 if isik else .8));m.cik(nn,'MP_NORMAL')
        # Ay bazaltı koyudur (yansıtma .10 dolayı); yatay yüzlerde ince, açık toz
        c=m.h(GUR+'float k=a.a*.62+b.a*.38;float g=lerp(.045,.150,saturate(k*1.15-.05))*(.72+.55*d.a);float to=smoothstep(.55,.92,nw.z+(b.a-.5)*.35)*(.45+.55*q.b(lp*.006));float3 r=lerp(g*float3(1.03,1.,.965),float3(.135,.131,.124)*(.82+.36*b.a),to*.72);return r;',a=a,b=b,d=d,nw=vn,lp=lp)
        m.cik(c,'MP_BASE_COLOR');m.cik(m.h('return .92-.22*b.a;',M1,b=b),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR')
        oy=m.h('return a.b*b.b%s;'%('*lerp(.55,1.,v.z)' if isik else ''),M1,a=a,b=b,**(dict(v=m.n('VertexColor')) if isik else {}));m.cik(oy,'MP_AMBIENT_OCCLUSION')
        if isik:                                                      # v.g = (g/.02)^.35/2.2; doğrudan güneşi oyundaki spot verir, burada yalnız sekme var. nit
            m.cik(m.h('float g=pow(max(v.y,0.)*2.2,1./.35)*.02;return c*(g*Gunes*.3183*oy*lerp(.65,1.35,saturate(n.z*.5+.5))+.012);',c=c,v=m.n('VertexColor'),oy=oy,n=nn,Gunes=m.sp('Gunes',130000.)),'MP_EMISSIVE_COLOR')
        m.bit()
    x=iceri(K+'Modeller/SM_MG_Magara.fbx','Meshes','SM_MG_Magara');x.set_material(0,eal.load_asset(G+'Materials/M_MG_Kaya'))
    z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);SME.remove_collisions(x)
    x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False);b=x.get_bounding_box()
    R['kaya']=[x.get_num_triangles(0),SME.has_vertex_colors(x),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]]
@adim('Esyalar')
def _():
    U=json.load(open(K+'esya.json'));R['mesh']=[]
    siy=Mat('M_MG_Karanlik','Materials',shading_model=UL);siy.cik(siy.n('Constant3Vector',constant=unreal.LinearColor(0,0,0,1)),'MP_EMISSIVE_COLOR');siy.bit()
    for f in sorted(os.listdir(K+'Esya')):
        n=f[:-4];x=iceri(K+'Esya/'+f,'Meshes',n)
        if not x: R['hata'].append('mesh '+n);continue
        for i,s in enumerate(x.static_materials):
            b=str(s.material_slot_name).split('.')[0];y=PR+(b.replace('M_','MI_',1)+'_T1' if b=='M_A9_Trim_Metal' else b)
            if n=='SM_MG_Agiz': y=G+'Materials/'+('M_MG_Set' if b=='M_A9_Trim_Metal' else 'M_MG_Karanlik')
            x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,b))
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ku=U.get(n,{}).get('kutu',[])
        if ku:
            bs=x.get_editor_property('body_setup');ag=bs.get_editor_property('agg_geom');L=[]
            for c_,b_ in ku: q=unreal.KBoxElem();q.set_editor_property('center',unreal.Vector(*c_));q.set_editor_property('x',b_[0]);q.set_editor_property('y',b_[1]);q.set_editor_property('z',b_[2]);L.append(q)
            ag.set_editor_property('box_elems',L);bs.set_editor_property('agg_geom',ag);x.set_editor_property('body_setup',bs)
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),[str(s.material_slot_name) for s in x.static_materials],SME.get_simple_collision_count(x),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
