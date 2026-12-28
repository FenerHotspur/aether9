# Yalnız kâğıtların malzemesi (yazı aynadaydı, 28 Aralık 05:37'de görüldü): /Game/Florida/Espri.   -ExecCmds="py C:/.../Tools/a9_espri_mal_kur.py"   Rapor: Saved/A9_EM_Kur.json
import unreal
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_EM_Kur'))
V=unreal.Vector;exec(compile(open(P+'Tools/a9_espri_kur.py',encoding='utf-8').read(),'a9_espri_kur','exec'),globals())
@adim('Kagitlar')
def _(): R['espri']=[str(q) for q in espri_mal()]
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
