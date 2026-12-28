# EARL'ÜN ÇİFTLİĞİ (Unreal): vinççinin evi, kulübesi, kümesi, bostanı ve toprak yolu; a9_hg_kur.py ile aynı kurucu.   Rapor: Saved/A9_CV_Kur.json
#   py Tools/a9_kos.py a9_cv_kur.py      Yer ve neden: Ciftlik/yer.json, YERLESIM_DEFTERI.csv
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_CV_Kur'));exec(_k[_k.index('def koy(yol'):_k.index('def kur2()')])
import json,math,glob
HAR='/Game/Florida/UcKm/Harita/L_A9_Florida_3km';V=unreal.Vector;KSO=KF+'Ciftlik/';LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
exec('if 1:\n'+(_k[_k.index('    def ic_mal2('):_k.index("    MEV=ic_mal('M_YE_Esya'")]))
BY_AYRI=json.load(open(KSO+'yer.json'))
@adim('Çiftliğin modelleri')
def _(): exec(compile(open(P+'Tools/a9_fl_bina.py',encoding='utf-8').read(),'a9_fl_bina','exec'),globals())
@adim('Oyunun oynattığı parçalar')
def _():
    E9=unreal.load_asset(G+'Kasaba/Ciftlik/M_FL_CvBahce')
    for d in('CvTulumbaKol','CvYemKova','CvTelKapi','CvKapiArka'): model(KSO+'SM_FL_%s.fbx'%d,'SM_FL_'+d,'Kasaba/Ciftlik',E9,False)
    # bostan ve tavuklar (a9_cv_canli.py): bitkinin ışığı ve rüzgârı ağaçlarınkiyle aynı malzemeden kopyadır
    FY='Kasaba/Ciftlik'
    for ad in('T_CV_Bostan','T_CV_Tavuk','T_CV_Meyve'):
        t=iceri(KSO+ad+'.png',FY,ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False)
    ham=_k[_k.index("    global MBI,MCI;F1="):];ham=ham[ham.index('F1='):ham.index('MBI=m.m')]
    b=_k[_k.index("    global MBI,MCI;F1="):];b=b[b.index('F1='):b.index('MBI=m.m')];b=b.replace("eal.load_asset(ESK+'Textures/T_KB_Bitki')","unreal.load_asset(G+'Kasaba/Ciftlik/T_CV_Bostan')").replace("MatF('M_FL_Bitki','Bitki'","MatF('M_CV_Bostan','Kasaba/Ciftlik'").replace('lerp(saturate(uv.x*5./9.),1.,kb)','lerp(saturate(uv.x*4.+.22),1.,kb)').replace('min(h*h*9.,h*16.)','min(h*h*70.,h*16.)')
    assert "M_CV_Bostan" in b and 'uv.x*4.' in b and 'h*h*70.' in b
    y9=dict(globals());y9['F1']=F1;exec('if 1:\n    '+b,y9);MB=unreal.load_asset(G+'Kasaba/Ciftlik/M_CV_Bostan');model(KSO+'SM_CV_Bostan.fbx','SM_CV_Bostan',FY,MB,False)
    # portakal ağaçları (a9_cv_meyve.py): aynı malzeme, kendi atlası; küçük ağaç, az sallanır
    b=ham.replace("eal.load_asset(ESK+'Textures/T_KB_Bitki')","unreal.load_asset(G+'Kasaba/Ciftlik/T_CV_Meyve')").replace("MatF('M_FL_Bitki','Bitki'","MatF('M_CV_Meyve','Kasaba/Ciftlik'").replace('min(h*h*9.,h*16.)','min(h*h*1.2,h*2.2)');assert 'M_CV_Meyve' in b and 'h*h*1.2' in b
    exec('if 1:\n    '+b,y9);model(KSO+'SM_CV_Meyve.fbx','SM_CV_Meyve',FY,unreal.load_asset(G+'Kasaba/Ciftlik/M_CV_Meyve'),False)
    m=MatF('M_CV_Tavuk',FY,used_with_instanced_static_meshes=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');s=m.n('TextureSample',texture=unreal.load_asset(G+'Kasaba/Ciftlik/T_CV_Tavuk'));c=m.h('return max(s.rgb*1.04,0.);',s=(s,'RGB'))
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.62),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.28),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False)
    for ad in('Tavuk','TavukBoyun','TavukBacak','Horoz','HorozBoyun','HorozBacak'): model(KSO+'SM_CV_%s.fbx'%ad,'SM_CV_'+ad,FY,m.m,False)
    # sineklik teli: ışığın üçte birini tutar; eğik bakınca koyulaşır
    m=MatF('M_CV_Tel',FY,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');vn=m.n('VertexNormalWS')
    m.cik(m.h('return float3(0.,0.,0.);'),'MP_EMISSIVE_COLOR');m.cik(m.h('float nv=abs(dot(normalize(wp-cam),normalize(vn)));return 1.-pow(.80,1./max(nv,.12));',F1,wp=wp,cam=cam,vn=vn),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False);model(KSO+'SM_FL_CvTel.fbx','SM_FL_CvTel',FY,m.m,False)
    t=eal.load_asset('/Game/Florida/UcKm/Zemin/T_FL3_Zemin');O={k:t.get_editor_property(k) for k in('srgb','compression_settings','max_texture_size','address_x','address_y','mip_gen_settings','lod_group','filter')}
    t=iceri(KF+'T_FL3_Zemin_Ciftlik.png','UcKm/Zemin','T_FL3_Zemin')
    for k,v in O.items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False)
