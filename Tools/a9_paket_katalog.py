# Sahibin sohbette gönderdiği bütün resim paketleri ve tek resimler: tekil liste + küçük resimler + projede var mı.
#   python3 -I Tools/a9_paket_katalog.py   ->  /home/claude/pk/*.jpg, /home/claude/pk_liste.json
import zipfile,glob,os,re,hashlib,json,io,collections,sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None;R='/home/claude/pk/';A='/home/claude/aether9/Kaynak_Varliklar/';K={};L=[];UZ=('png','jpg','jpeg','webp');yok=[]
P={}
for d,_,f in os.walk(A):
    for x in f:
        if x.lower().rsplit('.',1)[-1] in UZ: y=os.path.join(d,x);P.setdefault(hashlib.sha256(open(y,'rb').read()).hexdigest(),y[len(A):])
def ekle(kay,ad,b):
    h=hashlib.sha256(b).hexdigest()
    if h in K: K[h]['kaynak'].append(kay+'/'+ad);return
    try: im=Image.open(io.BytesIO(b));w,g=im.size;im.draft('RGB',(1024,1024)) if im.format=='JPEG' else 0;im=im.convert('RGBA');z=Image.new('RGBA',im.size,(120,120,120,255));z.alpha_composite(im);im=z.convert('RGB');im.thumbnail((640,640));im.save(R+'%04d.jpg'%len(L),quality=84)
    except Exception as e: yok.append((kay,ad,str(e)[:60]));return
    K[h]=dict(no=len(L),kaynak=[kay+'/'+ad],w=w,h=g,bayt=len(b),proje=P.get(h,''));L.append(K[h])
for z in sorted(glob.glob('/mnt/user-data/uploads/*.zip')):
    k=re.sub(r'^[0-9a-f]{8}-','',os.path.basename(z))[:-4]
    try: Z=zipfile.ZipFile(z)
    except Exception: yok.append((k,'','zip açılmadı'));continue
    for i in Z.infolist():
        if not i.is_dir() and i.filename.lower().rsplit('.',1)[-1] in UZ and '__MACOSX' not in i.filename: ekle(k,i.filename,Z.read(i))
for f in sorted(glob.glob('/mnt/user-data/uploads/*.*')):
    if f.lower().rsplit('.',1)[-1] in UZ:
        try: b=open(f,'rb').read()
        except OSError: yok.append(('_sohbet',os.path.basename(f),'dosya artık okunamıyor'));continue
        ekle('_sohbet',os.path.basename(f),b)
json.dump(dict(liste=L,yok=yok),open('/home/claude/pk_liste.json','w'),ensure_ascii=False,indent=0)
c=collections.Counter(l['kaynak'][0].split('/')[0] for l in L);d=collections.Counter(l['kaynak'][0].split('/')[0] for l in L if l['proje'])
print(len(L),'tekil resim; projede birebir',sum(1 for l in L if l['proje']),'; açılmayan',len(yok));[print(v,d[k],k) for k,v in sorted(c.items())];print(yok[:12])
