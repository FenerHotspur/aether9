# BAKKAL (Unreal): Ortega's Grocery, kasabanın 2. binası; a9_so_kur.py ile aynı kurucu.  Rapor: Saved/A9_BK_Kur.json      Yer ve neden: Bakkal/yer.json, KASABA_YERLESIM.md
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_BK_Kur'));exec(_k[_k.index('def koy(yol'):_k.index('def kur2()')])
import json,math,glob,textwrap
HAR='/Game/Florida/UcKm/Harita/L_A9_Florida_3km';V=unreal.Vector;KSO=KF+'Bakkal/';LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
exec(textwrap.dedent(_k[_k.index('    def ic_mal2('):_k.index("    MEV=ic_mal('M_YE_Esya'")]))
BY_AYRI=json.load(open(KSO+'yer.json'));KG={}
@adim('Bakkalın modelleri')
def _(): exec(compile(open(P+'Tools/a9_fl_bina.py',encoding='utf-8').read(),'a9_fl_bina','exec'),globals())
@adim('Bakkalın sesleri ve kâğıdı')
def _():
    for f in sorted(glob.glob(P+'Kaynak_Varliklar/08_Ses/Ev/SW_BK_*.wav')): w=iceri(f,'Ses',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(w.get_name())
    for ad in('Veresiye',):
        t=iceri(KSO+'T_SO_K_%s.png'%ad,'Kasaba/Bakkal','T_SO_K_'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);m=MatF('M_SO_K_'+ad,'Kasaba/Bakkal');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition')
        uv=m.h('return float2(.5-lp.y/100.,.5-lp.z/100.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,lp=lp);s=m.n('TextureSample',texture=t);mel.connect_material_expressions(uv,'',s,'UVs')
        # oda içinde durur: açık göğün ışığını değil, odanın lambasını alır
        c=m.h('return lp.x>49.?s.rgb*.86:float3(.42,.40,.34);',lp=lp,s=(s,'RGB'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.88),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw,yan='am*=.22;yan_=c*float3(1.,.93,.80)*.30;');m.bit();eal.save_loaded_asset(m.m,False);KG[ad]=m.m
def kur():
    if not le.load_level(HAR): R['hata'].append('harita acilmadi');return
    ESKI={'Bakkal','Bakkal_BkEv','Bakkal_BkYol','Bakkal_BkOnYol','Bakkal_Cam','Bakkal_IcCam','SO_Veresiye'};n=0
    for a in ea.get_all_level_actors():
        if a.get_actor_label() in ESKI: ea.destroy_actor(a);n+=1
    R['eski']=n;kasaba_koy();B=BY_AYRI['Bakkal'];ya=math.radians(B['yaw'])
    def dun(x,y,z): X,Y_=x,-y;return V((B['x']+X*math.cos(ya)-Y_*math.sin(ya))*100.,(B['y']+X*math.sin(ya)+Y_*math.cos(ya))*100.,(B['z']+z)*100.)
    # veresiye defteri tezgâhın müşteri yanında asılı durur: kasanın önü, -X yüzü okuyana bakar
    for ad,p,don,en,boy in(('Veresiye',(2.515,-.10,.62),180.,24.,33.),):
        a=ea.spawn_actor_from_class(unreal.A9Paper,dun(*p),unreal.Rotator(0.,0.,B['yaw']+don));a.set_actor_scale3d(V(.003,en/100.,boy/100.));a.set_editor_property('size',unreal.Vector2D(en,boy));a.set_editor_property('face',KG[ad]);a.set_actor_label('SO_'+ad);a.set_editor_property('is_spatially_loaded',False)
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
        if '/Florida/' not in p.get_path_name(): R.setdefault('dokunulmayan',[]).append(p.get_name())
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
