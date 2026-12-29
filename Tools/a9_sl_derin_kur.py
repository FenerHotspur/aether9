# SILO-4'ün beton ve zemin malzemeleri gerçek derinlikle yeniden kurulur; başka hiçbir varlığa dokunmaz (sahip, 29 Aralık 2026 03:49).  Tarif: Tools/a9_tn_kur.py 'Silo' adımının başı.  Rapor: Saved/A9_SL_Derin.json
# Yedek: Saved/yedek_silo (iş dosyası kopyalar). Kapatma: a9.Kabarti 0
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_kay=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_kay[:_kay.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_SL_Derin.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
_a=_kay.index("@adim('Silo')");exec(_kay[_a:_kay.index('    # dokunulan aletler',_a)])      # varil, dolap: en az ışık da buradan
kaydet()
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
