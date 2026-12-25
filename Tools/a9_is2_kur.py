# Yalnız istasyonun iç malzemeleri (Tools/a9_is_kur.py ile aynı adım). Rapor: Saved/A9_IS2_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_is2=open(_p+'Tools/a9_is_kur.py',encoding='utf-8').read()
exec(_is2.split("@adim('Istasyon dokulari')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_IS2_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for _a,_c,_s,_x in(('T_IS_Pano',T.TC_DEFAULT,True,4096),('T_IS_Pano_I',T.TC_DEFAULT,True,2048),('T_IS_Pano_M',T.TC_MASKS,False,2048),('T_IS_Pano_N',T.TC_NORMALMAP,False,2048)): doku(KI+'Dokular/'+_a+'.png',_a,_c,_s,_x)
YANSI_GUC=1.8;exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_yansima.py',encoding='utf-8').read())   # odaların lamba ve oda yansıması
exec("@adim('Istasyon malzemeleri')"+_is2.split("@adim('Istasyon malzemeleri')")[1].split('# Poly Haven (CC0)')[0])
