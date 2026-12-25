# Mavi vagon araba (sahibin ek paketi 05) -> Paket/Dis/SM_DV_Vagon.fbx + T_DV_Vagon.png.  python3 Tools/a9_dv_vagon.py
# Yöntem minibüsle aynı: resmin kamerası 16 noktadan çözüldü (sapma en çok 4 piksel), gövde kesitlerle kuruldu, doku aynı kameradan geri yansıtıldı. +X ön, +Y aracın solu, metre, ön dingil x=0. Görünmeyen sağ yan solun aynasıdır.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
KAM=(4465.361251,3.536077,-0.229018,-0.007627,15.389149,10.412488,5.230498)
def proj(X):
    f,yaw,pit,rol,*c=KAM;cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);fw=np.array((cy*cp,sy*cp,sp));r=np.array((sy,-cy,0.));u=np.cross(r,fw);A=np.cos(rol)*r+np.sin(rol)*u;B=-np.sin(rol)*r+np.cos(rol)*u;d=np.asarray(X,float)-c;w=d@fw;return np.stack([1288+f*(d@A)/w,724.5-f*(d@B)/w],-1)
KES=[(.80,[(.93,.50),(.975,.58),(.985,.72),(.965,.85),(.90,.900),(.60,.915),(.30,.925),(0,.935)]),
(.45,[(.90,.36),(.985,.55),(1.0,.72),(.975,.90),(.92,.950),(.62,.960),(.30,.970),(0,.985)]),
(-.45,[(.88,.32),(.985,.55),(1.0,.75),(.975,.93),(.91,.985),(.70,1.00),(.35,1.02),(0,1.03)]),
(-.96,[(.88,.32),(.985,.55),(1.0,.75),(.965,.94),(.89,1.00),(.80,1.045),(.42,1.05),(0,1.05)]),
(-1.37,[(.88,.32),(.985,.55),(1.0,.75),(.960,.95),(.885,1.00),(.665,1.39),(.61,1.445),(0,1.475)]),
(-2.0,[(.88,.32),(.985,.55),(1.0,.75),(.960,.95),(.885,1.00),(.675,1.42),(.62,1.475),(0,1.515)]),
(-2.9,[(.88,.32),(.985,.55),(1.0,.75),(.970,.98),(.900,1.03),(.680,1.42),(.62,1.475),(0,1.515)]),
(-3.89,[(.88,.36),(.98,.55),(1.0,.75),(.980,1.00),(.915,1.04),(.690,1.38),(.64,1.44),(0,1.475)]),
(-4.12,[(.88,.42),(.96,.55),(.98,.75),(.960,.98),(.90,1.02),(.80,1.06),(.40,1.08),(0,1.08)]),
(-4.21,[(.86,.42),(.93,.55),(.95,.75),(.93,.95),(.88,.98),(.75,1.0),(.40,1.02),(0,1.02)])]

