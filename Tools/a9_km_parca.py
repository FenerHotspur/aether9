# Sahibin kamyonet resimlerinden doğrultulmuş yüzeyler: koltuk derisi, boya, zemin sacı, hasır, direksiyon göbeği -> Paket/Dis/kamyonet/*.png   (asıllar: Paketler_2612/kamyonet/asil, git dışında)
import cv2,numpy as np,os
R='/home/claude/aether9/Kaynak_Varliklar/';D=R+'Paketler_2612/kamyonet/asil/';O=R+'Paket/Dis/kamyonet/';os.makedirs(O,exist_ok=True)
I={k:cv2.imread(D+f) for k,f in dict(k='01_kabin.jpg',z='02_zemin_vites_pedal.jpg',s='03_koltuk.jpg',d='04_direksiyon.jpg',g='05_garaj.jpg').items()}
def w(ad,k,Q,W,H): p=cv2.warpPerspective(I[k],cv2.getPerspectiveTransform(np.float32(Q),np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_AREA);cv2.imwrite(O+ad+'.png',p);P[ad]=p
P={}
w('sirt','s',[(836,122),(2098,196),(2010,858),(742,640)],1000,460);w('oturak','s',[(600,652),(1990,850),(1660,922),(430,728)],1000,300);w('on','s',[(414,742),(1690,924),(1690,1044),(438,842)],1000,110)
w('deri','s',[(1236,300),(1420,310),(1400,640),(1215,620)],256,400);w('boya','k',[(20,960),(500,885),(545,1010),(20,1120)],400,200);w('zemin','z',[(1090,470),(1370,440),(1420,640),(1110,680)],300,300)
w('hasir','k',[(860,1290),(1130,1240),(1190,1400),(820,1449)],400,260);w('tavan','k',[(1560,60),(2180,30),(2150,200),(1740,200)],400,200);w('kapi','k',[(1612,636),(2196,690),(2130,900),(1598,940)],700,300)
w('gobek','d',[(915,500),(1060,500),(1060,680),(915,680)],256,256);w('kasa','z',[(300,650),(620,640),(700,980),(400,1030)],300,300)
# göğüs: ikinci paketteki yakın çekim neredeyse karşıdan; doğrultulur, direksiyonla telsiz mikrofonunun örttüğü yer aynı boyayla kapatılır, bozuk yazılar düzeltilir
from PIL import Image,ImageDraw,ImageFont
F_=lambda z:ImageFont.truetype('/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf',z);AI=R+'Paketler_2612/arac_ici/asil/';rg=np.random.default_rng(8)
def dik(S,Q,W,H): return cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32(Q)*.96,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)
G=cv2.imread(AI+'v2/01_Yesil_Kamyonet/02_gosterge_paneli_ve_radyo.jpg');g=dik(G,[(98,306),(1240,275),(1234,456),(118,598)],1600,250).astype('f')
def kapat(g,M):                                                                # M: örtülecek yer; boya yaması + o sütunun kendi ışığı
    M=np.float32(M);tem=g[78:196,1160:1560];tem=tem-cv2.GaussianBlur(tem,(0,0),14);t=np.zeros_like(g);tk=np.concatenate([tem,tem[::-1],tem],0)[:250];t[:]=np.concatenate([tk,tk[:,::-1],tk,tk[:,::-1]],1)
    ok=(1-cv2.dilate(M,np.ones((9,9))))[...,None];L=cv2.GaussianBlur(g*ok,(0,0),34)/(cv2.GaussianBlur(ok,(0,0),34)[...,None]+1e-4);m=cv2.GaussianBlur(cv2.dilate(M,np.ones((5,5))),(0,0),2.5)[...,None];return g*(1-m)+(L+t)*m
