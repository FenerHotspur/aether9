# Sahibin 24 Aralık 2026 paketlerinin envanteri: her dosya, durumu, oyundaki yeri. python3 Tools/a9_envanter.py [cikti.xlsx] ; Documentation/ASSET_INVENTORY.md'yi de yazar.
# Durum yalnız kanıta göre yazılır: OYUNDA = çalışan oyunun karesinde görüldü; KURULDU = projede, daha karede görülmedi.
import json,os,sys,re,collections
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=json.load(open(D+'/Tools/a9_envanter.json'))
O,K,B,F,Y,BL='Oyunda','Kuruldu, denenecek','Bekliyor','Fikir kaynağı','Yedek','Belge'
# (dosya adında geçen parça, durum, yer) — ilk eşleşen geçerli
R=[('RENDER_A9_(LunarExcavator|MarsMiningExcavator|MarsMiningFacility|MarsDrill)',K,"Kazıcı, kepçe ve cevher tesisinin kaplaması"),('RENDER_A9_',B,"Reaktör ve tambur ayrıntısı"),('SK_A9_|SM_A9_(FSP|Lunar|Regolith|Screw)',F,"Biçim yol gösterdi, model yeniden kuruldu"),('textures_preview_512/',B,"Yedek malzemeler"),
('BOOKS/.*(BaseColor|Closed|Open)',B,"Gemideki ve üsteki kitaplık"),('BOOKS/.*(Normal|Roughness|_AO)',B,"Kitap yüzeyi"),('ARCHIVAL_CASES|BOOKSHELVES',B,"Kitaplık"),('REF_Moon_',F,"Ay iniş tozu"),('REF_Mars_',F,"Mars fırtınası ve hortum"),('REF_Earth_',F,"Dünya havası: oyunda yer yok"),('SHARED/(PBR|Decals|Flip|Niagara)',B,"Hava efektleri"),
('ConceptRenders/Aether9_(PoweredDescent|RoboticArm|PropulsionBay|MartianSunrise)',K,"Mars iniş aracının gövde kaplaması"),('ConceptRenders/.*(Entry|Parachute)',B,"Giriş ve paraşüt: iniş simülatörünün sonraki aşamaları"),('ConceptRenders/.*(Cockpit|CrewComp)',B,"İniş aracının içi"),('ConceptRenders/',F,"Mars iniş aracının biçimi, iniş tozu"),
('Meshes/(Exterior|LODs|Propulsion)/',F,"Ölçü ve biçim alındı, model yeniden kuruldu"),('Meshes/(Interior|Cameras)/',B,"İniş aracının içi"),('Meshes/Collisions/',BL,"Çarpışma kutuları; oyundaki araç kendi zemin hesabını kullanır"),('Textures/MI_',B,"Genel uzay malzemeleri: iniş aracının içi"),('TechnicalDrawings/',F,"Teknik çizim: ölçüler"),
('_keys_v2',O,'Bütün tuş ipuçları: Xbox, PlayStation, klavye'),('ui_keyboard_keys.png|ui_ps5_keys.png|ui_xbox_keys.png',Y,'v2 kullanılıyor'),
('corridor_hub_photo|observation_photo|bio_dome_photo',O,'Mars gemisi: RING HUB, gözlem odası, sera'),('ring_lounge_photo',B,'Mars gemisinin dördüncü yan odası'),('oval_ring_rooms/',Y,'Fotogerçekçi sürümü kullanılıyor'),
('sci_microgravity',O,'Mars gemisi, mikro yerçekimi bölmesi'),('science_research/aether9_sci',O,'SCI-02 laboratuvarı'),
('indoor_control_console|indoor_crew_chair',O,'Mars gemisi, gözlem odası'),('indoor_airlock_hatch|indoor_life_support|indoor_mainframe|living_crew03|living_food_rehyd|living_hydro|living_medical|living_eva_locker|living_mess',O,'Mars gemisi'),
('indoor_sleep_berth',O,'HAB-01, hava kilidinin yanı'),('grabrail',O,'Mars gemisi, yaşam bölümü'),('orbit_solar_wing',O,'İstasyonun güneş kanatları'),('orbit_',B,'İstasyonun dışı'),
('comms_rack',B,'COMMS-06'),('geology_bench',B,'SCI-02'),('suit_bench',B,'Hava kilidi'),('power_breaker',O,'POWER-03'),('spherical_tank',O,'ISRU-04'),('valve_airlock',O,'Üssün kapıları'),('inflatable_hab',K,'İlk barınak'),('wheel_tracks|dust_tracks',B,'Gezicinin arkası'),
('fuel_dispenser',O,'ISRU-04'),('fueling/',B,'Yakıt ikmali'),('rocket_stages|launch_pad/',B,'Fırlatma bölümü'),
('mars_crawler',F,'Mars gezicisinin biçimi'),('lunar_rover_broken',O,'Rover 2, iniş yerinden 250 m'),('lunar_rover_intact',O,'Ay görevleri'),('lunar_lander',B,'İniş aracının dış gövdesi'),('eva_suit',B,'Tulumun biçimi (arması takıldı)'),
('micro_damaged|micro_warning|cockpit_smoke|shock_arcs',O,'Arızalar'),('dust_puff|electrical_sparks|thruster_sparks|silt_scatter',B,'Efektler'),('cryo_ice|cockpit_dust|visor_dust',K,'Efektler'),('mars_red_dust',F,'Mars tozu'),
('mon_systems_schematic',B,'Kimyasal motor gösteriyor: yeri aktarım roketi'),('mon_',O,'HAB-01 ekranları'),('analog_gauges|cabin_decals',O,'HAB-01 gösterge panosu ve levhalar'),
('skybox_mars',F,'Mars göğü'),('skybox_',B,'Yükleme ekranı, arşiv'),('tripod_lamp',K,'Gece çalışma lambası'),('fire_extinguisher',K,'HAB-01 duvarı; daha kullanılmıyor'),('flight_checklist|toolkit_sheet',O,'Onarım'),('food_emergency',K,'İlk barınağın yanı'),('food_|personal_clutter',O,'Mars gemisi: yemek ve eşyalar'),
('mission_tablet|tablet_studio',O,'Görev tableti'),('core_sample|dosimeter|uhf_',O,'Seyir odası'),('space_helmet',B,'Raf eşyası'),('regolith_tileable|boulder_large',O,'Ay toprağı ve kayaları'),('moon_pebbles|moon_rocks|dust_mound',F,'Taş ve set biçimi'),
('09_Spacecraft/|crewed_pressurized|/11_Habitats/|drill_sensor',O,'Mars yerleşimi'),('geology_rocks_sheet|dark_basalt_pbr|regolith_albedo_tile|layered_sandstone',O,'Mars zemini ve kayaları'),('frost_regolith|ice_chamber|polar_ice',B,'Kutup ve buz bölgesi'),('blue_sunset_horizon',O,'Mars göğü: Güneş çevresinde mavi'),('dust_devil|regional_dust',O,'Toz hortumu, toz fırtınası'),
('valles_marineris_panorama|dried_riverbed|rock_arch|olympus_mons_lava',F,'Arazi biçimi'),('phobos_deimos_twilight',B,'Mars göğündeki uydular'),('meteorites_sheet|asteroids_sheet|comet_night|meteor_entry',B,'Gökyüzü olayları, göktaşları'),('retropropulsion',B,'Mars inişinin tozu'),
('01_Lunar_Recon|02_Mars_Coaxial',O,'DRN-01 ve DRN-02, uçuyor'),('01_Drones_Turnarounds',B,'Drone listesinde "yakında"'),('HUD_0',O,'Drone ekranı ve kamera kipleri'),('Fleet_Lineup|Ground_Support|Modular_Payloads',B,'Drone hangarı'),
('Landing_Pad_Decal',O,'Mars drone kalkış levhası'),('Blue_Sunset_Mie|Haboob',F,'Mars göğü ve fırtına'),('ORB_Mars|ORB_Olympus|Globe_LOD2|Global_Albedo',B,'Mars\'ın yörüngeden görünüşü'),('EDL_|CIN_EDL',B,'Mars\'a iniş'),('TEX_|GEO_|TER_|SM_Rock|SM_Boulder|SM_Outcrop',Y,'Daha iyi olan ana arşiv dokuları kullanılıyor'),('SKY_Mars',Y,'Gök hesapla çiziliyor'),
('Dust_Opacity|Tau_Curves|Weather_Presets|Sky_Presets|LUT_Mars|Scattering_LUT',F,'Toz ve gök değerleri'),('/T_.*_(Albedo|Normal|Roughness|AO|Height)',B,'Mineral türleri: başka Mars bölgeleri'),('Heightmap|_1009|_Height_|_Normal_1024|_Albedo_1024',B,'Başka Mars bölgelerinin arazisi (yapay veri, gerçek ölçüm değil)'),('SM_Phobos|SM_Deimos',B,'Phobos ve Deimos'),('SM_Lava|SM_Meteorite',B,'Lav tüneli, göktaşı')]
def tur(f): e=f.rsplit('.',1)[-1].lower();return {'py':'Kod','fbx':'3B model','glb':'3B model','gltf':'3B model','blend':'3B model','png':'Resim','jpg':'Resim','obj':'3B model','md':'Metin','json':'Veri','csv':'Veri','ini':'Ayar','hlsl':'Kod','html':'Sayfa'}.get(e,e)
def bul(f):
    e=f.rsplit('.',1)[-1].lower()
    for k,d,y in R:
        if re.search(k,'/'+f) and not(e in('md','json','csv','ini','html','hlsl','py','txt','h','mtl') and not re.search('Dust_Opt|Tau_|Weather_P|Sky_Pre|Scatter',f)): return d,y
    if e in('md','json','csv','ini','html','hlsl','py','txt','h','mtl'): return BL,'Kaynak ya da bilgi olarak okundu'
    if re.search('[Pp]review|Contact|Chart|Diagram|Sheet|Map|Palette|Catalog',f): return BL,'Önizleme resmi'
    return '?',''
