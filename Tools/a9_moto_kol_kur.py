# Motosiklet ve bisiklet sürücüsünün kolları ve eldiveni: /Game/Florida/Motosiklet (sahip, 28 Aralık 05:27: "Motorsikleti tutan eller ne öyle").   -ExecCmds="py C:/.../Tools/a9_moto_kol_kur.py"   Rapor: Saved/A9_MK_Kur.json
import unreal
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_MK_Kur'))
exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
KM_='Motosiklet'
@adim('Kollar')
def _():
    ARM['Ceket']=((.058,.036,.024),.52,0.,0.,0.,.35,6);m=arac_mal('Ceket',KM_);sm_=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['kol']=[]
    for ad in('SM_FL_UstKol','SM_FL_OnKol'):
        o=iceri(KF+'Motosiklet/%s.fbx'%ad,KM_,ad);z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z);o.set_material(0,m);sm_.remove_collisions(o);eal.save_loaded_asset(o,False);b=o.get_bounding_box();R['kol'].append([ad]+[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)])
@adim('Eldiven')
def _():
    # bilekten geriye kalan uzay eldiveni manşeti kesilir: kesim yerini oyun her kare verir (Bilek, Yon)
    m=MatF('M_FL_Eldiven',KM_,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_skeletal_mesh=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');uv=m.n('TextureCoordinate')
    b=m.n('VectorParameter',parameter_name='Bilek',default_value=unreal.LinearColor(0,0,0,0));y=m.n('VectorParameter',parameter_name='Yon',default_value=unreal.LinearColor(0,0,0,0))
    m.cik(m.h('return dot(wp-b,y)+1.;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,wp=wp,b=b,y=y),'MP_OPACITY_MASK')
    t=m.n('TextureSample',texture=INCE_,sampler_type=ALIN);u=m.h('return uv*5.;',unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv);mel.connect_material_expressions(u,'',t,'UVs')
    c=m.h('return float3(.135,.070,.034)*(.72+.55*d.b)*(.9+.2*d.a);',d=(t,'RGBA'));m.cik(m.n('Constant',r=.56),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
