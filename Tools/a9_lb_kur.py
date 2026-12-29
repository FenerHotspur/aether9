# ARABA LAMBALARININ CAMI (29 Aralık 2026, EKSIKLER O10): M_FL_Lamba. Far, stop ve sinyal yalnız ışık saçıyordu, bakınca camı karanlıktı. Tek düzlem kameraya döner (A9Passer.cpp): ortada mühürlü farın camı (18 cm), çevresinde gözün ve nemli havanın saçtığı hale.
#   py Tools/a9_kos.py a9_lb_kur.py      Rapor: Saved/A9_LB_Kur.json      Yalnız /Game/Florida/Hava/M_FL_Lamba ve Eddie'nin sözleri (AgirKurtarma/Ses/SW_AK_Soz_Ed*) yazılır
import unreal,traceback,os
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_LB_Kur'))
@adim('Lamba camı')
def _():
    m=MatF('M_FL_Lamba','Hava',blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True,shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
    k=[m.n('ScalarParameter',parameter_name=a_,default_value=v_,use_custom_primitive_data=True,primitive_data_index=i_) for i_,(a_,v_) in enumerate((('LR',1.),('LG',.8),('LB',.55),('Yanik',0.)))]
    m.cik(m.h('float d=length(uv-.5)*2.;float cam=1.-smoothstep(.115,.155,d);float hale=exp(-d*d*9.)*.22+.012/(d*d+.03)*(1.-smoothstep(.55,1.,d));float3 c=float3(r,g,b);return (lerp(c,1.,.55*cam)*cam*5.+c*hale*1.6)*k*17000.;',r=k[0],g=k[1],b=k[2],k=k[3],uv=m.n('TextureCoordinate')),'MP_EMISSIVE_COLOR');m.bit();eal.save_loaded_asset(m.m,False)
@adim('Eddie\'nin sözleri')
def _():
    import glob
    for f in sorted(glob.glob(KF+'AgirKurtarma/gorev/ses/SW_AK_Soz_Ed[A-Z]*.wav')): ad=os.path.basename(f)[:-4];w=iceri(f,'AgirKurtarma/Ses',ad);w.set_editor_property('looping',False);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(ad)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
