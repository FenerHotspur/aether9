# Sahibin kâğıt, etiket ve kir resimleri -> tek saydam sayfa: T_A9_KG_Sayfa.png (2048) + yer tablosu kagit.json
import cv2,numpy as np,json
A='Kaynak_Varliklar/Yuzey/Asil/';L=[]
def kes(a,ad,w,ic=2,delik=False):                                     # gri zeminden kâğıdı ayır
    f=a.astype(np.float32);bg=np.median(np.concatenate([f[:40].reshape(-1,3),f[-40:].reshape(-1,3)]),0);d=np.abs(f-bg).max(2);m=((d>26)|(f.mean(2)>bg.mean()+22)).astype(np.uint8);ham=m.copy();m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)))
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea);z=np.zeros(m.shape,np.uint8);cv2.drawContours(z,[c],-1,255,-1);z=z*ham if delik else z;z=cv2.erode(z,np.ones((2*ic+1,2*ic+1)));x,y,W,H=cv2.boundingRect(z);h=round(w*H/W);L.append((ad,np.dstack([cv2.resize(a[y:y+H,x:x+W],(w,h),interpolation=3),cv2.resize(z[y:y+H,x:x+W],(w,h),interpolation=3)])))
R=lambda n:cv2.imread(A+n+'.jpg')
kes(R('afis'),'AFIS',560);kes(R('valf_cizimi'),'VALF',520);kes(R('liste'),'LISTE2',420);kes(R('cocuk_resmi'),'ROKET',330);kes(R('aile'),'AILE',330)
e=R('etiketler');s=e.shape[0]/2048
for ad,(x,y) in dict(YUKSEK=(60,240),KRIYO=(700,200),BASINC=(1350,240),BASMA=(60,800),VINC=(710,740),TOPRAK=(1350,800),UZAK=(60,1480),YANICI=(700,1460),BOYAMA=(1350,1490)).items(): kes(e[int(y*s):int((y+580)*s),int(x*s):int((x+640)*s)],ad,280)
k=R('kir_sayfasi');c=k.shape[1]/3;r=k.shape[0]/4
for i,ad in enumerate(('YAG','PAS','KAHVE','EL','BOT','YANIK','SU','GRES','IS','YAG2','BANT2','TOZ')):
    q=cv2.resize(k[int(i//3*r):int((i//3+1)*r),int(i%3*c):int((i%3+1)*c)],(330,round(330*r/c)),interpolation=3).astype(np.float32)/255;a=np.clip((1-q.min(2))*1.05-.03,0,1);y,x=np.nonzero(a>.05);q=q[y.min():y.max()+1,x.min():x.max()+1];a=a[y.min():y.max()+1,x.min():x.max()+1];g=np.where(a[...,None]>.02,(q-(1-a[...,None]))/np.maximum(a[...,None],.02),0);L.append((ad,(np.dstack([np.clip(g,0,1),a])*255).astype(np.uint8)))
# sahibin boş kâğıtları + el yazısı (Caveat, OFL). Formüller doğru: Ay için mu = 4902.8 km3/s2, r = 1737.4 km
import cairocffi as c,math
b=R('bos_kagitlar');q=b.shape[0]/2048
for ad,(x0,y0,x1,y1),w in(('DEFTER',(180,70,1000,1060),470),('KARELI',(1060,70,1860,1060),400),('SARI',(220,1160,980,1910),250),('FORM',(1090,1090,1830,1990),380)): kes(b[int(y0*q):int(y1*q),int(x0*q):int(x1*q)],ad,w,1,ad=='DEFTER')
def yaz(ad,fn,r):
    i=next(k for k in L if k[0]==ad)[1];h,w=i.shape[:2];s_=c.ImageSurface(c.FORMAT_A8,w*2,h*2);k_=c.Context(s_);k_.scale(2,2);k_.set_source_rgba(0,0,0,1);k_.set_line_cap(c.LINE_CAP_ROUND)
    def t(m,x,y,z,a=0):
        k_.save();k_.translate(x,y);k_.rotate(math.radians(a));k_.select_font_face('Caveat',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD);k_.set_font_size(z);X=0;b_=z*.62
        for ch in m:                                      # Caveat'ta olmayan işaretler elle çizilir
            if ch in 'Δπ√':
                k_.set_line_width(z*.075);k_.new_path()
                if ch=='Δ': P=[(X+1,0),(X+b_*.42,-b_),(X+b_*.8,0),(X+1,0)];w_=b_*.95
                elif ch=='√': P=[(X,-b_*.35),(X+b_*.15,-b_*.45),(X+b_*.32,0),(X+b_*.55,-b_*1.05),(X+b_*.75,-b_*1.05)];w_=b_*.7
                else: P=[(X,-b_*.55),(X+b_*.7,-b_*.62)];[(k_.move_to(X+q_*b_,-b_*.58),k_.line_to(X+(q_-.04)*b_,0)) for q_ in(.22,.52)];w_=b_*.8
                k_.move_to(*P[0]);[k_.line_to(*q_) for q_ in P[1:]];k_.stroke()
            else: k_.move_to(X,0);k_.show_text(ch);w_=k_.text_extents(ch)[4]
            X+=w_
        k_.new_path();k_.restore()
    def l(P,z=1.6): k_.set_line_width(z);k_.move_to(*P[0]);[k_.line_to(*p_) for p_ in P[1:]];k_.stroke()
    fn(t,l,k_,w,h);m=np.ndarray((h*2,s_.get_stride()),np.uint8,buffer=s_.get_data())[:,:w*2];m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*.86;i[...,:3]=(i[...,:3]*(1-m)+np.array(r[::-1],np.float32)*m).astype(np.uint8)
def defter(t,l,k,w,h):
    t('Lunar orbit, 100 km circle',100,66,26);l([(100,72),(338,74)]);t('v² = μ ( 2/r - 1/a )',100,112,25);t('T = 2π √( a³ / μ )',290,112,25);t('μ = 4902.8 km³/s²',100,153,23);t('r = 1737.4 + 100 km',290,153,23)
    t('v = 1.634 km/s',100,196,27);t('T = 117.8 min',290,196,27);l([(98,203),(232,204)]);l([(288,203),(408,205)])
    t('Down to 15 km:',100,250,25);t('a = 1794.9 km',118,290,24);t('v at the top = 1.614 km/s',118,330,24);t('Δv = 19.5 m/s',118,372,29);k.set_line_width(2);k.save();k.translate(186,364);k.scale(1.,.27);k.arc(0,0,86,0,6.5);k.restore();k.stroke();t('that is all it takes!',290,374,21,-5)
    t('Rocket:  Δv = ve ln( m0 / m1 )',100,430,25);t('check the fuel margin. TWICE.',100,474,26,-1)
    k.new_path();k.set_line_width(1.8);k.arc(372,520,24,0,7);k.stroke();k.save();k.translate(366,520);k.scale(1.45,1);k.arc(0,0,38,0,7);k.restore();k.stroke();t('100',428,520,17);t('15',300,512,17)
def kareli(t,l,k,w,h):
    t('Tomatoes, height by day',50,52,25);l([(56,470),(56,110)],2);l([(56,470),(350,470)],2);P=[(56,462),(95,452),(134,430),(173,392),(212,340),(251,282),(290,236),(329,206)];l(P,2.4);[(k.new_path(),k.arc(x,y,3.4,0,7),k.fill()) for x,y in P];t('day 60',290,494,19);t('90 cm',64,122,19);t('light 16 h',204,410,21,-3);t('more potassium here?',150,248,20,-8);l([(262,252),(284,240)])
def sari(t,l,k,w,h): t('Whoever has the',22,58,29);t('13 mm wrench:',22,96,29);t('bring it back.',22,136,31);t('No questions.',22,174,29);t('K.',182,216,32)
def form(t,l,k,w,h):
    t('SHIFT LOG  /  WORKS-11',84,48,22);Y=[('0600','M','pumps ok'),('0800','M','printer, warm up'),('0930','K','filter 2 changed'),('1115','K','leak above ECLSS'),('1140','K','sealed, watch it'),('1400','M','harvest 3.1 kg'),('1620','M','lamp 2 dead'),('1625','M','no spare left'),('1900','K','quiet'),('2200','K','sleeping here')]
    for i,(a_,b_,c_) in enumerate(Y): y=151+i*14.95;t(a_,25,y,15);t(c_,65,y,15.5);t(b_,164,y,15)
yaz('DEFTER',defter,(34,42,86));yaz('KARELI',kareli,(40,48,70));yaz('SARI',sari,(30,40,90));yaz('FORM',form,(34,42,86));[cv2.imwrite('/tmp/kg_%s.png'%ad,i) for ad,i in L if ad in('DEFTER','KARELI','SARI','FORM')]
N=2048;S=np.zeros((N,N,4),np.uint8);T={};x=y=8;ra=0
F=[(6,6,N-12,N-12)]                                        # boş dikdörtgenler (en kısa kenar uyumu)
for ad,i in sorted(L,key=lambda t:-max(t[1].shape[:2])):
    h,w=i.shape[:2];W_,H_=w+10,h+10;x,y=min(((min(c_-W_,d_-H_),b_,a_) for a_,b_,c_,d_ in F if c_>=W_ and d_>=H_))[:0:-1];S[y:y+h,x:x+w]=i;T[ad]=[x,y,w,h];Y_=[]
    for a_,b_,c_,d_ in F:
        if x>=a_+c_ or x+W_<=a_ or y>=b_+d_ or y+H_<=b_: Y_.append((a_,b_,c_,d_));continue
        if x>a_: Y_.append((a_,b_,x-a_,d_))
        if x+W_<a_+c_: Y_.append((x+W_,b_,a_+c_-x-W_,d_))
        if y>b_: Y_.append((a_,b_,c_,y-b_))
        if y+H_<b_+d_: Y_.append((a_,y+H_,c_,b_+d_-y-H_))
    F=[f for f in set(Y_) if not any(g!=f and g[0]<=f[0] and g[1]<=f[1] and g[0]+g[2]>=f[0]+f[2] and g[1]+g[3]>=f[1]+f[3] for g in Y_)]
m=(S[...,3]>8).astype(np.uint8);_,lb=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);tab=np.zeros((lb.max()+1,2),int);tab[lb[ys,xs]]=np.c_[ys,xs];S[...,:3]=S[...,:3][tab[lb][...,0],tab[lb][...,1]]
cv2.imwrite('Kaynak_Varliklar/Atolye/Doku/T_A9_KG_Sayfa.png',S);json.dump(T,open('Kaynak_Varliklar/Atolye/kagit.json','w'));a=S[...,3:]/255.;cv2.imwrite('/tmp/kgs.jpg',cv2.resize((S[...,:3]*a+np.array([150,90,150])*(1-a)).astype(np.uint8),(1200,1200),interpolation=3));print(len(T))