M=np.zeros((250,1600),'uint8');cv2.fillPoly(M,[np.int32([(0,100),(70,102),(150,122),(215,152),(270,190),(335,250),(0,250)])],1);cv2.fillPoly(M,[np.int32([(968,98),(1072,98),(1142,122),(1142,250),(968,250)])],1)
for x,y,r in((573,167,50),(212,168,50)): cv2.ellipse(M,(x,y),(r,r),0,0,360,1,-1)
[cv2.rectangle(M,(a,b),(c,d),1,-1) for a,b,c,d in((386,234,436,250),(578,232,644,250))]
g=kapat(g,M)
def cz(P,c,k): t=g.astype('f').copy();cv2.polylines(t,[np.int32([(x*8,y*8) for x,y in P])],False,c,k,cv2.LINE_AA,3);return t
yy=[(44,100),(44,196),(47,206),(56,213),(340,214)];g=cz(yy,(34,40,38),3);g=cz([(x+3,y-2) for x,y in yy],(112,122,118),1);cv2.circle(g,(67,198),8,(96,104,102),-1,cv2.LINE_AA);cv2.circle(g,(67,198),8,(30,34,34),1,cv2.LINE_AA);cv2.line(g,(62,194),(72,202),(30,32,32),2,cv2.LINE_AA)
def yazi(s,cx,cy,w_,h_,b):
    im=Image.new('RGB',(w_*4,h_*4),(38,42,42));d=ImageDraw.Draw(im);d.rectangle([3,3,w_*4-4,h_*4-4],outline=(112,120,114),width=4);d.text((w_*2,h_*2),s,font=F_(b*4),fill=(206,212,204),anchor='mm');t=np.asarray(im.resize((w_,h_),Image.LANCZOS)).astype('f')*(1+.07*rg.normal(0,1,(h_,w_,1)));y,x=int(cy-h_/2),int(cx-w_/2);g[y:y+h_,x:x+w_]=t
