"""Yeni beyaz harita: kendi ölçülmüş arazimiz, yol ve bina modellerimiz, sahibin kâğıdının üstüne -> Florida/BeyazHarita/T_BH_Harita.png (4096 x 3072) ve yer.json   python3 Tools/a9_bh_ciz.py
Arazi: arazi_3km_rampa.r16 (USGS 3DEP + bizim yollarımız). Hiçbir tepe, su ya da yol resimden alınmaz. Su seviyesi oyundaki denizin (-1,20 m)."""
import bpy,json,glob,math,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/Kaynak_Varliklar/Florida/';W,H=4096,3072;KX,KY,KK=232,232,2608;S=KK/3000.;X0,Y0=-1150.,-1700.      # haritanın kâğıttaki karesi ve dünyanın sol üst köşesi (m)
px=lambda x,y:(KX+(x-X0)*S,KY+(y-Y0)*S)
A=(np.fromfile(R+'arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)*15/12800;A=A[:3000,:3000]
Z=cv2.resize(A,(KK,KK),interpolation=cv2.INTER_AREA);Zs=cv2.GaussianBlur(Z,(0,0),2.2);su=cv2.GaussianBlur((Z<-1.2).astype('f'),(0,0),.8)
# kâğıt: sahibin resmi; çerçevesi onun, içi bizim. Büyütülünce yumuşar: üstüne ince lif eklenir
K=cv2.imread(R+'BeyazHarita/sahip/01_kagit.jpg').astype('f');K=cv2.resize(K,(W,H),interpolation=cv2.INTER_CUBIC);rg=np.random.default_rng(5);lif=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype('f'),(0,0),1.1);K+=lif[...,None]*2.6
for z in((K.shape),): pass
C=np.ones((H,W,3),'f')      # çarpılan katman (BGR)
G=C[KY:KY+KK,KX:KX+KK]
gx,gy=cv2.Sobel(Zs,cv2.CV_32F,1,0,ksize=3)/8/ (1/S),cv2.Sobel(Zs,cv2.CV_32F,0,1,ksize=3)/8/(1/S);k=9.;n=np.sqrt((gx*k)**2+(gy*k)**2+1);gol=((gx*k*.707+gy*k*.707)*.72+.69)/n/.69      # ışık kuzeybatıdan, yükseklik 9 kat
G*=np.clip(.60+.40*gol,.72,1.05)[...,None]*(1-su[...,None])+su[...,None]
der=np.clip((-1.2-cv2.GaussianBlur(Z,(0,0),5))/7.,0,1);sc=np.float32((.905,.872,.822))*(1-.10*der[...,None])      # su: solgun mavi-gri, derinleştikçe koyulur
G*=(1-su[...,None])+sc*su[...,None]
def cizgi(sev,kal,renk,al,maske):
    r=Zs*400;o=np.zeros((KK,KK),np.uint8)
    for s in sev:
        cs,_=cv2.findContours((Zs>s).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
        for c in cs:
            if len(c)<60: continue
            p=c[:,0].astype('f');q=np.array([np.convolve(np.r_[p[-4:,i],p[:,i],p[:4,i]],np.ones(9)/9,'valid') for i in(0,1)]).T
            kn=(q[:,0]<3)|(q[:,1]<3)|(q[:,0]>KK-4)|(q[:,1]>KK-4)
            for a in np.split(np.arange(len(q)),np.where(kn)[0]):
                if len(a)>6: cv2.polylines(o,[np.round(q[a]*16).astype(np.int32)],False,255,kal,cv2.LINE_AA,4)
    m=(o/255.*al*maske)[...,None];G[:]=G*(1-m)+G*np.float32(renk)*m
cizgi([.5,1.5,2.5,3.5,4.5],1,(.62,.62,.62),.55,1-su);cizgi([1.,2.,3.,4.,5.,8.,11.],2,(.55,.55,.55),.75,1-su);cizgi([-3.,-5.,-7.,-9.],1,(.80,.74,.66),.8,su);cizgi([-1.2],3,(.50,.45,.40),.95,np.ones_like(su))
# yollar ve binalar: modellerin kendisi
kat=np.zeros((H,W),np.uint8);bina=np.zeros((H,W),np.uint8)
def dok(f,x,y,yaw,hed,cat=None,zmin=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f)
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]);V=V/100 if abs(V).max()>400 else V;c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));lx,ly=V[:,0],-V[:,1];P=np.c_[x+c*lx-s*ly,y+s*lx+c*ly];P=np.c_[px(P[:,0],P[:,1])]
        for p in o.data.polygons:
            if zmin is not None and V[list(p.vertices)][:,2].max()<zmin: continue
            cv2.fillPoly(hed,[np.round(P[list(p.vertices)]*16).astype(np.int32)],255,cv2.LINE_AA,4)
