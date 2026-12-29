# ELDEKİ KÜÇÜK EŞYALAR (Unreal): Eddie'nin üstüpüsü ve gazeteci çocuğun rulosu; rengi köşelerdedir.   Rapor: Saved/A9_GR_Kur.json
#   py Tools/a9_kos.py a9_gr_kur.py      Modeller: Tools/insan/ed_4_bez.py, gz_rulo.py
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_GR_Kur'))
FI='Insan'
@adim('Kucukler')
def _():
    m=MatF('M_ED_Bez',FI,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');c=m.h('return C0.rgb;',C0=m.n('VertexColor'));m.cik(m.n('Constant',r=.93),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False)
    for ad,kati in(('SM_ED_Bez',False),('SM_GZ_Rulo',True)):
        x=iceri(KF+'Insan/'+ad+'.fbx',FI,ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i in range(len(x.get_editor_property('static_materials'))): x.set_material(i,m.m)
        b=x.get_bounds();s=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R.setdefault('kutu',{})[ad]=[round(v,2) for v in(b.box_extent.x,b.box_extent.y,b.box_extent.z)]+[s.get_simple_collision_count(x),s.get_convex_collision_count(x)]
        if kati and s.get_simple_collision_count(x)+s.get_convex_collision_count(x)==0: s.add_simple_collisions(x,unreal.ScriptCollisionShapeType.CAPSULE);R['hata'].append('UCX gelmedi, kapsul kondu')
        eal.save_loaded_asset(x,False)
@adim('Yeni sozler')
def _():
    for ad in('SW_AK_Soz_EarlMotor',): w=iceri(KF+'AgirKurtarma/gorev/ses/'+ad+'.wav','AgirKurtarma/Ses',ad);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(ad)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
