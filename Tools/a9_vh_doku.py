# VİNÇ HELİKOPTERİ: göstergeler (T_VH_Kadran 2048x2048, 4x4 yuva) ve panel yazıları (T_VH_Yazi 2048x1024, R kanalı). Dijital ekran yoktur (1969).   python3 Tools/a9_vh_doku.py
# 0 hız(knot) 1 yükseklik 2 dikey hız 3 pusula / 4 devir(rotor, iki türbin) 5 tork 6 egzoz ısısı 7 gaz üreteci / 8 yağ basıncı 9 yağ ısısı 10 yakıt 11 hidrolik / 12 halat boyu 13 kanca yükü 14 ufuk 15 saat
import math
_s=open(__file__.replace('a9_vh_doku','a9_ck_doku'),encoding='utf-8').read();exec(_s[:_s.index('for i in range(9)')].replace('W,H=2048*S,1536*S','W,H=2048*S,2048*S').replace('(i//4+.5)/3','(i//4+.5)/4').replace('default_rng(12)','default_rng(64)'))
SA=(206,160,40);BE=(222,218,200)
for i in range(16): cx,cy=yer(i);d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(11,11,12))
def halka(i,a0,a1,say,alt,ad,bant=(),b=40,ry=160):      # a0..a1 derece; say: yazılar
    cx,cy=yer(i)
    for x0,x1,r in bant: d.arc((cx-226*S,cy-226*S,cx+226*S,cy+226*S),-90+x0,-90+x1,fill=r,width=13*S)
    n=(len(say)-1)*alt
    for k in range(n+1):
        a=a0+(a1-a0)*k/n;g=k%alt==0;cizgi(cx,cy,a,(192 if g else 209)*S,226*S,6 if g else 2.6)
    for j,t in enumerate(say):
        if t: q=math.radians(a0+(a1-a0)*j/(len(say)-1));yazi(cx+ry*S*math.sin(q),cy-ry*S*math.cos(q),t,b)
    for j,t in enumerate(ad.split('|')): yazi(cx,cy+(62+25*j)*S,t,23)
    return cx,cy
halka(0,0,330,['0','20','40','60','80','100','120'],4,'KNOTS',((0+330*30/120*0,330*104/120,YE),(330*104/120-1,330*106/120,KR)))
cx,cy=halka(1,0,360,['0','1','2','3','4','5','6','7','8','9',''],5,'ALT|100 FEET');d.rectangle((cx+44*S,cy-22*S,cx+112*S,cy+22*S),fill=(4,4,4),outline=(90,88,80),width=S);yazi(cx+78*S,cy,'29.98',26)
cx,cy=halka(2,-180-90+10,90-10,['','','','','','',''],1,'');
d.ellipse((cx-R+4*S,cy-R+4*S,cx+R-4*S,cy+R-4*S),fill=(11,11,12))
for k in range(-20,21): a=-90+k/20*160;g=k%5==0;cizgi(cx,cy,a,(192 if g else 209)*S,226*S,6 if g else 2.6)
for v,t in((0,'0'),(5,'.5'),(10,'1'),(15,'1.5'),(20,'2'),(-5,'.5'),(-10,'1'),(-15,'1.5')): q=math.radians(-90+v/20*160);yazi(cx+158*S*math.sin(q),cy-158*S*math.cos(q),t,36)
yazi(cx-20*S,cy-70*S,'UP',26);yazi(cx-20*S,cy+72*S,'DOWN',26);yazi(cx+60*S,cy+38*S,'1000 FT|MIN'.split('|')[0],20);yazi(cx+60*S,cy+60*S,'PER MIN',20)
cx,cy=yer(3)
for k in range(72): cizgi(cx,cy,k*5,(196 if k%2==0 else 208)*S,224*S,5 if k%2==0 else 2.4)
for k,t in enumerate(('N','3','6','E','12','15','S','21','24','W','30','33')):      # döner kart: yazılar dışa bakar
    q=Image.new('RGB',(120*S,120*S),(11,11,12));ImageDraw.Draw(q).text((60*S,60*S),t,font=f(50 if t in'NESW' else 38),fill=(230,120,40) if t=='N' else BE,anchor='mm');q=q.rotate(-k*30,resample=Image.BICUBIC);a=math.radians(k*30);im.paste(q,(int(cx+150*S*math.sin(a)-60*S),int(cy-150*S*math.cos(a)-60*S)),Image.fromarray(np.uint8(np.asarray(q).max(2)>40)*255))