@adim('Elde tutulan eşyalar')
def _():
    # odanın malzemesinin kopyası; tek fark: ışık haritası yerine odanın yansıma küresinin en yumuşak basamağından, yüzün baktığı yönden okunan ışık. Eşya nereye giderse oranın yönlü ışığını alır.
    global b_
    FY='Kasaba/Ciftlik';Y=BY_AYRI['Ciftlik']['yansi'];b_=_k[_k.index('    def ic_mal2('):_k.index("    MEV=ic_mal('M_YE_Esya'")]
    i=b_.index("L=m.h('''float w,h;");j=b_.index("La=m.h('return x.a;'")
    Y_="""float2 c=float2(.5-atan2(q.y,abs(q.x)+abs(q.y)<1e-4?1e-3:q.x)*.15915494,acos(clamp(q.z,-1.,1.))*.31830989);float3 g=t.SampleLevel(tSampler,c,5.5).rgb,l=y.SampleLevel(tSampler,c,5.5).rgb;g=g*g*2.;l=l*l*2.;
float2 d=(wp.xy-ey.xy)*.01;float2 p=float2(d.x*en.x+d.y*en.y,d.x*en.y-d.y*en.x);float ic=step(-5.3,p.x)*step(p.x,5.3)*step(-3.75,p.y)*step(p.y,3.75);float Eg=lerp(1.1+.7*saturate(q.z),dot(g,float3(.3,.59,.11))/.55,ic),El=dot(l,float3(.3,.59,.11))/.55*ic;return float4(pow(max(Eg,1e-5)*2.,.25),0.,0.,pow(max(El,1e-5)*.25,.25));"""
    yeni="wp9=m.n('WorldPosition');vg9=m.n('VertexNormalWS');vq=lambda ad,v=(0.,0.,0.,0.):m.n('VectorParameter',parameter_name=ad,default_value=unreal.LinearColor(*v));ey9,en9=vq('EvYer'),vq('EvYon',(1.,0.,0.,0.));q9=m.h('float3 n=normalize(v);return float3(n.x*en.x+n.y*en.y,n.x*en.y-n.y*en.x,n.z);',unreal.CustomMaterialOutputType.CMOT_FLOAT3,v=vg9,en=en9);L=m.h(%r,unreal.CustomMaterialOutputType.CMOT_FLOAT4,t=m.n('TextureObject',texture=D2['YansiGun'],sampler_type=LIN),y=m.n('TextureObject',texture=D2['YansiLamba'],sampler_type=LIN),q=q9,wp=wp9,ey=ey9,en=en9);"%Y_
    b_=(b_[:i]+yeni+b_[j:]).replace('def ic_mal2(','def ic_mal_el(');exec('if 1:\n'+b_,globals())
    D2={k:unreal.load_asset(G+FY+'/T_CV_'+k) for k in('Esya','Kabart','Isik','YansiGun','YansiLamba')};assert all(D2.values()),D2
    ME=ic_mal_el('M_CV_El',FY,D2,Y.get('la','l0'),'float bz=0.;float fr=0.;',Y['kutu'],Y['yer'],Y.get('asin',''),Y.get('kabart',1.),Y.get('mat',0.))
    ES=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);SH=unreal.ScriptCollisionShapeType
    for ad,sk in(('Top',SH.SPHERE),('Domates',SH.SPHERE),('Tabak',SH.NDOP26),('Catal',SH.BOX),('Konserve',SH.NDOP26),('Tuzluk',SH.NDOP26),('Cekic',None),('Odun',SH.NDOP26)):
        x=model(KSO+'SM_CV_E_%s.fbx'%ad,'SM_CV_E_'+ad,FY,ME,False);ES.remove_collisions(x)
        if sk is None: ES.set_convex_decomposition_collisions(x,4,16,100000)
        else: ES.add_simple_collisions(x,sk)
        x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX);eal.save_loaded_asset(x,False);R.setdefault('esya',[]).append([ad,ES.get_simple_collision_count(x),ES.get_convex_collision_count(x)])
    m=MatF('M_FL_EsyaGolge','Kasaba',blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT);uv=m.n('TextureCoordinate');k9=m.n('ScalarParameter',parameter_name='Koyu',default_value=.6,use_custom_primitive_data=True,primitive_data_index=0)
    m.cik(m.h('return float3(0.,0.,0.);'),'MP_EMISSIVE_COLOR');m.cik(m.h('float r=length(uv-.5)*2.;float a=saturate(1.-r);return k*a*a*(3.-2.*a);',F1,uv=uv,k=k9),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False)
    for f in sorted(glob.glob(P+'Kaynak_Varliklar/08_Ses/Ev/SW_FL_Vur*.wav')+glob.glob(P+'Kaynak_Varliklar/08_Ses/Ev/SW_FL_El*.wav')): w=iceri(f,'Ses',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False)
