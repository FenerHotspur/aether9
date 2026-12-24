# Kitaplığın 19 kitabını kaynağından bir kez indirir, sözleşme metnini ve kaynağın adını çıkarır, paragrafları birleştirir. Çıktı: Content/Data/Books/NN.txt, rapor Saved/A9_Kitap.json
# Hepsinin yazarı ve çevirmeni en az 70 yıl önce ölmüştür (Savaş Sanatı, çevirmen Lionel Giles 1958: bu yüzden yok). python Tools/a9_kitap_indir.py
import json,os,re,time,urllib.request
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=os.path.join(P,'Content','Data','Books');os.makedirs(D,exist_ok=True)
# sıra: Tools/a9_kitap_doku.py ile aynı. no, kaynak no, başlıkta aranan, çevirmende aranan
YENI=[]
K=[(1727,'odyssey','butler'),(1497,'republic','jowett'),(15877,'aurelius','long'),(1004,'divine comedy','longfellow'),(829,'gulliver',''),(1342,'pride and prejudice',''),(521,'robinson crusoe',''),(996,'quixote','ormsby'),(84,'frankenstein',''),(11,'alice',''),(135,'mis','hapgood'),(2701,'moby',''),(2600,'war and peace','maude'),(2554,'crime and punishment','garnett'),(164,'twenty thousand leagues',''),(345,'dracula',''),(1661,'sherlock',''),(35,'time machine',''),(36,'war of the worlds','')]
R={'kitap':[],'hata':[]}
# 164: kaynağın kendi kaydında çevirmen yazmaz; Online Books Page onu Lewis Page Mercier (ölümü 1875) çevirisi, hafif kısaltılmış, diye kaydeder.
for n,(g,a,c) in enumerate(K):
    if os.path.exists(os.path.join(D,'%02d.txt'%n)): continue
    try:
        for u in('https://www.gutenberg.org/cache/epub/%d/pg%d.txt'%(g,g),'https://www.gutenberg.org/files/%d/%d-0.txt'%(g,g)):
            try: t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Aether9-Library/1.0 (one-time download)'}),timeout=120).read().decode('utf-8-sig','replace');break
            except Exception as e: t='';son=str(e)
        if not t: raise RuntimeError(son)
        t=t.replace('\r\n','\n');bas=t[:3000];ad=(re.search(r'^Title:\s*(.+)$',bas,re.M) or [0,''])[1];cv=(re.search(r'^(?:Translator|Editor):\s*(.+(?:\n\s+\S.*)*)$',bas,re.M) or [0,''])[1].replace('\n',' ')
        i=re.search(r'\*\*\*\s*START OF.*?\*\*\*',t,re.S);j=re.search(r'\*\*\*\s*END OF',t);x=t[i.end():j.start()].strip('\n')
        x=re.sub(r'^\s*Produced by.*?\n\n','',x,flags=re.S);sat=[]
        for b in re.split(r'\n\s*\n',x):
            L=[q.rstrip() for q in b.split('\n') if q.strip()]
            if not L or re.search(r'gutenberg|\[illustration|e-?text|transcriber',b,re.I) and len(b)<1500: continue
            siir=len(L)>1 and max(map(len,L))<=58 or any(q.startswith('    ') for q in L[1:]) and len(L)>1
            sat.append('\n'.join(q.strip() for q in L) if siir or max(map(len,L))<44 else ' '.join(q.strip() for q in L))
        x='\n\n'.join(sat).replace('_','').replace('--','\u2014');x=re.sub(r'(?i)project gutenberg\S*','',x);x=re.sub(r' {2,}',' ',x)
        ok=a in ad.lower() and (not c or c in (cv+x[:6000]).lower());f=os.path.join(D,'%02d.txt'%n)
        if ok: open(f,'w',encoding='utf-8',newline='\n').write(x);YENI.append(str(n))
        else: R['hata'].append([n,g,'başlık ya da çevirmen tutmadı',ad,cv])
        R['kitap'].append([n,g,ad,cv,len(x),ok,x[:300]])
    except Exception as e: R['hata'].append([n,g,str(e)[:200]])
    json.dump(R,open(os.path.join(P,'Saved','A9_Kitap.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1);time.sleep(3)
R['bitti']=True;json.dump(R,open(os.path.join(P,'Saved','A9_Kitap.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
if YENI: import subprocess,sys;subprocess.run([sys.executable,os.path.join(P,'Tools','a9_kitap_temiz.py'),D]+YENI)
