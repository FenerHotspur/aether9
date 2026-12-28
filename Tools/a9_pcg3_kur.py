# 3 x 3 km haritanın bitkileri: a9_pcg_kur.py ile aynı makine ve aynı türler; harita, kare ve yaşam alanı büyür.
#   UnrealEditor.exe Aether9.uproject -EnablePlugins=PCG -A9FLAsil -ExecCmds="py C:/.../Tools/a9_pcg3_kur.py"      Rapor: Saved/A9_PCG3_Kur.json
import unreal
_p0=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_m=open(_p0+'Tools/a9_pcg_kur.py',encoding='utf-8').read()
def deg(a,b):
    global _m
    if a not in _m: raise RuntimeError('a9_pcg_kur.py degismis: '+a[:60])
    _m=_m.replace(a,b)
deg("'A9_PCG_Kur')","'A9_PCG3_Kur')");deg("'/Game/Florida/Maps/L_A9_Florida'","'/Game/Florida/UcKm/Harita/L_A9_Florida_3km'");deg("KP=KF+'Pcg/'","KP=KF+'Pcg3/'")
deg("(('T_FL_Habitat',1024),('T_FL_Habitat2',4096))","(('T_FL3_Habitat',2048),('T_FL3_Habitat2',4096))");deg("m=('T_FL_Habitat',","m=('T_FL3_Habitat',");deg("m=('T_FL_Habitat2',","m=('T_FL3_Habitat2',")
deg("MER=(30850.,-49200.);YARI=100850.","MER=(36250.,-18750.);YARI=151250.");deg("KIYI=(86000.,132000.,-150000.,51600.)","KIYI=(55000.,187400.,-170000.,132400.)");deg("HEP=(-70000.,131600.,-150000.,51600.)","HEP=(-115000.,187400.,-170000.,132400.)")
deg("open(KF+'arazi_kasaba.r16','rb')","open(KF+'arazi_3km_yollu.r16','rb')");deg("2*(int(round(y+1500))*2017+int(round(x+700)))","2*(int(round(y+1700))*3025+int(round(x+1150)))");deg("open(KP+'lamba_yol.json')","open(KF+'Pcg/lamba_yol.json')")
deg("'/Florida/Maps/')","'/Florida/UcKm/')");deg("'Saved/A9_FL_agac.json'","'Saved/A9_FL3_agac.json'");deg("Cizge('PCG_FL_'+ad)","Cizge('PCG_FL3_'+ad)")
deg("kutu=HEP,ppm=.012,ex=330.","kutu=HEP,ppm=.009,ex=330.");deg("kutu=HEP,ppm=.10,ex=110.","kutu=HEP,ppm=.06,ex=110.")      # sahip, 28 Aralık 04:27: "over vegetation yapmaz umarım"
exec(compile(_m,'a9_pcg3_kur_ic','exec'),globals())
