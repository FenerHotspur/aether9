# Anma sayfası fotoğrafları: sahibin arşivindeki NASA resmî portrelerinden (kamu malı) yalnız kırpma ve küçültme; rötuş yok. RIGHTS_REVIEW klasörü kullanılmaz.
# python3 -I Tools/a9_anma_foto.py <açılmış arşiv klasörü>  ->  Content/Data/Memorial/<ad>.img (JPEG, 480x600)
import sys,os,glob,csv,hashlib,json,cv2
A=sys.argv[1];O='Content/Data/Memorial/'
# yüzün ortası (resmin eni ve boyunun oranı), gözle konuldu
M=dict(Virgil_I_Grissom=(.587,.32),Edward_H_White_II=(.49,.30),Roger_B_Chaffee=(.50,.22),Francis_R_Scobee=(.53,.27),Michael_J_Smith=(.47,.275),Ellison_S_Onizuka=(.56,.245),Judith_A_Resnik=(.52,.29),Ronald_E_McNair=(.57,.22),Gregory_B_Jarvis=(.63,.355),S_Christa_McAuliffe=(.475,.27),Rick_D_Husband=(.51,.245),William_C_McCool=(.51,.26),Kalpana_Chawla=(.49,.36),David_M_Brown=(.50,.20),Laurel_B_Clark=(.50,.33),Michael_P_Anderson=(.485,.275),Ilan_Ramon=(.54,.26))
R={os.path.basename(r['filename'].replace('\\','/')):r for r in csv.DictReader(open(A+'/MANIFEST/PHOTO_INVENTORY.csv',encoding='utf-8-sig'))};K=[]
for f in sorted(glob.glob(A+'/*/Individual_Portraits/*.jpg')):
    n=os.path.basename(f);r=R[n];h=hashlib.sha256(open(f,'rb').read()).hexdigest();assert h.startswith(r['sha256_16'].lower()),n
    assert r['approved_collection']=='YES',n
    ad=n.split('_',2)[2][:-4];a=cv2.imread(f);H,W=a.shape[:2];cx,cy=M[ad][0]*W,M[ad][1]*H;h=.50*H;w=h*.8;x=min(max(cx-w/2,0),W-w);y=min(max(cy-h*.42,0),H-h)
    b=cv2.resize(a[int(y):int(y+h),int(x):int(x+w)],(480,600),interpolation=cv2.INTER_AREA);open(O+ad+'.img','wb').write(cv2.imencode('.jpg',b,[1,90])[1].tobytes());K.append((ad,r['image_id'],r['subject'],b))
J='Content/Data/HistoricFlights.json';d=json.load(open(J,encoding='utf-8'));n=0
for F in d['flights']:
    for p in F['crew']:
        for ad,i,s,_ in K:
            if s==p['name']: p['photo']=ad;p['photo_id']=i.replace('File:','').replace('.jpg','');n+=1
json.dump(d,open(J,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print('bağlanan',n);import numpy as np
cv2.imwrite('/tmp/anma.jpg',np.vstack([np.hstack([cv2.resize(k[3],(200,250)) for k in K[:9]]),np.hstack([cv2.resize(k[3],(200,250)) for k in K[8:17]])]))
