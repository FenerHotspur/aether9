# Envanter tablosu (Aşama 1): a9_envanter.py çıktısı (.jsonl) + eski harita dökümleri (Saved/Dokum) -> XLSX.
#   python3 -I Tools/a9_envanter_tablo.py <Envanter klasörü> <Dokum klasörü> <çıktı.xlsx>
# Sınıflar KURALLA verilir, elle bakılmış sayılmaz; "Dayanak" sütunu kuralı yazar.
import json,sys,os,re,glob,collections
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as L
E,DK,C=sys.argv[1:4]
PROJ=[('oyun','Aether9'),('citypark','CityPark deposu'),('citysample','CitySample deposu')]
goru=set()
for f in glob.glob(DK+'/*.csv'):
    for s in open(f,encoding='utf-8-sig',errors='replace'):
        m=re.search(r'(/Game/[^;.\s\']+)',s)
        if m: goru.add(m.group(1))
AY=re.compile(r'/(Ay|Moon|Moonbase|Mars|MarsKokpit|Orbit|LM|Yuzey|CubicFrontier|Cockpit|Kokpit|DarkHorizon|Station|Lab)(/|$)|_(Ay|Mars|LM|Moon|MB|MarsK)_|A9_Demo_Kokpit',re.I)
MAG=re.compile(r'^/Game/(CityPark|Downtown_West|DZ_Assets|EF_Grounds|PN_tropicalGroundPlants|CitySample\w*|BookStackBPV2|GV_FreeShrubsPack|Hollywood_Vol3|InspectionSystemPro|RuralAustralia|Scene_Warehouse|Fab\w*|Crowd|Vehicle\w*|Building\w*)(/|$)')
FLO=re.compile(r'palm|shrub|grass|fern|road|sidewalk|curb|asphalt|yol|house|fence|lamp|bench|tree|plant|ground|sand|car|truck|bus|pickup|hydrant|sign|EV_|warehouse|shop|store',re.I)
def say(x):
    m=re.search(r'\d+',str(x or '').replace(',','')); return int(m.group()) if m else None
rows=[];eksik=[]
for k,ad in PROJ:
    p=f'{E}/{k}.jsonl'
    if not os.path.exists(p): print('YOK',p);continue
    for s in open(p,encoding='utf-8'):
        d=json.loads(s);t=d['t'];pa=d['p']
        if '/__External' in pa: continue
        tri=say(t.get('Triangles') or t.get('NumTriangles'));lod=say(t.get('LODs'));c=d['c']
        dim=[int(q) for q in re.findall(r'\d+',t.get('Dimensions',''))[:2]];mb=round(d.get('b',0)/1048576,3)
        kor=k=='oyun' and bool(AY.search(pa));mg=bool(MAG.match(pa)) or k!='oyun';kay='UE Store / Fab' if mg else('Bizim / eklenen paketler' if k=='oyun' else ad)
        su='oyunda yüklendi (eski harita dökümü)' if k=='oyun' and pa in goru else 'denenmedi'
        if d['x']: su='eksik kopyalanmış: aslı depoda' if mg and k=='oyun' else 'bozuk: eksik bağımlılık'
        ned=[]
        if kor: si='KEEP';ned.append('Ay/Mars/uzay: salt okunur')
        elif d['x']: si='REPAIR';ned.append(f"{len(d['x'])} eksik bağımlılık"+('; oyuna yalnız gereken parçalar taşınmıştı, kullanılacaksa depodan tamamlanır' if mg and k=='oyun' else ''))
        elif c=='StaticMesh' and tri and tri>20000 and (lod or 1)<2: si='KEEP & OPTIMIZE';ned.append('20 binden çok üçgen, LOD yok')
        elif c=='Texture2D' and dim and max(dim)>2048: si='KEEP & OPTIMIZE';ned.append('doku 2048 üstü')
        elif t.get('NaniteEnabled')=='True': si='KEEP & OPTIMIZE';ned.append('Nanite açık; projede kapalı')
        else: si='KEEP';ned.append('kural: sorun bulunmadı')
        col=say(t.get('CollisionPrims'))
        if c=='StaticMesh' and col==0: ned.append('basit çarpışma yok')
        yuk='yüksek' if (tri or 0)>50000 or (dim and max(dim)>4096) or mb>50 else 'orta' if (tri or 0)>10000 or (dim and max(dim)>2048) or mb>10 else 'düşük'
        ye='hayır (korumalı)' if kor else 'aday' if c in('StaticMesh','SkeletalMesh','Material','MaterialInstanceConstant','Blueprint','SoundWave') and FLO.search(pa) and not d['x'] else 'bakılacak'
        rows.append([d['a'],c,pa.rsplit('/',1)[0],ad,kay,si,'EVET' if kor else '',su,ye,yuk,mb,tri,lod,col,t.get('ApproxSize',''),'x'.join(map(str,dim)),t.get('NaniteEnabled',''),len(d['d']),d['fn'],len(d['x']),'; '.join(ned)])
        for x in d['x']: eksik.append([ad,pa,x])
