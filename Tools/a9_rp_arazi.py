"""FIRLATMA RAMPASI, 1. adım (sahip, 28 Aralık 2026 06:19: "roket rampasının bir kopyasını yeni haritaya kur"). Ölçülmüş arazi değişmez; set yeni dosyaya eklenir ve KURGUDUR (biçimi LC-39 oranları).
Set: tepe 13,0 m; sekizgen, yarı en 104 m; yamaç 1:3. Paletli taşıyıcının yolu batıdan %5 ile çıkar; araç yolu güneydeki gerçek toprak yoldan %5 ile. Alev kanalı 18 m, doğuya (denize) açılır.
-> arazi_3km_rampa.r16, T_FL3_Zemin_Rampa.png, Rampa/yer.json      python3 Tools/a9_rp_arazi.py"""
import numpy as np,cv2,json,os
K='/home/claude/aether9/Kaynak_Varliklar/Florida/';N=3025;X0,Y0=-1150.,-1700.;C=(1020.,-900.);TEPE=13.;EG=3.;os.makedirs(K+'Rampa',exist_ok=True)
h=(np.fromfile(K+'arazi_3km_yollu.r16','<u2').reshape(N,N).astype('f')-32768)/128*.15;h0=h.copy();yy,xx=np.mgrid[0:N,0:N].astype('f');X=xx+X0-C[0];Y=yy+Y0-C[1];ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
sek=np.maximum(np.maximum(abs(X),abs(Y)),(abs(X)+abs(Y))*.7071*1.02);set_=TEPE-np.maximum(sek-104,0)/EG
def yol(p,yari):      # p: (x,y,z) noktaları, pafta metresi; düz tabla ve 1:3 yamaç
    o=np.full((N,N),-99.,'f')
    for a,b in zip(p,p[1:]):
        a,b=np.array(a,float),np.array(b,float);d=b[:2]-a[:2];L=np.hypot(*d);t=np.clip(((xx+X0-a[0])*d[0]+(yy+Y0-a[1])*d[1])/L**2,0,1);u=np.hypot(xx+X0-a[0]-t*d[0],yy+Y0-a[1]-t*d[1]);o=np.maximum(o,a[2]+(b[2]-a[2])*t-np.maximum(u-yari,0)/EG)
    return o
z=lambda x,y:float(h0[int(round(y-Y0)),int(round(x-X0))]);g=1.55;xb=916.-(TEPE-g)/.05
PALET=[(916.,-900.,TEPE),(xb,-900.,g),(610.,-900.,g)]
kes=lambda x:float(np.interp(x,[xb,916.],[g,TEPE]))
ARAC=[(800.,-738.,z(800,-738)+.08),(800.,-752.,z(800,-738)+.3),(800.,-850.,kes(808)),(806.,-864.,kes(812)),(822.,-870.,kes(822)),(916.,-870.,TEPE)]
r=np.maximum.reduce([set_,yol(PALET,25.),yol(ARAC,5.5)])
for x,y,yr in((770.,-1006.,26.),(1216.,-826.,24.),(1140.,-1030.,14.),(820.,-783.,12.)): r=np.maximum(r,z(x,y)+.35-np.maximum(np.hypot(xx+X0-x,yy+Y0-y)-yr,0)/8)      # tank, su kulesi ve siren odasının tesviyesi
h=np.maximum(h,cv2.GaussianBlur(r,(0,0),.9))
# hizmet döşemesinin altı: beton levha üstte kalır.  Alev kanalı: tabanı doğuya akar, denize açılır; duvarı ağ örter
dos=(sek<99.);h[dos]=TEPE-.30;TAB=lambda x:np.interp(x,[-46.,157.],[2.6,1.7])
kan=(abs(Y)<10.4)&(X>-47.5)&(X<158.);h[kan]=np.minimum(h[kan],TAB(X[kan])-.35)
np.clip(np.round(h*100/15*128+32768),0,65535).astype('<u2').tofile(K+'arazi_3km_rampa.r16')
m=cv2.imread(K+'T_FL3_Zemin_Yollu.png',-1);n=m.shape[0];b=cv2.resize((h-h0>.12).astype('f'),(n,n));b=cv2.GaussianBlur(b,(0,0),1.5);sekb=cv2.resize(sek,(n,n));Yb=cv2.resize(Y,(n,n));Xb=cv2.resize(X,(n,n))
# setin yamacı biçilmiş çimdir (rüzgâr tutmasın); paletli yolunun iki şeridi ve araç yolu ağla örtülür, kıyısı kum
q=m.astype('f')/255;yes=np.float32((0,0,0,1));q=q*(1-b[...,None])+yes*b[...,None]                      # dosya BGRA: B ıslak G yaprak R kum A çim
pal=((abs(Yb)<24)&(Xb>610-C[0])&(Xb<-100)).astype('f');ar=cv2.resize((yol(ARAC,5.)>-90).astype('f')*(np.isclose(yol([(a,b_,0) for a,b_,_ in ARAC],5.),0)).astype('f'),(n,n))
for w in(cv2.GaussianBlur(np.maximum(pal,ar),(0,0),1.6),): q=q*(1-w[...,None])+np.float32((0,0,1,0))*w[...,None]
temiz=cv2.GaussianBlur(((np.maximum(abs(Xb-(-55))-262,abs(Yb-0)-152)<0)).astype('f'),(0,0),3.)      # çitin içi: ağaçsız, biçilmiş ot
q[...,1]*=1-temiz;q[...,3]=np.maximum(q[...,3],temiz*.55*(1-q[...,2]))
cv2.imwrite(K+'T_FL3_Zemin_Rampa.png',(np.clip(q,0,1)*255+.5).astype('uint8'))
json.dump(dict(merkez=C,tepe=TEPE,palet=PALET,arac=ARAC,taban=[2.6,1.7],lox=[770.,-1006.],lh2=[1216.,-826.],su=[1140.,-1030.],cit=[[703.,-1052.],[1227.+0,-1052.],[1262.,-1010.],[1262.,-760.],[703.,-760.]],kapi=[800.,-760.],siren_oda=[820.,-783.,round(z(820,-783)+.35,3)]),open(K+'Rampa/yer.json','w'))
p=slice(480,1000),slice(1700,2480);s=h[p];gx=np.gradient(s,axis=1);gy=np.gradient(s,axis=0);o=np.clip(120+(-gx-gy)*160+s*3,0,255).astype('uint8');cv2.imwrite('/tmp/rp.png',np.hstack([cv2.cvtColor(o,cv2.COLOR_GRAY2BGR),cv2.resize(cv2.imread(K+'T_FL3_Zemin_Rampa.png',-1)[...,:3],(N,N))[p]]));print('tepe',h.max(),'xb',xb,'dolgu m3 %.0f'%np.maximum(h-h0,0).sum(),[round(z(*q[:2]),2) for q in ARAC[:2]],z(770,-1006),z(1216,-826),z(1262,-826))
