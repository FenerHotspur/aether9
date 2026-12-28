# İSMÆND'İN DONDURMALARI (Unreal): 30 model, atlas, fiyat levhası, sesler. Haritaya aktör koymaz: arabaları oyun getirir (A9IceCream.cpp).   Rapor: Saved/A9_IS_Kur.json
#   py Tools/a9_kos.py a9_ismaend_kur.py
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_IS_Kur'))
import glob
@adim('Dondurmalar ve levha')
def _():
    import glob;TX={}
    for ad in('Dondurma','Levha'):
        t=iceri(KF+'Ismaend/T_IS_%s.png'%ad,'Ismaend','T_IS_'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);TX[ad]=t
    m=MatF('M_IS_Dondurma','Ismaend');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');s=m.n('TextureSample',texture=TX['Dondurma'])
    c=m.h('return max(s.rgb*.94,0.);',s=(s,'RGB'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.42),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.4),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);MD=m.m
    m=MatF('M_IS_Levha','Ismaend');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition')
    uv=m.h('return float2(.5-lp.y/100.,.5-lp.z/100.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,lp=lp);s=m.n('TextureSample',texture=TX['Levha']);mel.connect_material_expressions(uv,'',s,'UVs')
    c=m.h('return lp.x>49.?s.rgb*.92:float3(.62,.58,.48);',lp=lp,s=(s,'RGB'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.38),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.45),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False)
    for f in sorted(glob.glob(KF+'Ismaend/SM_IS_*.fbx')):
        x=iceri(f,'Ismaend',os.path.basename(f)[:-4]);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,MD);eal.save_loaded_asset(x,False);R.setdefault('model',[]).append(x.get_name())
@adim('Sesler')
def _():
    for f in sorted(glob.glob(KF+'Ismaend/ses/SW_IS_*.wav')): w=iceri(f,'Ismaend',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(w.get_name())
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
