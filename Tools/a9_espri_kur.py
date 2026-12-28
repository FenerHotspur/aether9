# Uçan vinç şakası: tabela, tutanak, fidan ve kartı (Documentation/ESPRILER.md). a9_es_kur.py'nin kur2'si çağırır; garajın yükleme sahasına bakan duvarını ışınla bulur.
def espri_mal():
    ML={}
    for ad in('Tabela','Tutanak','Kart'):
        t=iceri(KF+'Espri/T_ESP_%s.png'%ad,'Espri','T_ESP_'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);m=MatF('M_ESP_'+ad,'Espri');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');vn=m.n('VertexNormalWS');lp=m.n('LocalPosition')
        uv=m.h('return float2(.5-lp.y/100.,.5-lp.z/100.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,lp=lp);s=m.n('TextureSample',texture=t);mel.connect_material_expressions(uv,'',s,'UVs')      # küpün +X yüzü okunan yüzdür
        c=m.h('return lp.x>49.?s.rgb*.86:float3(.42,.40,.34);',lp=lp,s=(s,'RGB'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.42 if ad=='Tabela' else .86),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);ML[ad]=m.m
    for f in sorted(os.listdir(KF+'Espri/ses')): w=iceri(KF+'Espri/ses/'+f,'Espri/Ses',f[:-4]);eal.save_loaded_asset(w,False)
    return ML
def espri_koy(yer):
    ML=espri_mal();w=ue.get_editor_world();R['espri']=[];HT=unreal.SystemLibrary.line_trace_single
    def duvar(x,z):
        h=HT(w,V(x*100.,5600.,z*100.),V(x*100.,3000.,z*100.),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True);t=h.to_tuple() if h else None;return (t[5].y,t[6]) if t else None      # (y, yüzeyin yönü)
    ADAY=[]
    for i in range(0,40):
        x=74.6+i*.5;d=[duvar(x+a,z) for a in(-.55,0.,.55) for z in(1.2,1.9)]
        if all(d) and max(q[0] for q in d)-min(q[0] for q in d)<4. and d[0][1].y>.9: ADAY.append((x,max(q[0] for q in d)))
    R['espri_duvar']=[(round(a,1),round(b)) for a,b in ADAY]
    if not ADAY: R['hata'].append('espri: duz duvar yok');return
    x,y=ADAY[-1]
    def kagit(ad,x,z,gen,yuk,kal,sabit,don=0.):
        a=ea.spawn_actor_from_class(unreal.A9Paper,V(x*100.,y+kal*.5+.3,z*100.),unreal.Rotator(don,0.,90.));a.set_actor_scale3d(V(kal/100.,gen/100.,yuk/100.))
        for k,v in dict(size=unreal.Vector2D(gen,yuk),face=ML[ad],fixed=sabit).items(): a.set_editor_property(k,v)
        a.set_actor_label('ESP_'+ad);a.set_editor_property('is_spatially_loaded',False);R['espri'].append([ad,round(x,2),round(y),z]);return a
    kagit('Tabela',x,1.85,90.,60.,.6,True);kagit('Tutanak',x-.72 if (x-.72)>=ADAY[0][0]-.6 else x+.72,1.52,20.,28.,.15,False,1.5)
    # fidan: aynı meşenin küçüğü, duvarın dibinde; kartı yanında
    f=eal.load_asset('/Game/Florida/Deneme/Pcg/SM_FLD_Mese1') or next((eal.load_asset(str(q).split('.')[0]) for q in eal.list_assets('/Game/Florida',recursive=True) if str(q).endswith('SM_FLD_Mese1')),None)
    if f: a=ea.spawn_actor_from_object(f,V(x*100.+20.,y+34.,yer(x+.2,(y+34.)/100.)-1.),unreal.Rotator(0.,0.,40.));a.set_actor_scale3d(V(.085,.085,.085));a.set_actor_label('ESP_Fidan');a.static_mesh_component.set_collision_profile_name('NoCollision')
    k=kagit('Kart',x+.55,.22,9.,6.,.15,False,-6.)
