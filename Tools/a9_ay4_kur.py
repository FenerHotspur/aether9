# Yalniz arazi malzemesi ve bolge dokulari (Tools/a9_ay3_kur.py; aglar yeniden alinmaz). Rapor: Saved/A9_Regolit3.txt
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_a4=open(_p+'Tools/a9_ay3_kur.py',encoding='utf-8').read()
_i=_a4.index('    # ---- arazi ağları');_j=_a4.index('    log("BITTI")')
exec(_a4[:_i]+_a4[_j:])
