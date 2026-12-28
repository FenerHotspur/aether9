"""Uçan vinç şakasının üç kâğıdı (Documentation/ESPRILER.md): emniyet tabelası, kaza tutanağı, fidanın kartı. Kendi çizimimiz, gerçek marka yok. python3 Tools/a9_espri_doku.py"""
import numpy as np,cv2,os
from PIL import Image,ImageDraw,ImageFont
O=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/Florida/Espri/';os.makedirs(O,exist_ok=True);L='/usr/share/fonts/truetype/liberation/';r=np.random.default_rng(8)
F=lambda f,s:ImageFont.truetype(f,s);SN=L+'LiberationSansNarrow-Bold.ttf';MO='/root/.fonts/Caveat.ttf';DA=L+'LiberationMono-Bold.ttf'
def orta(d,x,y,t,f,c): d.text((x,y),t,font=f,fill=c,anchor='mm')
def eskit(im,kir,pas=0):
    a=np.asarray(im.convert('RGB')).astype('f4')/255;h,w=a.shape[:2];n=lambda s:(lambda q:(q-q.min())/(q.max()-q.min()))(cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),s))
    a*=(1-kir*.5*n(40)-kir*.25*n(3))[...,None];y,x=np.mgrid[0:h,0:w];ke=np.minimum.reduce([x,y,w-1-x,h-1-y])/60.;a*=(1-.28*np.clip(1-ke,0,1)**2)[...,None]
    if pas:
        m=np.zeros((h,w),'f4')
        for vx,vy in((34,34),(w-34,34),(34,h-34),(w-34,h-34)): cv2.circle(m,(vx,vy),16,1.,-1);cv2.rectangle(m,(vx-5,vy),(vx+5,min(vy+110,h-1)),.7,-1)
        m=cv2.GaussianBlur(m,(0,0),7)*(.5+.8*n(4));ka=np.clip((n(5)-.78)*9,0,1)*np.clip(1.4-ke,0,1);m=np.clip(m+ka,0,1)[...,None]*pas;a=a*(1-m)+np.float32((.34,.16,.07))*m
        for vx,vy in((34,34),(w-34,34),(34,h-34),(w-34,h-34)): cv2.circle(a,(vx,vy),9,(.55,.53,.5),-1);cv2.line(a,(vx-6,vy-3),(vx+6,vy+3),(.2,.19,.18),2)
    return Image.fromarray(np.uint8(np.clip(a,0,1)*255))
# 1 tabela, 90 x 60 cm sac
im=Image.new('RGB',(1536,1024),(232,228,212));d=ImageDraw.Draw(im);d.rectangle((20,20,1515,1003),outline=(22,74,48),width=10);d.rectangle((20,20,1515,250),fill=(22,74,48));orta(d,768,138,'SAFETY FIRST',F(SN,190),(240,236,222))
d.rounded_rectangle((90,330,560,800),18,fill=(30,30,28));d.line((90,565,560,565),fill=(60,60,56),width=5);orta(d,325,565,'3',F(SN,430),(242,238,224));d.line((90,565,560,565),fill=(18,18,17),width=4)
for i,t in enumerate(('DAYS SINCE','THE CRANE','LAST FLEW')): d.text((630,330+i*158),t,font=F(SN,170),fill=(24,24,22))
im=eskit(im,.28,.85);d=ImageDraw.Draw(im);t=Image.new('RGBA',(1200,170));ImageDraw.Draw(t).text((10,10),'Who parked it on the tree?',font=F(MO,120),fill=(28,38,92,235));t=t.rotate(3,expand=True,resample=Image.BICUBIC);im.paste(t,(330,815),t);im.save(O+'T_ESP_Tabela.png')
# 2 tutanak, A4 benzeri 20 x 28 cm
im=Image.new('RGB',(1448,2048),(226,214,184));d=ImageDraw.Draw(im);k=(44,40,34);orta(d,724,130,'INCIDENT REPORT',F(SN,130),k);orta(d,724,226,'MOTOR POOL  ·  LOADING YARD',F(SN,58),k);d.line((90,280,1358,280),fill=k,width=6);y=320
for b,c in(('INCIDENT','Crane became airborne.'),('ALTITUDE','About a thousand metres. We stopped counting.'),("PILOT'S LICENCE",'None. He is a crane operator.'),('CAUSE','The crane parked on a tree. The tree maintains it was parked under.'),('ACTION TAKEN','Spoke to the tree.'),("OPERATOR'S REMARK",'"I could see the launch pad from up there. Tell the launch team ours is cheaper."')):
    d.text((90,y),b,font=F(SN,48),fill=(110,40,30));y+=58;s='';f=F(DA,46)
    for w in c.split():
        if d.textlength(s+' '+w,font=f)>1230: d.text((104,y),s,font=f,fill=(30,28,40));y+=62;s=w
        else: s=(s+' '+w).strip()
    d.text((104,y),s,font=f,fill=(30,28,40));y+=86;d.line((90,y-14,1358,y-14),fill=(150,136,108),width=2)
d.text((90,1880),'SIGNED',font=F(SN,48),fill=(110,40,30));t=Image.new('RGBA',(700,220));ImageDraw.Draw(t).text((10,10),'H. Lindqvist',font=F(MO,150),fill=(26,36,96,235));t=t.rotate(4,expand=True,resample=Image.BICUBIC);im.paste(t,(330,1790),t);im=eskit(im,.22);d=ImageDraw.Draw(im);d.ellipse((700,18,748,66),fill=(30,28,26))
o=np.asarray(im).astype('f4');cv2.circle(o,(1130,1640),150,(150,112,70),9);o=np.asarray(im)*.72+cv2.GaussianBlur(o,(0,0),2)*.28;Image.fromarray(np.uint8(o)).save(O+'T_ESP_Tutanak.png')
# 3 kart, 9 x 6 cm
im=Image.new('RGB',(768,512),(238,232,214));d=ImageDraw.Draw(im);orta(d,384,250,'Sorry.',F(MO,260),(34,70,40));eskit(im,.15).save(O+'T_ESP_Kart.png')
