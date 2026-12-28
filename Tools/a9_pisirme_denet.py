"""Pakete girmeme denetimi: kodun adıyla (metin yoluyla) yüklediği her /Game/... klasörü, DefaultGame.ini'de "her zaman pişir" listesinde ya da bir haritanın bağıyla mı geliyor?
Editörde her şey bulunur, pakette bulunmaz: bu yüzden eksik klasör ancak pakette ses ve model yokluğu olarak görünür. Çıkış kodu 1: eksik var. python3 Tools/a9_pisirme_denet.py"""
import re,glob,os,sys
P=os.path.dirname(os.path.abspath(__file__))+'/../'
ini=open(P+'Config/DefaultGame.ini',encoding='utf-8',errors='ignore').read();AC=re.findall(r'AlwaysCook=\(Path="([^"]+)"',ini);NC=re.findall(r'NeverCook=\(Path="([^"]+)"',ini)
Y={}
for f in glob.glob(P+'Source/Aether9/**/*.*',recursive=True):
    if not f.endswith(('.cpp','.h')): continue
    s=open(f,encoding='utf-8',errors='ignore').read()
    s=re.sub(r'//[^\n]*','',s)
    for m in re.finditer(r'"(/Game/[A-Za-z0-9_/]+)',s): Y.setdefault(m.group(1),set()).add(os.path.basename(f))
ic=lambda y,L:any(y==a or y.startswith(a+'/') or y.rstrip('/')==a for a in L)
eks=sorted(y for y in Y if not ic(y,AC))
for y in eks: print('EKSIK',y,'<-',', '.join(sorted(Y[y]))[:110])
print(len(Y),'yol,',len(eks),'listede degil,',len(AC),'klasor pisiyor');sys.exit(bool(eks))
