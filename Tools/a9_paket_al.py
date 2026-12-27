# Sahibin yeni resim paketini projeye alır ve SAHIBIN_PAKETLERI.csv'ye yazar.   python3 -I Tools/a9_paket_al.py <zip> <klasör> <aşama>
import zipfile,os,io,re,csv,sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None;R='/home/claude/aether9/';zp,kl,asm=sys.argv[1:4];C=R+'Documentation/SAHIBIN_PAKETLERI.csv';H=R+'Kaynak_Varliklar/Paketler_2712/%s/'%kl;os.makedirs(H,exist_ok=True)
n=max(int(r[0]) for r in csv.reader(open(C,encoding='utf-8-sig')) if r and r[0].isdigit())+1;Z=zipfile.ZipFile(zp);k=re.sub(r'^[0-9a-f]{8}-','',os.path.basename(zp))[:-4];W=csv.writer(open(C,'a',encoding='utf-8',newline=''))
for i in Z.infolist():
    if i.is_dir() or i.file_size>80e6: continue
    ad=re.sub(r'[^A-Za-z0-9_.]','_',os.path.basename(i.filename));u=ad.lower().rsplit('.',1)[-1]
    if u in('png','jpg','jpeg'):
        im=Image.open(io.BytesIO(Z.read(i)));w,h=im.size;al=im.mode in('RGBA','LA','P');im=im.convert('RGBA' if al else 'RGB');im.thumbnail((2752,2752));y=ad.rsplit('.',1)[0]+('.png' if al else '.jpg');im.save(H+y,**({} if al else dict(quality=93)));W.writerow([n,k,i.filename,w,h,'eklendi','Paketler_2712/%s/%s'%(kl,y),asm]);print(n,y,w,h);n+=1
    elif u in('md','txt','json'): open(H+ad,'wb').write(Z.read(i))
