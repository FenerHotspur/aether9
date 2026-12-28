# GÜNLÜK GAZETE (Unreal): THE HALCYON COURIER'in üç sayısı ve sundurmaya düşüş sesi; ertesi sabahın telefon sözleri. Haritaya aktör koymaz: gazeteyi oyun getirir (A9Rounds.cpp).   Rapor: Saved/A9_GZ_Kur.json
#   py Tools/a9_kos.py a9_gz_kur.py
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_GZ_Kur'))
import glob

@adim('Gazetenin sayfaları')
def _():
    for g in(14,15,16):
        t=iceri(KF+'Gazete/'+'T_GZ_%d.png'%g,'Gazete','T_GZ_%d'%g)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);m=MatF('M_GZ_%d'%g,'Gazete');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition')
        uv=m.h('return float2(.5-lp.y/100.,.5-lp.z/100.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,lp=lp);s=m.n('TextureSample',texture=t);mel.connect_material_expressions(uv,'',s,'UVs')
        c=m.h('return lp.x>49.?s.rgb*.86:float3(.42,.40,.34);',lp=lp,s=(s,'RGB'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False)
@adim('Sesler')
def _():
    for f in sorted(glob.glob(KF+'Gazete/'+'ses/SW_GZ_*.wav')): w=iceri(f,'Gazete',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(w.get_name())
    for f in sorted(glob.glob(KF+'AgirKurtarma/gorev/ses/SW_AK_Soz_Sabah*.wav')): w=iceri(f,'AgirKurtarma/Ses',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(w.get_name())
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
