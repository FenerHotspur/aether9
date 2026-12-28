# Eddie (A9_64): A9_00'ın yüzünden başlar, sahibin resminden ölçülen yüz alanı 79 noktaya aktarılır; saç denemeleri fotoğraflanır; bulut iskelet + doku; MEDIUM kurulum.
# py mh_7_eddie.py [bulut] [kur]    girdi: Araclar/eddie_alan.json (x,y,z,dx,dy,dz cm, UE eksenleri)    rapor: Saved/MH_7.json, Saved/foto/A9_64_*.png
import sys, traceback, time, unreal; sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Araclar')
from mh_ortak import *
EK = sys.argv[1:]; AD = 'A9_64'; YOL = '/Game/Kisi/'+AD; R = {'ad': AD, 'adim': [], 'hata': [], 'foto': []}
def yaz(): json.dump(R, open(P+'Saved/MH_7.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
def adim(ad):
    def s(f):
        t = time.time()
        try: f(); R['adim'].append('%s OK %.1f' % (ad, time.time()-t))
        except Exception: R['hata'].append(ad+': '+traceback.format_exc()[-1500:])
        yaz()
    return s
D = {'f': 0, 'i': 0}
@adim('kopya')
def _():
    if eal.does_asset_exist(YOL): eal.delete_asset(YOL)
    eal.duplicate_asset('/Game/Kisi/A9_00', YOL); D['c'] = unreal.load_asset(YOL); assert MS.try_add_object_to_edit(D['c'])
c = D['c']
@adim('iskelet kaldir')
def _(): MS.remove_face_rig(c)
@adim('yuz')
def _():
    A = json.load(open(P+'Araclar/eddie_alan.json')); n0 = noktalar(c); R['nokta0'] = [[round(v, 2) for v in p] for p in n0]; H = []; U = []
    for p in n0:
        L = sorted(((a[0]-p[0])**2+(a[1]-p[1])**2+(a[2]-p[2])**2, a) for a in A)[:8]; w = [1./(d+.05) for d, a in L]; s = sum(w); U.append(round(L[0][0]**.5, 2)); H.append([p[k]+sum(q*a[3+k] for q, (d, a) in zip(w, L))/s for k in range(3)])
    R['uzaklik'] = U; R['hata_cm'] = []
    for t in range(7):
        n = noktalar(c); e = [[H[i][k]-n[i][k] for k in range(3)] for i in range(len(n))]; R['hata_cm'].append(round(sum(math.hypot(*x) for x in e)/len(e), 3))
        MS.translate_face_landmarks(c, list(range(len(n))), [V(*[v*.8 for v in x]) for x in e])
    n = noktalar(c); R['hata_cm'].append(round(sum(math.dist(H[i], n[i]) for i in range(len(n)))/len(n), 3)); MS.commit_face_state(c)
@adim('deri')
def _():
    s = c.skin_settings; p = s.skin; R['deri_once'] = [p.u, p.v, p.face_texture_index, p.roughness]; p.u, p.v = .36, .66; s.skin = p; MS.commit_skin_settings(c, s)
SAC = ['Hair_S_Casual', 'Hair_S_SideSweptFringe', 'Hair_S_Clean', 'Hair_S_SweptUp']; REN = {'Melanin': .66, 'Redness': .14, 'Whiteness': .0}
def tak(ad):
    S = {'Hair': sac(c, 'Hair', ad, None), 'Eyebrows': sac(c, 'Eyebrows', 'Eyebrows_M_Natural', None), 'Beard': sac(c, 'Beard', 'Beard_S_Stubble', None)}; MS.on_edit_preview_collection(c); MS.assemble_for_preview(character=c)
    for k in S.values(): sac_renk(c, k, REN)
    MS.on_edit_preview_collection(c); MS.assemble_for_preview(character=c)
@adim('sac')
def _(): tak(SAC[0])
eal.save_asset(YOL)
def son():
    if 'bulut' in EK:
        @adim('bulut iskelet')
        def _(): q = unreal.MetaHumanCharacterAutoRiggingRequestParams(); q.blocking = True; q.report_progress = False; q.rig_type = unreal.MetaHumanRigType.JOINTS_ONLY; MS.request_auto_rigging(c, q)
        @adim('bulut doku')
        def _():
            for d_ in range(4):
                q = unreal.MetaHumanCharacterTextureRequestParams(); q.blocking = True; q.report_progress = False; MS.request_texture_sources(c, q); R['yuksek_doku'] = bool(c.has_high_resolution_textures)
                if R['yuksek_doku']: break
                time.sleep(4)
        R['kurulabilir'] = bool(MS.can_build_meta_human(c, True)); eal.save_asset(YOL); yaz()
    if 'kur' in EK:
        @adim('kurulum')
        def _():
            q = unreal.MetaHumanCharacterEditorBuildParameters(); q.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED; q.pipeline_quality = unreal.MetaHumanQualityLevel.HIGH; q.absolute_build_path = '/Game/MHM'; q.common_folder_path = '/Game/MHM/Ortak'; q.enable_wardrobe_item_validation = False
            assert MS.can_build_meta_human(c, True), 'kurulamaz: iskelet ya da doku yok'
            try: MS.build_meta_human(character=c, params=q)
            except RuntimeError as e: R['kurulum_uyari'] = str(e)[:300]
            unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True); R['varlik'] = [str(x) for x in eal.list_assets('/Game/MHM/'+AD, recursive=True)]
W, RT, K = studyo(); os.makedirs(P+'Saved/foto', exist_ok=True); R['adim'].append('studyo')
D['a'] = MS.spawn_meta_human_actor(c, True); PLAN = [(0, 0.), (0, 38.), (0, 80.)]+[(k, a) for k in (1, 2, 3) for a in (0., 38.)]; D['t'] = time.time(); kare(K, c)
def tik(dt):
    if D.get('icinde'): return      # kurulum sürerken editör yeniden çizer ve bu işlev kendi içinden çağrılır: ikinci kurulum çöküyordu (29 Aralık 02:31)
    D['icinde'] = True
    try:
        D['f'] += 1
        if D['f'] > 40 and time.time()-D['t'] > (25 if D['i'] == 0 else 12 if PLAN[D['i']][1] == 0 else 6):
            k, a = PLAN[D['i']]; ad = '%s_%s_%d' % (AD, SAC[k], a); K.capture_component2d.capture_scene(); unreal.RenderingLibrary.export_render_target(W, RT, P+'Saved/foto', ad+'.png'); R['foto'].append(ad); yaz(); D['i'] += 1; D['f'] = 0; D['t'] = time.time()
            if D['i'] < len(PLAN):
                k2, a2 = PLAN[D['i']]
                if k2 != k: EA.destroy_actor(D['a']); tak(SAC[k2]); D['a'] = MS.spawn_meta_human_actor(c, True)
                kare(K, c, a2); return
            unreal.unregister_slate_post_tick_callback(H); EA.destroy_actor(D['a']); tak(SAC[0]); son(); R['bitti'] = True; yaz(); MS.remove_object_to_edit(c); eal.save_asset(YOL); unreal.SystemLibrary.quit_editor()
    except Exception: R['hata'].append(traceback.format_exc()[-900:]); yaz(); unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
    finally: D['icinde'] = False
H = unreal.register_slate_post_tick_callback(tik); yaz()
