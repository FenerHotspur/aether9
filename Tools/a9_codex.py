# Bilgi arşivi: Kaynak_Varliklar/Codex/*.txt -> Content/Data/Codex/codex.txt. Kimlik, koşul, bağlantı, kaynak ve çizim denetimi. "ceviri": çevrilmemiş yazıları yazar.
import glob,re,sys,os
K='Kaynak_Varliklar/Codex/';hata=0;E={};D={};out=[];cur=None;metin=[]
KURAL={'landings','splash','docks','launches','samples','evasec','orbit','poweron','career','finds','cores','works','plans','marsplans','pumped','buildings','stage','relaytest','visits','horizon','legread','itv','itvtests','b_hab','b_sci','b_isru','b_med','b_green','rover','note_a','note_b','note_pump','note_fuel','note_any','marsorbit','marslanding','meteor'}
def h(*a):
    global hata;hata+=1;print('HATA',*a)
def kural(r,n):
    if r.strip()=='open': return
    for p in re.split(' or | and ',r):
        m=re.fullmatch(r'\s*(\w+)>=(\d+)\s*',p)
        if not m or m.group(1) not in KURAL: h(n,'kosul',r)
for f in sorted(glob.glob(K+'*.txt')):
    for no,l in enumerate(open(f,encoding='utf-8'),1):
        l=l.rstrip()
        if not l or l[0]==';': continue
        n='%s:%d'%(os.path.basename(f),no);op,r=l[0],l[2:]
        if op=='@':
            p=[x.strip() for x in r.split('|')]
            if len(p)!=7: h(n,'alan',len(p));continue
            if p[0] in E: h(n,'cift',p[0])
            cur=E[p[0]]=dict(p=p,t=0,l=[],s=0,n=n);mark=None;kural(p[4],n);metin+=[p[2],p[3]]+([p[5]] if p[5] else [])
        elif op=='=': mark=D[r.strip()]=[]
        elif mark is not None:
            if op not in 'LDABFCETGZ': h(n,'cizim',l)
            m=re.match(r'(\*\w+ )?((?:-?[\d.]+ ?)*)(.*)',r);s=m.group(2).split()
            if op in 'LD' and (len(s)<4 or len(s)%2): h(n,'cizgi',l)
            t=m.group(3).strip()
            if op=='T' and len(s)<4: h(n,'yazi',l)
            if op in 'TB' and len(s)>=4:   # T ve B'de dört sayıdan sonrası yazıdır
                q=re.sub(r'^\*\w+ ','',r).split(' ');t=' '.join(q[4:]).strip()
            if t: metin.append(t)
            mark.append(l)
        elif op=='?': kural(r,n)
        elif op in 'HSEF': cur['t']+=1;metin.append(r)
        elif op=='V':
            if ' = ' not in r: h(n,'olcu',l)
            else: metin+=r.split(' = ')
        elif op=='>': cur['l']=r.split(', ')
        elif op=='#': cur['s']+=1
        elif op!='L': h(n,'satir',l)
        if '|' in r and op!='@': h(n,'boru',l)
        out.append(l)
for k,e in E.items():
    for x in e['l']:
        if x not in E: h(e['n'],'bag',x)
    d=e['p'][6]
    if not d.startswith('globe') and d not in D: h(e['n'],'cizim yok',d)
    if not e['t'] or not e['s']: h(e['n'],'bos')
os.makedirs('Content/Data/Codex',exist_ok=True)
open('Content/Data/Codex/codex.txt','w',encoding='utf-8',newline='\n').write('\n'.join(out)+'\n')
print(len(E),'sayfa',len(D),'cizim',sum(e['t'] for e in E.values()),'paragraf',sum(len(m.split()) for m in metin),'sozcuk, hata',hata)
if 'ceviri' in sys.argv:
    R=set()
    for f in glob.glob('Kaynak_Varliklar/Dil/*.txt'):
        for l in open(f,encoding='utf-8'):
            if '|' in l and l[0]!=';': R.add(re.sub(r'\d+(?:[.,]\d+)*','#',l.split('|')[0]).lower())
    s=[]
    for m in metin:
        if re.sub(r'\d+(?:[.,]\d+)*','#',m).lower() not in R and re.search('[A-Za-z]{2}',m) and m not in s: s.append(m)
    print('\n'.join(s));print('eksik',len(s))
