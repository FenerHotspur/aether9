# İsmænd'in fiyat levhası: sahibin boş levhası (sahip/03) üstüne altı çeşit, adı ve fiyatı -> Florida/Ismaend/T_IS_Levha.png; satır yerleri levha.json.   Fiyatlar 1969 için KABUL, belgeye dayanmaz.   python3 Tools/a9_is_levha.py
import cv2,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/Kaynak_Varliklar/Florida/Ismaend/';a=cv2.imread(R+'sahip/03_fiyat_levhasi.jpg');h,w=a.shape[:2];s=w/2212.;K=[int(v*s) for v in(228,172,1984,1500)];a=a[K[1]:K[3],K[0]:K[2]];b=cv2.imread(R+'sahip/01_dondurmalar.jpg')
im=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB));d=ImageDraw.Draw(im);F=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-BoldItalic.ttf',int(z*s))
L=[('Vanilya','Vanilla Cone','10¢',(322,265,533,399),(110,440,505,830),(580,245,1905,420)),('Iki','Double Scoop','15¢',(1677,466,1888,600),(515,385,910,840),(305,450,1635,622)),('Yumusak','Soft Serve','10¢',(326,670,534,802),(935,345,1305,820),(580,650,1905,822)),('Cubuk','Chocolate Bar','15¢',(1677,870,1885,1002),(1355,405,1665,945),(305,852,1635,1024)),('Buz','Rocket Ice','5¢',(328,1074,535,1205),(1725,340,1985,975),(580,1052,1905,1222)),('Kap','Ice Cream Cup','10¢',(328,1274,535,1406),(2025,600,2440,1216),(580,1255,1905,1424))]
S=[];rg=np.random.default_rng(3)
for ad,ing,f,c,k,r in L:
    x0,y0,x1,y1=[int(v*s) for v in(c[0]-228+4,c[1]-172+4,c[2]-228-4,c[3]-172-4)];p=b[k[1]:k[3],k[0]:k[2]];hh=y1-y0;ww=int(p.shape[1]*hh/p.shape[0]);p=cv2.resize(p,(ww,hh),interpolation=cv2.INTER_AREA);kut=Image.new('RGB',(x1-x0,hh),(226,226,224));kut.paste(Image.fromarray(cv2.cvtColor(p,cv2.COLOR_BGR2RGB)),(((x1-x0)-ww)//2,0));im.paste(kut,(x0,y0))
    X0,Y0,X1,Y1=[(v-o)*s for v,o in zip(r,(228,172,228,172))];cy=(Y0+Y1)/2;renk=(38,52,92) if L.index((ad,ing,f,c,k,r))%2==0 else (156,40,42);d.text((X0+34*s,cy),ing,font=F(104),fill=renk,anchor='lm');d.text((X1-34*s,cy),f,font=F(112),fill=renk,anchor='rm')
    S.append(dict(ad=ad,orta=round(((c[1]+c[3])/2-172)/(1500-172),4),para=int(f[:-1])))
g=np.asarray(im).astype('f');n=cv2.GaussianBlur(rg.normal(0,1,g.shape[:2]).astype('f'),(0,0),1.2);g+=(n/n.std()*2.5)[...,None];cv2.imwrite(R+'T_IS_Levha.png',cv2.resize(cv2.cvtColor(g.clip(0,255).astype('uint8'),cv2.COLOR_RGB2BGR),(1024,768),interpolation=cv2.INTER_AREA));json.dump(S,open(R+'levha.json','w'),indent=0);print(S,(K[2]-K[0])/(K[3]-K[1]))