S=cv2.imread(G_+'25_otopark.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
OX,OY,SK=80,440,2.0;t=cv2.resize(S[440:1000,80:1070],None,fx=SK,fy=SK,interpolation=cv2.INTER_CUBIC).astype('f')
gri=(t.max(2)-t.min(2)<14)&(t.mean(2)>150);gri=cv2.morphologyEx(gri.astype('uint8'),cv2.MORPH_OPEN,np.ones((9,9)))      # stüdyo zemini araca sızmasın
n_,Lb,st,_=cv2.connectedComponentsWithStats(gri);bg=Lb==1+int(np.argmax(st[1:,4]));bg=cv2.dilate(bg.astype('uint8'),np.ones((5,5)))>0;k=(~bg).astype('f');f=t.copy()
for s in(6,24,80): a=cv2.GaussianBlur(t*k[...,None],(0,0),s);b=cv2.GaussianBlur(k,(0,0),s)[...,None];d=a/(b+1e-4);f=np.where((bg&(b[...,0]>.02)&(np.abs(f-t).sum(2)==0))[...,None],d,f)
koy('foto',f,0,0,215)
im=Image.new('RGB',(480,240),(196,206,196));d=ImageDraw.Draw(im);d.rectangle([8,8,471,231],outline=(40,84,120),width=8);d.text((240,140),'CH 1969',font=F_(150),fill=(40,84,120),anchor='mm');d.text((240,38),'CAPE HALCYON',font=F_(44),fill=(150,50,34),anchor='mm');koy('plaka',np.asarray(im)[:,:,::-1].astype('f'),0,1124)
for i,(ad,c) in enumerate(dict(mavi=(112,146,168),koyu=(26,27,28),krom=(168,170,170),kirmizi=(150,24,20),cam=(66,78,82),lastik=(36,36,35)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.25)),484+i*94,1124,90 if ad in('cam','krom') else 235)
cv2.imwrite(K+'T_DV_Vagon.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Vagon'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def fu(P): p=(proj(np.array(P,float))-(OX,OY))*SK;return [tuple(np.clip(c,1,(1978,1118))/2048) for c in p]
G=np.array([[(x,y,z) for y,z in k] for x,k in KES]);n=5;H=[]                                                    # ara kesitler: yansıtma her karede doğru kalsın
for a,b in zip(G,G[1:]): H+=[a*(1-i/n)+b*i/n for i in range(n)]
H=np.array(H+[G[-1]]);W_=[]
for j in range(H.shape[1]-1): W_+=[H[:,j]*(1-i/3)+H[:,j+1]*i/3 for i in range(3)]
H=np.stack(W_+[H[:,-1]],1);m=H.shape[1]
for i in range(len(H)-1):
    for j in range(m-1):
        P=[H[i,j],H[i,j+1],H[i+1,j+1],H[i+1,j]];ar=H[i,0,0]<-3.92;uv=fu(P) if not ar or j<9 else [bol('cam' if j>=15 and i<len(H)-8 else 'mavi',.5,.5)]*4;q(P[::-1],uv[::-1]);PR=[p*(1,-1,1) for p in P];q(PR,fu(P) if j<11 or H[i,0,0]<-1.6 else fu(PR)) if not ar or j<9 else q(PR,uv)
# burun ve tampon: gerçek iki yan
ys=np.linspace(-.975,.975,17);zs=[.36,.44,.56,.66,.675,.76,.85,.925];xo=[.02,.075,.085,.075,.0,.0,.0,.0];B=np.array([[(.80+o+.05*(1-(y/.975)**2)-(.02*max(abs(y)-.86,0)/.115),y*(1.012 if z<.67 else 1.0 if z<.8 else .985 if z<.9 else .935),.938-.036*abs(y)/.9 if z>.9 else z) for y in ys] for z,o in zip(zs,xo)])
for i in range(len(zs)-1):
    for j in range(16): P=[B[i,j],B[i,j+1],B[i+1,j+1],B[i+1,j]];q(P,fu(P))
for i in range(3):                                                       # tamponun yan dönüşü
    for s,j in((-1,0),(1,16)): P=[B[i,j],B[i,j]*(0,1,1)+(.47,0,0),B[i+1,j]*(0,1,1)+(.47,0,0),B[i+1,j]];uv=[fu([B[i,j]])[0]]*2+[fu([B[i+1,j]])[0]]*2;q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
q([(.79,-.96,.40),(.79,.96,.40),(.79,.95,.88),(.79,.6,.905),(.79,0,.925),(.79,-.6,.905),(.79,-.95,.88)],[bol('koyu',.5,.5)]*7)
q([(.955,-.19,.44),(.955,.19,.44),(.955,.19,.63),(.955,-.19,.63)],[bol('plaka',*v) for v in((0,1),(1,1),(1,0),(0,0))])
q([(.8,-.93,.36),(.8,.93,.36),(-4.2,.86,.40),(-4.2,-.86,.40)][::-1],[bol('koyu',.5,.5)]*4)
# arka: bagaj kapağı, cam, lambalar
E=G[-1];r=[tuple(p) for p in E]+[tuple(p*(1,-1,1)) for p in E[::-1]];r=r[::-1];q(r,[bol('mavi',.5,.5)]*len(r));ku((-4.24,0,.50),(.10,1.9,.17),'krom');[ku((-4.215,s*.80,.80),(.03,.16,.24),'kirmizi') for s in(-1,1)]
# tekerler: dış yüzleri resimden, iç kısmı lastik
for x in(0,-2.981):
    for s in(-1,1):
        bo((x,s*.70,.35),(x,s*.945,.35),.345,'lastik',26);p=[(x+.342*math.cos(2*math.pi*j/26),.947,.35+.342*math.sin(2*math.pi*j/26)) for j in range(26)];uv=fu([(a,.94,c) for a,b,c in p]);P=[(a,s*b,c) for a,b,c in p];q(P[::-1] if s>0 else P,uv[::-1] if s>0 else uv)
for s in(-1,1): bo((-1.02,s*.90,1.02),(-1.02,s*1.02,1.09),.012,'krom',5);bo((-1.06,s*1.04,1.12),(-.99,s*1.04,1.12),.052,'krom',12)
for s in(-1,1): bo((-2.0,s*.52,1.56),(-3.75,s*.52,1.55),.016,'krom',5);[bo((x,s*.52,1.47),(x,s*.52,1.56),.016,'krom',5) for x in(-2.0,-3.75)]
[bo((x,-.52,1.56),(x,.52,1.56),.016,'krom',5) for x in(-2.0,-3.75)];bo((-.62,-.86,1.0),(-.68,-.86,1.95),.006,'krom',4)
q([(-4.6,-1.25,.012),(1.3,-1.25,.012),(1.3,1.25,.012),(-4.6,1.25,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');fbx('SM_DV_Vagon')
