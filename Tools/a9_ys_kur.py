# YAĞMURDA ISLANAN YÜZEYLER (29 Aralık 2026): gök, zemin, yol, bitki ve yağmur çizgisi malzemeleri yeniden kurulur; ıslaklık ortak ışığın içindedir (a9_fl_gokhlsl.py YUZ). Haritaya ve modele dokunmaz.
#   py Tools/a9_kos.py a9_ys_kur.py      Rapor: Saved/A9_YS_Kur.json      Yedek: iş dosyası Content/Florida/Hava ve Zemin'i kopyalar
import unreal,json,traceback
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_u=open(_p+'Tools/a9_fl3_kur.py',encoding='utf-8').read()
_u=_u[:_u.index("exec(compile(_s,")];exec(compile(_u,'a9_fl3_on','exec'),globals())
_s=_s.replace("'A9_FL3_Kur'","'A9_YS_Kur'");KLB='Bitki'
exec(compile(open(_p+'Tools/a9_fl_ot_ek.py',encoding='utf-8').read(),'a9_fl_ot_ek','exec'),globals())
_i=_s.index("@adim('Yol malzemeleri')");_b=_s.index("@adim('Zemin malzemesi')")
try:
    exec(compile(_s[:_b],'a9_fl_cim_a','exec'),globals());exec(compile(_s[_b:_i],'a9_ys_b','exec'),globals());exec(compile(_s[_i:_s.index("@adim('Yollar')")],'a9_ys_y','exec'),globals());exec(compile(_s[_s.index("@adim('Bitki malzemeleri')"):_s.index('def bahce_koy')],'a9_ys_bi','exec'),globals())
except Exception: R['hata'].append(traceback.format_exc()[-1500:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