for t in(('DEFROST',711,43,58,16,13),('WIPERS',797,43,58,16,13),('FAN',882,43,54,16,13),('HEADLIGHTS',567,49,66,16,12),('PANEL',566,117,58,16,13),('LIGHTS',113,117,58,16,13),('IGNITION',113,51,56,16,12),('FIELD UTILITY VEHICLE 08.  RETURN KEYS TO ROSA.',801,122,256,20,14)): yazi(*t)
cv2.imwrite(O+'gogus.png',np.clip(g,0,255));P['gogus']=np.uint8(np.clip(g,0,255))
r=dik(G,[(735,583),(934,552),(936,622),(738,662)],480,170).astype('f');im=Image.new('RGB',(262*4,62*4),(96,160,226));d=ImageDraw.Draw(im)
for i in range(26): d.line([60+36*i,120,60+36*i,120-(56 if i%5==0 else 30)],fill=(24,40,70),width=4)
[d.text((60+180*i,36),s,font=F_(46),fill=(20,34,60),anchor='mm') for i,s in enumerate(('55','70','90','110','130','160'))];d.text((524,186),'KILOCYCLES x 10',font=F_(44),fill=(20,34,60),anchor='mm');d.line([560,6,560,242],fill=(40,40,200),width=8)
k=np.asarray(im.resize((262,62),Image.LANCZOS)).astype('f');l_=cv2.GaussianBlur(r[18:80,84:346],(0,0),14);k=k*l_/(l_.mean((0,1))+1);r[18:80,84:346]=k;cv2.imwrite(O+'telsiz.png',np.clip(r,0,255));P['telsiz']=np.uint8(np.clip(r,0,255))
# krem kadranlar: donuk ibre silinir (oyunda gerçek ibre döner), altında kalan yazı yeniden yazılır. "UNLEADED" 1969'da yoktu
S=cv2.imread(AI+'05_kadranlar.jpg')
def kadran(ad,cx,yaz_,orta):
    q=S[725-222:725+222,cx-222:cx+222].astype('f');h=cv2.cvtColor(np.uint8(q),cv2.COLOR_BGR2HSV);yy,xx=np.mgrid[:444,:444].astype('f');R_=np.hypot(xx-222,yy-222);m=(((h[...,0]<10)|(h[...,0]>170))&(h[...,1]>95)&(h[...,2]>50)&(R_<196)).astype('uint8')
    n_,l_b,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((3,3))),connectivity=8);m=(np.isin(l_b,[i for i in range(1,n_) if st[i,4]>900])).astype('uint8')
    m=cv2.dilate(m,np.ones((9,9)));m=np.maximum(m,np.roll(np.roll(m,9,0),5,1));m=np.maximum(m,cv2.dilate(m,np.ones((7,7))))
    for a,b,c,d in orta: m[b:d,a:c]=1
    kg=((q.min(2)>105)&(m==0)&(R_<200)).astype('f');kg=cv2.erode(kg,np.ones((3,3)))[...,None];L=cv2.GaussianBlur(q*kg,(0,0),11)/(cv2.GaussianBlur(kg,(0,0),11)[...,None]+1e-3);gr=q-cv2.GaussianBlur(q,(0,0),3);gr=np.roll(gr[60:160,150:290],3,1);gr=np.tile(gr*(np.abs(gr)<9),(5,4,1))[:444,:444];ms=cv2.GaussianBlur(np.float32(m*(R_<203)),(0,0),1.6)[...,None];q=q*(1-ms)+(L+gr)*ms
    im=Image.fromarray(np.uint8(np.clip(q,0,255))).resize((1776,1776),Image.LANCZOS);d=ImageDraw.Draw(im);[d.text((x*4,y*4),s,font=F_(b*4),fill=(34,38,40),anchor='mm') for s,x,y,b in yaz_]
    if ad=='hiz':
        d.rectangle([148*4,276*4,298*4,312*4],fill=(120,170,190));d.rectangle([153*4,280*4,293*4,308*4],fill=(26,28,30));[d.text(((166+23*i)*4,294*4),c,font=F_(112),fill=(214,224,226) if i<5 else (30,30,30),anchor='mm') if i<5 else (d.rectangle([269*4,280*4,293*4,308*4],fill=(170,196,206)),d.text((281*4,294*4),c,font=F_(112),fill=(36,38,40),anchor='mm')) for i,c in enumerate('584192')];d.line([222-0,0,222,0],fill=(0,0,0))
        for a in np.linspace(-135,135,46)[:5]: t_=math_=np.radians(a);b=abs((a+135)%30)<1e-3;d.line([(222+197*np.sin(t_))*4,(222-197*np.cos(t_))*4,(222+(172 if b else 184)*np.sin(t_))*4,(222-(172 if b else 184)*np.cos(t_))*4],fill=(34,38,40),width=16 if b else 7)
    if ad=='yag': t_=np.radians(-135);d.line([(222+199*np.sin(t_))*4,(222-199*np.cos(t_))*4,(222+172*np.sin(t_))*4,(222-172*np.cos(t_))*4],fill=(34,38,40),width=18)
    q=np.asarray(im.resize((444,444),Image.LANCZOS));cv2.imwrite(O+'k_%s.png'%ad,q);P['k_'+ad]=q.copy()
kadran('hiz',376,[('0',107,322,44)],[(92,302,126,345),(140,270,304,318)]);kadran('yakit',985,[('REGULAR',222,214,30),('E',66,212,44)],[(150,180,290,250),(52,192,82,232)])
kadran('isi',1593,[('COLD',74,212,36)],[(36,190,116,234)]);kadran('yag',2202,[('0',104,322,44)],[(88,300,122,344)])
kadran('amper',985,[('AMPS',222,374,42),('CHARGE',222,214,30),('0',222,86,44),('-',108,150,60),('+',336,150,56)],[(50,190,90,234),(150,180,290,250),(170,350,280,400),(196,60,250,112),(94,72,162,132),(288,72,350,132),(345,186,384,236)])
if __name__=='__main__':
    C=np.zeros((4400,1420,3),'uint8');y=x=0;hh=0
    for n,p in P.items():
        p=p[:,:1420]
        if x+min(p.shape[1],1420)>1420: x=0;y+=hh+6;hh=0
        C[y:y+p.shape[0],x:x+p.shape[1]]=p;cv2.putText(C,n,(x+6,y+26),0,.8,(0,255,255),2);x+=p.shape[1]+6;hh=max(hh,p.shape[0])
    cv2.imwrite('/tmp/x/parca.jpg',C[:y+hh])
