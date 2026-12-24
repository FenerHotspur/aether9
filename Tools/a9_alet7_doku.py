# Tamir aletleri (sahibin resimleri, Kaynak_Varliklar/Alet/Tamir). python3 Tools/a9_alet7_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
def ac(n):
    i=cv2.imread(K+'Tamir/aether9_repair_%s.png'%n,-1);m=(i[...,3]>235).astype(np.uint8);q=i[...,:3]*m[...,None]
    for _ in range(70): g=cv2.dilate(q,np.ones((3,3)));q=np.where(q.sum(2,keepdims=True)==0,g,q)
    return q
def al(i,x,y,w,h,W,H): return cv2.resize(i[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC if W>w else cv2.INTER_AREA)
i=ac('toolkit_sheet')
# ölçü aleti: ibre, düğme ve yuvalar 3B parçadır; resimdekiler silinir
o=al(i,217,382,170,264,612,950);k=3.6
def boya(o,cx,cy,r,kay):
    m=np.zeros(o.shape[:2],np.uint8);cv2.circle(m,(cx,cy),r,255,-1);s=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255;p=np.median(o[kay[1]:kay[1]+kay[3],kay[0]:kay[0]+kay[2]].reshape(-1,3),0);rg=np.random.default_rng(2);g=cv2.GaussianBlur(rg.normal(0,1,o.shape[:2]).astype(np.float32),(0,0),6)[...,None]*30;o[:]=np.clip(o*(1-s)+(p+g)*s,0,255).astype(np.uint8)
boya(o,293,713,124,(60,560,60,30))
for x0,y0,x1,y1 in((452,718,520,770),): o[y0:y1,x0:x1]=np.median(o[y1:y1+30,x0:x1].reshape(-1,3),0);yaz(o,'x10',486,744,34)
# kadran: temiz çizilir (ohm ölçeği terstir: sonsuz solda, sıfır sağda)
P=Image.new('RGB',(480*3,300*3),(226,233,232));d=ImageDraw.Draw(P);import math
cx,cy=240*3,330*3
F=lambda n,a='BarlowCondensed-Medium':ImageFont.truetype(D+'Content/Slate/Fonts/%s.ttf'%a,n*3)
def ya(r,c,L,n,uz,kl):
    d.arc((cx-r*3,cy-r*3,cx+r*3,cy+r*3),-138,-42,fill=c,width=4)
    for q in range(n+1):
        t=math.radians(-138+96*q/n);b=uz if q%5==0 else uz*.55;d.line([(cx+r*3*math.cos(t),cy+r*3*math.sin(t)),(cx+(r+b)*3*math.cos(t),cy+(r+b)*3*math.sin(t))],fill=c,width=kl)
    for q,s in enumerate(L):
        t=math.radians(-138+96*q/(len(L)-1));d.text((cx+(r+uz+12)*3*math.cos(t),cy+(r+uz+12)*3*math.sin(t)),s,font=F(17),fill=c,anchor='mm')
ya(252,(34,36,38),('INF','500','100','50','20','5','0'),30,13,4);ya(198,(34,36,38),('0','10','20','30','40','50'),25,11,3);ya(150,(168,38,34),('0','50','100','150','200','250'),25,9,3)
d.text((60*3,262*3),'OHMS',font=F(20,'BarlowCondensed-SemiBold') if os.path.exists(D+'Content/Slate/Fonts/BarlowCondensed-SemiBold.ttf') else F(20),fill=(168,38,34),anchor='mm');d.text((418*3,262*3),'AETHER-9',font=F(20),fill=(34,36,38),anchor='mm')
P=cv2.cvtColor(np.asarray(P.resize((480,300),Image.LANCZOS)),cv2.COLOR_RGB2BGR).astype(np.float32);v=np.clip(1.02-((np.mgrid[0:300,0:480][0]-150)/420)**2-((np.mgrid[0:300,0:480][1]-240)/560)**2,0,1)[...,None]
kd=lambda x,y:(int((x-217)*k),int((y-382)*k));a=kd(231,398);b=kd(366,484);o[a[1]:b[1],a[0]:b[0]]=cv2.resize((P*v*np.array((.93,.98,1.)))[:, :].clip(0,255).astype(np.uint8),(b[0]-a[0],b[1]-a[1]),interpolation=cv2.INTER_AREA)
kaydet('Olcer',[(o,0,0),(cv2.GaussianBlur(np.clip(np.array(((172,196,206)))+cv2.GaussianBlur(np.random.default_rng(9).normal(0,1,(900,200)).astype(np.float32),(0,0),9)[...,None]*60,0,255).astype(np.uint8),(0,0),1),620,0)])
# yangın tüpü: gövde silindiri, vana, sap
i=ac('fire_extinguisher');g=al(i,297,300,268,790,460,860);sil(g,30,150,150,250,14);kaydet('Tup9',[(g,0,0),(al(i,384,62,216,104,300,140),480,0),(al(i,446,192,46,46,120,120),480,160),(al(i,300,745,270,110,460,150),480,300)])
# tripod lamba: ön yüz ve yan yüz
i=ac('tripod_lamp');o=duz(i,[(292,124),(466,124),(466,336),(292,336)],560,680);y=duz(i,[(472,106),(578,102),(578,322),(472,346)],300,680)
c=np.zeros(o.shape[:2],np.uint8);cv2.ellipse(c,(262,342),(236,296),0,0,360,255,-1)
z=np.mgrid[0:680,0:560].astype(np.float32);r=np.hypot((z[1]-262)/236,(z[0]-342)/296);b_=np.clip(1.15-r,0,1)[...,None];l=(np.array((150,196,214))*(.45+.75*b_)+np.random.default_rng(1).normal(0,7,(680,560,1))).clip(0,255);l=cv2.GaussianBlur(l.astype(np.float32),(0,0),1.2);s=cv2.GaussianBlur(c,(0,0),2).astype(np.float32)[...,None]/255;o=(o*(1-s)+l*s).astype(np.uint8)
cv2.rectangle(y,(100,140),(246,216),(44,150,196),-1);yaz(y,'CAUTION',173,163,34,ad='BarlowCondensed-Medium');yaz(y,'HOT LAMP',173,196,28,ad='BarlowCondensed-Medium');kaydet('Tripod',[(o,0,0),(y,570,0)])
# tork anahtarı, tornavida, havya, bant: tek yaprak
i=ac('toolkit_sheet');T=al(i,109,78,936,128,1000,137);T[44:100,270:425]=cv2.resize(T[44:100,425:440],(155,56));T[44:100,270:425]=cv2.GaussianBlur(T[44:100,270:425],(0,0),2);yaz(T,'AETHER-9',330,62,20);yaz(T,'TORQUE 0-40 NM',330,84,14)
kaydet('Aletler',[(T,0,0),(al(i,119,246,918,97,1000,106),0,150),(al(i,123,690,820,100,1000,122),0,270),(al(i,552,393,236,230,300,292),0,400),(al(i,895,444,26,111,60,256),320,400)])
