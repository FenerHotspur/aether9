# Ateşleme odasının üç görevlisi: var olan bedenlerin kopyası, kendi dokularıyla (Tools/a9_ao_kadro.py). Rapor: Saved/A9_AOK_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_mh=open(_p+'Tools/a9_mh_kur.py',encoding='utf-8').read()
exec(_mh.split("@adim('Dokular')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_AOK_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
YENI={'A9_43':('A9_33',[.24,.23,.215]),'A9_44':('A9_33',[.016,.011,.009]),'A9_45':('A9_41',[.035,.018,.010]),'A9_46':('A9_42',[.10,.085,.07]),'A9_47':('A9_41',[.120,.050,.028]),'A9_48':('A9_41',[.014,.011,.010]),'A9_49':('A9_33',[.115,.085,.060])}      # 47: arşivci (a9_of_kadro.py)
@adim('Gorevliler')
def _():
    for n,(o,sac) in YENI.items():
        yol=G+'Meshes/SK_'+n
        if not eal.does_asset_exist(yol): eal.duplicate_asset(G+'Meshes/SK_'+o,yol)
        x=eal.load_asset(yol);Y=[]
        T_={}
        for ad in('Yuz_BC','Tulum_BC','Yama'):
            f=KI+'Dokular/T_%s_%s.png'%(n,ad)
            if os.path.exists(f):
                t=iceri(f,'Textures','T_%s_%s'%(n,ad));t.set_editor_property('srgb',True);t.set_editor_property('compression_settings',T.TC_BC7);t.set_editor_property('max_texture_size',1024);eal.save_loaded_asset(t);T_[ad]=t
        for s in x.get_editor_property('materials'):
            mi=s.get_editor_property('material_interface');ad=str(mi.get_name()).replace('MI_'+o,'MI_'+n);yy=G+'Materials/'+ad
            if ad!=str(mi.get_name()):
                if not eal.does_asset_exist(yy): eal.duplicate_asset(G+'Materials/'+str(mi.get_name()),yy)
                mi=eal.load_asset(yy)
            y=ad.split('_')[-1];d={'Deri':'Yuz_BC','Tulum':'Tulum_BC','Yama':'Yama'}.get(y)
            if d in T_: MEL.set_material_instance_texture_parameter_value(mi,'BC',T_[d])
            elif y not in('Deri','El','Tulum','Yama','GozL','GozR','Dis'): MEL.set_material_instance_vector_parameter_value(mi,'Renk',unreal.LinearColor(*sac,1))
            MEL.update_material_instance(mi);eal.save_loaded_asset(mi);s.set_editor_property('material_interface',mi);Y.append(s);R.setdefault('yuva',{}).setdefault(n,[]).append(ad)
        x.set_editor_property('materials',Y);eal.save_loaded_asset(x)
        if not Y: R.setdefault('hata',[]).append('malzeme yok '+n)
R['bitti']=True;kaydet()
