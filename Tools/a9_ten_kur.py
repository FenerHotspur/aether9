# Kadronun ten rengi düzeltilmiş giysi dokularını oyuna alır (Tools/a9_kadro_ten.py). Yalnız var olan dokuların üstüne yazar. Rapor: Saved/A9_TEN_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_mh=open(_p+'Tools/a9_mh_kur.py',encoding='utf-8').read()
exec(_mh.split("@adim('Dokular')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_TEN_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
@adim('Ten')
def _():
    R['alinan']=[]
    for n in range(31,48):
        for ad in('Tulum_BC','Yama'):
            f=KI+'Dokular/T_A9_%d_%s.png'%(n,ad);v=G+'Textures/T_A9_%d_%s'%(n,ad)
            if not os.path.exists(f) or not eal.does_asset_exist(v): continue
            o=eal.load_asset(v);q={k:o.get_editor_property(k) for k in('srgb','compression_settings','max_texture_size','address_x','address_y','lod_group')}
            t=iceri(f,'Textures','T_A9_%d_%s'%(n,ad));[t.set_editor_property(k,w) for k,w in q.items()];eal.save_loaded_asset(t);R['alinan'].append(t.get_name())
    if len(R['alinan'])<16: R.setdefault('hata',[]).append('az doku: %d'%len(R['alinan']))
R['bitti']=True;kaydet()
