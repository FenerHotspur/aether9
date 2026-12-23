# Whisper (cevrimdisi konusma tanima, MIT) programini ve modelini resmi kaynagindan indirir, SHA-256 ile dogrular.
#   python Tools/a9_whisper_indir.py     cikti: ThirdParty/Whisper/ , rapor: Saved/A9_Whisper.json
import os, json, urllib.request, zipfile, hashlib, shutil
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = os.path.join(P, 'ThirdParty', 'Whisper'); G = os.path.join(P, 'Saved', 'Whisper_gecici'); R = {'dosya': [], 'hata': []}
SURUMLER = ('b5454', 'v1.9.2')      # b5454: 1.9.5 ile ayni gunun derlemesi; yoksa 1.9.2 (baslik duzeni 1.8.2-1.9.5 arasinda ayni)
MODEL, MODEL_SHA = 'ggml-small-q5_1.bin', 'ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb'
def ac(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Aether9-Indir/1.0'}), timeout=120)
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def al(u, p, want):
    if not (os.path.exists(p) and sha(p) == want):
        with ac(u) as r, open(p + '.yarim', 'wb') as f: shutil.copyfileobj(r, f, 1 << 20)
        got = sha(p + '.yarim')
        if got != want: os.remove(p + '.yarim'); raise RuntimeError('SHA-256 uymuyor: %s %s' % (os.path.basename(p), got))
        os.replace(p + '.yarim', p)
    R['dosya'].append([os.path.basename(p), os.path.getsize(p), want])
def rapor(): json.dump(R, open(os.path.join(P, 'Saved', 'A9_Whisper.json'), 'w'), indent=1)
os.makedirs(K, exist_ok=True); os.makedirs(G, exist_ok=True)
try:
    a = None; R['varliklar'] = {}
    for s in SURUMLER:
        rel = json.loads(ac('https://api.github.com/repos/ggml-org/whisper.cpp/releases/tags/' + s).read())
        R['varliklar'][s] = [[x['name'], x['size'], x.get('digest')] for x in rel['assets']]
        uygun = [x for x in rel['assets'] if x['name'].lower().endswith('.zip') and 'x64' in x['name'].lower() and 'whisper' in x['name'].lower() and not any(k in x['name'].lower() for k in ('cuda', 'cublas', 'blas', 'vulkan', 'linux', 'ubuntu', 'macos', 'arm'))]
        if uygun: a = uygun[0]; R['secilen'] = [s, a['name']]; break
    if not a: raise RuntimeError('Windows x64 paketi bulunamadi')
    ZIP = a['name']
    if not (a.get('digest') or '').startswith('sha256:'): raise RuntimeError('GitHub SHA-256 vermedi')
    z = os.path.join(G, ZIP); al(a['browser_download_url'], z, a['digest'][7:])
    with zipfile.ZipFile(z) as f:
        R['zip'] = [[i.filename, i.file_size] for i in f.infolist()]
        for i in f.infolist():
            n = os.path.basename(i.filename)
            if n.lower().endswith('.dll') and (n.lower() == 'whisper.dll' or n.lower().startswith('ggml')):
                open(os.path.join(K, n), 'wb').write(f.read(i))
    al('https://huggingface.co/ggerganov/whisper.cpp/resolve/main/' + MODEL, os.path.join(K, MODEL), MODEL_SHA)
    al('https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base-q5_1.bin', os.path.join(K, 'ggml-base-q5_1.bin'), '422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898')
    shutil.copy(os.path.join(P, 'Source', 'ThirdParty', 'Whisper', 'LICENSE'), os.path.join(K, 'LICENSE.txt'))
except Exception as e: R['hata'].append(repr(e)[:400])
R['klasor'] = {n: os.path.getsize(os.path.join(K, n)) for n in sorted(os.listdir(K))}; R['bitti'] = True; rapor()
