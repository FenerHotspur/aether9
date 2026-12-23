# Ucretsiz CC0 varliklari kaynagindan indirir: Poly Haven (API) ve ambientCG. Editor gerekmez.
#   python Tools/a9_ph_indir.py            cikti: Kaynak_Varliklar/Indirilen/<kaynak>/<ad>/ , rapor: Saved/A9_Indir.json
import os, json, urllib.request, zipfile, io, time
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = os.path.join(P, 'Kaynak_Varliklar', 'Indirilen'); R = {'model': {}, 'doku': {}, 'hata': []}
def al(u, bekle=60): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Aether9-Indir/1.0'}), timeout=bekle).read()
def yaz(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(d)
MODEL = 'vintage_spacecraft_instrument vintage_radio_transceiver television_02 retro_multimeter metal_tool_chest metal_toolbox fire_alarm korean_fire_extinguisher_01 modular_industrial_pipes_01 modular_electric_cables industrial_pastic_container ammo_box small_lpg_tank adjustable_wrench combination_wrench security_light binoculars Camera_01 cassette_player industrial_microscope ratchet_wrench pastic_torch_6v old_military_compressor power_box_01 utility_box_01 bench_vice_01 Drill_01 measuring_tape_01'.split()
for ad in MODEL:
    try:
        f = json.loads(al('https://api.polyhaven.com/files/'+ad)); b = json.loads(al('https://api.polyhaven.com/info/'+ad)); c = '2k' if '2k' in f['gltf'] else sorted(f['gltf'])[0]; g = f['gltf'][c]['gltf']; D = os.path.join(K, 'PolyHaven', ad)
        L = [(ad+'.gltf', g['url'])]+[(n, v['url']) for n, v in g.get('include', {}).items()]; top = 0
        for n, u in L:
            p = os.path.join(D, *n.split('/'))
            if not os.path.exists(p): yaz(p, al(u, 180))
            top += os.path.getsize(p)
        R['model'][ad] = {'coz': c, 'dosya': [n for n, _ in L], 'bayt': top, 'yazar': list(b.get('authors', {})), 'ad': b.get('name'), 'ucgen': b.get('polycount'), 'boyut_mm': b.get('dimensions'), 'url': 'https://polyhaven.com/a/'+ad, 'lisans': 'CC0'}
    except Exception as e: R['hata'].append([ad, str(e)[:200]])
    json.dump(R, open(os.path.join(P, 'Saved', 'A9_Indir.json'), 'w'), indent=1)
for ad in ('Metal032', 'Metal009', 'Rubber004', 'Fabric030', 'Fabric061', 'Fabric036', 'Metal050A'):
    D = os.path.join(K, 'ambientCG', ad)
    try:
        if not os.path.isdir(D): z = zipfile.ZipFile(io.BytesIO(al('https://ambientcg.com/get?file=%s_2K-JPG.zip' % ad, 240))); [yaz(os.path.join(D, os.path.basename(n)), z.read(n)) for n in z.namelist() if n.lower().endswith('.jpg')]
        R['doku'][ad] = {'dosya': sorted(os.listdir(D)), 'url': 'https://ambientcg.com/view?id='+ad, 'lisans': 'CC0'}
    except Exception as e: R['hata'].append([ad, str(e)[:200]])
R['bitti'] = True; json.dump(R, open(os.path.join(P, 'Saved', 'A9_Indir.json'), 'w'), indent=1)
