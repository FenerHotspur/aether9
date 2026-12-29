# KUMDAKİ İZLER (Unreal): damga resimleri ve oyunun içine bastığı yükseklik resmi -> /Game/Florida/Izler. Araziyi okutan satır a9_fl_kur.py'nin zemin malzemesindedir: bundan SONRA a9_fl_cim.py çalışır.   Rapor: Saved/A9_IZ_Kur.json
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_IZ_Kur'))
@adim('Izler')
def _():
    TA=unreal.TextureAddress
    for a in('Ayak','Lastik','Bisiklet'):
        t=iceri(KF+'Izler/T_FL_Iz_%s.png'%a,'Izler','T_FL_Iz_'+a)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,address_x=TA.TA_MIRROR,address_y=TA.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False)
    yol=G+'Izler/RT_FL_Iz';r=eal.load_asset(yol) if eal.does_asset_exist(yol) else at.create_asset('RT_FL_Iz',G+'Izler',unreal.TextureRenderTarget2D,unreal.TextureRenderTargetFactoryNew())
    for k,v in dict(render_target_format=unreal.TextureRenderTargetFormat.RTF_R8,size_x=4096,size_y=4096,address_x=TA.TA_WRAP,address_y=TA.TA_WRAP,clear_color=unreal.LinearColor(.5,.5,.5,1.),auto_generate_mips=False).items(): r.set_editor_property(k,v)
    eal.save_loaded_asset(r,False);R['rt']=[r.get_editor_property('size_x'),str(r.get_editor_property('render_target_format'))]
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
