# Çiftliğin yüzey resmini (T_FL_Cv.png) yeniden alır: a9_cv_dokum.py demiri yeniledi. Geometri, ışık ve harita değişmez.
#   py Tools/a9_kos.py a9_cv_doku.py      Rapor: Saved/A9_CV_Doku.json
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_CV_Doku'))
def kur():
    t=iceri(KF+'Ciftlik/T_FL_Cv.png','Kasaba/Ciftlik','T_FL_Cv');TA=unreal.TextureAddress
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=4096,address_x=TA.TA_CLAMP,address_y=TA.TA_CLAMP).items(): t.set_editor_property(k,v)
    R['kayit']=bool(eal.save_loaded_asset(t,False));R['yol']=t.get_path_name()
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
