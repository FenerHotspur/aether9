# Ses kaydı: her ses dosyası, nereden geldiği, süresi, tepe ve yaklaşık yüksekliği. Çıktı: Documentation/SOUND_REGISTER.csv + özet .md. python3 Tools/a9_ses_kaydi.py
import glob,os,re,csv,numpy as np,soundfile as sf
KOD={p:open(p,encoding='utf-8',errors='ignore').read() for p in glob.glob('Tools/**/*.py',recursive=True) if 'kaydi' not in p}
OY=''.join(open(p,encoding='utf-8',errors='ignore').read() for p in glob.glob('Source/**/*.*',recursive=True))+''.join(open(p,encoding='utf-8',errors='ignore').read() for p in glob.glob('Content/Data/**/*.*',recursive=True) if p.endswith(('.json','.txt','.csv')))
def kaynak(f):
    n=os.path.basename(f)[:-4];k=re.sub(r'_?\d+$','',n);d=os.path.basename(os.path.dirname(f))
    for a in(n,k,re.sub(r'^SW_','',k)):
        c=[p for p,s in KOD.items() if a in s and re.search(r'ses|uret|radyo|telsiz|teyp|imza|film|prolog|sound|wav',s) and not p.endswith('_kur.py') and 'test' not in p]
        if c: return min(c,key=lambda p:(not re.search('ses|uret|teyp|imza',p),len(p)))
    c=[p for p,s in KOD.items() if '/%s/'%d in s and 'wav' in s and not p.endswith('_kur.py')];return c[0] if c else '?'
R=[]
for f in sorted(glob.glob('Kaynak_Varliklar/**/*.wav',recursive=True)+glob.glob('Kaynak_Varliklar/**/*.ogg',recursive=True)):
    x,sr=sf.read(f,always_2d=True);m=x.mean(1);w=int(.4*sr);b=[np.mean(m[i:i+w]**2) for i in range(0,max(1,len(m)-w),w//2)] or [np.mean(m**2)];b=np.array(b);g=b[b>max(b.max()*1e-3,1e-10)]
    t=float(np.abs(x).max());n=os.path.basename(f)[:-4];k=re.sub(r'\d+$','',n)
    R.append(dict(file=f.replace('Kaynak_Varliklar/',''),seconds=round(len(x)/sr,2),rate=sr,channels=x.shape[1],peak_db=round(20*np.log10(t+1e-9),1),loud_db=round(10*np.log10((g.mean() if len(g) else 1e-12)+1e-12),1),clipped=int((np.abs(x)>=.9999).sum()>3),made_by=kaynak(f),named_in_game='yes' if n in OY or k in OY or re.sub(r'^SW_[A-Z]{2}_','',k) in OY else 'indirect'))
with open('Documentation/SOUND_REGISTER.csv','w',newline='',encoding='utf-8') as o: q=csv.DictWriter(o,R[0].keys());q.writeheader();q.writerows(R)
G={}
for r in R: G.setdefault(os.path.dirname(r['file']),[]).append(r)
print(len(R),'ses',sum(r['clipped'] for r in R),'kırpılmış',sum(r['made_by']=='?' for r in R),'kaynağı belirsiz')
L=['| %s | %d | %.0f | %.0f to %.0f | %s |'%(g,len(v),sum(r['seconds'] for r in v),min(r['loud_db'] for r in v),max(r['loud_db'] for r in v),', '.join(sorted({os.path.basename(r['made_by']) for r in v})[:5])) for g,v in G.items()]
open('/tmp/ses_tablo.txt','w').write('\n'.join(L));print('\n'.join(L));print([ (r['file'],r['made_by']) for r in R if r['made_by']=='?' or r['clipped']][:20])
