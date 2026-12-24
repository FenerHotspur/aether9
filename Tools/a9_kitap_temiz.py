# İndirilen kitap metinlerinden dizgi artıklarını ayıklar (resim adları, sayfa taraması notları, yalnız ']' satırlar) ve metni kitabın kendi başına başlatır. python3 Tools/a9_kitap_temiz.py <kaynak klasör>
import re,sys,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Content/Data/Books/';os.makedirs(P,exist_ok=True)
for n in (map(int,sys.argv[2:]) if len(sys.argv)>2 else range(19)):
    if not os.path.exists(os.path.join(sys.argv[1],'%02d.txt'%n)): print(n,'yok');continue
    t=open(os.path.join(sys.argv[1],'%02d.txt'%n),encoding='utf-8').read();o=[]
    for b in t.split('\n\n'):
        k=b.strip()
        if not k or re.fullmatch(r'[\]\[\s]+|Full Size|\S+\.jpg.*|Illustration.*|\*+(\s*\*)*',k,re.I) or re.search(r'\.jpg|ebook|e-book|pgdp|www\.|https?:|transcri',k,re.I) and len(k)<900: continue
        k=re.sub(r'\n\]$','',k);k=re.sub(r'\[(?:Pg|Page)?\s*\d+\]','',k);o.append(k)
    s='\n\n'.join(o);s=re.sub(r'\[[A-Z]\]','',s) if n==2 else s;s=re.sub(r'\[Illustration[^\]]*\]?','',s);s=re.sub(r'\n{3,}','\n\n',s)
    # kitabın kendisinden önceki yayınevi sayfaları ve başkasının önsözü atılır
    B={2:('\n\nTHE THOUGHTS\n\nOF\n\nMARCUS AURELIUS','THE THOUGHTS'),5:('\n\nIt is a truth universally','PRIDE AND PREJUDICE\n\nby Jane Austen\n\nCHAPTER I.\n\nIt is'),18:('\n\nThe War of the Worlds','The War')}.get(n)
    if B: i=s.index(B[0]);s=B[1]+s[i+2:][len(B[1].split('\n\n')[-1]):]
    # içindekiler listesi kesilir: ilk başlığın metinde ikinci kez geçtiği yere kadar
    d=lambda x:re.sub(r'[^a-z0-9]+',' ',x.lower()).strip();m=re.search(r'(?im)^(?:table of )?contents\b.*$',s[:6000])
    ilk={4:('The author of these Travels',1),9:('Alice was beginning to get very tired',1),14:('The year 1866 was signalised',1),15:('3 May. Bistritz',3),17:('The Time Traveller (for so it will',1),18:('No one would have believed in the last',2)}.get(n)
    if ilk:                                               # liste biçimi tutmayan kitaplar: ilk cümleden önceki başlıklar korunur
        i=s.find(ilk[0]);i=i if i>0 else s.index(ilk[0].split()[-1]);j=s.rfind('\n\n',0,i)
        for _ in range(ilk[1]): j=s.rfind('\n\n',0,j)
        s=(s[:m.start()] if m else s[:s.index('NEW YORK')] if n==15 else '').rstrip()+s[j:]
    elif m:
        q=[l for l in s[m.end():m.end()+4000].split('\n') if d(l)];kes=0
        for e in q[:3]:
            k=[x.start() for x in re.finditer(r'(?m)^.*$',s[m.end():m.end()+60000]) if d(x.group())==d(e) or d(x.group()) and len(d(x.group()))>8 and d(x.group())==d(re.sub(r'\s+\d+$','',e))]
            if len(k)>1: kes=m.end()+k[1];break
        if kes: s=s[:m.start()].rstrip()+'\n\n'+s[kes:]
    open(P+'%02d.txt'%n,'w',encoding='utf-8',newline='\n').write(s);print(n,len(t),len(s),ascii(s[:110]))
