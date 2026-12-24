# Sahibin ARES kokpit resimlerinden (24.12.2026) ortak pano dokusu: boya, yıpranma, okunur yazı. Resimlerdeki bozuk yazılar kullanılmadı.
# -> Kaynak_Varliklar/Itv/Ic/Dokular/T_IV_Ares.png (RGBA 2048x1024). Alfa: 1 boya, 0 çıplak metal.
import cairocffi as c,numpy as np,cv2
W,H=2048,1024;s=c.ImageSurface(c.FORMAT_ARGB32,W,H);k=c.Context(s);PPM=1100.                    # piksel / metre
def rgb(h): h=h.lstrip('#');return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def dik(x,y,w,h,r): k.set_source_rgb(*rgb(r));k.rectangle(x,y,w,h);k.fill()
def yazi(t,x,y,b,r='#D9D6CB',o=.5,ar=.6):
    k.select_font_face('Barlow Condensed SemiBold',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_NORMAL);k.set_font_size(b);k.set_source_rgb(*rgb(r));w=sum(k.text_extents(q)[4]+ar for q in t)-ar;x-=w*o
    for q in t: k.move_to(x,y+b*.35);k.show_text(q);x+=k.text_extents(q)[4]+ar
def cz(p,w=1.6,r='#D9D6CB'): k.set_source_rgb(*rgb(r));k.set_line_width(w);k.move_to(*p[0]);[k.line_to(*q) for q in p[1:]];k.stroke()
BOYA='#4B5259';dik(0,0,W,H,BOYA);R={};KEN=[]
def pano(ad,x,y,w,h): R[ad]=(x,y,w,h);KEN.append((x,y,w,h));return x,y,w,h                      # w,h piksel; metre = /PPM
def grup(t,x0,x1,y): cz([(x0,y+7),(x0,y),(x1,y),(x1,y+7)]);w=len(t)*8+14;dik((x0+x1)/2-w/2,y-8,w,16,BOYA);yazi(t,(x0+x1)/2,y,17)
def sira(ad,x,y,L,bas):                                                                          # beş şalter, 5.2 cm ara
    x,y,w,h=pano(ad,x,y,352,176);grup(bas,x+22,x+w-22,y+24)
    for i,t in enumerate(L): u=x+w/2+(i-2)*57.;yazi(t,u,y+50,14);yazi('ON',u,y+68,10);yazi('OFF',u,y+150,10)
sira('SW1',0,0,['ION A','ION B','XENON','GIMBAL','HEATER'],'MAIN ENGINES');sira('SW2',360,0,['AIR','WATER','FANS','HEAT','LIGHT'],'CABIN');sira('SW3',720,0,['RADIO','BEACON','RADAR','GYRO A','GYRO B'],'NAVIGATION')
import math
x,y,w,h=pano('KN',0,184,352,176)                                                                # üç döner seçici
for i,(t,L) in enumerate((('MODE',['OFF','MAN','AUTO','SEQ']),('THRUST',['0','25','50','75','100']),('ANTENNA',['LOW','HIGH','ALL']))):
    u,v=x+62+i*114,y+100;yazi(t,u,y+22,17)
    for j,q in enumerate(L): a=math.radians(-60+120*j/(len(L)-1)-90);cz([(u+math.cos(a)*33,v+math.sin(a)*33),(u+math.cos(a)*40,v+math.sin(a)*40)]);yazi(q,u+math.cos(a)*51,v+math.sin(a)*49,12)
x,y,w,h=pano('KR',360,184,176,176);yazi('SEPARATE',x+48,y+24,16);yazi('FIRE GAS',x+128,y+24,16);yazi('LIFT, THEN PUSH',x+88,y+160,12)
x,y,w,h=pano('LP',544,184,528,176);yazi('SHIP STATUS',x+w/2,y+15,17)                          # lamba bloğu 6x2, içleri canlı
R['CRT']=(1080,184,8,8)
def levha(ad,x,y,w,h,L,r,t,b): dik(x,y,w,h,r);R[ad]=(x,y,w,h);[yazi(q,x+w/2,y+h*(i+.5)/len(L),b,t) for i,q in enumerate(L)]
levha('N1',0,376,170,34,['TELEMETRY'],'#8E9091','#1B1C1E',22);levha('N2',180,376,170,34,['NAVIGATION'],'#8E9091','#1B1C1E',22);levha('N3',360,376,330,76,['ITV-01   FLIGHT DECK','SWITCHES SET FOR CRUISE'],'#8E9091','#1B1C1E',22)
levha('PR',700,376,420,130,['BUILT IN LUNAR ORBIT','FOR ALL WHO LOOK UP'],'#A98444','#1E1912',34)
pano('BOS',1130,376,300,300)                                                                    # düz boya: çerçeveler
if __name__=='__main__':
    b=np.ndarray((H,W,4),np.uint8,buffer=s.get_data()).copy();q=np.random.default_rng(31);bl=lambda g:cv2.GaussianBlur(q.normal(0,1,(H,W)).astype(np.float32),(0,0),g);nz=lambda a:(a-a.mean())/a.std()
    gr=nz(bl(1.6))*.6+nz(bl(4.))*.5+nz(bl(14.))*.45;kn=np.ones((H,W),np.uint8)
    for x,y,w,h in KEN: cv2.rectangle(kn,(x+1,y+1),(x+w-2,y+h-2),0,2)
    uz=cv2.distanceTransform(kn,cv2.DIST_L2,5);boya=np.abs(b[:,:,:3].astype(int)-np.array([0x59,0x52,0x4B])).max(2)<8;m=boya&(gr>2.5-1.75*np.exp(-uz/5.));al=np.full((H,W),255,np.uint8)
    b[:,:,:3]=np.clip(b[:,:,:3].astype(np.float32)*(1+.05*nz(bl(30.))[:,:,None]+.02*nz(bl(.8))[:,:,None]),0,255);b[m,:3]=(176,176,170);al[m]=0
    for _ in range(90): x,y=q.integers(0,W),q.integers(0,H);a=q.uniform(0,6.28);l=q.uniform(8,60);cv2.line(b,(int(x),int(y)),(int(x+math.cos(a)*l),int(y+math.sin(a)*l)),(118,112,104,255),1,cv2.LINE_AA)
    for ad in('N1','N2','N3','PR'): x,y,w,h=R[ad];al[y:y+h,x:x+w]=0
    b[:,:,3]=al;cv2.imwrite('Kaynak_Varliklar/Itv/Ic/Dokular/T_IV_Ares.png',b);cv2.imwrite('/tmp/iva.jpg',b[:520,:1440,:3])
