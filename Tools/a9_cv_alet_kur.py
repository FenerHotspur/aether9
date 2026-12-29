# EARL'ÜN TULUMBASI VE KOVALARI (Unreal): modeller, dört malzeme; bahçenin ışığı ve posta kutusu a9_pk_kur.py ile gelir. Haritaya aktör koymaz: A9Farmhouse yerine koyar.   Rapor: Saved/A9_CVA_Kur.json
#   py Tools/a9_kos.py a9_cv_alet_kur.py
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_CVA_Kur'))
import glob
@adim('Tulumba ve kovalar')
def _():
    TC=unreal.TextureCompressionSettings;S_=unreal.MaterialSamplerType;Y='Kasaba/Ciftlik';KA=KF+'Ciftlik/alet/';MT={}
    for ad,pr,sp in(('Dokum',.62,.40),('Cinko',.44,.55),('Tahta',.80,.25),('Yem',.90,.15)):
        t=iceri(KA+'T_CV_%s.png'%ad,Y,'T_CV_'+ad);n=iceri(KA+'T_CV_%s_N.png'%ad,Y,'T_CV_%s_N'%ad)
        for x,d in((t,dict(srgb=True,compression_settings=TC.TC_BC7)),(n,dict(srgb=False,compression_settings=TC.TC_NORMALMAP))):
            for k,v in d.items(): x.set_editor_property(k,v)
            eal.save_loaded_asset(x,False)
        m=MatF('M_CV_'+ad,Y);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');s=m.n('TextureSample',texture=t);r=m.n('TextureSample',texture=n,sampler_type=S_.SAMPLERTYPE_NORMAL);m.cik(r,'MP_NORMAL','RGB');nw=m.n('PixelNormalWS')
        c=m.h('return max(s.rgb*.95,0.);',s=(s,'RGB'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=pr),'MP_ROUGHNESS');m.cik(m.n('Constant',r=sp),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);MT[ad]=m.m
    for f in sorted(glob.glob(KA+'SM_CV_*.fbx')):
        ad=os.path.basename(f)[:-4];x=iceri(f,Y,ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,q in enumerate(x.get_editor_property('static_materials')):
            n_=str(q.get_editor_property('imported_material_slot_name'))+str(q.get_editor_property('material_slot_name'));x.set_material(i,MT[next((k for k in MT if k in n_),'Cinko')])
        x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False);R.setdefault('model',[]).append([ad,x.get_num_triangles(0),x.get_num_sections(0)])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