for d,j in(('Yol','yol_yer.json'),('Yol3','yol3_yer.json')):
    for ad,v in json.load(open(R+j)).items():
        if isinstance(v,list) and os.path.exists(R+d+'/'+ad+'.fbx'): dok(R+d+'/'+ad+'.fbx',v[0],v[1],0.,kat)
YER={}
for f in glob.glob(R+'*/yer.json')+[R+'bina_yer.json']:
    for ad,v in json.load(open(f)).items():
        if not(isinstance(v,dict) and 'dis' in v): continue
        YER[ad]=[v['x'],v['y']]
        for m in v['dis']:
            if m.endswith(('Yol','Kapi','Direk','Bahce')): continue
            q=R+v['klasor']+'/SM_FL_%s.fbx'%m
            if os.path.exists(q): dok(q,v['x'],v['y'],v['yaw'],bina,zmin=1.2)
ev=json.load(open(R+'ev_yer.json'));YER['Ev']=[ev['x'],ev['y']];a,b=px(ev['x'],ev['y']);cv2.rectangle(bina,(int(a-8*S),int(b-5*S)),(int(a+8*S),int(b+5*S)),255,-1)
rp=json.load(open(R+'Rampa/yer.json'));YER['Rampa']=rp['merkez'];kat=cv2.GaussianBlur(kat,(0,0),.7);ic=cv2.erode(kat,np.ones((3,3),np.uint8))
m=(kat/255.)[...,None];C[:]=C*(1-m)+np.float32((.30,.30,.30))*m;m=(bina/255.)[...,None];C[:]=C*(1-m)+np.float32((.13,.13,.13))*m
I=np.clip(K*C,0,255).astype(np.uint8);cv2.imwrite('/tmp/bh_kare.png',np.clip(249*C[KY:KY+KK,KX:KX+KK],0,255).astype(np.uint8));im=Image.fromarray(I[:,:,::-1]);d=ImageDraw.Draw(im,'RGBA')
fb=lambda b,k=0:ImageFont.truetype(['/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf','/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'][k],b);ink=(38,38,40,235);d.rectangle([KX,KY,KX+KK,KY+KK],outline=(40,40,42,230),width=3)
for i in range(1,6):      # 500 m kareler, askerî harita gibi
    a=KX+i*KK/6;d.line([a,KY,a,KY+KK],fill=(60,60,66,46),width=1);d.line([KX,KY+i*KK/6,KX+KK,KY+i*KK/6],fill=(60,60,66,46),width=1)
for i in range(6): d.text((KX+(i+.5)*KK/6,KY-30),'ABCDEF'[i],font=fb(34,2),fill=ink,anchor='mm');d.text((KX-32,KY+(i+.5)*KK/6),str(i+1),font=fb(34,2),fill=ink,anchor='mm')
# pafta yazısı: sağ sütun; altı kişilere ve işlere ayrılmıştır (iğneler oyunda gerçek zamanlı konur)
x=KX+KK+90;xr=W-240;d.text((x,300),'PORT HALCYON',font=fb(96),fill=ink);d.text((x,412),'and the lagoon coast, Florida',font=fb(50,1),fill=ink);d.line([x,492,xr,492],fill=ink,width=3);d.text((x,520),'Ground heights from the public survey.',font=fb(38,1),fill=ink);d.text((x,568),'The town is fictional.',font=fb(38,1),fill=ink)
y=2690;bl=500*S
for i in range(2): d.rectangle([x+i*bl,y,x+(i+1)*bl,y+16],fill=ink if i%2==0 else (250,250,248,255),outline=ink,width=2)
[d.text((x+i*bl,y-34),t,font=fb(32,2),fill=ink,anchor='mm') for i,t in enumerate(('0','500','1000 m'))];d.text((x,y+40),'Contour interval 0.5 m',font=fb(34,1),fill=ink)
nx,ny=xr-60,2560;d.polygon([(nx,ny-110),(nx-26,ny),(nx,ny-22)],fill=ink);d.polygon([(nx,ny-110),(nx+26,ny),(nx,ny-22)],outline=ink);d.text((nx,ny-140),'N',font=fb(50),fill=ink,anchor='mm')
im.save(R+'BeyazHarita/T_BH_Harita.png');json.dump(dict(kare=[KX,KY,KK],sol_ust=[X0,Y0],metre=3000,yerler=YER,insanlar=[x,650,xr,2380]),open(R+'BeyazHarita/yer.json','w'),indent=1);im.resize((1600,1200),Image.LANCZOS).save('/tmp/bh.jpg',quality=92);print(YER)
