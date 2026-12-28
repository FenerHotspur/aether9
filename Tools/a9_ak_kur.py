# AĞIR KURTARMA, Unreal'a kurulum: çekici (CK), alçak dorse (DS), F-1 ve arabası (F1) -> /Game/Florida/AgirKurtarma; menteşeler Content/Data/A9_<ek>.json.   Rapor: Saved/A9_AK.json
# Yalnız /Game/Florida/AgirKurtarma yazılır. Harita açılmaz; Ay ve Mars'a dokunulmaz.
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_AK'))
import json as j_,shutil
exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
KT=KF+'AgirKurtarma/';KU='AgirKurtarma';MM={};import sys as sy_;EKLER=[a for a in sy_.argv[1:] if a.isupper() and len(a)==2];TAK={k:v for k,v in dict(CK='cekici',DS='dorse',F1='f1',VN='vinc',VH='helikopter',KN='koni',MT='meteo').items() if not EKLER or k in EKLER};JS={k:j_.load(open(KT+'%s/A9_%s.json'%(v,k))) for k,v in TAK.items()}
@adim('Malzemeler')
def _():
    TC=unreal.TextureCompressionSettings
    def dk(ad,sr,b):
        t=iceri(KT+'doku/%s.png'%ad,KU+'/Doku',ad)
        for k,v in dict(srgb=sr,compression_settings=TC.TC_BC7,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);return t
    KAD,YZ,LV=dk('T_CK_Kadran',True,2048),dk('T_CK_Yazi',False,2048),dk('T_CK_Levha',True,2048);SI=(.055,.055,.050)
    for n in sorted({m for J in JS.values() for m in J['_']['mal']}):
        a={'CK_':'Ck','F1_':'F1','MP_':'','VN_':'Vn','VH_':'Vh','MT_':'Mt'}[n[:3]]+n[3:]
        if a in('Cam','FarCam','GostergeCam','CkKadran','VnKadran','VhKadran','VhYazi'): continue
        y_=G+KU+'/Malzeme/M_AK_'+a      # yalnız bir araç kurulurken ortak malzeme yeniden derlenmez
        if EKLER and eal.does_asset_exist(y_): MM[n]=eal.load_asset(y_);continue
        try: MM[n]=arac_mal(a,KU+'/Malzeme',on='M_AK_',sablon=[dict(t=LV,yon='ON',xc=0.,zc=79.2,w=93.,h=24.)] if a=='CkLevha' else [dict(t=YZ,kan='g',yon='Y',xc=4.,zc=163.,w=74.,h=37.,renk=SI)] if a=='CkKrem' else ())
        except Exception: R['hata'].append(a+' '+traceback.format_exc()[-500:])
    for s in ('LR' if 'CK' in TAK else ''): MM['Kapi_'+s]=arac_mal('CkKrem_'+s,KU+'/Malzeme',on='M_AK_',sablon=[dict(t=YZ,kan='r',yon=s,xc=-42.,zc=-2.,w=62.,h=31.,renk=SI)])
    for a,k in(('Cam',dict(toz=.12)),('FarCam',dict(ton=(.8,.8,.76),dolu=.10,toz=.12)),('GostergeCam',dict(toz=.03,dolu=.0))): MM['MP_'+a]=arac_cam(a,KU+'/Malzeme',on='M_AK_',**k)
    if 'VN' in TAK: VKA=dk('T_VN_Kadran',True,1024)
    for ka_,tx_ in (('CK_Kadran',KAD),)+((('VN_Kadran',VKA),) if 'VN' in TAK else ())+((('VH_Kadran',dk('T_VH_Kadran',True,2048)),) if 'VH' in TAK else ()):
     m=MatF({'CK_Kadran':'M_AK_Kadran','VN_Kadran':'M_AK_VnKadran','VH_Kadran':'M_AK_VhKadran'}[ka_],KU+'/Malzeme');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');vc=m.n('VertexColor');s=m.n('TextureSample',texture=tx_);yk=m.n('ScalarParameter',parameter_name='Yanik',default_value=0.,use_custom_primitive_data=True,primitive_data_index=1);c=m.h('return s.rgb;',s=(s,'RGBA'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.6),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw,yan='am*=lerp(.45,1.,vc.g)*2.6;yan_+=c*float3(1.15,.92,.50)*yk1*.9;',vc=vc,yk1=yk);m.bit();eal.save_loaded_asset(m.m,False);MM[ka_]=m.m
    if 'VH' in TAK:      # yazılar: yalnız harfler çizilir, altındaki boya görünür
        t9=dk('T_VH_Yazi',False,2048);m=MatF('M_AK_VhYazi',KU+'/Malzeme',blend_mode=unreal.BlendMode.BLEND_MASKED);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');vc=m.n('VertexColor');s=m.n('TextureSample',texture=t9,sampler_type=ALIN);yk=m.n('ScalarParameter',parameter_name='Yanik',default_value=0.,use_custom_primitive_data=True,primitive_data_index=1)
        c=m.h('return float3(.56,.54,.47);',s=(s,'R'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.6),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');m.cik(m.h('return s;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,s=(s,'R')),'MP_OPACITY_MASK');isikla(m,c,wp,cam,nw,yan='am*=lerp(.45,1.,vc.g)*1.6;yan_+=c*float3(1.15,.55,.30)*yk1*.9;',vc=vc,yk1=yk);m.bit();eal.save_loaded_asset(m.m,False);MM['VH_Yazi']=m.m
