# Yalnız bulutlar: iki dikişsiz doku ve gökyüzü kubbesinin malzemesi (Tools/a9_er_kur.py'nin aynı adımları). Rapor: Saved/A9_Bulut_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read()
_bas=_e.split("@adim('Dokular')")[0];_dok="@adim('Dokular')"+_e.split("@adim('Dokular')")[1].split("@adim('Parametre koleksiyonu')")[0]
_dok=_dok.replace("sorted(os.listdir(K+'Dokular'))","('T_ER_Atmosfer_Dikissiz.jpg','T_ER_StormDeck_Dikissiz.jpg')")
_ara=_e.split("@adim('Parametre koleksiyonu')")[1].split('\n@adim')[0]      # yalnız yardımcılar için aşağıda ayıklanır
exec(_bas)
def kaydet(): json.dump(R,open(P+'Saved/A9_Bulut_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec(_dok)
