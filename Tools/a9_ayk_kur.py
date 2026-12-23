# Ay kuresinin malzemesi ve egim dokusu (Tools/a9_o1_ay_kur.py; diger dokular ve ag yeniden alinmaz). Once eski malzeme yedeklenir.
import unreal, os, shutil
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_y=_p+'Kaynak_Varliklar/Yedek/2026-12-24_ay/';os.makedirs(_y,exist_ok=True)
if not os.path.exists(_y+'M_A9_Ay_Yorunge.uasset.orig'): shutil.copy(_p+'Content/_Project/Orbit/M_A9_Ay_Yorunge.uasset',_y+'M_A9_Ay_Yorunge.uasset.orig')
_o=open(_p+'Tools/a9_o1_ay_kur.py',encoding='utf-8').read()
_o=_o.replace('for fn in ("T_A9_Ay_Albedo.jpg", "T_A9_Ay_Normal.png", "T_A9_Ay_Egim.png"): imp(fn)','imp("T_A9_Ay_Egim.png")').replace('mesh_yol = imp("SM_A9_Ay_Kure.obj")','mesh_yol = []')
exec(_o)
