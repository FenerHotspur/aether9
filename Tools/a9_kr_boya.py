# Koridorun boyası (sahibin iç mekân paketi 1, resim 03): krem üst, turkuaz alt, siyah süpürgelik, briket derzleri; sarı şablon yön yazısı ve krem tavan. Eski gerçek beton dokusunun pürüzü altta kalır.
# python3 Tools/a9_kr_boya.py  (sonra a9_tn_yuzey.py).  Girdi: ham/T_KR_{Duvar,Esya}_ilk.png
import cv2,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Koridor/';rg=np.random.default_rng(31);yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0];F_=lambda b:ImageFont.truetype(FN,int(b))
N=1024;W=cv2.imread(K+'ham/T_KR_Duvar_ilk.png').astype('f');L=W.mean(2);pad=lambda a,s:cv2.GaussianBlur(cv2.copyMakeBorder(a,3*s,3*s,3*s,3*s,cv2.BORDER_REFLECT),(0,0),s)[3*s:-3*s,3*s:-3*s]
y,x=np.mgrid[:N,:N].astype('f');H=2.88*(1-y/N);X=x/N*3.04                 # metre
# eski dokunun ayrıntısı: tavan altındaki bulanık bant (H>2.3) orta duvardan alınan parçayla değişir; boru hattı kalır
D=L/(pad(L,28)+1);D[:210]=D[330:540][::-1];D=np.clip(D,.55,1.35)
gr=lambda s,sx=None:(lambda a:a/a.std())(np.real(np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*np.exp(-2*np.pi**2*((np.fft.fftfreq(N)[:,None]*s)**2+(np.fft.fftfreq(N)[None]*(sx or s))**2)))).astype('f'))
KREM,TURK,SIY,BRI=[np.float32(c[::-1]) for c in((204,194,168),(108,146,136),(30,31,32),(136,134,126))]
sn=1.16+.0012*gr(9);alt=np.clip((sn-H)*180,0,1)[...,None];sup=np.clip((.105+.0012*gr(12)-H)*200,0,1)[...,None]
C=KREM*(1-alt)+TURK*alt;C=C*(1+.030*gr(40)+.018*gr(3))[...,None]
# briket: 40 x 20 cm, sıralar yarım kaydırmalı; derz çukur ve kirli
sy=2.88/15;sx=3.04/8;row=np.floor(H/sy);dy=np.abs((H/sy-row)-.5);dx=np.abs(((X/sx+.5*(row%2))%1)-.5);dz=np.minimum((.5-dy)*sy,(.5-dx)*sx);derz=np.exp(-(dz/.0045)**2);ton=rg.normal(0,1,(15,9)).astype('f');C=C*(1+.022*ton[row.astype(int)%15,(np.floor(X/sx+.5*(row%2))%8).astype(int)])[...,None]
C=C*(1-.30*derz)[...,None];C=C*(1-sup)+SIY*(1+.06*gr(3))[...,None]*sup
# kir: yukarıdan sızma, süpürgeliğin üstünde paspas izi, el yüksekliğinde sürtünme
sz=np.clip(gr(46,5)-1.15,0,2)*np.clip((2.75-H)/2.2,0,1);C=C*(1-.13*sz)[...,None];C=C*(1-.22*np.exp(-np.clip(H-.105,0,9)/.07)*np.clip(.6+.4*gr(24),0,1.4))[...,None];C=C*(1-.07*np.clip(gr(7,60)-.9,0,2)*np.exp(-((H-.95)/.16)**2))[...,None]
C*=(.45+.55*D)[...,None]
# dökülen boya: köşe ve derzlerde briket görünür; turkuazın altından krem çıkar
u=gr(5)*.55+gr(1.6)*.30+gr(17)*.55;yk=np.exp(-((H-.16)/.10)**2)*.95+np.exp(-((H-1.16)/.03)**2)*.55+.25*derz;m=np.clip((u+yk-2.35)*5,0,1)[...,None];mk=np.clip((u+yk-2.05)*5,0,1)[...,None]*alt*(1-sup);C=C*(1-mk)+KREM*.94*mk;C=C*(1-m)+BRI*(.8+.2*D)[...,None]*m
# eski kablo boruları ve kutuları gerçek resimden kalır
hat=np.zeros((N,N),'f');cv2.rectangle(hat,(438,0),(480,N*52//100),1,-1);cv2.rectangle(hat,(542,0),(584,N*52//100),1,-1);cv2.rectangle(hat,(444,560),(580,614),1,-1);hat=cv2.GaussianBlur(hat,(0,0),1.6);ko=np.clip((pad(L,20)-L-9)/10,0,1)+(np.abs(x-512)<76)*0;
bw=W.copy();bw[:210]=W[230:440][::-1] if 0 else W[210:211];g=np.maximum.reduce([np.exp(-((x-c)/7.)**6) for c in(461,563)])*(y<560);kt=((np.abs(x-478)<30)|(np.abs(x-546)<30))&(y>562)&(y<612);g=np.maximum(g,kt.astype('f'));g=cv2.GaussianBlur(g.astype('f'),(0,0),.8)[...,None];C=C*(1-g)+bw*1.02*g
C=C.clip(0,255).astype('uint8');cv2.imwrite(K+'T_KR_Duvar.png',C)
# ---- eşya atlasında boş yerler: krem tavan (1716,4,324,890), yön yazısı (884,1364,440,250), telefon altı levha (884,1630,200,120)
A=cv2.imread(K+'ham/T_KR_Esya_ilk.png');T=cv2.imread(R+'Kaynak_Varliklar/Paket/Tunel/T_TN_Tavan.png').mean(2).astype('f');T=cv2.resize(T,(890,900))[:,:].T if 0 else cv2.resize(T,(324,890));T=T/(cv2.GaussianBlur(T,(0,0),30)+1);t=KREM*np.float32((.93,.92,.90))*(.35+.65*np.clip(T,.6,1.3))[...,None]
b_=np.minimum(np.arange(890)%111,110-np.arange(890)%111);t=t*(1-.28*np.exp(-(b_/1.6)**2))[:,None,None];A[4:894,1716:2040]=t.clip(0,255).astype('uint8')
wy=[int((1-h/2.88)*N) for h in(2.10,1.42)];k=C[wy[0]:wy[1],int(.0*N/3.04):int(1.2*N/3.04)];w,h=440,int(440*k.shape[0]/k.shape[1]);k=cv2.resize(k,(w,h),interpolation=cv2.INTER_CUBIC).astype('f');S=3;im=Image.new('L',(w*S,h*S),0);d=ImageDraw.Draw(im)
for i,s in enumerate(('PAD TUNNEL','SUIT ROOM','LAUNCH COMPLEX 9')):
    yy=(34+i*(h-68)/2)*S;d.text((96*S,yy),s,font=F_(46*S),fill=255,anchor='lm');d.rectangle([48*S,yy-6*S,78*S,yy+6*S],fill=255) ;d.polygon([(76*S,yy-15*S),(76*S,yy+15*S),(94*S-4*S,yy)],fill=255) if 0 else (d.polygon([(66*S,yy-16*S),(66*S,yy+16*S),(88*S,yy)],fill=255))
q=np.asarray(im.resize((w,h),Image.LANCZOS)).astype('f')/255;q*=np.clip(1.25-.33*np.abs(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),1.3)*3.2),.25,1);SAR=np.float32((20,128,190));k=k*(1-q[...,None]*.9)+SAR*q[...,None]*.9*(k.mean(2,keepdims=True)/205);A[1364:1364+h,884:884+w]=k.clip(0,255).astype('uint8');print('yazı',w,h,'duvar yüksekliği 1.42-2.10')
im=Image.new('RGB',(600,360),(176,38,30));d=ImageDraw.Draw(im);d.rectangle([12,12,587,347],outline=(236,230,214),width=8);d.text((300,120),'PAD PHONE',font=F_(110),fill=(236,230,214),anchor='mm');d.text((300,245),'ALL CALLS ARE RECORDED',font=F_(50),fill=(236,230,214),anchor='mm');A[1630:1750,884:1084]=np.asarray(im.resize((200,120),Image.LANCZOS))[:,:,::-1]
cv2.imwrite(K+'T_KR_Esya.png',A);cv2.imwrite('/tmp/w.jpg',np.hstack([C,cv2.resize(A,(1024,1024))]))
