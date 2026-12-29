"""STANDART KAPISI (sahip, 28 Aralık 2026 16:11: "sen kendin hatırla artık her işte"). Oyuna giden her paketten önce çalışır; kalan varsa paket yapılmaz.
python3 Tools/a9_standart.py <eski commit>      Bakar: SES_DERSI.md (sınav, en az üç çekim), HLSL/py söz dizimi yok sayılmaz, korunan dünyalara dokunulmaz.
Bir kural bilerek aşılıyorsa sebebi ISTISNA tablosuna yazılır; boş geçilmez."""
import os,re,subprocess,sys,glob
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..');sys.path.insert(0,'Tools');import a9_ses_olc as so
eski=sys.argv[1];D=[f for f in subprocess.run(['git','diff','--name-only',eski,'HEAD'],capture_output=True,text=True).stdout.split('\n') if f and os.path.exists(f)];K=[]
ISTISNA={'SW_VH_Pala':'altı palanın saniyede 18,5 vuruşu: rotorun kendi hızı','SW_VH_Kuyruk':'kuyruk rotoru: makine sesi','SW_VH_Disli':'dişli kutusunun inlemesi: makine sesi','SW_VH_Vinc':'hidrolik vinç: makine sesi','SW_VH_Turbin':'türbin: sürekli ton','SW_VH_Mars':'türbin yükselirken ateşleyici tıkırtısı','SW_AK_Telefon':'telefon zili: tokmak hattın 20 Hz akımıyla iki çana sırayla vurur, titreşim zilin kendisidir','SW_AK_Kepenk':'kepenk: zincir baklaları kasnağa düzenli oturur','SW_AK_Demlik':'kaynayan demlik: kabarcık ve kapak tıkırtısı','SW_CK_Difer':'dingil dişlisinin inlemesi: makine sesi, sürekli ton','SW_CK_Pompa':'hidrolik pompa ötüşü: makine sesi, sürekli ton','SW_CK_Kompres':'kompresör 25 vuruş/sn: makinenin kendi hızı','SW_CK_FrenCiyak':'balata ötüşü 2,2 kHz, insan sesi bandının üstünde'}
# 1 ses sınavı
for f in D:
    if f.endswith('.wav') and '/Florida/' in f and 'Soz_' not in f and '/Radyo/' not in f:
        if 'SW_DG_' in f: continue      # gerçek hayvan ve gök kaydı (NPS): hayvanın gırtlağı vardır, sesin başı doğaldır; dinlenerek kesildi
        r,t,H=so.olc(f);ad=re.sub(r'_\d$','',os.path.basename(f)[:-4]);H=[h for h in H if not(h.startswith('GIRTLAK') and ad in ISTISNA)]
        if H: K.append('SES %s: %s'%(os.path.basename(f),', '.join(H)))
# 2 en az üç çekim: kodda Say(...) ile çalınan yeni vurmalı sesin _2 ve _3'ü olmalı
yeni={re.sub(r'_[23]$','',os.path.basename(f)[:-4]) for f in D if f.endswith('.wav') and 'SW_CK_' in f};kod=''.join(open(f,encoding='utf-8').read() for f in glob.glob('Source/Aether9/Private/Florida/*.cpp'))
TEK={'Mars','Dur','Bogul','HavaliKorna','KornaIc','TelsizAc','TelsizKapa'}      # uzun, tek seferlik olaylar
for a in sorted(yeni):
    k=a[6:]
    if k not in TEK and re.search(r'Say\(TEXT\("%s"\)'%k,kod) and not all(glob.glob('Kaynak_Varliklar/Florida/AgirKurtarma/ses/%s_%d.wav'%(a,i)) for i in(2,3)): K.append('CEKIM %s: üç çekim yok'%a)
# 3 korunan dünyalar
for f in D:
    if re.search(r'(^|/)(Moon|Mars|Ay|L_Test)(/|\.|_)',f) and f.startswith(('Content/','Source/')): K.append('KORUNAN '+f)
# 4 betik söz dizimi
for f in D:
    if f.endswith('.py'):
        try: compile(open(f,encoding='utf-8').read(),f,'exec')
        except SyntaxError as e: K.append('BETIK %s: %s'%(f,e))
# 5 altyazı: görevin her sözü üç dilde yazılıdır (sahip, 28 Aralık 18:58)
AL={l.split('|')[0]:l.rstrip('\n').split('|') for l in open('Content/Data/Language/agir_sozler.txt',encoding='utf-8') if not l.startswith(';')}
for a in re.findall(r"^\s*(\w+)=\('[^']+','",open('Tools/a9_ak_ses.py',encoding='utf-8').read(),re.M)+re.findall(r'Say\(TEXT\("(\w+)"\)\)',open('Source/Aether9/Private/Florida/A9Recovery.cpp',encoding='utf-8').read()):
    if len(AL.get(a,()))!=5 or not all(AL[a][2:]): K.append('ALTYAZI %s: üç dilde yazısı yok'%a)
