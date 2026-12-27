# AĞIR ÇEKİCİ: göstergeler (T_CK_Kadran 2048x1536, 4x3 yuva: hız devir hava yağ / ısı yakıt amper şanzıman / diferansiyel) ve yazılar (T_CK_Yazi: R kapı şablonu, G kaput numarası; T_CK_Levha: sarı levha).   python3 Tools/a9_ck_doku.py
# Yazılar kurgusaldır; kurum amblemi ve gerçek marka yoktur. Dijital ekran yoktur (1960'lar).
import math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
C='/home/claude/aether9/Kaynak_Varliklar/Florida/AgirKurtarma/doku/';FB='/root/.fonts/barlow-condensed-latin-600-normal.ttf';S=2;W,H=2048*S,1536*S;im=Image.new('RGB',(W,H),(9,9,9));d=ImageDraw.Draw(im);BE=(216,210,190);KR=(190,48,26);YE=(64,120,60);R=242*S;rg=np.random.default_rng(12)
f=lambda b:ImageFont.truetype(FB,int(b*S));yer=lambda i:(int((i%4*.25+.125)*W),int((i//4+.5)/3*H))
def yazi(x,y,t,b,r=BE): d.text((x,y),t,font=f(b),fill=r,anchor='mm')
def cizgi(cx,cy,a,r0,r1,w,r=BE): a=math.radians(a);d.line([(cx+r0*math.sin(a),cy-r0*math.cos(a)),(cx+r1*math.sin(a),cy-r1*math.cos(a))],fill=r,width=int(w*S))
for i in range(9): cx,cy=yer(i);d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(13,13,14))
def buyuk(i,n,adim,alt,ad,kir=None,b=44):
    cx,cy=yer(i)
    if kir: d.arc((cx-226*S,cy-226*S,cx+226*S,cy+226*S),-90+kir[0],-90+kir[1],fill=KR,width=14*S)
    for k in range(n*alt+1):
        a=-135+270*k/(n*alt);g=k%alt==0;cizgi(cx,cy,a,(196 if g else 212)*S,230*S,5 if g else 2.4)
        if g: q=math.radians(a);yazi(cx+162*S*math.sin(q),cy-162*S*math.cos(q),str(k//alt*adim),b)
    for j,t in enumerate(ad.split('|')): yazi(cx,cy+(70+26*j)*S,t,24)
    return cx,cy
cx,cy=buyuk(0,8,10,5,'MILES PER HOUR');d.rectangle((cx-86*S,cy+104*S,cx+86*S,cy+142*S),fill=(3,3,3),outline=(90,88,80),width=S)
for k,q in enumerate('061947'): yazi(cx-71*S+k*28.4*S,cy+123*S,q,32,(225,222,205))
buyuk(1,6,5,5,'RPM|X 100',(90,135))
def kucuk(i,ad,bir,say,kir=(),yes=None):
    cx,cy=yer(i)
    if yes: d.arc((cx-212*S,cy-212*S,cx+212*S,cy+212*S),-90+yes[0],-90+yes[1],fill=YE,width=14*S)
    for a,b in kir: d.arc((cx-212*S,cy-212*S,cx+212*S,cy+212*S),-90+a,-90+b,fill=KR,width=16*S)
    n=(len(say)-1)*4
    for k in range(n+1): g=k%4==0;cizgi(cx,cy,-60+120*k/n,(170 if g else 190)*S,218*S,8 if g else 4)
    for j,t in enumerate(say): q=math.radians(-60+120*j/(len(say)-1));yazi(cx+132*S*math.sin(q),cy-132*S*math.cos(q),t,46)
    yazi(cx,cy+84*S,ad,56);yazi(cx,cy+132*S,bir,34)
kucuk(2,'AIR','LBS PRESSURE',('0','60','120'),((-60,0),));kucuk(3,'OIL','LBS PRESSURE',('0','50','100'),((-60,-42),));kucuk(4,'WATER','DEG F',('100','180','250'),((25,60),),(-8,20));kucuk(5,'FUEL','DIESEL',('E','½','F'),((-60,-48),));kucuk(6,'AMPERES','',('60','0','60'));kucuk(7,'TRANS','DEG F',('100','200','300'),((25,60),));kucuk(8,'AXLE','DEG F',('100','200','300'),((25,60),))
im=im.resize((2048,1536),Image.LANCZOS);A=np.asarray(im).astype('f');gu=lambda s,sh:(lambda n:n/n.std())(cv2.GaussianBlur(rg.normal(0,1,sh).astype('f'),(0,0),s));n,ag=gu(9,(1536,2048)),gu(1.2,(1536,2048));A=A*(1-.06*np.clip(n,0,2))[...,None]*(1+.03*ag)[...,None]+np.float32((5,4,3))*np.clip(n+.4,0,2)[...,None];Image.fromarray(np.uint8(np.clip(A,0,255))).save(C+'T_CK_Kadran.png')
def sab(im,t,y,b,ar=8,kes=True):
    F_=ImageFont.truetype(FB,b);d=ImageDraw.Draw(im);w=sum(d.textlength(c,font=F_)+ar for c in t)-ar;x=im.size[0]/2-w/2
    for c in t:
        q=Image.new('L',(b*2,b*2),0);e=ImageDraw.Draw(q);l=d.textlength(c,font=F_);e.text((20,b),c,font=F_,fill=255,anchor='lm',stroke_width=2,stroke_fill=255)
        if kes and c in 'ACDGOPQR08B46': m=20+l/2;e.rectangle((m-b*.030,0,m+b*.030,b*2),fill=0)
        im.paste(255,(int(x)-20,int(y-b)),q);x+=l+ar
def boya(im,k=1.):      # şablon kenarı kaçak, yer yer solmuş
    a=np.asarray(im).astype('f')/255;n,n2=gu(2.2,a.shape),gu(24,a.shape);a=cv2.GaussianBlur(a,(0,0),2.2);return np.clip((a-.5+n*.05)*5+.5,0,1)*np.clip(1.12-.32*k*np.clip(n2+.35*n,0,3),.10,1)
k1=Image.new('L',(2048,1024),0);sab(k1,'SPACEFLIGHT',230,330,14);sab(k1,'OPERATIONS',540,330,14);sab(k1,'HEAVY TRANSPORT',830,210,12);k2=Image.new('L',(2048,1024),0);sab(k2,'SO-HT 64-192',512,300,14)
a,b=boya(k1),boya(k2);cv2.imwrite(C+'T_CK_Yazi.png',np.uint8(np.dstack([a*0,b,a])*255))
k3=Image.new('L',(2048,528),0);sab(k3,'WIDE LOAD',268,430,18,False);a=boya(k3,.8);n,n2,n3=gu(3,a.shape),gu(40,a.shape),gu(1.,a.shape);y=np.float32((26,138,196))*(1-.10*np.clip(n2,0,2))[...,None]*(1+.025*n3)[...,None];y=y*(1-a[...,None])+np.float32((18,20,22))*a[...,None];kn=np.minimum.reduce([*np.meshgrid(np.minimum(np.arange(2048),np.arange(2048)[::-1]),np.minimum(np.arange(528),np.arange(528)[::-1]))]).astype('f');pas=np.clip((n*.5+n2*.9+.35*n3-1.15+np.exp(-kn/26.)*1.25)*2.2,0,1);y=y*(1-pas[...,None])+np.float32((24,44,82))*(.7+.3*np.clip(n3*.3+1,0,2))[...,None]*pas[...,None];cv2.imwrite(C+'T_CK_Levha.png',np.uint8(np.clip(y,0,255)))
cv2.imwrite('/tmp/ckd.jpg',np.vstack([cv2.resize(cv2.imread(C+'T_CK_Kadran.png'),(1200,900),interpolation=3),cv2.resize(cv2.imread(C+'T_CK_Levha.png'),(1200,309),interpolation=3),cv2.resize(cv2.imread(C+'T_CK_Yazi.png'),(1200,600),interpolation=3)]))
