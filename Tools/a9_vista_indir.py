# İstasyondan görünen Dünya: NASA Worldview Snapshots (GIBS), S-NPP VIIRS gerçek renk, tek gün, gerçek bulutlar. NASA verisi, kullanım kısıtı yok.
# Çıktı: Saved/Vista/d_<sütun>_<satır>.jpg (0,011 derece = 1,2 km/piksel) ve detay kareleri k_<n>.jpg (250 m/piksel).
import os,sys,urllib.request,time
O=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'Saved','Vista');os.makedirs(O,exist_ok=True);L=open(O+'/durum.txt','w')
def y(*a): L.write(' '.join(map(str,a))+'\n');L.flush()
U='https://wvs.earthdata.nasa.gov/api/v1/snapshot?REQUEST=GetSnapshot&TIME=%s&BBOX=%s&CRS=EPSG:4326&LAYERS=%s&FORMAT=image/jpeg&WIDTH=%d&HEIGHT=%d'
def al(ad,t,kutu,kat,w,h):
    p=O+'/'+ad+'.jpg'
    if os.path.exists(p) and os.path.getsize(p)>20000: y(ad,'var');return
    for k in range(3):
        try:
            r=urllib.request.Request(U%(t,','.join('%.4f'%v for v in kutu),kat,w,h),headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(r,timeout=180) as f: b=f.read()
            if b[:2]!=b'\xff\xd8': y(ad,'JPEG degil',b[:200]);time.sleep(3);continue
            open(p,'wb').write(b);y(ad,len(b));return
        except Exception as e: y(ad,'HATA',e);time.sleep(4)
V='VIIRS_SNPP_CorrectedReflectance_TrueColor'
# ince bulut ayrıntısı: açık okyanusta dört kare (güney, batı, kuzey, doğu)
for n,(la,lo) in enumerate(((14,-45),(-18,-85),(-12,80),(24,-140))): al('k_%d'%n,'2021-03-20',(la-2.3,lo-2.3,la+2.3,lo+2.3),V,2048,2048)
for r in range(3):
    for s in range(9): al('d_%d_%d'%(s,r),'2021-03-20',(-51+34*r,-180+40*s,-51+34*(r+1),-180+40*(s+1)),V,3640,3094)
for s in range(3): al('g_%d'%s,'2016-01-01',(-51,-180+120*s,51,-60+120*s),'VIIRS_Black_Marble',3640,3094)
y('BITTI')
