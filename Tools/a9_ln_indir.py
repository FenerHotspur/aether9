# Seyir odası için CC0 modeller (Poly Haven). Editor gerekmez. Rapor: Saved/A9_LN_Indir.json
#   katalog : adayların listesi (Saved/A9_LN_Katalog.json) ve küçük resimleri (Saved/ln_kucuk.tar)
#   al      : ISTE listesini indirir -> Kaynak_Varliklar/Indirilen/PolyHaven/<ad>/
import os, json, sys, tarfile, io, urllib.request
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = os.path.join(P, 'Kaynak_Varliklar', 'Indirilen', 'PolyHaven'); S = os.path.join(P, 'Saved')
R = {'model': {}, 'hata': []}
def al(u, bekle=60): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Aether9-Indir/1.0'}), timeout=bekle).read()
def yaz(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(d)
def rapor(): json.dump(R, open(os.path.join(S, 'A9_LN_Indir.json'), 'w'), indent=1)
ISTE = 'mid_century_lounge_chair coffee_table_round_01 modern_ceiling_lamp_01 chess_set ceramic_vase_01 ceramic_vase_04 potted_plant_04 decorative_book_set_01 wall_clock tea_set_01'.split()
if 'katalog' in sys.argv:
    A = json.loads(al('https://api.polyhaven.com/assets?t=models', 180)); L = {}
    AR = 'lamp light lighting seating chair sofa table clock telephone phone chess vase planter potted plant glass cup mug bottle tray speaker telescope carpet rug cushion pillow book television ottoman stool bowl ashtray'.split()
    for ad, b in A.items():
        m = ' '.join([ad.lower()]+[x.lower() for x in b.get('categories', [])+b.get('tags', [])])
        if any(a in m for a in AR): L[ad] = {'kat': b.get('categories'), 'uc': b.get('polycount'), 'mm': [round(x) for x in b.get('dimensions') or []], 'yazar': list(b.get('authors', {}))}
    json.dump(L, open(os.path.join(S, 'A9_LN_Katalog.json'), 'w'))
    with tarfile.open(os.path.join(S, 'ln_kucuk.tar'), 'w') as T:
        for ad in L:
            try: d = al('https://cdn.polyhaven.com/asset_img/thumbs/%s.png?width=200&height=200' % ad); i = tarfile.TarInfo(ad+'.png'); i.size = len(d); T.addfile(i, io.BytesIO(d))
            except Exception as e: R['hata'].append([ad, 'resim '+str(e)[:120]])
    R['katalog'] = len(L); rapor()
for ad in ISTE:
    try:
        f = json.loads(al('https://api.polyhaven.com/files/'+ad)); b = json.loads(al('https://api.polyhaven.com/info/'+ad)); c = '2k' if '2k' in f['gltf'] else sorted(f['gltf'])[0]; g = f['gltf'][c]['gltf']; D = os.path.join(K, ad); top = 0
        F = [(ad+'.gltf', g['url'])]+[(n, v['url']) for n, v in g.get('include', {}).items()]
        for n, u in F:
            p = os.path.join(D, *n.split('/'))
            if not os.path.exists(p): yaz(p, al(u, 240))
            top += os.path.getsize(p)
        R['model'][ad] = {'coz': c, 'dosya': [n for n, _ in F], 'bayt': top, 'yazar': list(b.get('authors', {})), 'ad': b.get('name'), 'ucgen': b.get('polycount'), 'boyut_mm': b.get('dimensions'), 'url': 'https://polyhaven.com/a/'+ad, 'lisans': 'CC0'}
    except Exception as e: R['hata'].append([ad, str(e)[:200]])
    rapor()
R['bitti'] = True; rapor()
