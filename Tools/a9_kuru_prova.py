# Kuru prova: Unreal kurucu betiğini laptopa göndermeden, sahte bir unreal ile koşar; ad, girinti, dosya hatasını burada yakalar.   python3 -I Tools/a9_kuru_prova.py a9_so_kur.py
import sys,types,os,re
from unittest.mock import MagicMock
class U(MagicMock):
    pass
u=U(name='unreal');P='/tmp/sahte_proje/'
os.makedirs(P+'Saved',exist_ok=True)
for d in('Tools','Kaynak_Varliklar','Content','Config','Documentation'):
    if not os.path.exists(P+d): os.symlink(''+os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+d,P+d)
u.Paths.convert_relative_path_to_full=lambda x:P;u.Paths.project_dir=lambda:P
import glob as _g
_n=set()
for f in _g.glob(P+'Tools/a9_*.py'):
    for m in re.finditer(r'isinstance\(([^()]*(?:\([^()]*\))?[^()]*)\)',open(f,encoding='utf-8',errors='ignore').read()): _n|=set(re.findall(r'\b(?:unreal|E|u)\.([A-Z]\w+)',m.group(1)))
for n in _n: setattr(u,n,type(n,(MagicMock,),{}))
u.log_error=lambda s:print('UE',s)
u.SystemLibrary.get_command_line=lambda:''
sys.modules['unreal']=u;sys.argv=['x',sys.argv[1]]
exec(compile(open(P+'Tools/a9_kos.py').read(),'kos','exec'),globals())
# adımlar hatayı yutar ve rapora yazar (radyo modelleri 29 Aralık'ta böyle atlandı): rapordaki hata burada da hatadır
if R_:=globals().get('R'):
    if isinstance(R_,dict) and R_.get('hata'): [print('ADIM HATASI',str(h)[-700:]) for h in R_['hata']];sys.exit(1)
