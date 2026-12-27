# YENİ EARTH BASE haritasını kurar: /Game/Florida/Maps/L_A9_Florida (World Partition). Eski haritalara dokunmaz.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_fl_kur.py"      (-ExecutePythonScript KULLANMA: betik bitince düzenleyiciyi kapatır, adımlar yarıda kalır)      Rapor: Saved/A9_FL_Kur.json
import unreal,traceback
# KORUMA (sahibin kuralı, 27 Aralık 2026 14:25): Ay ve Mars salt okunur. Bu betik yalnız /Game/Florida altına yazar; eski kurucuları çalıştırmaz, eski haritayı açmaz.
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read()
exec(_e[:_e.index('# ------------------------------------------------ dokular')].replace('A9_Kur_Izler','A9_FL_Izler').replace('A9_ER_Kur','A9_FL_Kur').replace("G='/Game/Aether9/EarthReturn/'","G='/Game/Florida/'"))
exec(_e[_e.index("E=unreal;M3="):_e.index("def mi(ad,kl,ebeveyn")]);TOHUM=False;ZORLA=set()
_m=open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read();exec([l for l in _m.split('\n') if l.startswith('GUR=')][0])      # gürültü işlevi: yalnız metin
_x=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read();exec([l for l in _x.split('\n') if l.startswith('HAVA=')][0])
MPC=unreal.load_asset('/Game/Aether9/EarthReturn/Data/MPC_EarthReturn')                                                   # yalnız okunur
HAR='/Game/Florida/Maps/L_A9_Florida';KF=P+'Kaynak_Varliklar/Florida/';ESK='/Game/Aether9/EarthSide/';ea=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);le=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);ue=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
cmd=lambda c: unreal.SystemLibrary.execute_console_command(ue.get_editor_world(),c)
GUNES=75000.                                                                       # eski dünyanın güneşi (A9_Demo_Kokpit.umap dosyasından okundu)
@adim('Zemin malzemesi')
def _():
    global MZ,MS
    t=iceri(KF+'T_FL_Maske.png','Textures','T_FL_Maske')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=True,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);T_={n:eal.load_asset(ESK+'Textures/T_EV_'+n) for n in('Cim','Saman','Cakil')}
    for n,v in T_.items():
        if not v: raise RuntimeError('doku yok '+n)
    m=Mat('M_FL_Zemin','Materials');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
    def uvd(tex,bol): 
        s=m.n('TextureSample',texture=tex);u=m.h('return wp.xy/%.1f;'%bol,unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',s,'UVs');return s
    mk=m.n('TextureSample',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);u=m.h('return (wp.xy*.01-float2(-700.,-1500.))/2017.;',unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',mk,'UVs')
    s1,s2,s3,s4,s5=uvd(T_['Cim'],310.),uvd(T_['Cim'],1370.),uvd(T_['Saman'],420.),uvd(T_['Cakil'],340.),uvd(T_['Cakil'],1810.)
    c=m.h(GUR+"""float g1=q.b(float3(wp.xy*.00042,1.)),g2=q.b(float3(wp.xy*.0031,4.)),g3=q.n(float3(wp.xy*.021,9.));float uz=saturate(length(wp-cam)/9000.);
float3 ci=lerp(a.rgb,b.rgb*1.05,.25+.55*uz)*float3(1.70,1.78,1.22)*(.72+.56*g2);ci=lerp(ci,dot(ci,float3(.4,.4,.4))*float3(1.35,1.12,.62),smoothstep(.52,.74,g1*.7+g3*.3)*(1.-.65*k.g)*.75);ci*=lerp(1.,float3(.86,1.04,.80),k.g*.6);
float3 ku=s.rgb*float3(1.10,1.02,.70)*(.70+.5*g2);ci=lerp(ci,ku,saturate(k.b*smoothstep(.38,.62,g2*.6+g3*.4))*.8);
float3 to=lerp(d.rgb,e.rgb,uz*.6)*float3(1.02,.94,.78)*(.80+.3*g2);ci=lerp(ci,to,smoothstep(.30,.62,k.r+(g3-.5)*.45));
float z=wp.z*.01;float kum=max(smoothstep(-.35,-.75,z+(g2-.5)*.5),smoothstep(90000.,93500.,wp.x+(g2-.5)*2600.));float3 su=lerp(d.rgb,e.rgb,.5);su=dot(su,.3333)*float3(1.62,1.50,1.26)*(.86+.22*g2);su*=lerp(1.,.62,smoothstep(-.75,-1.15,z));ci=lerp(ci,su,saturate(kum));return max(ci,0.);""",wp=wp,cam=cam,a=(s1,'RGBA'),b=(s2,'RGBA'),s=(s3,'RGBA'),d=(s4,'RGBA'),e=(s5,'RGBA'),k=(mk,'RGB'))
    m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.92),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.06),'MP_SPECULAR')
    m.cik(m.h(HAVA+'am=lerp(float3(.44,.47,.44)*(.55+.45*nw.z),float3(.030,.040,.070),Safak.x);return (c*(am+float3(.15,.14,.06)*(1.-Safak.x))*T+pus*(1.-T)*.92)*Nit.x;',c=c,wp=wp,cam=cam,nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit();MZ=m.m
    m=Mat('M_FL_Su','Materials',two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time')
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.12),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.35),'MP_SPECULAR')
    dal='float2 p=wp.xy*.01;float ya=saturate(1.-length(wp-cam)/60000.);float2 e=0.;float2 y[5]={float2(.9,.43),float2(-.5,.86),float2(.2,-.98),float2(-.97,-.2),float2(.7,-.71)};float l[5]={7.3,4.1,2.3,1.1,.53};float a[5]={.030,.028,.024,.018,.012};for(int i=0;i<5;i++){float k=6.283/l[i];float f=dot(p,y[i])*k-t*sqrt(9.81*k);e+=y[i]*k*l[i]*a[i]*.16*cos(f);}float3 n=normalize(float3(-e*ya,1.));'
    m.cik(m.h(dal+'return n;',wp=wp,cam=cam,t=tm),'MP_NORMAL') if False else None
    m.cik(m.h('return float3(.020,.060,.068);',wp=wp),'MP_BASE_COLOR')
    m.cik(m.h(HAVA.replace('nw.z','1.')+dal+'float3 v=normalize(cam-wp);float fr=.02+.98*pow(1.-saturate(dot(n,v)),5.);float3 r=reflect(-v,n);float3 gk=lerp(float3(.62,.72,.82),float3(.16,.33,.66),saturate(r.z*1.6));float3 su=lerp(float3(.055,.165,.170),float3(.030,.095,.130),smoothstep(0.,40000.,wp.x-100000.));float pa=pow(saturate(dot(r,normalize(SunDir.xyz))),420.)*9.;return ((su*(1.-fr)+gk*fr+pa*float3(1.,.94,.82))*T+pus*(1.-T)*.92)*lerp(1.,.06,Safak.x)*Nit.x;',wp=wp,cam=cam,t=tm,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR');m.bit();MS=m.m
D=dict(faz=0,bek=0.)
def kur1():
    if eal.does_asset_exist(HAR): R['not']='harita vardi, yeniden kuruluyor';unreal.EditorLoadingAndSavingUtils.new_blank_map(False);eal.delete_directory('/Game/Florida/Maps')
    ok=le.new_level(HAR,True);R['harita']=bool(ok);w=ue.get_editor_world();R['dunya']=w.get_path_name()
    cmd('a9.FlArazi %sarazi.r16 2017 -70000 -150000 15 %s'%(KF,MZ.get_path_name()))
def koy(yol,x,y,z=0.,yaw=0.,ad=None,s=1.,mal=None,carp=True):
    o=eal.load_asset(yol);a=ea.spawn_actor_from_object(o,unreal.Vector(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,yaw))
    if not a: R['hata'].append('konamadi '+yol);return None
    a.set_actor_label(ad or yol.split('/')[-1]);c=a.static_mesh_component;c.set_mobility(unreal.ComponentMobility.STATIC)
    if s!=1.: a.set_actor_scale3d(unreal.Vector(s,s,1.))
    if mal: c.set_material(0,mal)
    if not carp: c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return a
def kati(yol):      # gerçek üçgenleri çarpışma olan kopya: asıl varlığa dokunulmaz; yalnız geometri çoğalır, dokular ve malzemeler ortaktır
    ad=yol.split('/')[-1];y='/Game/Florida/Modeller/'+ad
    if not eal.does_asset_exist(y):
        if not eal.duplicate_asset(yol,y): R['hata'].append('kopya olmadi '+yol);return yol
        R.setdefault('kati',[]).append(yol)
    o=eal.load_asset(y);b=o.get_editor_property('body_setup')
    if b and b.get_editor_property('collision_trace_flag')!=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE: b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(o,False)
    return y
def kur2():
    s=ea.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,20000),unreal.Rotator(0.,-56.,35.));c=s.light_component;c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_intensity(GUNES);c.set_light_color(unreal.LinearColor(1.,.94,.83,1.));s.set_actor_label('Gunes')
    for k,v in dict(dynamic_shadow_distance_movable_light=11000.,dynamic_shadow_cascades=3,cascade_distribution_exponent=3.,contact_shadow_length=.035).items(): c.set_editor_property(k,v)
    PL='/Engine/BasicShapes/Plane';koy(PL,308.,-492.,-1.2,ad='Deniz',s=90.,mal=MS,carp=False)
    M=ESK+'Meshes/'
    YO=kati(M+'SM_EV_Yol');n=0;y=66.
    while y>-1236.: koy(YO,47.25,y,.0,ad='Yol_%03d'%n);y-=24.;n+=1
    R['yol']=n
    ps=ea.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(4300.,-20000.,150.),unreal.Rotator(0.,0.,-90.));ps.set_actor_label('Baslangic')
    for r,x,y,yaw in((3,50.5,-206.,-90.),(0,43.6,-176.,-90.),(8,43.6,-160.,-90.)):
        a=ea.spawn_actor_from_class(unreal.A9Car,unreal.Vector(x*100.,y*100.,150.),unreal.Rotator(0.,0.,yaw));a.set_editor_property('ride',r);a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_%d'%r)
    if os.path.exists(P+'Saved/a9_fl_sinama.txt'):      # 1. aşama sınaması: ışığı önceden pişmiş üç yapı World Partition haritasında; 2. aşamada kaldırılır
        import struct;_h=open(KF+'arazi.r16','rb').read();yz=lambda x,y:(struct.unpack_from('<H',_h,2*(int(y+1500)*2017+int(x+700)))[0]-32768)/128.*.15
        for n,x,y,yaw in(('SM_DV_EvA',84.,-214.,0.),('SM_MH_Oda',84.,-248.,0.),('SM_BA_Oda',84.,-276.,0.)): koy(M+n,x,y,yz(x,y)+.12,yaw,'Sinama_'+n)
        R['sinama']=[round(yz(84.,y),2) for y in(-214.,-248.,-276.)]
    ws=ue.get_editor_world().get_world_settings();ws.set_editor_property('default_game_mode',unreal.A9FloridaMode);ws.set_editor_property('force_no_precomputed_lighting',True);ws.set_editor_property('kill_z',-100000.)
