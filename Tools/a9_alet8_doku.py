# Göstergeler, etiketler, görev yaması (sahibin resimleri, Kaynak_Varliklar/Alet/Isaret). python3 Tools/a9_alet8_doku.py
# Kadranın çerçevesi ve eskimiş kâğıdı onundur; ölçek oyundaki gerçek değere göre yeniden çizilir, aynı yazı düzeniyle.
import os,math
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
def ac(n):
    i=cv2.imread(K+'Isaret/aether9_ui_%s.png'%n,-1);m=(i[...,3]>235).astype(np.uint8);q=i[...,:3]*m[...,None]
    for _ in range(40): g=cv2.dilate(q,np.ones((3,3)));q=np.where(q.sum(2,keepdims=True)==0,g,q)
    return q,i[...,3]
g,_=ac('analog_gauges_sheet');FT=lambda n:ImageFont.truetype(D+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf',int(n*3))
SY,KI,YE,MA=(38,36,34),(176,44,38),(58,120,66),(66,112,150)
# ad, birim, en az, en çok, büyük çizgi, küçük bölme, [(renk, a, b)]
G=[('PRESSURE','kPa',0,60,10,5,[(KI,0,25),(YE,31,38),(KI,52,60)]),('TEMP','\u00b0C',-40,50,10,5,[(MA,-40,0),(YE,18,27),(KI,40,50)]),('BATTERY','kWh',0,500,100,5,[(KI,0,60)]),('OXYGEN','kg',0,1500,250,5,[(KI,0,60)]),('WATER','LITRES x 100',0,20,5,5,[(KI,0,1)]),('DOSE RATE','mGy PER DAY',0,2,.5,5,[(KI,1.2,2)])]
P=[];yer_=[(111,37),(431,37),(750,37),(111,352),(431,352),(750,352)]
for n,(ad,bi,a0,a1,bu,kc,Bn) in enumerate(G):
    x,y=yer_[n];o=cv2.resize(g[y+2:y+288,x+2:x+288],(340,340),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[0:340,0:340].astype(np.float32);r=np.hypot(xx-170,yy-170)
    kag=np.median(o[(r>30)&(r<104)].reshape(-1,3),0);rg=np.random.default_rng(20+n);ds=sum(cv2.resize(rg.normal(0,1,(k,k)).astype(np.float32),(340,340),interpolation=cv2.INTER_CUBIC)*w for k,w in((5,5),(14,3.2),(60,2)));f=kag+ds[...,None]*np.array((1.5,1.05,.8))-np.clip((r-78)/34,0,1)[...,None]**2*np.array((46,34,26))
    s=np.clip((112-r)/2,0,1)[...,None];o=(o*(1-s)+np.clip(f,0,255)*s).astype(np.uint8)
    L=Image.new('RGBA',(1020,1020),(0,0,0,0));d=ImageDraw.Draw(L);c=510;an=lambda v:math.radians(135+270*(v-a0)/(a1-a0));pt=lambda v,rr:(c+rr*3*math.cos(an(v)),c+rr*3*math.sin(an(v)))
    for renk,u,v in Bn: d.arc((c-103*3,c-103*3,c+103*3,c+103*3),math.degrees(an(u)),math.degrees(an(v)),fill=renk+(235,),width=24)
    d.arc((c-104*3,c-104*3,c+104*3,c+104*3),135,405,fill=SY+(255,),width=4)
    q=int(round((a1-a0)/bu*kc))
    for k in range(q+1):
        v=a0+k*bu/kc;b=k%kc==0;d.line([pt(v,104),pt(v,88 if b else 95)],fill=SY+(255,),width=9 if b else 4)
        if b: t=('%g'%round(v,2));d.text(pt(v,74),('+' if a0<0 and v>0 else '')+t,font=FT(15.5),fill=SY+(255,),anchor='mm')
    d.text((c,c-34*3),ad,font=FT(21 if len(ad)<9 else 18),fill=SY+(255,),anchor='mm');d.text((c,c+34*3),bi,font=FT(13),fill=SY+(255,),anchor='mm')
    L=cv2.resize(np.asarray(L),(340,340),interpolation=cv2.INTER_AREA).astype(np.float32);A=L[...,3:]/255*.93;o=(o*(1-A)+L[...,2::-1]*A).clip(0,255).astype(np.uint8);P.append((o,(n%3)*341,(n//3)*341))
kaydet('Panel',P)
# etiketler: 1024 yaprak, alfa kendi alfası (maskeli malzeme)
i,a=ac('cabin_decals_sheet');T=np.zeros((1024,1024,4),np.uint8);T[...,:3]=60;Y={}
def koy(ad,x,y,w,h,X,Z,W):
    H=int(round(h*W/w));T[Z:Z+H,X:X+W,:3]=cv2.resize(i[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC);T[Z:Z+H,X:X+W,3]=cv2.resize(a[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC);Y[ad]=(X,Z,W,H)
koy('Yama',801,293,318,320,0,0,420);koy('Cikis',33,38,321,221,430,0,290);koy('Duman',798,38,321,221,730,0,290);koy('Basinc',381,38,389,221,430,210,350);koy('Ok',33,279,580,176,0,430,520);koy('Oklar',33,468,606,148,0,600,520)
for k,x in enumerate((63,349,636,922)): koy('Bol%d'%(k+1),x,650,170,186,530+(k%2)*200,430+(k//2)*215,190)
cv2.imwrite(K+'Doku/T_AL_Isaret.png',T);import json;json.dump(Y,open(K+'Doku/isaret.json','w'));print(Y);cv2.imwrite('/tmp/al_Isaret.jpg',(T[...,:3]*(T[...,3:]/255.)+110*(1-T[...,3:]/255.)).astype(np.uint8))