# 6 sahibin istedikleri unutulmaz (sahip, 29 Aralık 00:13): EKSIKLER.md'deki her satırın durumu yazılıdır; eski dünyada sürülen her araç o listede ya da yeni haritanın kodundadır
E6=open('Documentation/EKSIKLER.md',encoding='utf-8').read();B6=E6.split('## İstendi ya da eskiden vardı')[-1] if '## İstendi ya da eskiden vardı' in E6 else ''
S6=[[c.strip() for c in l.strip().strip('|').split('|')] for l in B6.split('\n') if l.startswith('|') and not l.startswith(('|---','| Ne '))]
if len(S6)<15: K.append('EKSIKLER: "İstendi ya da eskiden vardı" tablosu yok ya da kısalmış (%d satır); biten satır silinmez, durumu değişir'%len(S6))
for r in S6:
    if len(r)!=4 or not all(r): K.append('EKSIKLER: durumu boş satır: %s'%(r[0] if r else '?'))
AR6={'SM_DV_Ismaend':'İsmænd','SM_DV_Otobus':'Otobüs','SM_DV_Traktor':'Traktör','SM_DV_Tanker':'tanker','SM_DV_May':'MAY','SM_TN_Van':'inibüs'};W6=open('Source/Aether9/Private/Expedition/A9ExpeditionWalk.cpp',encoding='utf-8').read()
for m in sorted(set(re.findall(r'\{ TEXT\("(SM_(?:DV|TN)_\w+)"\), TEXT\("Kabin',W6))):
    if m not in ('SM_DV_Kamyonet',) and (m not in AR6 or AR6[m] not in B6): K.append('EKSIKLER: %s eski dünyada sürülüyor, listede yok'%m)
# 7 KATI KURAL (sahip, 29 Aralık 2026 05:16): kabartmalı yüzey (POM) yeni şehre GİREMEZ; eski şehirde de yalnız SILO-4'te denenir. İstisnası yoktur, ISTISNA tablosu bu kurala bakmaz
POM=re.compile(r'KABARTI|KABSL|Kabarti|[Pp]arallaxOcclusion|POM_|yan_?yuruyus|du\*z')
IZIN={'Tools/a9_tn_kur.py','Tools/a9_sl_derin_kur.py','Tools/a9_sl_derinlik.py','Tools/a9_sl_yuzey.py','Tools/a9_standart.py','Tools/a9_hlsl_dene.py','Source/Aether9/Private/Expedition/A9ExpeditionSilo.cpp'}
for f in sorted(glob.glob('Tools/*.py')+glob.glob('Source/**/*.cpp',recursive=True)+glob.glob('Source/**/*.h',recursive=True)):
    if f not in IZIN and POM.search(open(f,encoding='utf-8',errors='ignore').read()): K.append('POM YASAK: %s (yalnız eski üssün SILO-4 dosyalarında olabilir)'%f)
T7=open('Tools/a9_tn_kur.py',encoding='utf-8').read()
if T7.count('KABSL')!=2 or "('SL_Beton_S',None)):" not in T7: K.append('POM YASAK: a9_tn_kur.py içinde SILO-4 dışına çıkmış olabilir')
for f in glob.glob('Kaynak_Varliklar/Florida/**/yer.json',recursive=True):
    if '"derin"' in open(f,encoding='utf-8').read(): K.append('POM YASAK: '+f)
# 8 YOL BOŞ (sahip, 29 Aralık 2026 11:01): asfalta 2,5 m'den yakın direk, çit, kutu duramaz; ölçü a9_yol_bos.py'nin, burada tazeliğine ve sonucuna bakılır
import json as j8,hashlib as h8,os as o8
Y8=j8.load(open('Kaynak_Varliklar/Florida/yol_bos.json',encoding='utf-8'))
for b8 in Y8['cisim']: K.append('YOL BOS DEGIL: %s'%b8)
for f8,z8 in Y8['ozet'].items():
    if not o8.path.exists('Kaynak_Varliklar/Florida/'+f8) or h8.sha256(open('Kaynak_Varliklar/Florida/'+f8,'rb').read()).hexdigest()[:16]!=z8: K.append('YOL BOS: %s degisti, python3 Tools/a9_yol_bos.py yeniden kosulmali'%f8)
# 9 PAKETE GİRER (29 Aralık 2026): kodun adıyla yüklediği Florida klasörü pişirme listesinde olmalı; v46'da bisiklet, gazete, dondurma, posta ve radyo listede değildi, editörde görünmeyen eksik
import subprocess as s9
for y9 in s9.run([sys.executable,'Tools/a9_pisirme_denet.py'],capture_output=True,text=True).stdout.split('\n'):
    z9=y9.split(' ')
    if y9.startswith('EKSIK /Game/Florida/') and z9[1]!='/Game/Florida/' and '/L_A9_' not in z9[1]: K.append('PAKETE GIRMEZ: %s, Config/DefaultGame.ini listesine eklenmeli'%y9[6:])
print('STANDART: %d dosya, %d kalan'%(len(D),len(K)));print('\n'.join(K));sys.exit(1 if K else 0)