@adim('Modeller')
def _():
    sm_=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['model']={}
    for ek,J in JS.items():
        for ad in J:
            if ad=='_': continue
            n_='SM_%s_%s'%(ek,ad);o=iceri(KT+'%s/%s.fbx'%(TAK[ek],n_),KU,n_)
            if not o: R['hata'].append('model yok '+n_);continue
            z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
            for i,q in enumerate(o.get_editor_property('static_materials')):
                n=str(q.get_editor_property('material_slot_name'));x=MM.get(ad) if ad in('Kapi_L','Kapi_R') and n=='CK_Krem' else MM.get(n)
                if x: o.set_material(i,x)
                else: R['hata'].append('malzeme yok %s %s'%(n_,n))
            uc=J[ad]['ucgen'];L=((1.,1.),(.45,.42),(.16,.17),(.05,.06)) if uc>25000 else ((1.,1.),(.40,.16),(.12,.06),(.03,.02)) if uc>6000 else ((1.,1.),(.45,.14),(.15,.05)) if uc>1500 else None
            if L:
                try: sm_.set_lods(o,unreal.EditorScriptingMeshReductionOptions(False,[unreal.EditorScriptingMeshReductionSettings(*q) for q in L]))
                except Exception as e: R['hata'].append('LOD %s %s'%(n_,str(e)[:90]))
            sm_.remove_collisions(o);eal.save_loaded_asset(o,False);R['model'][n_]=[uc,[sm_.get_number_verts(o,i) for i in range(sm_.get_lod_count(o))]]
        shutil.copyfile(KT+'%s/A9_%s.json'%(TAK[ek],ek),P+'Content/Data/A9_%s.json'%ek)
@adim('Sesler')
def _():
    import glob as g2
    for f in g2.glob(KT+'ses/SW_CK_*.wav')+g2.glob(KT+'ses/SW_VH_*.wav'):
        w=iceri(f,KU+'/Ses',os.path.basename(f)[:-4])
        if os.path.basename(f)[6:-4] in('Motor_0','Motor_1','Motor_2','Motor_3','Zil','Isitici','FanHava','Pala','Turbin','Kuyruk','Vinc'): w.set_editor_property('looping',True)
        eal.save_loaded_asset(w,False);R['ses']=R.get('ses',0)+1
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
