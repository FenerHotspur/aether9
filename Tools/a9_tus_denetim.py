# Tuş rehberinin denetimi: bildirilen her kumanda tuşu o dosyada rehber dışında gerçekten okunuyor mu, her yazının Danca ve Türkçesi var mı.
#   python3 -I Tools/a9_tus_denetim.py        çıkış 1 = uymayan var
import re,glob,os,sys
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));kotu=0;yazi=set();n=0
# Aynı fiziksel tuşun iki adı
ES={'Gamepad_RightTrigger':'Gamepad_RightTriggerAxis','Gamepad_LeftTrigger':'Gamepad_LeftTriggerAxis','Gamepad_LeftY':'Gamepad_LeftX','Gamepad_RightY':'Gamepad_RightX'}
es=lambda x:ES.get(x,x)
# Kendi okumayıp başka sınıfın okuduğu tuşlar: (dosya, tuş) -> okuyan
BASKA={('A9ExpeditionGuide.cpp',None):['Expedition/A9ExpeditionController.cpp','Player/AstronautPawn.cpp'],('AstronautPawn.cpp',None):['Mission/A9Coach.cpp']}
KOKPIT={'Gamepad_LeftX','Gamepad_RightX'}                                      # yön ve bakış: kokpitte Enhanced Input eşlemesinden
for f in glob.glob(K+'/Source/Aether9/Private/**/*.cpp',recursive=True):
    s=open(f,encoding='utf-8').read();ad=os.path.basename(f)
    if 'UA9PadGuide::Offer(' not in s or ad=='A9PadGuide.cpp': continue
    dis=s;blok=[]
    for m in re.finditer(r'UA9PadGuide::Offer\(|\bL\.Add\(\{ \{',s):
        i=m.start();d=0;j=i
        while True:
            c=s[j]
            d+=c=='(';d-=c==')';j+=1
            if c==')' and d==0: break
        blok.append(s[i:j])
    for b in blok: dis=dis.replace(b,'')
    for y in BASKA.get((ad,None),[]): dis+=open(K+'/Source/Aether9/Private/'+y,encoding='utf-8').read()
    okunan={es(x) for x in re.findall(r'EKeys::(Gamepad_\w+)',dis)}
    if ad=='A9ExpeditionGuide.cpp': okunan|=KOKPIT|{'Gamepad_RightTriggerAxis','Gamepad_LeftTriggerAxis'}      # Stick() ve gaz: pilotun eşlemesi
    for b in blok:
        for t in {es(x) for x in re.findall(r'EKeys::(Gamepad_\w+)',b)}:
            n+=1
            if t not in okunan: kotu+=1;print('OKUNMUYOR',ad,t,b[:60].replace('\n',' '))
        for sat in re.findall(r'\{ \{ EKeys[^}]*\}, (.*)',b): yazi|=set(re.findall(r'TEXT\("([^"]+)"\)',sat)[1:] if not sat.startswith('b') else re.findall(r'TEXT\("([^"]+)"\)',sat)[2:])
    if ad=='AstronautPawn.cpp':
        for sat in re.findall(r'\t\tAdd\(\w+, TEXT\("[^"]*"\), (.*)',s): yazi|=set(re.findall(r'TEXT\("([^"]+)"\)',sat))
    if ad=='A9ExpeditionWalk.cpp': yazi|=set(re.findall(r'Use = [^;]*?TEXT\("([^"]+)"\)',s))|{'Drive the truck'}
yazi={y for y in yazi if y.strip() and y!='E: '}
var={}
for d in('da','tr'): var[d]={l.split('\t')[0] for l in open(K+'/Content/Data/Language/%s.txt'%d,encoding='utf-8')}
eksik=sorted(y for y in yazi if any(y not in var[d] for d in var))
print(n,'tuş bildirimi,',kotu,'uymayan;',len(yazi),'yazı,',len(eksik),'çevirisi eksik')
for y in eksik: print('  ',y)
sys.exit(1 if kotu or eksik else 0)
