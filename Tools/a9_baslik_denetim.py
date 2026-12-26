# Derlemeden önce iki sık hata: (1) yalnız adı bildirilmiş türün üyesi, başlığı eklenmemiş dosyada kullanılıyor; (2) başka .cpp'nin yerel işlevi çağrılıyor.   python3 -I Tools/a9_baslik_denetim.py
import re,glob,os,collections
R=os.path.dirname(os.path.abspath(__file__))+'/../Source/Aether9/';H={f:open(f,encoding='utf-8',errors='ignore').read() for f in glob.glob(R+'**/*.h',recursive=True)};C={f:open(f,encoding='utf-8',errors='ignore').read() for f in glob.glob(R+'**/*.cpp',recursive=True)}
sil=lambda s:re.sub(r'"(?:\\.|[^"\\\n])*"','""',re.sub(r'//[^\n]*|/\*.*?\*/','',s,flags=re.S));C={f:sil(s) if 0 else s for f,s in C.items()};n=0
TANIDIK={('A9AcousticsSubsystem.cpp','Ear'),('A9ExpeditionSilo.cpp','Body'),('A9MomentWidget.cpp','Ink'),('A9MomentWidget.cpp','Paper'),('A9Coach.cpp','Soft'),('A9Type.cpp','Out'),('A9Tablet.cpp','Soft'),('A9Tablet.cpp','Paper'),('A9OpsTerminal.cpp','Mid')}      # derlendiği bilinen satırlar
bas={os.path.basename(f):s for f,s in H.items()}
def ek(s,g=None):                                                          # bir dosyanın kendi başlıklarımız üzerinden aldığı bütün başlık adları
    g=g if g is not None else set()
    for i in re.findall(r'#include\s+"([^"]+)"',s):
        b=os.path.basename(i)
        if b not in g: g.add(b);ek(bas.get(b,''),g)
    return g
for h,s in H.items():
    uye=[(t,a) for t,a in re.findall(r'(?:TObjectPtr|TWeakObjectPtr)<class (\w+)>>?\s+(\w+)',s)];snf=re.findall(r'class (?:AETHER9_API )?([UA]A9\w+)\s*:',s)
    if not uye or not snf: continue
    for c,t in C.items():
        if not any(k+'::' in t for k in snf): continue
        g=ek(t);t2=sil(t)
        for tur,ad in set(uye):
            if tur[1:]+'.h' in g or tur+'.h' in g or not re.search(r'(?<![\w.>])%s(?:\[[^\]]*\])?->'%ad,t2) or any(re.search(r'class (?:\w+_API )?%s\s*(?:final\s*)?:'%tur,bas.get(x,'')) for x in g): continue
            if (os.path.basename(c),ad) in TANIDIK: continue
            print('BASLIK EKSIK',os.path.relpath(c,R),ad,tur);n+=1
yerel=collections.defaultdict(set);DEF=re.compile(r'^\t?(?:static |inline |constexpr |FORCEINLINE )*(?:const )?[A-Za-z_][\w:<>,]*[ *&]+(\w+)\([^;{}]*\)(?: const)?\s*(?:\{|$)',re.M)
for c,t in C.items():
    for ad in DEF.findall(sil(t)): yerel[ad].add(c)
hep=' '.join(H.values());gen={a for a in yerel if re.search(r'\b%s\s*\('%a,hep)}
for c,t in C.items():
    t2=sil(t)
    for ad in set(re.findall(r'(?<![\w.:>~])([A-Z]\w+)\(',t2)):
        if ad in yerel and c not in yerel[ad] and ad not in gen and not re.search(r'\b%s\s*=\s*\[|auto %s\b|struct %s\b|[*&\w>] %s\('%(ad,ad,ad,ad),t2) and (os.path.basename(c),ad) not in TANIDIK: print('BASKA DOSYANIN ISLEVI',os.path.relpath(c,R),ad,'<-',os.path.basename(next(iter(yerel[ad]))));n+=1
print('baslik denetimi: %d supheli'%n)