def arazi_var(): return any(isinstance(a,unreal.LandscapeStreamingProxy) for a in ea.get_all_level_actors())
def tik(dt):
    if D.get('ic'): return      # kaydetme penceresi yeni kare çalıştırır: iç içe çağrı düzenleyiciyi kilitler
    D['ic']=True
    try: adimla(dt)
    finally: D['ic']=False
def adimla(dt):
    try:
        D['bek']-=min(dt,.1)      # uzun bir karede adımlar üst üste binmesin
        if D['bek']>0: return
        if D['faz']==1 and not arazi_var():
            D['say']=D.get('say',0)+1;D['bek']=1.
            if D['say']>240: raise RuntimeError('arazi kurulmadi')
            return
        f=D['faz'];D['faz']+=1;R['faz']=f;kaydet()
        if f==0: kur1();D['bek']=12.      # (a9.FlArazi sonraki karede çalışır)
        elif f==1:
            kur2()
            for m in(MZ,MS): eal.save_loaded_asset(m,False)
            D['bek']=20.
        elif f==2: 
            K_=[x for x in list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())];ic=[x for x in K_ if '/Florida/' in str(x.get_path_name())];R['dokunulmayan']=[str(x.get_path_name()) for x in K_ if x not in ic][:40]      # Florida dışındaki kirli paket KAYDEDİLMEZ
            R['kayit']=bool(unreal.EditorLoadingAndSavingUtils.save_packages(ic,True));R['kaydedilen']=len(ic);D['bek']=6.
        elif f==3: R['kirli']=[str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()][:9];R['aktor']=len(ea.get_all_level_actors());R['arazi_parca']=sum(isinstance(a,unreal.LandscapeStreamingProxy) for a in ea.get_all_level_actors());R['bitti']=True;kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
    except Exception: R['hata'].append(traceback.format_exc()[-1500:]);kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
HH=unreal.register_slate_post_tick_callback(tik)
