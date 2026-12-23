# Yalnız ikinci ve üçüncü kademe: arkası kapalı yeni modeller (Tools/a9_av_mesh.py). Rapor: Saved/A9_KD_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_v=open(_p+'Tools/a9_av_kur.py',encoding='utf-8').read()
exec(_v.split("@adim('Arac dokulari')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_KD_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
import shutil
_g=P+'Saved/kd_model/';shutil.rmtree(_g,ignore_errors=True);os.makedirs(_g)
for _n in('Kademe2','Kademe3'): shutil.copy(KV+'Modeller/SM_AV_%s.fbx'%_n,_g)
_m="@adim('Arac modelleri')"+_v.split("@adim('Arac modelleri')")[1]
_m=_m.replace("modeller(KV+'Modeller/'","modeller(_g").replace("for n,d in OZ.items():","for n,d in [(a,b) for a,b in OZ.items() if a in('Kademe2','Kademe3')]:")
exec(_m)