@adim('Çiftliğin sesleri')
def _():
    for f in sorted(glob.glob(KF+'AgirKurtarma/gorev/ses/SW_AK_*.wav')):
        ad=os.path.basename(f)[:-4]
        if any(k in ad for k in('_Cv','_Earl','Demlik','Kapak','Dugme')): w=iceri(f,'AgirKurtarma/Ses',ad);w.set_editor_property('looping',ad in('SW_AK_CvGaz','SW_AK_Demlik'));eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(ad)
def kur():
    if not le.load_level(HAR): R['hata'].append('harita acilmadi');return
    n=0
    for a in ea.get_all_level_actors():
        if str(a.get_actor_label()).startswith('Ciftlik'): ea.destroy_actor(a);n+=1
    R['eski']=n;kasaba_koy();Y9=BY_AYRI['Ciftlik'];koy(G+'Kasaba/Ciftlik/SM_CV_Bostan',Y9['x'],Y9['y'],Y9['z'],Y9['yaw'],'Ciftlik_Bostan',carp=False);koy(G+'Kasaba/Ciftlik/SM_CV_Meyve',Y9['x'],Y9['y'],Y9['z'],Y9['yaw'],'Ciftlik_Meyve',carp=False);a9=koy(G+'Kasaba/Ciftlik/SM_FL_CvTel',Y9['x'],Y9['y'],Y9['z'],Y9['yaw'],'Ciftlik_Tel',carp=False);a9.static_mesh_component.set_cast_shadow(False);say={}
    for a in ea.get_all_level_actors():      # binanın ve avlunun üstünde bitki durmaz
        if not isinstance(a,unreal.A9PlantField) or not str(a.get_actor_label()).startswith('FL_Bitki'): continue      # yapı alanlarına (AG_, RP_) dokunulmaz
        for m in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for X0,X1,Y0,Y1 in((-58100.,-53700.,-82000.,-78300.),(-56450.,-56150.,-92800.,-82000.),(-49500.,-46600.,-92700.,-89200.),(-34600.,-30900.,-106200.,-103200.),(-39900.,-36100.,-119100.,-115200.)):      # evin avlusu, kümes, bostan, kulübe, tulumba; toprak yol; üç komşunun evi ve ağzı
                L=list(m.get_instances_overlapping_box(unreal.Box(V(X0,Y0,-2000.),V(X1,Y1,4000.)),True))
                if L: a.modify();m.modify();m.remove_instances(L);say[a.get_actor_label()]=say.get(a.get_actor_label(),0)+len(L)
    R['silinen_bitki']=say
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
        if '/Florida/' not in p.get_path_name(): R.setdefault('dokunulmayan',[]).append(p.get_name())
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