S=[]
for p,f,b in E:
    d,y=bul(f);q=f.split('/');S.append((p,q[0].replace('Aether9_','').replace('_',' ') if p=='Ana arşiv' and len(q)>1 else (q[-2].replace('_',' ') if len(q)>1 else ''),q[-1],tur(f),d,y,round(b/1024)))
bos=[s for s in S if s[4]=='?'];say=collections.Counter(s[4] for s in S);print(dict(say),'bilinmeyen',[s[2] for s in bos])
if __name__=='__main__' and len(sys.argv)>1:
    from openpyxl import Workbook
    from openpyxl.styles import Font,PatternFill,Alignment
    from openpyxl.worksheet.datavalidation import DataValidation
    W=Workbook();w=W.active;w.title='Özet';v=W.create_sheet('Dosyalar');H=[O,K,B,F,Y,BL];P=list(dict.fromkeys(s[0] for s in S));n=len(S)+1;bas=PatternFill('solid',fgColor='1F3A4D');RK={O:'CFE8D5',K:'DCE9F7',B:'FBE7C6',F:'E9E4F2',Y:'E6E6E6',BL:'F3F3F3'}
    w.append(['Bugünkü asset paketlerinin durumu, 24 Aralık 2026']);w['A1'].font=Font(bold=True,size=14);w.append([]);w.append(['Paket']+H+['Toplam'])
    for p in P: r=w.max_row+1;w.append([p]+["=COUNTIFS(Dosyalar!$A$2:$A$%d,$A%d,Dosyalar!$E$2:$E$%d,%s$3)"%(n,r,n,'BCDEFG'[i]) for i in range(6)]+['=SUM(B%d:G%d)'%(r,r)])
    r=w.max_row;w.append(['Toplam']+['=SUM(%s4:%s%d)'%(c,c,r) for c in 'BCDEFGH']);w.append([])
    for a,b in((O,'Çalışan oyunun ekranında görüldü.'),(K,'Projeye eklendi, oyunda daha görülmedi.'),(B,'Daha eklenmedi.'),(F,'Biçimi, rengi ya da değerleri yol gösterdi; dosyanın kendisi oyunda değil.'),(Y,'Daha iyi bir sürümü kullanılıyor.'),(BL,'Metin, veri ya da önizleme.')): w.append([a,b]);w.cell(w.max_row,1).fill=PatternFill('solid',fgColor=RK[a])
    for c in w[3]: c.font=Font(bold=True,color='FFFFFF');c.fill=bas;c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
    for c in w[r+1]: c.font=Font(bold=True)
    w.column_dimensions['A'].width=24;w.row_dimensions[3].height=34
    for c in 'BCDEFGH': w.column_dimensions[c].width=13
    v.append(['Paket','Klasör','Dosya','Tür','Durum','Yer ya da not','KB'])
    sira={k:i for i,k in enumerate(H)}
    for s in S: v.append(list(s));v.cell(v.max_row,5).fill=PatternFill('solid',fgColor=RK.get(s[4],'FF9999'))
    for c in v[1]: c.font=Font(bold=True,color='FFFFFF');c.fill=bas
    for c,g in zip('ABCDEFG',(18,30,48,11,21,46,9)): v.column_dimensions[c].width=g
    v.freeze_panes='A2';v.auto_filter.ref='A1:G%d'%n;dv=DataValidation(type='list',formula1='"%s"'%';'.join(H).replace(';',','),allow_blank=False);H2=[h.replace(',','') for h in H];W.save(sys.argv[1])
M=['# Owner\'s asset packs of 24 December 2026','','Made by `Tools/a9_envanter.py`. Source of the pictures: AI-generated with Google Gemini, directed by Alpis Bayram.','Duplicates between packs are counted once. State: Oyunda = seen in a running game; Kuruldu = in the project, not seen yet; Bekliyor = open; Fikir kaynağı = guided shape, colour or values; Yedek = a better version is used; Belge = text or data.','',' | '.join('%s %d'%(k,say[k]) for k in say)+' | total %d'%len(S),'','| Pack | File | State | Place |','|---|---|---|---|']+['| %s | `%s` | %s | %s |'%(s[0],s[2],s[4],s[5]) for s in S]
open(D+'/Documentation/ASSET_INVENTORY.md','w',encoding='utf-8').write('\n'.join(M)+'\n')
