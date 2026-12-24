# Şişme barınak HAB-01 (sahibin resmi). python3 Tools/a9_alet9_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
i=oku('moonbase_inflatable_hab_dome')
# iki kayışın arasındaki dilim düzleşir: satır satır sol ve sağ kenar
Y=np.array([128,170,222,310,410,500,560,632],np.float32);S=np.array([566,540,514,482,455,436,432,432],np.float32);G=np.array([584,612,640,672,697,714,720,722],np.float32)
t=np.linspace(0,1,760);y=np.interp(t,[0,.09,.2,.38,.58,.76,.88,1],Y);s=np.interp(y,Y,S);g=np.interp(y,Y,G);u=np.linspace(.035,.965,300)
mx=(s[:,None]*(1-u)+g[:,None]*u).astype(np.float32);o=cv2.remap(i,mx,np.repeat(y[:,None],300,1).astype(np.float32),cv2.INTER_CUBIC)
f=o.astype(np.float32);b=cv2.GaussianBlur(f,(0,0),60);f=np.clip(f*(np.array((168,184,190),np.float32)/(.7*b+.3*np.median(b.reshape(-1,3),0))),0,255).astype(np.uint8)
d=f.copy();a0,a1=404,690                                # pencereli satırlar: yan kumaşın aynası ortayı örter
w=np.zeros((760,300),np.float32);cv2.ellipse(w,(150,(a0+a1)//2),(84,(a1-a0)//2+14),0,0,360,1,-1);w=cv2.GaussianBlur(w,(0,0),9)[...,None]
yan=np.zeros_like(f);sol=f[:,2:70];yan[:,82:150]=sol[:,::-1];yan[:,150:218]=f[:,230:298][:,::-1];yan[:,60:82]=f[:,48:70];yan[:,218:240]=f[:,230:252]
yan=cv2.GaussianBlur(yan,(0,0),.8);d=(f*(1-w)+yan*w).astype(np.uint8);z=d.copy()
F_=ImageFont.truetype(D+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf',62*3);L=Image.new('L',(900,240),0);q=ImageDraw.Draw(L);q.text((450,120),'HAB-01',font=F_,fill=235,anchor='mm',stroke_width=5,stroke_fill=235)
l=np.asarray(L.resize((300,80),Image.LANCZOS)).astype(np.float32)/255
for x in range(300):                                    # şablon baskı: harflerde dikey kopukluk
    if x%31 in(0,1): l[:,x]*=.15
r=np.random.default_rng(3);l=l*(cv2.GaussianBlur(r.random((80,300)).astype(np.float32),(0,0),1.6)>.44)*.86;l=cv2.GaussianBlur(l,(0,0),.7)[...,None]
z[330:410]=(z[330:410]*(1-l)+np.array((52,54,56))*l).astype(np.uint8)
kp=cv2.warpAffine(i,np.array([[190/160.,0,-92*190/160.],[0,190/222.,-479*190/222.]],np.float32),(190,190),flags=cv2.INTER_AREA)
hz=duz(i,[(440,655),(700,655),(700,672),(440,672)],420,44);mt=ton(duz(i,[(275,480),(330,470),(338,620),(285,640)],200,190),(138,142,142))
kt=ton(duz(i,[(585,690),(660,690),(660,735),(585,735)],200,140),(116,122,126));kaydet('Kubbe',[(d,0,0),(f,301,0),(z,602,0),(kp,0,768),(hz,200,768),(mt,625,768),(kt,200,816)])
