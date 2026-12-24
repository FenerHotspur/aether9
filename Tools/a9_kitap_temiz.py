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
    s='\n\n'.join(o);s=re.sub(r'\[Illustration[^\]]*\]?','',s);s=re.sub(r'\n{3,}','\n\n',s)
    # kitabın kendisinden önceki yayınevi sayfaları ve başkasının önsözü atılır
    B={2:('\n\nTHE THOUGHTS\n\nOF\n\nMARCUS AURELIUS','THE THOUGHTS'),5:('\n\nIt is a truth universally','PRIDE AND PREJUDICE\n\nby Jane Austen\n\nCHAPTER I.\n\nIt is'),18:('\n\nThe War of the Worlds','The War')}.get(n)
    if B: i=s.index(B[0]);s=B[1]+s[i+2:][len(B[1].split('\n\n')[-1]):]
    open(P+'%02d.txt'%n,'w',encoding='utf-8',newline='\n').write(s);print(n,len(t),len(s),ascii(s[:110]))
