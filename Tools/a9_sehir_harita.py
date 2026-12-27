from PIL import Image,ImageDraw,ImageFont
import glob
W,H=2100,3420;S=1.36;im=Image.new('RGB',(W,H),'#f4f1ea');d=ImageDraw.Draw(im,'RGBA')
f=lambda s,b=0:ImageFont.truetype([p for p in glob.glob('/usr/share/fonts/**/DejaVuSans%s.ttf'%('-Bold' if b else ''),recursive=True)][0],s)
OX,OY=460,3350
P=lambda x,y:(OX+(x-47.25)*S,OY-(y+20)*S*.96)
K=dict(konut='#e9c46a',ticaret='#e07a5f',kamu='#5b8db8',sanayi='#8d8d93',yesil='#7fae72',us='#b9b4a7',su='#a9cfe0',ulasim='#6d597a')
def kutu(x0,x1,y0,y1,t,yeni):
    a,b=P(x0,y1),P(x1,y0);c=K[t];d.rectangle([a,b],fill=c+('70' if yeni else 'ff'),outline=c if yeni else '#333333',width=3 if yeni else 2)
# su, yol
d.polygon([P(300,150),P(265,380),P(290,520),P(330,760),P(420,900),P(420,-20),P(330,-20)],fill=K['su'])
d.line([P(47.25,-20),P(47.25,2330)],fill='#4a4a4a',width=11);d.ellipse([P(36,194),P(58,174)],outline='#4a4a4a',width=6)
d.line([P(47.25,411.5),P(262,411.5)],fill='#4a4a4a80',width=8);d.line([P(-110,-20),P(-110,1790)],fill=K['ulasim']+'90',width=5)
for a in(17,77):d.line([P(a,349),P(a,475)],fill='#4a4a4a80',width=4)
L=[(-60,150,-20,165,'us',0,'CAPE HALCYON üssü','havaalanı, rampa, demiryolu sahası'),(12,82,192,345,'konut',0,'Gardenia Lane','8 beton blok ev'),(12,82,349,475,'ticaret',0,'Çarşı','dükkân, lokanta, motel, sinema, tamirhane'),
(-6,38,461,512,'yesil',0,'Halcyon Park',''),(56,82,492,536,'kamu',0,'Sağlık ocağı, itfaiye',''),(12,38,517,602,'kamu',0,'Kilise, ilkokul',''),(56,82,538,562,'kamu',1,'Karakol',''),
(225,285,375,450,'yesil',1,'Kıyı','iskele, kayık rampası, yemci'),(60,170,640,725,'ticaret',1,'Süpermarket','otoparkı önde, 1966-68 tipi'),(-60,35,640,860,'ticaret',1,'Yol kenarı şeridi','hamburgerci, çamaşırhane, oto galeri'),(60,150,745,860,'ticaret',1,'Yeni motel, benzinci',''),
(60,190,930,1160,'sanayi',1,'Hafif sanayi','müteahhit depoları, kereste, trafo'),(-70,35,1190,1330,'konut',1,'Karavan parkı','24 yer'),(-30,125,1375,1490,'konut',0,'FUTURE CITY','6 ev, 4 satılık arsa'),
(60,250,1560,1720,'yesil',1,'Narenciye bahçesi',''),(-90,35,1800,2000,'yesil',1,'Narenciye bahçesi',''),(60,150,1800,1860,'sanayi',1,'Paketleme evi',''),(-60,160,2250,2330,'yesil',0,"Thomas'ın çiftliği",'')]
for y in(222.5,1036.5,1756.5):L.append((8,34,y-14,y+14,'ulasim',1,'MAY garajı %d'%(1+[222.5,1036.5,1756.5].index(y)),''))
for x0,x1,y0,y1,t,n,a,b in L:kutu(x0,x1,y0,y1,t,n)
# etiketler: sağ sütunda, yerin hizasında, çizgiyle
E=sorted([(P(x1,(y0+y1)/2),t,n,a,b) for x0,x1,y0,y1,t,n,a,b in L],key=lambda e:e[0][1]);ys=[];y=250
for e in E:y=max(y,e[0][1]-24);ys.append(y);y+=78
ov=ys[-1]-3300
if ov>0:
    ys[-1]=3300
    for i in range(len(ys)-2,-1,-1):ys[i]=min(ys[i],ys[i+1]-78)
for e,y in zip(E,ys):
    (px,py),t,n,a,b=e;d.line([(px+3,py),(1000,y+22),(1040,y+22)],fill='#77777799',width=2);d.rectangle([1046,y+6,1074,y+34],fill=K[t]+('70' if n else 'ff'),outline='#333')
    d.text((1092,y-2),a+('' if not n else '  (yeni)'),font=f(34,1),fill='#222');b and d.text((1092,y+38),b,font=f(26),fill='#555')
d.text((60,50),'PORT HALCYON',font=f(64,1),fill='#222');d.text((60,128),'Arazi kullanımı, kuzey yukarıda. Dolu renk oyunda var; soluk renk, lagün ve hat henüz yok.',font=f(32),fill='#444')
d.line([(70,3380),(70+500*S*.96,3380)],fill='#222',width=6);d.text((70,3335),'500 m',font=f(30),fill='#222')
lx=60;ly=205
d.text(P(330,300),'Lagün',font=f(32),fill='#2b5d75');d.text((P(-110,900)[0]-150,P(0,900)[1]),'hat',font=f(28),fill='#6d597a')
im.save('sehir_plani.png');im.resize((1050,1710)).save('k.png')