halka(4,-135,135,['0','20','40','60','80','100','120'],4,'PERCENT RPM|R  1  2',((-135+270*92/120,-135+270*104/120,YE),(-135+270*110/120,-135+270*111.5/120,KR)))
halka(5,-135,135,['0','20','40','60','80','100','120'],4,'TORQUE|PERCENT',((-135+270*0/120,-135+270*85/120,YE),(-135+270*85/120,-135+270*100/120,SA),(-135+270*100/120,-135+270*102/120,KR)))
halka(6,-135,135,['0','2','4','6','8','10'],4,'EXH TEMP|C X 100',((-135+270*.25,-135+270*.62,YE),(-135+270*.62,-135+270*.70,SA),(-135+270*.70,-135+270*.717,KR)))
halka(7,-135,135,['0','20','40','60','80','100','120'],4,'GAS PROD|PERCENT',((-135+270*56/120,-135+270*100/120,YE),(-135+270*102/120,-135+270*104/120,KR)))
halka(8,-135,135,['0','50','100','150'],5,'OIL|PSI',((-135+270*.27,-135+270*.67,YE),(-135+270*.13,-135+270*.15,KR)));halka(9,-135,135,['-50','0','50','100','150'],5,'OIL|DEG C',((-135+270*.45,-135+270*.80,YE),(-135+270*.86,-135+270*.88,KR)))
halka(10,-135,135,['0','2','4','6','8'],4,'FUEL|LBS X 1000',((-135,-135+270*.09,KR),));halka(11,-135,135,['0','1','2','3','4'],4,'HYD|PSI X 1000',((-135+270*.70,-135+270*.80,YE),))
halka(12,0,360,['0','10','20','30','40','50','60','70','80','90',''],5,'CABLE|FEET');halka(13,-150,150,['0','4','8','12','16','20','24'],4,'HOOK LOAD|LBS X 1000',((-150+300*0/24,-150+300*20/24,YE),(-150+300*20/24,-150+300*20.6/24,KR)))
cx,cy=yer(14);d.pieslice((cx-R,cy-R,cx+R,cy+R),180,360,fill=(70,112,140));d.pieslice((cx-R,cy-R,cx+R,cy+R),0,180,fill=(66,44,28));d.line((cx-R,cy,cx+R,cy),fill=BE,width=4*S)
for k in(-3,-2,-1,1,2,3): w=(70 if k%2==0 else 40)*S;y=cy+k*42*S;d.line((cx-w,y,cx+w,y),fill=BE,width=3*S);yazi(cx+w+22*S,y,str(abs(k)*10),20) if k%2==0 else None
cx,cy=yer(15)
for k in range(60): cizgi(cx,cy,k*6,(196 if k%5==0 else 210)*S,226*S,6 if k%5==0 else 2.2)
for k in range(1,13): q=math.radians(k*30);yazi(cx+160*S*math.sin(q),cy-160*S*math.cos(q),str(k),40)
yazi(cx,cy+70*S,'8 DAYS',20)
im=im.resize((2048,2048),Image.LANCZOS);A=np.asarray(im).astype('f');gu=lambda s,sh:(lambda n:n/n.std())(cv2.GaussianBlur(rg.normal(0,1,sh).astype('f'),(0,0),s));n,ag=gu(9,(2048,2048)),gu(1.2,(2048,2048));A=A*(1-.05*np.clip(n,0,2))[...,None]*(1+.03*ag)[...,None]+np.float32((4,3,2))*np.clip(n+.4,0,2)[...,None];Image.fromarray(np.uint8(np.clip(A,0,255))).save(C+'T_VH_Kadran.png')
# panel yazıları: 8 x 16 yuva; R kanalı
Z=['BATTERY','GENERATOR 1','GENERATOR 2','ENGINE 1','ENGINE 2','START','FUEL PUMP 1','FUEL PUMP 2','ROTOR BRAKE','HOIST POWER','HOOK ARM','HOOK RELEASE','LANDING LIGHT','NAV LIGHTS','ANTI COLLISION','PANEL LIGHTS','WIPER','PITOT HEAT','CABIN HEAT','VENT FAN','HYD 1','HYD 2','AUX SERVO','INTERCOM','VHF','UHF','ADF','COMPASS','CIRCUIT BREAKERS','FIRE PULL 1','FIRE PULL 2','MASTER CAUTION','LOAD MAX 20000 LBS','CHECK HOOK BEFORE LIFT','CAPE HALCYON 64','AFT STATION','PILOT','COPILOT','OFF','ON','DOWN','UP','CABLE','SHEAR','TEST','RESET','LOW FUEL','CHIP DETECTOR']
y=Image.new('L',(2048,1024),0);e=ImageDraw.Draw(y)
for k,t in enumerate(Z):
    F_=ImageFont.truetype(FB,46);w=e.textlength(t,font=F_);F_=ImageFont.truetype(FB,int(46*min(1,236/max(w,1))));e.text((k%8*256+128,k//8*64+32),t,font=F_,fill=255,anchor='mm')
e.text((1024,760),'CAPE HALCYON',font=ImageFont.truetype(FB,330),fill=255,anchor='mm');a=np.asarray(y);cv2.imwrite(C+'T_VH_Yazi.png',np.dstack([a*0,a*0,a]));cv2.imwrite('/tmp/gy/vhd.jpg',cv2.resize(cv2.imread(C+'T_VH_Kadran.png'),(1100,1100),interpolation=3))
