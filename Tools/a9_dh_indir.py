# Dark Horizon arazisi: Ay'ın uzak yüzünden (Güney Kutbu-Aitken havzası) gerçek yükseklik modelleri. LROC NAC DTM, NASA / GSFC / Arizona State University.
#   python Tools/a9_dh_indir.py     cikti: Kaynak_Varliklar/09_Yorunge/NASA/ (depoya konmaz), rapor: Saved/A9_DH_Indir.json
import os, json, urllib.request, time
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(P, 'Kaynak_Varliklar', '09_Yorunge', 'NASA'); R = {'dosya': {}, 'hata': []}
K = 'https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/DATA/SDP/NAC_DTM/'
for u in ('CHANGE4/NAC_DTM_CHANGE4.LBL', 'CHANGE4/NAC_DTM_CHANGE4.TIF', 'CHANGE6/NAC_DTM_CHANGE6.LBL', 'CHANGE6/NAC_DTM_CHANGE6.TIF'):
    p = os.path.join(D, os.path.basename(u))
    try:
        if not os.path.exists(p):
            with urllib.request.urlopen(urllib.request.Request(K+u, headers={'User-Agent': 'Aether9-Indir/1.0'}), timeout=120) as f, open(p+'.yarim', 'wb') as g:
                while True:
                    b = f.read(1 << 20)
                    if not b: break
                    g.write(b)
            os.replace(p+'.yarim', p)
        R['dosya'][os.path.basename(u)] = os.path.getsize(p)
    except Exception as e: R['hata'].append([u, str(e)[:200]])
    json.dump(R, open(os.path.join(P, 'Saved', 'A9_DH_Indir.json'), 'w'), indent=1)
R['bitti'] = True; json.dump(R, open(os.path.join(P, 'Saved', 'A9_DH_Indir.json'), 'w'), indent=1)