W=Workbook();F=Font(name='Arial',size=10);HB=Font(name='Arial',size=10,bold=True,color='FFFFFF');HF=PatternFill('solid',fgColor='1F2A36')
def sayfa(ws,bas,veri,gen):
    ws.append(bas)
    for r in veri: ws.append(r)
    for h in ws[1]: h.font=HB;h.fill=HF;h.alignment=Alignment(wrap_text=True,vertical='center')
    for i,g in enumerate(gen,1): ws.column_dimensions[L(i)].width=g
    ws.freeze_panes='B2';ws.auto_filter.ref=f'A1:{L(len(bas))}{max(2,len(veri)+1)}'
    for r in ws.iter_rows(min_row=2):
        for h in r: h.font=F
oz=W.active;oz.title='Özet';env=W.create_sheet('Envanter')
B=['Ad','Tür','Klasör','Proje','Kaynak','Sınıf','Korumalı (Ay/Mars)','Çalışma durumu','Florida için','Yük','Boyut (MB)','Üçgen','LOD sayısı','Basit çarpışma','Ölçü (cm)','Doku boyutu','Nanite','Bağımlılık','Kullanan','Eksik bağımlılık','Dayanak']
sayfa(env,B,rows,[34,20,52,18,24,17,12,32,17,9,10,10,8,10,16,12,9,11,10,10,60])
n=len(rows)+1;ad=[p[1] for p in PROJ]
oz.append(['Aether9 varlık envanteri']);oz['A1'].font=Font(name='Arial',size=14,bold=True)
oz.append(['Sınıflar kuralla verildi; "Dayanak" sütunu kuralı yazar. Elle ve oyunda bakılmamış varlık "denenmedi" yazar.']);oz.append([])
def blok(b,anah,sut):
    r=oz._current_row+1;oz.append([b]+ad+['Toplam'])
    for h in oz[r]: h.font=HB;h.fill=HF
    for a in anah:
        q=oz._current_row+1;oz.append([a]+[f"=COUNTIFS(Envanter!${sut}$2:${sut}${n},$A{q},Envanter!$D$2:$D${n},{L(i+2)}${r})" for i in range(len(ad))]+[f'=SUM(B{q}:{L(len(ad)+1)}{q})'])
    oz.append([])
blok('Sınıf',['KEEP','KEEP & OPTIMIZE','REPAIR','REBUILD','REPLACE'],'F')
blok('Çalışma durumu',sorted({r[7] for r in rows}),'H')
blok('Tür',[x for x,_ in collections.Counter(r[1] for r in rows).most_common(15)],'B')
for r in oz.iter_rows(min_row=2):
    for h in r:
        if h.font.b is not True: h.font=F
oz.column_dimensions['A'].width=40
for i in range(2,6): oz.column_dimensions[L(i)].width=20
sayfa(W.create_sheet('Eksik bağımlılıklar'),['Proje','Varlık','Bulunamayan'],eksik,[20,70,70])
KOK=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));UZ={'Cockpit','Defense','EarthReturn','Environment','Horizon','Itv','Mars','Mission','Moonbase','Navigation','Odyssey','Spacecraft','Station','Transit','Operations','Drone','Autonomy','Health','Career'}
sis=[]
for k in sorted(os.listdir(KOK+'/Source/Aether9/Private')):
    y=KOK+'/Source/Aether9/Private/'+k
    if not os.path.isdir(y): continue
    F_=[f for r,_,q in os.walk(y) for f in[r+'/'+x for x in q if x.endswith('.cpp')]]
    sis.append([k,len(F_),sum(sum(1 for _ in open(f,encoding='utf-8',errors='replace')) for f in F_),'Ay / Mars / uzay: korumalı' if k in UZ else 'Florida (yeni)' if k=='Florida' else 'Eski Earth Base (donduruldu)' if k=='Expedition' else 'Ortak','27.12.2026 yeni haritada oyunda denendi; sonuç Documentation/YENI_HARITA.md' if k=='Florida' else '27.12.2026 eski haritada oyunda denendi' if k=='Expedition' else 'derlendi (27.12.2026); bugün ayrıca denenmedi'])
sayfa(W.create_sheet('C++ sistemleri'),['Sistem','Dosya','Satır','Dünya','Durum'],sis,[22,9,10,30,70])
import csv
for ad_,f,g in(('Taşıma listesi','TASIMA_LISTESI.csv',[9,44,40,18,34,48,38]),('Eksikler','EKSIK_LISTESI.csv',[10,44,12,36,44,48,20]),('Paketlerimiz','PAKET_LISTESI.csv',[9,24,20,9,10,40,44]),('Fab adayları','FAB_KATALOG.csv',[18,42,26,50,20,18,44,34,44,12,10,20,30])):
    k=list(csv.reader(open(KOK+'/Documentation/'+f,encoding='utf-8-sig')));ws=W.create_sheet(ad_);sayfa(ws,k[0],k[1:],g)
    for r in ws.iter_rows(min_row=2):
        for h in r: h.alignment=Alignment(wrap_text=True,vertical='top')
W._sheets=[W[k] for k in('Özet','Taşıma listesi','Eksikler','Paketlerimiz','Envanter','Eksik bağımlılıklar','C++ sistemleri','Fab adayları')];W.active=0
W.save(C);print(len(rows),'varlık;',len(eksik),'eksik;',collections.Counter(r[5] for r in rows),collections.Counter(r[7] for r in rows))
