# Oyuncunun evinin içi yeniden içe aktarılır (29 Aralık 2026: yeni telefon, UV'siz dış parçalar düzeltildi, ışık baştan pişti). Haritada yalnız 'OyuncuEvi' aktörünün parça listesi yenilenir.
#   py Tools/a9_kos.py a9_ye_kur.py      Rapor: Saved/A9_YE_Kur.json      Yedek: Saved/yedek_ye (iş dosyası kopyalar)
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_kay=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_kay[:_kay.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_YE_Kur'))
PE=P+'Kaynak_Varliklar/Paket/OyuncuEvi/';EVLI=True
exec(_kay[_kay.index("@adim('Oyuncunun evi')"):_kay.index("@adim('Kasabanın binaları')")])
def parca():
    import json as j_
    if not le.load_level('/Game/Florida/UcKm/Harita/L_A9_Florida_3km'): R['hata'].append('harita acilmadi');return
    PJ={p['ad']:p for p in j_.load(open(PE+'parca.json'))};ev=[a for a in ea.get_all_level_actors() if a.get_actor_label()=='OyuncuEvi']
    if len(ev)!=1: R['hata'].append('OyuncuEvi %d tane'%len(ev));return
    L=list(ev[0].get_editor_property('parts'));Y=[]
    for q in L:
        ad=str(q.get_editor_property('name'));p=PJ.get(ad)
        if p:
            kay=p['tur'] in('Kayan','Cekmece');es=q.get_editor_property('at');at_=unreal.Vector(p['m'][0]*100.,-p['m'][1]*100.,p['m'][2]*100.);mk=p['mik']*100. if kay else -p['mik']
            if abs(es.x-at_.x)+abs(es.y-at_.y)+abs(es.z-at_.z)>.05 or abs(q.get_editor_property('amount')-mk)>.01: R.setdefault('degisen',[]).append([ad,round(es.x,1),round(es.y,1),round(es.z,1),'->',round(at_.x,1),round(at_.y,1),round(at_.z,1),mk])
            for k,v in dict(at=at_,axis=unreal.Vector(p['e'][0],-p['e'][1],p['e'][2]),amount=mk,mesh=eal.load_asset(G+'Ev/SM_YE_'+ad)).items(): q.set_editor_property(k,v)
        Y.append(q)
    ev[0].set_editor_property('parts',Y);ev[0].modify();R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()+unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if '/Florida/' in p.get_path_name()],True))
try: parca()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
