# Üç dilli metinler: Kaynak_Varliklar/Dil/*.txt (İngilizce|Dansk|Türkçe) -> Content/Data/Language/da.txt, tr.txt. Denetler; "eksik" ile koddaki çevrilmemiş yazıları listeler.
import glob,re,sys,collections
K='Kaynak_Varliklar/Dil/';O='Content/Data/Language/';R={};hata=0
for f in sorted(glob.glob(K+'*.txt')):
    for no,l in enumerate(open(f,encoding='utf-8'),1):
        l=l.rstrip('\n')
        if not l or l[0]==';': continue
        x=l.split('|')
        if len(x)!=3 or not all(v.strip() for v in x): print('BICIM',f,no,l[:80]);hata+=1;continue
        k=re.sub(r'\d+(?:[.,]\d+)*','#',x[0]).lower()
        if k in R and R[k][1:3]!=x[1:]: print('CIFT',f,no,x[0][:60])
        for d,v in zip(('da','tr'),x[1:]):
            n=x[0].count('#')+len(re.findall(r'\d+(?:[.,]\d+)*',x[0]));m=[int(q or 0) for q in re.findall(r'#([1-9]?)',v)]
            if m and (max(m)>n or len(m)>n+2): print('SAYI',f,no,d,l[:90]);hata+=1
            if x[0].count('*')==1 and v.count('*')!=1: print('YILDIZ',f,no,d,l[:90]);hata+=1
        R[k]=x
for i,d in ((1,'da'),(2,'tr')):
    open(O+d+'.txt','w',encoding='utf-8',newline='\n').write('; Tools/a9_dil.py uretir\n'+''.join('%s\t%s\n'%(x[0],x[i]) for x in R.values()))
print(len(R),'satir, hata',hata)
if 'eksik' in sys.argv:
    C=collections.defaultdict(list);W=[re.compile('^'+'.*'.join(map(re.escape,k.split('*')))+'$') for k in R if '*' in k]
    for f in glob.glob('Source/Aether9/P*/**/*.*',recursive=True):
        if any(q in f for q in('SelfTest','PadTest','A9TalkMind','A9Language')) or (len(sys.argv)>2 and sys.argv[2] not in f): continue
        s='\n'.join(l for l in open(f,encoding='utf-8').read().split('\n') if not re.search('UE_LOG|CVar|Cmd|#include|LoadObject|Debug|GConfig',l))
        for m in re.finditer(r'TEXT\("((?:[^"\\]|\\.)*)"\)',s):
            t=m.group(1).replace('\\"','"').replace('\\u2019','’').strip();u=re.sub(r'%[-+0-9.]*[dfsiux]',lambda q:'*' if q.group(0)[-1]=='s' else '#',t).replace('%%','%')
            if len(t)<3 or t[0]=='/' or re.search('[ığşöüçİ]',t) or not re.search('[A-Za-z]{2}',t) or re.match(r'^[A-Za-z0-9_./:-]+$',t) and not re.match(r'^[A-Z][a-z]+$|^[A-Z]{3,}$',t): continue
            k=re.sub(r'\d+(?:[.,]\d+)*','#',u).lower()
            if k in R or k.rstrip('.:?') in R or any(w.match(k) for w in W) or u in C[f]: continue
            C[f].append(u)
    for f in sorted(C): print('==',f,len(C[f]));print('\n'.join(C[f])) if len(sys.argv)>2 else 0
    print('toplam eksik',sum(map(len,C.values())))
