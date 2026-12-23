# Spor odası: ışık haritası ve dört model (kabuk, eşya, bar, krank). Malzemeler ITV içiyle ortaktır (önce a9_iv_kur.py). Tekrar çalıştırılabilir. Rapor: Saved/A9_GY_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_gy_kur.py      Kaynak: Tools/a9_gy_mesh.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_GY_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Itv/';KI=P+'Kaynak_Varliklar/Itv/Spor/';T=unreal.TextureCompressionSettings;UST='4.';D={}
@adim('Isik haritasi')
def _():
    x=iceri(KI+'Dokular/T_GY_Isik.png','Textures','T_GY_Isik')
    for k,v in dict(srgb=False,compression_settings=T.TC_BC7,max_texture_size=1024,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x)
@adim('Modeller')
def _(): modeller(KI+'Modeller/','M_','IV_')
R['bitti']=True;kaydet()
