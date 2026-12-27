# VİNÇ göstergeleri: T_VN_Kadran 1024x512, solda bom açısı (0-90 derece), sağda kanca yükü (0-25 ton).   python3 Tools/a9_vn_doku.py
import math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
C='/home/claude/aether9/Kaynak_Varliklar/Florida/AgirKurtarma/doku/';S=4;im=Image.new('RGB',(1024*S,512*S),(9,9,9));d=ImageDraw.Draw(im);BE=(216,210,190);f=lambda b:ImageFont.truetype('/root/.fonts/barlow-condensed-latin-600-normal.ttf',int(b*S))
def kadran(cx,ad,bir,say,kir):
    cx,cy=cx*S,256*S;d.ellipse((cx-240*S,cy-240*S,cx+240*S,cy+240*S),fill=(14,14,15));d.arc((cx-214*S,cy-214*S,cx+214*S,cy+214*S),-90+kir[0],-90+kir[1],fill=(190,48,26),width=16*S);n=(len(say)-1)*3
    for k in range(n+1):
        a=math.radians(-60+120*k/n);g=k%3==0;r0=(172 if g else 192)*S;d.line([(cx+r0*math.sin(a),cy-r0*math.cos(a)),(cx+220*S*math.sin(a),cy-220*S*math.cos(a))],fill=BE,width=(8 if g else 4)*S)
    for j,t in enumerate(say): q=math.radians(-60+120*j/(len(say)-1));d.text((cx+138*S*math.sin(q),cy-138*S*math.cos(q)),t,font=f(50),fill=BE,anchor='mm')
    d.text((cx,cy+88*S),ad,font=f(58),fill=BE,anchor='mm');d.text((cx,cy+136*S),bir,font=f(36),fill=BE,anchor='mm')
kadran(256,'BOOM','DEGREES',('0','30','60','90'),(-60,-28));kadran(768,'LOAD','TONS',('0','5','10','15','20','25'),(36,60))
im=im.resize((1024,512),Image.LANCZOS);A=np.asarray(im).astype('f');n=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(512,1024)).astype('f'),(0,0),7);n/=n.std();Image.fromarray(np.uint8(np.clip(A*(1-.06*np.clip(n,0,2))[...,None]+np.float32((4,3,2))*np.clip(n+.4,0,2)[...,None],0,255))).save(C+'T_VN_Kadran.png')
