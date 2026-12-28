# Calvin'in gece istasyonu, Unreal'a alma: yalnız /Game/Florida/Radyo yazılır.   -ExecCmds="py C:/.../Tools/a9_fr_kur.py"   Rapor: Saved/A9_FR_Kur.json
import unreal
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_FR_Kur'))
@adim('Radyo')
def _():
    R['radyo']=[]
    for f in sorted(os.listdir(KF+'Radyo')):
        if f.endswith('.wav'): w=iceri(KF+'Radyo/'+f,'Radyo',f[:-4]);w.set_editor_property('looping',False);eal.save_loaded_asset(w,False);R['radyo'].append([f[:-4],round(w.get_editor_property('duration'),1)])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
