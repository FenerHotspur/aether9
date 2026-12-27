# MOTOR POOL 08: göstergeler (T_MP_Kadran 2048x1024, 4x2 yuva: hız yakıt amper ısı / yağ) ve kapının şablon yazısı (T_MP_Yazi: R kapı yazısı, G torpido etiketi).   python3 Tools/a9_mp08_doku.py
# Yazı kurgusaldır: gerçek marka, amblem ve kurum işareti yoktur.
import math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
C='/home/claude/aether9/Kaynak_Varliklar/Florida/Kamyonet/doku/';FB='/root/.fonts/barlow-condensed-latin-600-normal.ttf';S=2;W,H=2048*S,1024*S;im=Image.new('RGB',(W,H),(9,9,9));d=ImageDraw.Draw(im);BE=(214,208,186);KR=(190,48,26);R=242*S
f=lambda b:ImageFont.truetype(FB,int(b*S))
def yazi(x,y,t,b,r=BE): d.text((x,y),t,font=f(b),fill=r,anchor='mm')
def cizgi(cx,cy,a,r0,r1,w,r=BE): a=math.radians(a);d.line([(cx+r0*math.sin(a),cy-r0*math.cos(a)),(cx+r1*math.sin(a),cy-r1*math.cos(a))],fill=r,width=int(w*S))
def yer(i): return int((i%4*.25+.125)*W),int((1-(i//4*.5+.25))*H)
for i in range(5):
    cx,cy=yer(i);d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(13,13,14))
cx,cy=yer(0)
for k in range(51):
    a=-135+270*k/50;b=k%5==0;cizgi(cx,cy,a,(196 if b else 212)*S,230*S,5 if b else 2.4)
    if k%5==0: q=math.radians(a);yazi(cx+164*S*math.sin(q),cy-164*S*math.cos(q),str(k*2),42)
yazi(cx,cy+78*S,'MILES PER HOUR',21);d.rectangle((cx-74*S,cy+104*S,cx+74*S,cy+142*S),fill=(3,3,3),outline=(90,88,80),width=S)
for k,q in enumerate('048213'): yazi(cx-61*S+k*24.4*S,cy+123*S,q,32,(225,222,205) if k<5 else (20,20,20)) if k<5 else (d.rectangle((cx+49*S,cy+106*S,cx+73*S,cy+140*S),fill=(214,208,186)),yazi(cx+61*S,cy+123*S,q,32,(20,20,20)))
def kucuk(i,ad,sol,orta,sag,kir=None):
    cx,cy=yer(i)
    if kir: d.arc((cx-214*S,cy-214*S,cx+214*S,cy+214*S),-90+kir[0],-90+kir[1],fill=KR,width=16*S)
    for k in range(9): b=k%2==0;cizgi(cx,cy,-60+15*k,(172 if b else 190)*S,218*S,8 if b else 4)
    for a,t in((-60,sol),(0,orta),(60,sag)):
        q=math.radians(a);yazi(cx+136*S*math.sin(q),cy-136*S*math.cos(q),t,52)
    yazi(cx,cy+92*S,ad,58)
kucuk(1,'FUEL','E','½','F',(-60,-48));kucuk(2,'AMPERES','D','','C');kucuk(3,'TEMP','C','','H',(48,60));kucuk(4,'OIL','0','30','60',(-60,-50))
im=im.resize((2048,1024),Image.LANCZOS);A=np.asarray(im).astype('f');rg=np.random.default_rng(4);n=cv2.GaussianBlur(rg.normal(0,1,(1024,2048)).astype('f'),(0,0),9);n/=n.std();ag=cv2.GaussianBlur(rg.normal(0,1,(1024,2048)).astype('f'),(0,0),1.2);ag/=ag.std();A=A*(1-.05*np.clip(n,0,2))[...,None]*(1+.03*ag)[...,None]+np.float32((5,4,3))*np.clip(n+.4,0,2)[...,None]
Image.fromarray(np.uint8(np.clip(A,0,255))).save(C+'T_MP_Kadran.png')
# şablon: harflerin köprüleri vardır (gerçek şablon kesimi), boya kenarı hafif kaçaktır
im=Image.new('L',(2048,1280),0);d=ImageDraw.Draw(im);S=1
def sab(t,y,b,ar=8):
    F_=ImageFont.truetype(FB,b);w=sum(d.textlength(c,font=F_)+ar for c in t)-ar;x=1024-w/2
    for c in t:
        q=Image.new('L',(b*2,b*2),0);e=ImageDraw.Draw(q);l=d.textlength(c,font=F_);e.text((20,b),c,font=F_,fill=255,anchor='lm',stroke_width=2,stroke_fill=255)
        if c in 'ACDGOPQR08B4': m=20+l/2;e.rectangle((m-b*.030,0,m+b*.030,b*2),fill=0)
        elif c in 'EFSLTI' and c not in 'TI': e.rectangle((20+l*.52,0,20+l*.52+b*.05,b*2),fill=0) if c=='S' else None
        im.paste(255,(int(x)-20,int(y-b)),q);x+=l+ar
sab('SPACEFLIGHT',210,340,14);sab('OPERATIONS',520,340,14);sab('MOTOR POOL',800,240,12);sab('08',1080,300,16)
a=np.asarray(im).astype('f')/255;n=cv2.GaussianBlur(rg.normal(0,1,a.shape).astype('f'),(0,0),2.2);n/=n.std();n2=cv2.GaussianBlur(rg.normal(0,1,a.shape).astype('f'),(0,0),26);n2/=n2.std();a=cv2.GaussianBlur(a,(0,0),2.4);a=np.clip((a-.5+n*.05)*5+.5,0,1);a*=np.clip(1.12-.30*np.clip(n2+.35*n,0,3),.12,1)
im=Image.new('L',(2048,1280),0);d=ImageDraw.Draw(im);d.text((1024,64),'PROPERTY OF SPACEFLIGHT OPERATIONS',font=ImageFont.truetype(FB,112),fill=255,anchor='mm');b=np.asarray(im).astype('f')/255
cv2.imwrite(C+'T_MP_Yazi.png',np.uint8(np.dstack([a*0,b,a])*255));cv2.imwrite('/tmp/yz.jpg',np.vstack([cv2.resize(cv2.imread(C+'T_MP_Kadran.png'),(1200,600),interpolation=cv2.INTER_AREA),cv2.resize(np.dstack([np.uint8(a*200+30)]*3),(1200,750),interpolation=cv2.INTER_AREA)]))
