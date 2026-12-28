# BAY 3 (Unreal): yük kabul ve muayene atölyesi; a9_hg_kur.py ile aynı kurucu. Bina, A9Bay, ön beton; parseldeki bitkiler kalkar.   Rapor: Saved/A9_BA_Kur.json
#   py Tools/a9_kos.py a9_ba_kur.py      Yer ve neden: Bay3/yer.json, YERLESIM_DEFTERI.csv
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_BA_Kur'));exec(_k[_k.index('def koy(yol'):_k.index('def kur2()')])
import json,math,glob
HAR='/Game/Florida/UcKm/Harita/L_A9_Florida_3km';V=unreal.Vector;KSO=KF+'Bay3/';LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
exec('if 1:\n'+(_k[_k.index('    def ic_mal2('):_k.index("    MEV=ic_mal('M_YE_Esya'")]))
BY_AYRI=json.load(open(KSO+'yer.json'))
@adim('Atölyenin modelleri')
def _(): exec(compile(open(P+'Tools/a9_fl_bina.py',encoding='utf-8').read(),'a9_fl_bina','exec'),globals())
@adim('Elde tutulan eşyanın malzemesi')
def _():
    exec(compile(open(P+'Tools/a9_el_ortak.py',encoding='utf-8').read(),'a9_el_ortak','exec'),globals())
    for B9 in BY_AYRI.values(): el_mal(B9['ic'],B9)
@adim('Ay hazırlık panosu')
def _():      # a9_hp_pano.py: yüzü sahibin resmi; ışığını BAY 3'ün yansıma küresinden alır
    FH='Kasaba/Hazirlik';KH=KF+'Hazirlik/';TC=unreal.TextureCompressionSettings
    for ad,srgb,tc in(('T_HP_Esya',True,TC.TC_BC7),('T_HP_Kabart',False,TC.TC_BC7)):
        t=iceri(KH+ad+'.png',FH,ad)
        for k,v in dict(srgb=srgb,compression_settings=tc,max_texture_size=4096).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False)
    ME=el_mal('BA',BY_AYRI['Bay3'],'M_HP_Esya',FH,'T_HP_')
    m=MatF('M_HP_Lamba',FH,used_with_instanced_static_meshes=False);kd=[m.n('ScalarParameter',parameter_name=a_,default_value=.2,use_custom_primitive_data=True,primitive_data_index=i_) for i_,a_ in enumerate(('R9','G9','B9','Yanik'))];wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');vn=m.n('VertexNormalWS');uv=m.n('TextureCoordinate')
    m.cik(m.h('return float3(r,g,b)*.30;',r=kd[0],g=kd[1],b=kd[2]),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.14),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.6),'MP_SPECULAR')
    m.cik(m.h('float3 c=float3(r,g,b);float3 v=normalize(cam-wp),N=normalize(vn);float nv=saturate(dot(v,N));float d=length(uv-.5)*2.;float halka=.82+.18*sin(d*38.);float3 R=reflect(-v,N);float pc=smoothstep(.93,.985,dot(R,normalize(float3(.25,-.35,.9))));float3 sonuk=c*(.10+.10*nv)*halka+pc*.35+pow(1.-nv,4.)*.10;float3 yanik=(c*3.2+c.ggg*.0+float3(1.,.85,.6)*pow(saturate(1.-d*1.5),2.)*1.6)*halka;return (sonuk+yanik*k)*17000.;',r=kd[0],g=kd[1],b=kd[2],k=kd[3],wp=wp,cam=cam,vn=vn,uv=uv),'MP_EMISSIVE_COLOR');m.bit();eal.save_loaded_asset(m.m,False)
    for f in sorted(glob.glob(KH+'SM_HP_*.fbx')): ad=os.path.basename(f)[:-4];x=model(f,ad,FH,m.m if ad=='SM_HP_Lamba' else ME,ad=='SM_HP_Pano');R.setdefault('pano',[]).append(ad)
@adim('Atölyenin sesleri')
def _():
    for f in sorted(glob.glob(KF+'AgirKurtarma/gorev/ses/SW_AK_*.wav')):
        ad=os.path.basename(f)[:-4]
        if any(k in ad for k in('_Evi','Damga','FisOtur','UcDeger','Kalem','BayMotor','Cingirak')): w=iceri(f,'AgirKurtarma/Ses',ad);w.set_editor_property('looping',ad=='SW_AK_BayMotor');eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(ad)
def kur():
    if not le.load_level(HAR): R['hata'].append('harita acilmadi');return
    n=0
    for a in ea.get_all_level_actors():
        if str(a.get_actor_label()).startswith('Bay3'): ea.destroy_actor(a);n+=1
    R['eski']=n;kasaba_koy();say={}
    for a in ea.get_all_level_actors():      # binanın ve avlunun üstünde bitki durmaz
        if not isinstance(a,unreal.A9PlantField) or not str(a.get_actor_label()).startswith('FL_Bitki'): continue      # yapı alanlarına (AG_, RP_) dokunulmaz
        for m in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for X0,X1,Y0,Y1 in((73050.,75950.,-85300.,-82200.),):      # atölyenin parseli
                L=list(m.get_instances_overlapping_box(unreal.Box(V(X0,Y0,-2000.),V(X1,Y1,4000.)),True))
                if L: a.modify();m.modify();m.remove_instances(L);say[a.get_actor_label()]=say.get(a.get_actor_label(),0)+len(L)
    R['silinen_bitki']=say
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
        if '/Florida/' not in p.get_path_name(): R.setdefault('dokunulmayan',[]).append(p.get_name())
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
