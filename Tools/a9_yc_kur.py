# YOL ÇİZGİLERİ (sahip, 28 Aralık 2026 22:10: "yolda çizgiler kendi kendine spawn oluyor, sen yürüdükçe"): yol parçalarını ve çizgi malzemesini yeniler; harita açılmaz, değişmez.   Rapor: Saved/A9_YC_Kur.json
#   py Tools/a9_kos.py a9_yc_kur.py
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_YC_Kur'))
def _al(a,b):
    s=_k[_k.index(a):_k.index(b)]
    for x,y in(("j_.load(open(KF+'yol_yer.json'))","{**j_.load(open(KF+'yol_yer.json')),**j_.load(open(KF+'yol3_yer.json'))}"),("iceri(KF+'Yol/%s.fbx'%ad,'Yol',ad)","iceri(KF+('Yol3/%s.fbx' if 'FL3' in ad else 'Yol/%s.fbx')%ad,'Yol',ad)")): s=s.replace(x,y)
    return s
exec(compile(_al('def cizgi_kal(',"@adim('Bitki malzemeleri')"),'yollar','exec'))
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
