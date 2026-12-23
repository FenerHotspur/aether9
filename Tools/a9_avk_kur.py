# Yalniz arac kaplamasi: yipranma dokusu, ana malzeme ve ornekleri (Tools/a9_av_kur.py ile ayni adimlar). Rapor: Saved/A9_AVK_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_ak=open(_p+'Tools/a9_av_kur.py',encoding='utf-8').read()
exec(_ak.split("@adim('Arac dokulari')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_AVK_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec("@adim('Arac dokulari')"+_ak.split("@adim('Arac dokulari')")[1].split("@adim('Arac modelleri')")[0].replace("('T_AV_Kaplama_N',T.TC_NORMALMAP,4096),('T_AV_Kaplama_M',T.TC_MASKS,2048),",'').replace(",('T_AV_Yazi',T.TC_ALPHA,4096)",','))
