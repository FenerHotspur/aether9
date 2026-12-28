# MEŞE YOLU, 3. adım (Unreal): /Game/Florida/MeseYolu/Harita/L_A9_FL_MeseYolu. Zemin ve su, eski şehrin ve yeni haritanın malzemeleriyle aynı makineden; yol, meşeler ve otlar Tools/a9_my_hazir.py'nin hesapladığı yerlerde.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_my_kur.py"      Rapor: Saved/A9_MY_Kur.json      Önce: a9_my_hazir.py, a9_my_yol.py
# KORUMA: yalnız /Game/Florida/MeseYolu yazılır. Eski şehir, yeni harita, Ay ve Mars açılmaz.
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_es_kur.py',encoding='utf-8').read()
def deg(a,b):
    global _e
    if a not in _e: raise RuntimeError('a9_es_kur.py degismis: '+a[:70])
    _e=_e.replace(a,b)
_e=_e[:_e.index('def donus(q)')]+_e[_e.index('def adimla(dt):'):]
deg("'A9_ES_Kur'","'A9_MY_Kur'");deg("HAR='/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir'","HAR='/Game/Florida/MeseYolu/Harita/L_A9_FL_MeseYolu'");deg("L=j_.load(open(KE+'yerlesim.json'));","KM=KF+'MeseYolu/';")
deg("iceri(KE+ad+'.png','EskiSehir/Zemin',ad)","iceri(KM+ad+'.png','MeseYolu/Zemin',ad)");deg("maske('T_ES_Zemin1'),maske('T_ES_Zemin2')","maske('T_MY_Zemin1'),maske('T_MY_Zemin2')");deg("MatF('M_ES_Zemin','EskiSehir/Zemin')","MatF('M_MY_Zemin','MeseYolu/Zemin')")
deg("exec(compile(open(P+'Tools/a9_es_yuzey.py',encoding='utf-8').read(),'a9_es_yuzey','exec'),globals())","")
deg("cmd('a9.FlArazi %sarazi_es.r16 2017 -70000 -131600 15 %s Arazi 100'%(KE,ME.get_path_name()))","cmd('a9.FlArazi %sarazi_my.r16 2017 -70000 -131600 15 %s Arazi 100'%(KM,ME.get_path_name()));cmd('a9.FlArazi %scevre_my.r16 1009 %d %d 15 %s Cevre 1008'%(KM,-70000-404*1008,-131600-404*1008,ME.get_path_name()))")
deg("'/Florida/EskiSehir/' in str(x.get_path_name()) or '/Florida/Modeller/' in str(x.get_path_name())","'/Florida/MeseYolu/' in str(x.get_path_name())")
i=_e.index('def adimla(dt):')
_e=_e[:i]+'''
def kur2():
    import struct
    s=ea.spawn_actor_from_class(unreal.DirectionalLight,V(0,0,20000),unreal.Rotator(0.,-62.,-172.));c=s.light_component;c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_intensity(GUNES);c.set_light_color(unreal.LinearColor(1.,.94,.83,1.));s.set_actor_label('Gunes')
    for k,v in dict(dynamic_shadow_distance_movable_light=11000.,dynamic_shadow_cascades=3,cascade_distribution_exponent=3.,contact_shadow_length=.035).items(): c.set_editor_property(k,v)
    hv=ea.spawn_actor_from_class(unreal.A9Sky,V(0.,0.,0.));hv.set_actor_label('Gok_ve_Hava');hv.set_editor_property('is_spatially_loaded',False);K_=[eal.load_asset(str(q).split('.')[0]) for d_ in('/Game/Florida/Hava','/Game/Florida/Ses') for q in eal.list_assets(d_,recursive=True)];hv.set_editor_property('keep',[k for k in K_ if k])
    for a in ea.get_all_level_actors():
        if isinstance(a,unreal.LandscapeStreamingProxy): a.set_editor_property('is_spatially_loaded',False)
    su=koy('/Engine/BasicShapes/Plane',308.,-308.,-1.2,ad='Lagun',s=24000.,mal=eal.load_asset(MS.get_path_name().split('.')[0]),carp=False);su.set_editor_property('is_spatially_loaded',False)
    yer=j_.load(open(KM+'yol/yer.json'));MYO={k:eal.load_asset('/Game/Florida/Materials/M_FL_'+v) for k,v in dict(Asfalt='Asfalt',Toprak='ToprakYol',Cizgi='Cizgi').items()}
    if not all(MYO.values()): R['hata'].append('yol malzemesi yok')
    for ad,(x,y,z) in yer.items():
        o=iceri(KM+'yol/%s.fbx'%ad,'MeseYolu/Yol',ad);z_=o.get_editor_property('nanite_settings');z_.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z_)
        for i,q in enumerate(o.get_editor_property('static_materials')): o.set_material(i,MYO[str(q.get_editor_property('imported_material_slot_name')).split('.')[0]])
        o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(o,False)
        a=koy(G+'MeseYolu/Yol/'+ad,x,y,z);a.static_mesh_component.set_cast_shadow(False);a.set_editor_property('is_spatially_loaded',False)
    R['yol']=len(yer)
    # bitki: model, katı mı, gölge, görüş (m)
    TUR=dict(Elm09=('SM_FLD_Elm09',True,True,800),Maple11=('SM_FLD_Maple11',True,True,800),Elm10=('SM_FLD_Elm10',True,True,800),Maple10=('SM_FLD_Maple10',True,True,800),Palm=('SM_FLD_Palmiye',True,True,1300),EsCim=('SM_ES_Cimen',False,False,32),EsUzun=('SM_ES_UzunOt',False,False,75),KumOt3=('SM_FLD_KumOt3',False,False,75),Egrelti=('SM_FLD_Egrelti',False,False,50),Palmetto1=('SM_FLD_Palmetto1',False,True,150),Palmetto2=('SM_FLD_Palmetto2',False,True,150),Cali2=('SM_FLD_Cali2',False,True,150),Cicek1=('SM_FLD_Cicek1',False,False,60),Ufuk=('SM_FLD_Mese0',False,False,0))
    AS={}
    for y in eal.list_assets('/Game/Florida',recursive=True):
        n=str(y).split('/')[-1].split('.')[0]
        if n.startswith('SM_'): AS.setdefault(n,str(y).split('.')[0])
    ham=open(KM+'bitki.bin','rb').read();p=0;R['bitki']={}
    while p<len(ham):
        ad,n=struct.unpack_from('<16sI',ham,p);ad=ad.rstrip(b'\\0').decode();p+=20;v=struct.unpack_from('<%df'%(5*n),ham,p);p+=20*n;m,kt,gl,uz=TUR[ad];o=eal.load_asset(AS[m]) if m in AS else None
        if not o: R['hata'].append('bitki modeli yok '+m);continue
        # göz önünde olmayan parça çizilmesin: 250 m'lik kareler ayrı katman olur
        KR={}
        for i in range(n): x,y,z,yw,b=v[5*i:5*i+5];KR.setdefault((int(x//250),int(y//250)) if ad!='Ufuk' else 0,[]).append(unreal.Transform(V(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,yw),V(b,b,b)))
        w=ea.spawn_actor_from_class(unreal.A9PlantField,V(0.,0.,0.));w.set_actor_label('MY_Bitki_'+ad);w.set_editor_property('is_spatially_loaded',False);R['bitki'][ad]=sum(w.lay(o,[],T_,kt,gl,uz*100) for T_ in KR.values())
    y=j_.load(open(KM+'yol.json'));u=y['uc']['yeni'];x0,y0=u['yer'];dx,dy=u['dis'];ps=ea.spawn_actor_from_class(unreal.PlayerStart,V((x0-dx*62)*100.,(y0-dy*62)*100.,250.),unreal.Rotator(0.,0.,math.degrees(math.atan2(-dy,-dx))));ps.set_actor_label('Baslangic')
    w_=iceri(KM+'ses/SW_MY_Muzik.wav','MeseYolu/Ses','SW_MY_Muzik')
    if w_: w_.set_editor_property('looping',False);eal.save_loaded_asset(w_,False)
    else: R['hata'].append('muzik yok')
    ws=ue.get_editor_world().get_world_settings();ws.set_editor_property('default_game_mode',unreal.A9FloridaMode);ws.set_editor_property('force_no_precomputed_lighting',True);ws.set_editor_property('kill_z',-100000.)
'''+_e[i:]
deg("D.get('en',60)","D.get('en',65)")
exec(compile(_e,'a9_my_kur_ic','exec'),globals())
