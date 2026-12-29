# RADYOLAR (Unreal): Tools/a9_radyo_yap.py'nin modelleri; her odada o odanın ışığını alan malzemeyle (a9_el_ortak.py).   Rapor: Saved/A9_RA_Kur.json
#   py Tools/a9_kos.py a9_radyo_kur.py      Oyunda AA9House kurar: M_<KOD>_FrKrem / M_<KOD>_FrCeviz varsa o radyo görünür.
import unreal,traceback,json,os,glob
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_RA_Kur'))
LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;FR='RadyoAlici';KR=KF+'RadyoAlici/'
exec('if 1:\n'+(_k[_k.index('    def ic_mal2('):_k.index("    MEV=ic_mal('M_YE_Esya'")]))
@adim('Dokular')
def _():
    for a in('Ceviz','Krem','Telsiz'):
        for b in('Esya','Kabart'):
            t=iceri(KR+'T_FR_%s_%s.png'%(a,b),FR,'T_FR_%s_%s'%(a,b))
            for k,v in dict(srgb=b=='Esya',compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
            eal.save_loaded_asset(t,False)
@adim('Malzemeler')
def _():
    exec(compile(open(P+'Tools/a9_el_ortak.py',encoding='utf-8').read(),'a9_el_ortak','exec'),globals())
    ME=el_mal('CV',json.load(open(KF+'Ciftlik/yer.json'))['Ciftlik'],'M_CV_FrKrem',FR,'T_FR_Krem_');R['mal']=[str(ME.get_path_name())]
    for kod,kl,an in(('HG','AgirGaraj',None),('SO','SirenOda',None)):
        ME=el_mal(kod,next(iter(json.load(open(KF+kl+'/yer.json')).values())),'M_%s_FrTelsiz'%kod,FR,'T_FR_Telsiz_');R['mal'].append(str(ME.get_path_name()))
    for a in('Ceviz','Krem','Telsiz'):      # yanan kadran: kendi ışığı, özel veri 1 lambanın ısınması
        m=MatF('M_FR_%sIsik'%a,FR,shading_model=unreal.MaterialShadingModel.MSM_UNLIT);s=m.n('TextureSample',texture=eal.load_asset(G+FR+'/T_FR_%s_Esya'%a));k=m.n('ScalarParameter',parameter_name='Kor',default_value=0.,use_custom_primitive_data=True,primitive_data_index=1)
        m.cik(m.h('return s.rgb*(.10+k*1.25)*17000.;',s=(s,'RGB'),k=k),'MP_EMISSIVE_COLOR');m.bit();eal.save_loaded_asset(m.m,False)
@adim('Modeller')
def _():
    for ad,ml in(('Ceviz','M_FR_CevizIsik'),('Krem','M_CV_FrKrem'),('CevizIsik','M_FR_CevizIsik'),('KremIsik','M_FR_KremIsik'),('Ibre','M_CV_FrKrem'),('Dugme','M_CV_FrKrem'),('Telsiz','M_HG_FrTelsiz'),('Mikrofon','M_HG_FrTelsiz'),('TelsizLamba','M_FR_TelsizIsik')):
        x=iceri(KR+'SM_FR_%s.fbx'%ad,FR,'SM_FR_'+ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,eal.load_asset(G+FR+'/'+ml));unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(x);eal.save_loaded_asset(x,False);b=x.get_bounds();R.setdefault('kutu',{})[ad]=[round(v,2) for v in(b.origin.x,b.origin.y,b.origin.z,b.box_extent.x,b.box_extent.y,b.box_extent.z)]
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
