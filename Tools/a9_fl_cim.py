# ARAZİNİN KENDİ OTU ve KUMUL OTU (28 Aralık 2026). 1) paketin kaktüse benzeyen kumul otu yerine kendi deniz yulafımız (aynı varlık adı: bütün haritalar kendiliğinden yenisini gösterir)
# 2) 3 km haritanın zemin malzemesine LandscapeGrassOutput: kısa çim ve bozkır otu yalnız kameranın çevresinde büyür; yolda, kumda, yapı yerinde ve suda çıkmaz. Haritanın kendisi değişmez.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_fl_cim.py"      Rapor: Saved/A9_FL_Cim.json
import unreal,json,traceback
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_u=open(_p+'Tools/a9_fl3_kur.py',encoding='utf-8').read()
_u=_u[:_u.index("exec(compile(_s,")];exec(compile(_u,'a9_fl3_on','exec'),globals())
_s=_s.replace("'A9_FL3_Kur'","'A9_FL_Cim'");KLB='Bitki'
exec(compile(open(_p+'Tools/a9_fl_ot_ek.py',encoding='utf-8').read(),'a9_fl_ot_ek','exec'),globals())
_i=_s.index("@adim('Yol malzemeleri')");_b=_s.index("@adim('Zemin malzemesi')")
try:
    exec(compile(_s[:_b],'a9_fl_cim_a','exec'),globals());exec(compile(_s[_b:_i],'a9_fl_cim_b','exec'),globals())
except Exception: R['hata'].append(traceback.format_exc()[-1500:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
