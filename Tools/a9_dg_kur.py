# DOĞANIN SESLERİ ve ana tema (Unreal) -> /Game/Florida/Doga/Ses. Önce: Tools/a9_doga_ses.py.   py Tools/a9_kos.py a9_dg_kur.py   Rapor: Saved/A9_DG_Kur.json   Haritaya dokunmaz.
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_r=open(_q+'Tools/a9_rp_kur.py',encoding='utf-8').read()
exec(_r[:_r.index('RM={}')].replace("'A9_RP_Kur'","'A9_DG_Kur'"))
import glob as g2
try:
    for f in sorted(g2.glob(KF+'Doga/ses/SW_*.*')):
        w=iceri(f,'Doga/Ses',os.path.basename(f)[:-4])
        if not w: R['hata'].append('ses yok '+f);continue
        w.set_editor_property('looping',f.endswith('Circir.wav'));eal.save_loaded_asset(w,False);R['ses']=R.get('ses',0)+1
except Exception: R['hata'].append(traceback.format_exc()[-1500:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
