# Yiyecek ve kişisel eşya (sahibin resimleri, Kaynak_Varliklar/Alet/Yemek). python3 Tools/a9_alet10_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
def ac(n):
    i=cv2.imread(K+'Yemek/aether9_%s.png'%n,-1);m=(i[...,3]>225).astype(np.uint8);q=i[...,:3]*m[...,None]
    for _ in range(60): g=cv2.dilate(q,np.ones((3,3)));q=np.where(q.sum(2,keepdims=True)==0,g,q)
    return q
def al(i,x,y,w,h,W,H): return cv2.resize(i[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC if W>w else cv2.INTER_AREA)
i=ac('food_pouches_sheet');P=[]
def etiket(a,x0,y0,x1,y1,ad,sag='REHYDRATE  8 MIN'):      # etiketin yazısı: gerçek kurum adı ve bozuk satırlar silinir
    k=np.median(a[y0+4:y1-4,x0+4:x1-4].reshape(-1,3),0);k=np.maximum(k,(176,196,204));r=np.random.default_rng(len(ad));a[y0:y1,x0:x1]=np.clip(k+cv2.GaussianBlur(r.normal(0,1,(y1-y0,x1-x0)).astype(np.float32),(0,0),3)[...,None]*22,0,255)
    s=ad.split('\n');cx=(x0+x1)//2
    for q,t in enumerate(s): yaz(a,t,cx,(y0+y1)//2-6+(q-(len(s)-1)/2)*24,27 if len(t)<9 else 23)
    yaz(a,'AETHER-9 GALLEY',x0+6,y0+11,11,ank='lm');yaz(a,sag,x1-6,y1-10,11,ank='rm')
for n,(x,ad) in enumerate(((69,'BEEF STEW'),(335,'SCRAMBLED\nEGGS'),(601,'PEACHES'),(865,'COFFEE'))):
    a=al(i,x,72,212,324,212,324);etiket(a,38,118,182,202,ad);P.append((a,n*216,0))
for n,(x,ad) in enumerate(((113,'CHICKEN'),(380,'APPLESAUCE'))): a=al(i,x,464,128,328,128,328);P.append((a,866,0) if n==0 else (cv2.resize(a,(100,256)),866,330))
P+=[(al(i,606,475,205,317,170,264),0,328),(al(i,871,474,208,318,170,264),174,328)]
b=ac('food_beverages_gear')
for n,x in enumerate((464,678,892)): P.append((al(b,x+8,214,150,292,124,264),348+n*128,328))
g=al(b,108,170,232,470,150,300);P.append((g,734,328))
c=ac('indoor_personal_clutter')
d=duz(c,[(449,76),(541,120),(488,196),(383,166)],10,10);d=duz(c,[(446,70),(547,117),(492,200),(378,155)],10,10)
df=duz(c,[(891,70),(1094,120),(983,397),(757,313)],190,270)[:, :];sil(df,20,30,170,120,8);df[24:124,14:176]=cv2.GaussianBlur(df[130:230,14:176],(0,0),1.2);yaz(df,'AETHER-9',95,66,30,(34,38,42));yaz(df,'CREW LOG',95,98,26,(34,38,42));P.append((df,0,600))
P.append((duz(c,[(862,477),(1083,512),(1033,807),(801,767)],210,280),196,600))
s=c[545:792,100:328];P.append((cv2.resize(s,(230,250)),412,600))
P.append((duz(c,[(62,229),(302,74),(434,194),(188,362)],300,230),648,636))
P.append((al(c,412,560,320,220,180,106),412,856))
kaydet('Yiyecek',P)
