# Sunum: müzik imzaları ve uyarlanır katmanlar. Rapor: Saved/A9_SUNUM_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_SUNUM_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Presentation/'
@adim('Imzalar')
def _():
    S=P+'Kaynak_Varliklar/08_Ses/Imza/';R['ses']=[]
    for f in sorted(os.listdir(S)):
        if not f.endswith('.wav'): continue
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=G+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(G+'Audio/'+f[:-4])
        if x:
            x.set_editor_property('looping',f.startswith('KAT_'))
            try: x.set_editor_property('sound_group',unreal.SoundGroup.SOUNDGROUP_MUSIC)
            except Exception as h: R['uyari']=str(h)
            eal.save_loaded_asset(x)
        R['ses'].append([f,bool(x),x.get_editor_property('duration') if x else 0])
R['bitti']=True;kaydet()
unreal.SystemLibrary.quit_editor()
