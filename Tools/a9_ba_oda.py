# BAY 3: yük kabul ve muayene atölyesi, içi (BA) -> Florida/Bay3/{T_BA_Esya,T_BA_Kabart}.png, parca.json, /tmp/t/ba.blend, ba_isik.json
#   python3 Tools/a9_ba_oda.py;  python3 Tools/a9_oda_pisir.py ba bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py ba pisir 24
# Ağır Kurtarma 7. sahne. Resimler: AgirKurtarma/sahip/02 ve 03, montaj_sahip/03, 06 (çelik iskelet, sarı köprü vinç, iskele kulesi, takım panosu, sigorta duvarı, sarı-siyah kenar). Kurum yazısı ve amblemi alınmaz.
# Eksen: metre, +Z yukarı, büyük kapı ön yüzde (-Y, teslim betonuna bakar). İç ölçü 24 x 26 m, saçakta 12 m; köprü vinç rayı 9,2 m. Yer ve ölçü KURGUDUR.
z_=open('/home/claude/aether9/Tools/a9_bz_oda.py',encoding='utf-8').read();h_=open('/home/claude/aether9/Tools/a9_hg_oda.py',encoding='utf-8').read();i=z_.index('# ================ yazıhane');T_='/home/claude/aether9/Kaynak_Varliklar/Florida/Tamirhane/sahip/'
z1=z_[:i].replace("'Florida/Benzinci/').replace(","'Florida/Bay3/').replace(",1).replace('T_BZ_','T_BA_').replace("cv2.imread(KS+'05_beton_yagli.jpg')","cv2.imread('%s06_beton_yagli.jpg')"%T_)
z1=z1.replace("'STAND CLEAR OF LIFT'","'LOOK UP BEFORE YOU LIFT'").replace("'CASH IS BEST. GOATS CONSIDERED'","'CAPACITY 15 TONS. NOT 16.'").replace("'REST ROOM. ASK FOR KEY'","'RECEIVING INSPECTION'").replace("'Where is it, Ray?'","'It was here Tuesday'").replace("(11,8,'YOU ARE HERE')","(745,-845,'YOU ARE HERE')").replace("'CREDIT'","'RECEIVED'")
z1=z1.replace("""(('J. Reed, 10 gal.','3.39'),('Pad crew bus','on the Pad'),('Lady with goat','goat paid'),('Preacher, tires','has faith'),('Ray (me)','no'))""","""(('Pump, 1','dent. ours'),('Pump, 1 again','no dent'),('Crate, empty','why'),('Engine, 1',''),('Cone, 1',''))""")
exec(h_[h_.index('z1=z1.replace("cv2.imwrite(K+'):h_.index('exec(z1)\n')].replace('T_HG_','T_BA_'))
z1=z1.replace("duz((196,196,186),510,510)","duz((150,156,152),510,510)").replace("cv2.imwrite(K+'T_BA_Esya.png'","YER_();cv2.imwrite(K+'T_BA_Esya.png'").replace("cv2.imwrite(K+'T_BA_Kabart.png',KB[:,:,::-1]","cv2.imwrite(K+'T_BA_Kabart.png',KB[:,:,::-1]")
MS_='/home/claude/aether9/Kaynak_Varliklar/Florida/AgirKurtarma/montaj_sahip/'
exec(open('/home/claude/aether9/Tools/a9_ba_evi.py',encoding='utf-8').read())
def dokuma(k,w,h,n=9,al=1.):      # küçük örnekten dikişsiz, tekrarı seçilmeyen yüzey: rastgele yamalar yumuşak kenarla, halka üstünde
    kh,kw=k.shape[:2];o=cv2.GaussianBlur(k,(0,0),40);k=k*(o.mean((0,1))/np.maximum(o,8));S=np.zeros((h,w,3),'f');W_=np.zeros((h,w,1),'f')+1e-4;yy,xx=np.mgrid[0:kh,0:kw].astype('f');m=(np.clip(np.minimum(np.minimum(yy,kh-1-yy),np.minimum(xx,kw-1-xx))/(min(kh,kw)*.30),0,1)**2)[...,None]
    for j in range(int(h/(kh*.45))+1):
        for i in range(int(w/(kw*.45))+1):
            z=k[::rg.choice((-1,1)),::rg.choice((-1,1))];z=np.rot90(z,2) if rg.random()<.5 else z;Y_=(int(j*kh*.45+rg.integers(-20,20))+np.arange(kh))%h;X_=(int(i*kw*.45+rg.integers(-20,20))+np.arange(kw))%w;S[np.ix_(Y_,X_)]+=z*m;W_[np.ix_(Y_,X_)]+=m
    return S/W_
def gp(h,w,s):      # dikişsiz gürültü
    g=np.fft.rfft2(rg.normal(0,1,(h,w)));fy=np.fft.fftfreq(h)[:,None];fx=np.fft.rfftfreq(w)[None];g*=np.exp(-2*(math.pi*s)**2*(fx**2+fy**2));o=np.fft.irfft2(g,s=(h,w)).astype('f');return o/o.std()
KH=np.ones((4096,4096),'f')
def YUZEY_():      # sahibin malzeme tablosu (montaj_sahip/11): 05 beton, 03 pul pul emaye, 06 lastik; 03'ün yeşil panosu ve limon arabası. Oyunda oda bembeyaz ve düzdü (ba1, 28 Aralık)
    m11=cv2.imread(MS_+'11_malzeme_tablosu.jpg').astype('f');w=1020;yy,xx=np.mgrid[0:w,0:w].astype('f')
    be=cv2.resize(m11[136:330,1086:1212],None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC);t=dokuma(be,w,w);t*=np.float32((104,110,112))/t.mean((0,1));n1,n2,n3=gp(w,w,120),gp(w,w,30),gp(w,w,7);t*=(1+.055*n1+.035*n2+.02*n3)[...,None]
    fz=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,w-1-yy));dz=np.exp(-(fz/2.2)**2);t*=(1-.62*dz-.10*np.exp(-(fz/14)**2))[...,None];cila=np.clip(92+34*n1+16*n2+12*n3+70*dz,74,205);koy('beton',1026,2,t,cila,cv2.GaussianBlur(ayr(t,.8,7),(0,0),1.6)*1.6-3.*dz,3.)      # vernikli beton: dokunulan yer parlak, döküntülü yer mat; lambayı ve kapıyı yansıtır
    bh,bw=w//10,w//5;yb=yy+bh//2;kay=((yb//bh)%2)*(bw//2)+bw//4;dx=np.minimum((xx+kay)%bw,bw-1-(xx+kay)%bw);dy=np.minimum(yb%bh,bh-1-yb%bh);dr=np.minimum(dx,dy).astype('f');h9=-3.*(1-sm(1,5,dr));bn=rg.normal(0,1,(10,6));tn=bn[(yb//bh).astype(int)%10,((xx+kay)//bw).astype(int)%5]      # derzler karenin kıyısına gelmez: orada derinlik kesiliyor
    ak=np.zeros((w,w),'f')
    for _ in range(26): x9=int(rg.integers(0,w));y9=int(rg.integers(0,w));l9=int(rg.integers(60,420));b9=float(rg.uniform(.4,1.));k=np.arange(l9);ak[(y9+k)%w,(x9+(2*np.sin(k/40.)).astype(int))%w]+=b9*(1-k/l9)
    ak=cv2.GaussianBlur(ak,(0,0),2.2)*7;kir=(1+.03*tn+.035*gp(w,w,90)+.018*gp(w,w,2.)-.20*(1-sm(0,4,dr))-.16*np.clip(ak,0,1))[...,None];koy('blok',2050,2,duz((150,150,136),w,w)*kir,158,h9+.25*gp(w,w,1.6),2.)
    # gerçek derinlik (Kabart'ın alfası, 1 = yüz, 0 = 12 mm içeride): malzeme bunu bakışa göre kaydırır (sahip, 29 Aralık 03:49). Karenin kıyısı yüz kalır: komşu kareye taşmaz
    KH[:]=1.;kh9=np.clip(9.5*(1-sm(1.5,6.5,dr))+.9*np.clip(gp(w,w,2.2)-1.2,0,2),0,12)/12.;ke9=np.clip(np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,w-1-yy))/14.,0,1);KH[2:2+w,2050:2050+w]=1-kh9*np.clip(ke9*2-1,0,1)
    x0,y0,ww,hh=Y['blokt'];kt9=cv2.resize(KH[2:2+w,2050:2050+w],(ww,hh),interpolation=cv2.INTER_AREA);KH[y0:y0+hh,x0:x0+ww]=kt9
    x0,y0,ww,hh=Y['blokt'];zt=dokuma(cv2.resize(m11[150:330,572:772],None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC),ww,hh);zt*=np.float32((74,92,84))/zt.mean((0,1));kb9=cv2.resize(kir[...,0],(ww,hh),interpolation=cv2.INTER_AREA)[...,None];koy('blokt',x0,y0,zt*kb9,128);KB[y0:y0+hh,x0:x0+ww]=cv2.resize(KB[2:2+w,2050:2050+w],(ww,hh),interpolation=cv2.INTER_AREA)
    x0,y0,ww,hh=Y['sac'];yy,xx=np.mgrid[0:hh,0:ww].astype('f');o9=np.abs(((xx/ww*8)%1)-.5)*2;pr=sm(.25,.55,o9);oy=(1-pr);c=duz((138,146,138),hh,ww)*(1-.30*oy+.05*gp(hh,ww,50)+.03*gp(hh,ww,5))[...,None];vd=np.minimum((yy-60)%255,254-(yy-60)%255);c*=(1-.45*np.exp(-(vd/3.)**2)*(pr>.8))[...,None];ps=np.clip(gp(hh,ww,9)+.6*gp(hh,ww,2)-1.9,0,1)[...,None];c=c*(1-ps)+duz((92,66,48),hh,ww)*ps;koy('sac',x0,y0,c,138+60*ps[...,0],pr*30.,1.6)
    # yeni kareler: benzincinin yağ kutularının yerine
    for k,ad in enumerate(('zeytin','limon','leke0','leke1','leke2','lastikiz')): Y[ad]=Y.pop('yag%d'%k)
    def yz9(ad,t,p,h=None): x9,y9,w9,h9=Y[ad];koy(ad,x9,y9,t,p,h,1.) if h is not None else koy(ad,x9,y9,t,p)
    x9,y9,w9,h9=Y['zeytin'];z=dokuma(cv2.resize(m11[150:330,572:772],None,fx=1.2,fy=1.2),w9,h9);z*=np.float32((78,104,78))/z.mean((0,1));pl=np.clip(gp(h9,w9,5)+.5*gp(h9,w9,1.5)-2.0,0,1)[...,None];yz9('zeytin',z*(1-pl)+duz((112,76,58),h9,w9)*pl,120)
    pl=np.clip(gp(h9,w9,6)+.6*gp(h9,w9,1.6)-1.9,0,1)[...,None];yz9('limon',duz((158,156,62),h9,w9)*(1+.05*gp(h9,w9,30)-.05*np.clip(gp(h9,w9,4),0,2))[...,None]*(1-pl)+duz((86,78,60),h9,w9)*pl,118+60*pl[...,0])
    zb=A[2:1022,1026:2046,:3].astype('f')
    for k,(tk,r9) in enumerate(((.34,1.),(.5,.8),(.62,.55))):      # üç ayrı leke: yağ, su izi, yama. Kenarı betona karışır
        yy,xx=np.mgrid[0:h9,0:w9].astype('f');u=np.hypot((xx-w9/2)/(w9*.42),(yy-h9/2)/(h9*.42))+.16*gp(h9,w9,22)+.06*gp(h9,w9,6);m9=np.clip((1-u)*3,0,1);z=zb[300+k*60:300+k*60+h9,200:200+w9];h_z=(1-np.clip(np.maximum(np.abs(xx-w9/2)/(w9*.5),np.abs(yy-h9/2)/(h9*.5)),0,1))
        m9*=np.clip(h_z*8,0,1);kr=np.clip(1-np.abs(u-1)*7,0,1)*.25;yz9('leke%d'%k,z*(1-(1-tk)*m9-.5*kr*np.clip(h_z*8,0,1))[...,None],np.clip(120-46*m9*r9,74,220))
    # gösterge yüzü: 300 derece ölçek, kırmızı bölge, ibre; duvar saati ayrı karedir
    def gst(d):
        d.ellipse([2,2,253,253],fill=(236,232,216));d.arc([26,26,229,229],30,60,fill=(170,40,34),width=12)
        for k in range(51): a=math.radians(-150+6*k);r9=104 if k%5 else 96;l9=92 if k%5 else 74;d.line([128+r9*math.sin(a)*1.06,128-r9*math.cos(a)*1.06,128+l9*math.sin(a),128-l9*math.cos(a)],fill=(30,30,32),width=2 if k%5 else 4)
        for k in range(6): a=math.radians(-150+60*k);d.text((128+58*math.sin(a),128-58*math.cos(a)),str(k*100),font=fo(24),fill=(30,30,32),anchor='mm')
        d.text((128,88),'LB / SQ IN',font=fo(15),fill=(60,60,64),anchor='mm');a=math.radians(-104);d.polygon([(128+90*math.sin(a),128-90*math.cos(a)),(128+7*math.cos(a),128+7*math.sin(a)),(128-24*math.sin(a),128+24*math.cos(a)),(128-7*math.cos(a),128-7*math.sin(a))],fill=(24,24,26));d.ellipse([118,118,138,138],fill=(24,24,26))
    x9,y9,w9,h9=Y['kadran'];koy('kadran',x9,y9,ciz(w9,h9,(30,30,30),gst),84)
    def st9(d):
        d.ellipse([0,0,255,255],fill=(238,234,220));[d.line([128+(112 if 1 else 0)*math.sin(i*math.pi/30),128-112*math.cos(i*math.pi/30),128+(100 if i%5 else 92)*math.sin(i*math.pi/30),128-(100 if i%5 else 92)*math.cos(i*math.pi/30)],fill=(28,28,30),width=2 if i%5 else 6) for i in range(60)];[d.text((128+74*math.sin(k*math.pi/6),128-74*math.cos(k*math.pi/6)),str(k),font=fo(34),fill=(28,28,30),anchor='mm') for k in range(1,13)]
        for a,l9,w9_ in((math.radians(30*4+15),52,9),(math.radians(6*28),82,6)): d.line([128-14*math.sin(a),128+14*math.cos(a),128+l9*math.sin(a),128-l9*math.cos(a)],fill=(24,24,26),width=w9_)
    x9,y9,_,_=Y['lastikiz'];koy('saat9',x9,y9,ciz(256,256,(30,30,30),st9),84)
    x9,y9,w9,h9=Y['mese'];A[y9:y9+h9,x9:x9+w9,:3]=np.clip((A[y9:y9+h9,x9:x9+w9,:3].astype('f')*.62+A[y9:y9+h9,x9:x9+w9,:3].astype('f').mean(2,keepdims=True)*.38)*.80,0,255)      # yıllanmış meşe: turuncusu gitmiş
def YER_():
    YUZEY_()      # aşınmış sarı boya, garajın betonu üstünde: yazı (mermer karesi), tarama (tavan karesi), sandık tahtası (dama karesi)
    b0,b1,bw,bh=Y['beton'];bt=A[b1:b1+bh,b0:b0+bw,:3].astype('f');kb=KB[b1:b1+bh,b0:b0+bw]
    def bas(ad,x,y,w,h,ciz_,ol):
        im=Image.new('L',(w,h),0);ciz_(ImageDraw.Draw(im));m=np.asarray(im).astype('f')/255*np.clip(.86-.9*np.clip(gr(h,w,9)+.6*gr(h,w,40)-.7,0,1),0,1);z=cv2.resize(bt[:int(h*ol)%bh or bh,:int(w*ol)%bw or bw],(w,h),interpolation=cv2.INTER_AREA);sr=np.float32((44,140,176));t=z*(1-m[...,None])+sr*(.55+.45*z.mean(2,keepdims=True)/max(z.mean(),1))*m[...,None];koy(ad,x,y,np.clip(t,0,255),205);KB[y:y+h,x:x+w]=cv2.resize(kb[:int(h*ol)%bh or bh,:int(w*ol)%bw or bw],(w,h),interpolation=cv2.INTER_AREA)
    bas('bay3',1030,1290,1000,260,lambda d:d.text((500,130),'BAY 3   KEEP CLEAR',font=fo(118),fill=255,anchor='mm'),.6)
    bas('tarama',2,1026,510,510,lambda d:[d.polygon([(a,510),(a+48,510),(a+558,0),(a+510,0)],fill=255) for a in range(-510,510,127)],.6)
    w=1020;h=1020;yy,xx=np.mgrid[0:h,0:w].astype('f');k9=(yy/170).astype(int);t=np.float32((112,152,184))*(1+.10*np.sin(k9*7.3)+.10*gr(h,w,60)+.10*np.repeat(gr(h,24,3),w//24+1,1)[:h,:w])[...,None];t*=(1-.75*(np.abs(yy%170-1)<3))[...,None];im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);d.text((510,255),'PUMP, LEFT-HANDED',font=fo(92),fill=255,anchor='mm');d.text((510,425),'THIS SIDE UP',font=fo(110),fill=255,anchor='mm');d.text((510,595),'(THE OTHER SIDE ALSO)',font=fo(70),fill=255,anchor='mm');d.polygon([(120,520),(190,410),(260,520)],fill=255);d.rectangle((170,520,210,610),fill=255)
    m=np.asarray(im).astype('f')/255*np.clip(1-.6*np.clip(gr(h,w,5)-.4,0,1),0,1);koy('sandik',2,2,np.clip(t*(1-.82*m[...,None]),0,255),190)
    def kay(d):      # yuvarlak kayıt kâğıdı: ibre en sert değişte durur, 0-3 m/sn, 300 derece
        d.ellipse([6,6,494,494],fill=(240,234,212),outline=(60,60,60),width=5);[d.ellipse([250-r,250-r,250+r,250+r],outline=(176,120,96),width=2) for r in(90,140,190)]
        for k in range(31): a=math.radians(-150+10*k);r=175 if k%10 else 150;d.line([250+215*math.sin(a),250-215*math.cos(a),250+r*math.sin(a),250-r*math.cos(a)],fill=(50,50,50),width=3 if k%10 else 6)
        for k in range(4): a=math.radians(-150+100*k);d.text((250+122*math.sin(a),250-122*math.cos(a)),str(k),font=fo(54),fill=(40,40,44),anchor='mm')
        d.text((250,360),'WORST KNOCK',font=fo(30),fill=(150,42,34),anchor='mm');d.text((250,392),'M/SEC',font=fo(24),fill=(40,40,44),anchor='mm')
    def olc_(d):      # direnç ölçer: sağda 0, solda sonsuz (gerçek ibreli aletin ters ölçeği), R/(R+10) ile yatar
        d.rectangle([0,0,499,499],fill=(236,230,208));d.arc([40,90,460,510],200,340,fill=(40,40,44),width=5)
        for R,t in((0,'0'),(2,'2'),(5,'5'),(10,'10'),(20,'20'),(50,'50'),(200,'200'),(1e9,'OPEN')): f=1-R/(R+10.);a=math.radians(-60+120*f);d.line([250+210*math.sin(a),300-210*math.cos(a),250+180*math.sin(a),300-180*math.cos(a)],fill=(40,40,44),width=5);d.text((250+150*math.sin(a),300-150*math.cos(a)),t,font=fo(26),fill=(150,42,34) if R>1e6 else (40,40,44),anchor='mm')
        d.text((250,400),'OHMS',font=fo(48),fill=(40,40,44),anchor='mm');d.text((250,450),'ZERO IT FIRST',font=fo(24),fill=(150,42,34),anchor='mm')
    # duvardaki iki teknik çizim (mavi kopya): çizgi 3 mm'lik boruydu, oyunda boş mavi levha gibi duruyordu (ba3, 29 Aralık). Karede 90 derece yatık durur
    def mavi9(k9):
        S9=4;im=Image.new('RGB',(262*S9,520*S9),(34,66,116));d=ImageDraw.Draw(im);B=(222,232,240);I=(150,176,206);L=lambda P,w=5,c=B:d.line([(x*S9,y*S9) for x,y in P],fill=c,width=w,joint='curve');Y9=lambda x,y,t,n,c=B,an='mm':d.text((x*S9,y*S9),t,font=fo(int(n*S9)),fill=c,anchor=an)
        [L([(x,8),(x,512)],1,(52,86,138)) for x in range(8,262,16)];[L([(8,y),(254,y)],1,(52,86,138)) for y in range(8,520,16)];L([(8,8),(254,8),(254,512),(8,512),(8,8)],8)
        def ok9(x,y0,y1,t): L([(x,y0),(x,y1)],3,I);[L([(x-4,y),(x+4,y)],3,I) for y in(y0,y1)];d.rectangle([(x-14)*S9,((y0+y1)/2-7)*S9,(x+14)*S9,((y0+y1)/2+7)*S9],fill=(34,66,116));Y9(x,(y0+y1)/2,t,10,I)
        if k9==0:      # motor, askı kirişinde: yandan görünüş
            P=[(0,96),(24,96),(24,120),(15,128),(15,150),(30,172),(44,212),(55,262),(62,318)];[L([(118+s*x,y) for x,y in P],7) for s in(-1,1)];L([(56,318),(180,318)],7);[L([(118-w9,y),(118+w9,y)],3,I) for w9,y in((30,172),(44,212),(55,262),(15,140))]
            L([(118,40),(118,350)],2,I);L([(60,62),(176,62),(176,74),(60,74),(60,62)],6);[L([(118+s*50,74),(118+s*22,98)],5) for s in(-1,1)];d.ellipse([(118-9)*S9,44*S9,(118+9)*S9,62*S9],outline=B,width=6)
            [L([(118+s*15,136),(118+s*36,146),(118+s*36,196)],4) for s in(-1,1)];ok9(218,96,318,'9 FT');L([(56,336),(180,336)],3,I);Y9(118,345,'5 FT',10,I);t9=('ENGINE, SLUNG','LIFT AT THE BEAM ONLY','NEVER BY THE BELL')
        else:      # yük beşiği ve dört zincir: üstten ve yandan
            L([(40,60),(200,60),(200,170),(40,170),(40,60)],7);[L([(x,60),(x,170)],3,I) for x in(80,120,160)];d.ellipse([78*S9,73*S9,162*S9,157*S9],outline=B,width=7)
            for x,y,x1,y1 in((40,60,91,85),(200,60,149,85),(40,170,91,145),(200,170,149,145)): L([(x,y),(x1,y1)],5);d.ellipse([(x-5)*S9,(y-5)*S9,(x+5)*S9,(y+5)*S9],outline=B,width=5)
            L([(40,300),(200,300),(200,314),(40,314),(40,300)],7);[L([(118+s*40,300),(118+s*34,214),(118,206)],7) for s in(-1,1)];[L([(118+s*82,300),(118+s*36,240)],5) for s in(-1,1)];d.arc([(118-92)*S9,(300-26)*S9,(118-44)*S9,(300+26)*S9],270,318,fill=I,width=3);Y9(58,284,'45',9,I);ok9(222,206,300,'6 FT')
            t9=('CRADLE, FOUR CHAINS','CHECK AFTER THE FIRST MILE','AND AFTER EVERY HARD STOP')
        L([(8,400),(254,400)],5);L([(8,436),(254,436)],3);L([(150,436),(150,512)],3);Y9(131,418,t9[0],19);Y9(16,450,t9[1],9.5,I,'lm');Y9(16,466,t9[2],9.5,I,'lm');Y9(16,494,'SCALE 1:20',9,I,'lm');Y9(158,450,'BAY 3',15,B,'lm');Y9(158,472,'SHEET %d OF 2'%(k9+1),10,I,'lm');Y9(158,494,'DRAWN  E. A.',10,I,'lm')
        g=np.asarray(im.resize((262,520),Image.LANCZOS)).astype('f')[:,:,::-1];g=np.clip(g*(1+.05*gr(520,262,24))[...,None],0,255);return np.rot90(g).copy()
    koy('mavi_a',1765,2885,mavi9(0),190);koy('mavi_b',2300,2885,mavi9(1),190)
    koy('dkay',3074,606,ciz(500,500,(150,150,146),kay)*(1+.02*gr(500,500,30))[...,None],170);koy('dolc',3584,606,ciz(500,500,(236,230,208),olc_)*(1+.02*gr(500,500,30))[...,None],120)
    def fis_(b,r,z9): return lambda d:(d.rectangle([10,10,330,470],outline=r,width=5),d.text((170,60),b,font=fo(50),fill=r,anchor='mm'),[d.line([34,130+44*k,306,130+44*k],fill=(120,120,124),width=2) for k in range(6)],d.text((170,400),z9,font=fo(26),fill=(50,50,54),anchor='mm'),d.text((170,438),'SIGN HERE',font=fo(24),fill=(50,50,54),anchor='mm'))
    koy('fbeyaz',3074,1120,ciz(340,480,(240,238,228),fis_('ACCEPTED',(38,92,92),'IT CAN GO UP')),210);koy('fpembe',3424,1120,ciz(340,480,(232,172,168),fis_('HOLD',(150,42,34),'LOOK AGAIN')),210)
    for k in range(10): koy('r%d'%k,1030+100*k,1026,ciz(100,150,(238,232,210),lambda d,k=k:d.text((50,78),str(k),font=fo(120,FC),fill=(70,70,80),anchor='mm')),210)
    koy('rn',1030,1180,ciz(60,90,(238,232,210),lambda d:d.ellipse([24,64,36,76],fill=(70,70,80))),210)
_YER0=YER_
def YER_(): _YER0();EVI_DOKU()
exec(z1)
BX0,BX1,BY0,BY1,BZ=-12.,12.,-13.,13.,12.;KW=8.4;KHB=8.2;KP=(-10.6,-9.6);RZ=9.2;YC=[-13.+5.2*i for i in range(6)];CL=(9.9,11.5)
dos('beton',BX0,BX1,BY0,BY1,0.,False,3.)
# duvarlar: altta 2,4 m boyalı blok (1,2 m turkuaz), üstte dik oluklu sac; iki yanda ince uzun tepe pencereleri
def dvr(o,u,L,D_=()):
    for a,b,t,bb in((0.,1.2,'blokt',2.),(1.2,2.4,'blok',2.)): duv(o,u,L,a,b,t,bb,D_)
    duv(o,u,L,2.4,BZ,'sac',1.6,D_)
YP=[(y+.5,y+4.7) for y in YC[:-1]]
AB=(3.80,6.15);YS_=[(s,a,b,*CL) for s in(-1,1) for a,b in YP]+[(1,*YP[k],*AB) for k in(0,2,4)]+[(-1,*YP[k],*AB) for k in(2,4)]      # camlar: (yan, y0, y1, z0, z1). Alt şerit çaprazsız gözlerde; gün ışığı yere huzme düşürür (montaj_sahip/03)
dvr((BX0,BY1),(1,0),BX1-BX0);dvr((BX1,BY1),(0,-1),BY1-BY0,[(BY1-b,BY1-a,c,d) for s,a,b,c,d in YS_ if s>0]);dvr((BX1,BY0),(-1,0),BX1-BX0,[(BX1-KW/2,BX1+KW/2,0.,KHB),(BX1-KP[1],BX1-KP[0],0.,2.12)]);dvr((BX0,BY0),(0,1),BY1-BY0,[(a-BY0,b-BY0,c,d) for s,a,b,c,d in YS_ if s<0])
for s,a,b,c_,d_9 in YS_: x=s*12.05;[ku((x,u,(c_+d_9)/2),(.07,.05,d_9-c_+.05),'kursun',olc=1.) for u in np.linspace(a,b,6)];[ku((x,(a+b)/2,z),(.07,b-a+.05,.05),'kursun',olc=1.) for z in np.linspace(c_,d_9,3 if d_9-c_<2 else 4)];P=[(x,a,c_),(x,b,c_),(x,b,d_9),(x,a,d_9)];cam(P if s>0 else P[::-1]);ku((s*11.93,(a+b)/2,c_-.03),(.16,b-a+.10,.05),'kursun',olc=1.)
# çelik: I kesitli kolon, vinç kirişi ve rayı, çapraz bağ, makas, aşık
def ib(p,q_,h=.34,b=.26,t=.022,ad='kursun',up=(0,0,1)):      # p'den q'ya I profil
    p,q_=np.array(p,float),np.array(q_,float);d=q_-p;L=np.linalg.norm(d);d/=L;up=np.array(up,float)
    if abs(d@up)>.9: up=np.array((1.,0,0))
    s=np.cross(d,up);s/=np.linalg.norm(s);v=np.cross(s,d);n=len(V);ku((0,0,0),(L,t,h),ad,olc=1.6);[ku((0,0,k*(h/2-t/2)),(L,b,t),ad,olc=1.6) for k in(-1,1)];M_=np.stack([d,s,v],1);V[n:]=[tuple(M_@np.array(w)+(p+q_)/2) for w in V[n:]]
for s in(-1,1):
    x=s*11.72
    for y in YC:
        yy_=min(max(y,-12.8),12.8);ib((x,yy_,0),(x,yy_,BZ),.42,.30,up=(1,0,0));ku((x,yy_,.02),(.62,.52,.04),'kursun',olc=1.);ku((s*11.30,yy_,RZ-.42),(.50,.30,.24),'kursun',olc=1.)
        if s*1: ku((s*11.44,yy_,.75),(.10,.34,1.5),'sari',olc=1.)      # çarpma koruması
    ib((s*11.05,BY0+.1,RZ-.24),(s*11.05,BY1-.1,RZ-.24),.52,.30,.026,'sari');ku((s*11.05,0,RZ+.05),(.07,BY1-BY0-.3,.09),'ray',olc=2.)
    for k in(1,3): a,b=YC[k],YC[k+1];[boru([(s*11.80,a+.2,z0),(s*11.80,b-.2,z1_)],.045,'kursun',8) for z0,z1_ in((2.6,8.6),(8.6,2.6))]
    for z in(3.4,6.4): ib((s*11.86,BY0+.1,z),(s*11.86,BY1-.1,z),.18,.12,.014)
TP=lambda x:13.6-abs(x)/12.*1.6      # çatı eğimi
for y in YC:
    y=min(max(y,-12.8),12.8);X=np.linspace(-11.7,11.7,13);[ib((a,y,11.95),(b,y,11.95),.20,.20,.018) for a,b in((-11.7,0),(0,11.7))];[ib((a,y,TP(a)-.12),(0,y,TP(0)-.12),.20,.20,.018) for a in(-11.7,11.7)]
    for a,b in zip(X,X[1:]): boru([(a,y,11.95),(b,y,TP(b)-.15)] if a<0 else [(a,y,TP(a)-.15),(b,y,11.95)],.040,'kursun',7);boru([(b,y,11.95),(b,y,TP(b)-.15)],.034,'kursun',7) if abs(b)<11 else None
SK=1.5
for s in(-1,1):
    for k in range(5):
        a,b=YC[k],YC[k+1]
        for x0,x1 in((SK,6.7),(6.7,12.)): P=[(s*x0,a,TP(x0)),(s*x1,a,TP(x1)),(s*x1,b,TP(x1)),(s*x0,b,TP(x0))];uv=[bol('sac',*t) for t in((0,0),(0,1),(1,1),(1,0))];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
        cam([(s*0,a,TP(0)),(s*SK,a,TP(SK)),(s*SK,b,TP(SK)),(s*0,b,TP(0))][::s])
    for x in(1.5,3.6,5.7,7.8,9.9): ib((s*x,-12.9,TP(x)-.06),(s*x,12.9,TP(x)-.06),.12,.08,.010)
for u in np.arange(-12.4,12.6,1.3): [boru([(s*0,u,TP(0)-.02),(s*SK,u,TP(SK)-.02)],.018,'kursun',5) for s in(-1,1)]
q([(-12.,-13.,12.),(12.,-13.,12.),(0,-13.,13.6)][::-1],[bol('sac',0,1),bol('sac',1,1),bol('sac',.5,0)][::-1]);q([(-12.,13.,12.),(12.,13.,12.),(0,13.,13.6)],[bol('sac',0,1),bol('sac',1,1),bol('sac',.5,0)])
for x in(-7.2,0.,7.2):
    for y in(-7.8,0.,7.8): boru([(x,y,TP(x)-.2),(x,y,11.35)],.010,'siyah',5);tor((x,y,11.35),(0,0,-1),[(0,.05),(.12,.09),(.30,.30),(.305,.295),(.14,.10,'isik'),(.26,.08,'isik'),(.29,0,'isik')],'galvaniz',24);ISIK.append((x,y,10.95,3.2))
# alçak asılı lambalar: her biri bir işin üstünde (tezgâh, gösterge panosu, çizim masası, pompa masası, beşik, raf); salonun geri kalanı loş kalır, derinlik buradan gelir
for x,y,h9 in((1.9,11.9,3.3),(4.4,11.9,3.3),(-10.4,.6,3.4),(-9.7,-4.6,3.1),(-9.4,7.5,3.2),(-5.2,10.6,5.2),(9.9,.4,3.6),(-9.6,-10.6,3.2)): boru([(x,y,h9+.5),(x,y,TP(x)-.2)],.006,'siyah',4);tor((x,y,h9+.5),(0,0,-1),[(0,.03),(.10,.05),(.24,.22),(.245,.215),(.12,.06,'isik'),(.20,.05,'isik'),(.22,0,'isik')],'turkuaz',22);ISIK.append((x,y,h9+.18,1.15))
# büyük kapı: iki sürgülü çelik kanat; dışarı kayar. Sağdaki küçük kapı dış cephenin kapısıdır
for s in(-1,1):
    def kn(s=s):
        xm=s*KW/4;ku((xm,BY0-.12,KHB/2),(KW/2-.02,.05,KHB-.04),'sac',olc=1.6);[ku((xm,BY0-.075,z),(KW/2-.02,.06,.14),'kursun',olc=1.6) for z in(.12,2.1,4.1,6.1,KHB-.12)];[ku((xm+t*(KW/4-.07),BY0-.075,KHB/2),(.14,.06,KHB-.06),'kursun',olc=1.6) for t in(-1,1)];boru([(xm-s*(KW/4-.4),BY0-.03,1.35),(xm-s*(KW/4-.4),BY0+.03,1.30),(xm-s*(KW/4-.4),BY0+.03,.95),(xm-s*(KW/4-.4),BY0-.03,.90)],.016,'sari',8)
        [ku((xm,BY0-.092,.62+.0*k),(KW/2-.3,.012,.30),'sari',olc=1.) for k in range(1)]
    par('Kanat%d'%(0 if s<0 else 1),'Kayan',(s*KW/4,BY0-.12,KHB/2),(s,0,0),KW/2-.25,kn)
ku((0,BY0-.10,KHB+.14),(KW*2,.24,.24),'kursun',olc=1.6);ku((0,BY0-.12,.012),(KW+.2,.10,.024),'ray',olc=2.);[ku((s*(KW/2+.10),BY0+.02,KHB/2),(.20,.24,KHB),'kursun',olc=1.6) for s in(-1,1)]
for x in KP: ku((x,BY0-.05,1.08),(.08,.18,2.16),'zeytin',olc=1.)
ku((sum(KP)/2,BY0-.05,2.16),(1.12,.18,.08),'dograma',olc=1.)
# yer: sarı çizgiler, BAY 3 yazısı, iki ray oluğu, ızgaralı kanal
for x,y in((0,-8.7),): res('bay3',(x,y,.0045),(1,0,0),(0,1,0),4.6,1.2)
for s in(-1,1):
    for k in range(3): res('tarama',(s*4.35,-10.7+2.1*k,.0045),(1,0,0),(0,1,0),2.05,2.05)
for x in(-3.1,3.1): ku((x,-1.5,.003),(.12,18.,.004),'sari',pah=0.)
for y in(-10.5,7.5): ku((0,y,.003),(6.3,.12,.004),'sari',pah=0.)
for x in(-5.2,5.2): [ku((x+t,0,.004),(.035,25.8,.010),'ray',olc=2.) for t in(-.10,.10)];ku((x,0,.002),(.14,25.8,.004),'siyah',olc=2.)
for k in range(43): ku((8.2,-12.7+.6*k,.006),(.52,.045,.014),'kursun',pah=0.) if k%1==0 else None
[ku((8.2+t,0,.006),(.04,25.6,.014),'kursun',pah=0.) for t in(-.28,.28)]
# lekeler tek tek: her birinin sebebi üstünde ya da yanında durur
for ad,x,y,w9,h9,a in(('leke0',-6.7,3.1,1.9,1.2,.4),('leke0',-9.9,8.0,1.1,.8,1.4),('leke1',2.2,-11.9,2.6,1.6,.1),('leke1',10.3,-9.9,1.5,1.1,.8),('leke2',6.9,6.2,1.2,.8,-.3),('leke0',10.2,2.4,1.2,.8,1.5),('leke2',-2.2,8.9,1.2,.8,.2)): c9,d9=math.cos(a),math.sin(a);res(ad,(x,y,.0032),(c9,d9,0),(-d9,c9,0),w9,h9)
# iskele kulesi (arka sağ): üç kat, sarı korkuluk, merdiven
def kul(x0,x1,y0,y1,K_):
    for x in(x0,x1):
        for y in(y0,y1): ib((x,y,0),(x,y,K_[-1]+1.1),.16,.16,.014)
    for z in K_:
        [ib((x,y0,z-.10),(x,y1,z-.10),.18,.10,.012) for x in(x0,x1)];[ib((x0,y,z-.10),(x1,y,z-.10),.18,.10,.012) for y in(y0,y1)];ku(((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.03),'delikli' if 'delikli' in Y else 'galvaniz',olc=1.)
        for h9 in(.55,1.1): [boru([(x,y0,z+h9),(x,y1,z+h9)],.022,'sari',7) for x in(x0,x1)];boru([(x0,y1,z+h9),(x1,y1,z+h9)],.022,'sari',7)
        [boru([(x,y,z),(x,y,z+1.1)],.022,'sari',7) for x in(x0,x1) for y in np.linspace(y0,y1,4)]
    for a,b in zip([0]+K_[:-1],K_): [boru([(x,y0,a+.1),(x,y1,b-.2)],.022,'kursun',6) for x in(x0,x1)]
kul(4.9,7.6,9.0,12.2,[2.6,5.2,7.8])
def mrd(x0,x1,y0,y1,z0,z1_):      # y boyunca merdiven
    n=int(round((z1_-z0)/.2));[ku(((x0+x1)/2,y0+(y1-y0)*(k+.5)/n,z0+(z1_-z0)*(k+1)/n-.02),(x1-x0,abs(y1-y0)/n*1.05,.03),'galvaniz',pah=0.,olc=1.) for k in range(n)]
    for x in(x0,x1): ib((x,y0,z0+.02),(x,y1,z1_-.02),.20,.07,.012,'kursun',(1,0,0));boru([(x,y0,z0+1.),(x,y1,z1_+1.)],.022,'sari',7);[boru([(x,y0+(y1-y0)*t,z0+(z1_-z0)*t),(x,y0+(y1-y0)*t,z0+(z1_-z0)*t+1.)],.018,'sari',6) for t in np.linspace(0.02,.98,5)]
mrd(3.9,4.8,5.6,9.4,0.,2.6)
# köprü vinç: iki sarı kiriş, araba, tambur; kumanda kutusu sarkar. Oyunda A9Bay sürer: Kopru y, Araba x
CYK=-4.
def kopru():
    for t in(-.75,.75): ib((-11.05,CYK+t,RZ+.62),(11.05,CYK+t,RZ+.62),.72,.30,.028,'sari');ku((0,CYK+t,RZ+1.01),(21.4,.06,.05),'ray',olc=2.)
    for s in(-1,1): ku((s*11.05,CYK,RZ+.30),(.34,2.3,.34),'sari',olc=1.6);[tor((s*11.05,CYK+t*.85,RZ+.16),(s,0,0),[(-.06,0),(-.0599,.15),(.06,.15),(.0601,0)],'siyah',18) for t in(-1,1)]
    res('y_kredi',(0,CYK-.905,RZ+.62),(1,0,0),(0,0,1),3.4,.62)
par('Kopru','Vinc',(0,CYK,RZ+.62),(0,1,0),0,kopru)
def araba():
    ku((0,CYK,RZ+1.12),(1.5,1.9,.12),'kursun',olc=1.6);tor((-.45,CYK,RZ+1.44),(1,0,0),[(0,.24),(.02,.27),(.05,.20),(.85,.20),(.88,.27),(.90,.24)],'celik',26);ku((.62,CYK+.45,RZ+1.38),(.40,.62,.42),'gri',pah=.02,olc=1.);tor((.62,CYK+.12,RZ+1.40),(0,-1,0),[(0,.17),(.42,.17),(.46,.12),(.47,0)],'mavi',20);[tor((sx*.55,CYK+t*.75,RZ+1.12),(0,1,0),[(-.04,0),(-.0399,.11),(.04,.11),(.0401,0)],'siyah',14) for sx in(-1,1) for t in(-1,1)]
par('Araba','Vinc',(0,CYK,RZ+1.12),(1,0,0),0,araba)
# çalışma yerleri: arka duvarda tezgâh, pano, dolap, mengene (garajınkiler); sol duvarda sigorta panoları, borular
i0=z_.index('BY=GY1-.36');exec(z_[i0:z_.index('# lastikler: sağ duvarda')].replace('GY1','BY1').replace('TX_,TY_=3.15,3.4','TX_,TY_=1.9,10.2').replace('BY=','BY_=').replace('BY-','BY_-').replace('BY,','BY_,').replace('BY+','BY_+'))
for k,(y,w9,h9) in enumerate(((-9.2,.5,.8),(-8.5,.5,.8),(-7.6,.9,1.9),(-6.5,.9,1.9),(-5.6,.4,.6),(-4.9,.6,1.0))): ku((-11.42,y,1.55),(.26,w9,h9),'gri',pah=.012,olc=1.);ku((-11.285,y,1.55),(.012,w9-.08,h9-.08),'gri',pah=.004,olc=1.);boru([(-11.45,y,1.55+h9/2),(-11.45,y,3.3)],.026,'galvaniz',8);ku((-11.27,y+w9*.32,1.55),(.03,.03,.14),'siyah')
for z in(3.3,3.42,3.54): boru([(-11.45,-9.8,z),(-11.45,11.8,z)],.030,'galvaniz',8)
res('y_wc',(BX0+.30+.0,-2.2,2.0),(0,1,0),(0,0,1),1.6,.32) if 0 else None
# kabul masası: defter, iki fiş kutusu, damga, telefon, lamba; duvarda saat ve harita yok, takvim var
MX,MY,MH=-9.6,-10.6,.78;masa9(MX,MY,MH);masaustu9(MX,MY,MH)
res('defter',(MX-.05,MY+.04,MH+.0155),(-1,0,0),(0,-1,0),.40,.264);ku((MX-.05,MY+.04,MH+.008),(.44,.30,.012),'zeytin')
for dx,ad,t_ in((.42,'FisBeyaz','ek_bey'),(.60,'FisPembe','ek_kir')): etiketler9(t_,(MX+dx,MY+.05,MH+.0015));par(ad,'Fis',(MX+dx,MY+.05,MH+.0048),(0,0,1),0,lambda dx=dx,t_=t_:etiket9(t_,(MX+dx,MY+.05,MH+.0048)))
for k in range(10): par('R%d'%k,'Rakam',(-6.+.1*k,11.6,2.9),(0,0,1),0,lambda k=k:res('r%d'%k,(-6.+.1*k,11.6,2.9),(1,0,0),(0,1,0),.024,.036))
par('Rn','Rakam',(-5.,11.6,2.9),(0,0,1),0,lambda:res('rn',(-5.,11.6,2.9),(1,0,0),(0,1,0),.0144,.0216))
par('Damga','Damga',(MX+.55,MY-.24,MH+.05),(0,0,1),0,lambda:(ku((MX+.55,MY-.24,MH+.0125),(.076,.030,.019),'dm_blk',pah=.002,yuz={'+y':'dm_blk','-y':'dm_blk'},olc=.1),ku((MX+.55,MY-.24,MH+.0025),(.070,.026,.003),'mercan',pah=0.),izt((MX+.55,MY-.24,MH+.022),(0,0,1),[(0,.0085),(.006,.0085),(.0065,.0088),(.016,.0082),(.028,.0095),(.040,.0145),(.050,.0150),(.056,.0120),(.058,0)],'dm_sap',yuk=(0,1,0),m=20,dik=True)));ku((MX+.38,MY-.25,MH+.006),(.112,.072,.012),'celik',pah=.003);res('kt_mur',(MX+.38,MY-.25,MH+.0125),(-1,0,0),(0,-1,0),.110,.070);yer(lambda:(ku((0,-.035,.005),(.112,.072,.008),'celik',pah=.003),res('kt_kap',(0,-.035,.0095),(-1,0,0),(0,-1,0),.110,.070)),MX+.38,MY-.287,MH+.010,0.,don(-1.1,0));par('Zil','Cingirak',(MX+.24,MY-.27,MH+.03),(0,0,1),0,lambda:zil9(MX,MY,MH))
par('KayIz','Rakam',(-4.8,11.6,2.9),(0,0,1),0,lambda:res('mercan',(-4.8,11.6,2.9),(1,0,0),(0,1,0),.01,.01))
lamba9(MX-.68,MY-.16,MH,.88,.47)
ku((MX+.02,MY+.95,.46),(.42,.42,.05),'bez',pah=.02,olc=1.);[boru([(MX+.02+a*.17,MY+.95+b*.17,.44),(MX+.02+a*.20,MY+.95+b*.20,0)],.012,'krom',7) for a in(-1,1) for b in(-1,1)]
# yeşil haç dolabı, yangın tüpleri, gaz tüpleri, variller, telefon, sepet, el arabası, takoz, yağ lekesinin sebebi: hidrolik ünite
ku((BX1-.35+.0,-9.0,1.7),(.16,.42,.52),'beyaz',pah=.012);[ku((BX1-.435,-9.0,1.7),(.006,*d_),'kir' if 0 else 'yesilh' if 'yesilh' in Y else 'turkuaz',pah=0.) for d_ in((.26,.08),(.08,.26))]
GX0=BX0+.25;i0=z_.index("def varil(x,y,ad)");exec(z_[i0:z_.index("yer(kmp,6.4,4.6,0.,.0)")]);varil(10.6,-11.6,'mavi');varil(9.9,-11.7,'kursun');varil(10.7,-10.9,'kirmizi');yer(kmp,10.4,2.2,0.,-math.pi/2)
for k in range(5): tor((-10.9+.30*k,12.55,0),(0,0,1),[(0,0),(.001,.115),(1.22,.115),(1.32,.07),(1.38,.035),(1.46,.034),(1.47,0)],('kursun','mercan','gri','zeytin','kursun')[k],20)
boru([(-11.1,12.36,.85),(-9.5,12.36,.85)],.008,'galvaniz',5)
for x,y in((-11.35,4.2),(11.3,-4.4)): tor((x,y,.70),(0,0,1),[(0,0),(.001,.075),(.46,.075),(.50,.04),(.54,.02),(.541,0)],'kirmizi',16)
def hid():      # hidrolik deneme arabası (montaj_sahip/03, 3. pano): limon yeşili sac gövde, eğik gösterge yüzü, üstte vanalar, yanda hortum, içte makara ve pompa
    L9,D9=1.52,.74
    for sx in(-1,1): ku((sx*(L9/2-.02),0,.66),(.03,D9,.76),'limon',pah=.004,olc=1.)
    ku((0,0,.30),(L9,D9,.05),'limon',pah=.006,olc=1.);ku((0,D9/2-.015,.66),(L9,.02,.74),'limon',olc=1.);ku((-.36,-D9/2+.015,.58),(.76,.025,.56),'limon',pah=.004,olc=1.);ku((-.36,-D9/2-.002,.58),(.58,.010,.44),'limon',pah=.004,olc=1.);boru([(-.18,-D9/2-.01,.70),(-.18,-D9/2-.035,.70),(-.18,-D9/2-.035,.60),(-.18,-D9/2-.01,.60)],.007,'krom',7)
    ku((0,0,1.04),(L9+.04,D9+.04,.035),'limon',pah=.006,olc=1.);[ku((0,s9*(D9/2+.01),1.085),(L9+.04,.018,.07),'limon',olc=1.) for s9 in(1,)];[ku((s9*(L9/2+.02),.02,1.13),(.022,D9,.16),'limon',don(s9*.35,1),olc=1.) for s9 in(-1,1)]
    e9=don(-.42,0);ku((-.40,-.16,1.26),(.60,.20,.40),'limon',e9,.01,olc=1.);nz=e9@np.array((0,-1.,0));up9=e9@np.array((0,0,1.))
    c0=np.array((-.40,-.16,1.26))+nz*.101
    for dx,dz9,r9 in((-.14,.06,.085),(.10,.08,.055),(.10,-.08,.045)): c9=c0+np.array((dx,0,0))+up9*dz9;tor(c9,nz,[(0,r9+.012),(.022,r9+.012),(.026,r9)],'siyah',24);disk(c9+nz*.0265,nz,r9,'kadran',24,up9)
    for dx in(-.20,-.08): tor(c0+np.array((dx,0,0))-up9*.12,nz,[(0,.014),(.03,.012),(.031,.028),(.045,.028),(.046,0)],'kirmizi',12)
    # vanalar ve çelik borular
    for k9,x in enumerate((.16,.42,.62)):
        tor((x,.08,1.06),(0,0,1),[(0,.05),(.03,.05),(.031,.032),(.13,.036),(.16,.05),(.19,.05),(.20,.018),(.29,.014),(.291,0)],('celik','pirinc','celik')[k9],16);boru([(x-.075,.08,1.345),(x+.075,.08,1.345)],.009,'celik',7);tor((x+.05,.08,1.15),(1,0,0),[(0,.022),(.03,.030),(.05,.030),(.051,.018),(.16,.018)],'pirinc',12)
    boru([(-.10,.22,1.06),(-.10,.22,1.50),(.05,.22,1.56),(.50,.22,1.56),(.62,.20,1.50),(.62,.10,1.36)],.019,'krom',10);boru([(-.55,.24,1.06),(-.55,.24,1.42),(-.35,.24,1.46),(-.14,.22,1.40)],.014,'krom',9)
    # içte makara ve pompa (sağ göz açık)
    tor((.30,-.22,.60),(0,1,0),[(0,.0),(.001,.24),(.02,.24),(.021,.10),(.30,.10),(.301,.24),(.32,.24),(.321,0)],'siyah',26);[tor((.30,-.195+.034*k9,.60),(0,1,0),[(-.014,.18),(-.008,.205),(.008,.205),(.014,.18)],'lastik',26) for k9 in range(9)]
    tor((.62,-.10,.45),(0,1,0),[(0,.0),(.001,.085),(.24,.085),(.26,.04),(.33,.04),(.331,0)],'kursun',18)
    # yanda asılı hortum halkası, tekerler, çekme kolu
    for k9 in range(6): U9=np.linspace(0,2*math.pi,25);boru([(-L9/2-.05-.022*(k9%3),.20*math.cos(u)*(1+.03*k9),.78+.26*math.sin(u)*(1+.03*k9)) for u in U9],.013,'lastik',6,False)
    boru([(-L9/2,-.02,1.06),(-L9/2-.13,-.02,1.06),(-L9/2-.14,-.02,1.10)],.012,'celik',7)
    for sx in(-1,1):
        for sy in(-1,1): tor((sx*.58,sy*.27-.03,.115),(0,1,0),[(0,0),(.001,.075),(.004,.112),(.056,.112),(.06,.075),(.061,0)],'lastik',20);ku((sx*.58,sy*.27,.24),(.10,.09,.07),'kursun',pah=.006);[ku((sx*.58,sy*.27+t9*.045,.17),(.05,.008,.16),'kursun') for t9 in(-1,1)]
    boru([(L9/2,-.26,.98),(L9/2+.18,-.26,1.05),(L9/2+.18,.26,1.05),(L9/2,.26,.98)],.015,'celik',8)
yer(hid,-6.9,3.4,0.,.4)
res('y_wc',(-9.0,BY0+.006,2.62),(-1,0,0),(0,0,1),2.0,.40);res('y_lift',(6.4,BY0+.006,2.1),(-1,0,0),(0,0,1),1.5,.30);res('y_sigara',(7.4,BY0+.006,1.6),(-1,0,0),(0,0,1),1.0,.20);res('takvim',(-7.6,BY0+.006,1.8),(-1,0,0),(0,0,1),.36,.516)
[ku((x,y,.05),(.12,.30,.12),'mese',don(a)) for x,y,a in((2.6,-9.6,.1),(-2.5,-9.8,1.2),(3.6,8.2,.4))]
# ---- dolu köşeler: her şeyin bu binada bir işi var
def sandik(w,d,h,yuz=True):      # tahta sandık, köşe çıtalı, altı kızaklı
    ku((0,0,h/2+.08),(w,d,h),'mese',olc=1.);[ku((s*w*.36,0,.04),(.10,d,.08),'mese',olc=1.) for s in(-1,1)];[ku((sx*(w/2+.008),sy*(d/2+.008),h/2+.08),(.09,.09,h),'mese',olc=1.) for sx in(-1,1) for sy in(-1,1)]
    if yuz: q([(-w/2+.05,-d/2-.012,.10),(w/2-.05,-d/2-.012,.10),(w/2-.05,-d/2-.012,h+.06),(-w/2+.05,-d/2-.012,h+.06)],[bol('sandik',*t) for t in((0,1),(1,1),(1,0),(0,0))])
def raf4(L=2.7,n=4,h=2.6):      # ağır yük rafı
    [ku((sx*L/2,sy*.40,h/2),(.07,.05,h),'kursun',olc=1.) for sx in(-1,1) for sy in(-1,1)]
    for k in range(n): z=.18+k*(h-.35)/(n-1);[ku((0,sy*.40,z),(L,.04,.10),'sari',olc=1.) for sy in(-1,1)];ku((0,0,z+.055),(L-.04,.84,.02),'galvaniz',olc=1.)
R_=np.random.RandomState(3)
for j,y in enumerate((-1.2,1.9)):      # sağ duvar: parça rafları; kutular, bobinler, contalar
    yer(raf4,11.05,y,0.,-math.pi/2)
    for k in range(4):
        z=.255+k*.75;u=-1.15
        while u<1.05:
            w=R_.uniform(.28,.55);h=R_.uniform(.18,.46);a=R_.randint(5);cx,cy=11.05+R_.uniform(-.06,.06),y-u-w/2
            if a<2: yer(lambda w=w,h=h:ku((0,0,h/2),(w-.05,.60,h),('kutu','mese')[a],olc=1.),cx,cy,z,-math.pi/2+R_.uniform(-.05,.05))
            elif a==2: tor((cx,cy,z),(0,0,1),[(0,w*.42),(.02,w*.42),(.021,w*.22),(h*.8,w*.22),(h*.8+.001,w*.42),(h*.8+.02,w*.42),(h*.8+.021,0)],'mese',18);tor((cx,cy,z+.03),(0,0,1),[(0,w*.36),(h*.74,w*.36)],('siyah','kirmizi','mavi')[k%3],18)
            elif a==3: ku((cx,cy,z+h*.4),(.50,w-.06,h*.8),('gri','kursun','mavi')[(k+j)%3],pah=.01,olc=1.)
            else: [tor((cx,cy,z+.02+.05*t),(0,0,1),[(-.02,w*.30),(-.018,w*.40),(.018,w*.40),(.02,w*.30)],'lastik',20) for t in range(4)]
            u+=w+.05
yer(sandik,8.9,-8.9,0.,.10,None) if 0 else yer(lambda:sandik(1.5,1.0,1.05),9.6,-7.0,0.,.12);yer(lambda:sandik(.9,.7,.62,False),9.75,-7.02,1.14,-.10);yer(lambda:sandik(1.2,1.2,.9),9.7,5.0,0.,-.5)
# açılmış sandık: kapağı yaslı, içi talaş; bugün gelen birinci parça
def acik(): [ku((sx*.70,0,.45),(.03,1.0,.74),'mese',olc=1.) for sx in(-1,1)];[ku((0,sy*.50,.45),(1.4,.03,.74),'mese',olc=1.) for sy in(-1,1)];ku((0,0,.38),(1.36,.96,.50),'supurge',pah=.06,olc=1.);ku((0,0,.04),(1.4,1.0,.08),'mese',olc=1.);ku((.95,0,.52),(.04,1.0,1.10),'mese',don(0) if 0 else None,olc=1.)
yer(acik,-8.9,-1.0,0.,.2)
# iki iş masası ve üstündekiler; vinç kancası altında değil, kenarda
def masa(L=2.4): ku((0,0,.86),(L,.80,.05),'mese',olc=1.5);[ku((sx*(L/2-.08),sy*.32,.42),(.07,.07,.84),'kursun',olc=1.) for sx in(-1,1) for sy in(-1,1)];ku((0,0,.24),(L-.1,.70,.03),'galvaniz',olc=1.)
for x,y,a in((-9.4,5.9,math.pi/2),(-9.4,9.2,math.pi/2)): yer(masa,x,y,0.,a)
def olcu(): ku((0,0,.17),(.42,.30,.34),'gri',pah=.012,olc=1.);[disk(np.array((-.10+.20*k,-.153,.22)),np.array((0,-1.,0)),.075,'kadran',22,(0,0,1)) for k in range(2)];[tor((-.13+.085*k,-.15,.075),(0,-1,0),[(0,.018),(.022,.016),(.023,0)],'siyah',12) for k in range(4)]
def pompa(): tor((0,0,.05),(0,0,1),[(0,.17),(.03,.17),(.05,.11),(.16,.13),(.24,.13),(.28,.08),(.40,.06),(.41,0)],'celik',26);tor((.10,0,.21),(1,0,0),[(0,.05),(.12,.05),(.121,.085),(.14,.085),(.141,0)],'celik',18);boru([(-.10,0,.20),(-.24,0,.22),(-.28,0,.10)],.030,'kursun',10)
yer(olcu,-9.55,5.3,.885,math.pi/2);yer(olcu,-9.55,6.0,.885,math.pi/2+.15);yer(pompa,-9.35,6.75,.885,.3);yer(pompa,-9.4,9.0,.885,1.2)
for k in range(7): tor((-9.62+.0*k,9.55+.075*k,.885),(0,0,1),[(0,.024),(.10+.012*(k%3),.024),(.101,.0)],('celik','pirinc')[k%2],10)
for k in range(5): ku((-9.35,8.15+.10*k,.30+.0),(.36,.07,.16+.03*(k%3)),('kirmizi','gri','kutu')[k%3],pah=.006)
# dönen beşik: yükü yatırıp çevirerek muayene etmek için (resim 03, 2. parça)
def halka():
    U=np.linspace(0,2*math.pi,49)
    for y in(-.85,.85): [boru([(r*math.cos(u),y+dy,2.05+r*math.sin(u)) for u in U],t,'mavi',7,False) for r,dy,t in((1.55,-.07,.035),(1.55,.07,.035),(1.28,-.07,.030),(1.28,.07,.030))];[ku((1.415*math.cos(u),y,2.05+1.415*math.sin(u)),(.26,.15,.05),'kursun',None) if 0 else boru([(1.28*math.cos(u),y,2.05+1.28*math.sin(u)),(1.55*math.cos(u),y,2.05+1.55*math.sin(u))],.045,'mavi',7) for u in U[:-1:2]]
    [boru([(1.42*math.cos(u),-.85,2.05+1.42*math.sin(u)),(1.42*math.cos(u),.85,2.05+1.42*math.sin(u))],.055,'mavi',9) for u in np.linspace(0,2*math.pi,9)[:-1]+.39]
def besik():
    [ib((-1.75,y,.34),(1.75,y,.34),.24,.16,.016,'mavi') for y in(-1.0,1.0)];[ib((x,-1.1,.34),(x,1.1,.34),.24,.16,.016,'mavi') for x in(-1.6,1.6)]
    for sx in(-1,1):
        for y in(-.85,.85): tor((sx*.86,y-.08,.62),(0,1,0),[(0,0),(.001,.13),(.16,.13),(.161,0)],'lastik',20);[ku((sx*.86,y+t,.52),(.20,.03,.34),'mavi',olc=1.) for t in(-.11,.11)]
        [tor((sx*1.6,y-.05,.13),(0,1,0),[(0,0),(.001,.13),(.10,.13),(.101,0)],'celik',18) for y in(-1.,1.)]
par('Halka','Halka',(-3.9 if 0 else 4.0*0-0.,6.2*0,2.05),(0,1,0),360,lambda:None) if 0 else None
yer(besik,-5.2,10.6,0.);par('Halka','Halka',(-5.2,10.6,2.05),(0,1,0),360,lambda:yer(halka,-5.2,10.6,0.))
# askı takımları: duvarda zincir, kilit, sapan (resim 03, 4. parça)
ku((-11.40,2.9,1.95),(.05,2.0,.14),'mese',olc=1.)
for k in range(6):
    y=2.05+.34*k;tor((-11.38,y,1.95),(1,0,0),[(0,.018),(.12,.016),(.13,.028),(.14,0)],'celik',10)
    if k%2==0: [tor((-11.30,y,1.90-.075*j),((1,0,0) if j%2 else (0,1,0)),[(-.012,.030),(-.006,.044),(.006,.044),(.012,.030)],'kursun',10) for j in range(15)]
    else: boru([(-11.29,y-.02,1.93),(-11.29,y-.12,1.5),(-11.29,y-.10,1.0),(-11.29,y,.86),(-11.29,y+.10,1.0),(-11.29,y+.12,1.5),(-11.29,y+.02,1.93)],.016,'celik',8)
# elektrik duvarı: panolardan yukarı çıkan borular
for y in(-9.2,-8.5,-7.75,-7.45,-6.65,-6.35,-5.6,-4.9): boru([(-11.45,y,2.2),(-11.45,y,9.0)],.022,'galvaniz',7)
# hortum makarası, hortum yerde sebebiyle: hidrolik ünitenin yanında
boru([(-6.9+.9,3.9,.02)]+[(-5.6+.42*math.cos(a)*(1+.02*a),3.9+.42*math.sin(a)*(1+.02*a),.022+.004*a) for a in np.linspace(0,15,70)],.016,'siyah',7)
# seyyar merdiven ve temizlik köşesi
def mrd2(): [boru([(sx*.24,0,0),(sx*.20,.55,2.3)],.025,'mese',7) for sx in(-1,1)];[boru([(sx*.24,1.15,0),(sx*.20,.60,2.3)],.022,'mese',7) for sx in(-1,1)];[ku((0,.24*k*.24+.05,.27*k+.25),(.46,.09,.025),'mese') for k in range(8)]
yer(mrd2,8.0,6.4,0.,.7);tor((11.3,-10.2,0),(0,0,1),[(0,0),(.001,.17),(.34,.20),(.341,.185),(.03,.16),(.031,0)],'galvaniz',22);boru([(11.45,-10.5,.03),(11.62,-10.55,1.45)],.014,'mese',7);ku((11.45,-10.5,.06),(.30,.09,.12),'supurge')
# ---- duvar donanımı (montaj_sahip/03 ve 06): gösterge panosu ve boruları, ölçü dolapları, çizim masası, hava kanalı, çerçeveli çizim, saat, uyarılar
def gosterge(L9=2.2,H9=1.5):      # yeşil emaye pano: iki büyük, altı küçük gösterge, altında iğne vanalar, bakır boru
    ku((0,0,0),(L9,.03,H9),'zeytin',pah=.004,olc=1.);[ku((sx*(L9/2-.03),.10,-.05),(.05,.20,H9+.1),'kursun',olc=1.) for sx in(-1,1)]
    for k9,(x,z,r9) in enumerate(((-.62,.36,.20),(-.10,.36,.20),(.48,.50,.10),(.82,.50,.10),(.48,.20,.10),(.82,.20,.10),(-.80,-.12,.08),(-.48,-.12,.08),(-.16,-.12,.08),(.16,-.12,.08),(.48,-.12,.08),(.80,-.12,.08))):
        tor((x,-.015,z),(0,-1,0),[(0,r9+.018),(.035,r9+.018),(.042,r9)],'siyah' if k9%5 else 'krom',26);disk((x,-.0585,z),(0,-1,0),r9,'kadran',26);ku((x,-.018,z-r9-.05),(r9*1.3,.004,.035),'kir',pah=0.)
        if k9>5: tor((x,-.015,z-.24),(0,-1,0),[(0,.012),(.05,.012),(.051,.034),(.066,.034),(.067,0)],('kirmizi','siyah')[k9%2],12);boru([(x,-.03,z-.25),(x,-.03,z-.36),(x+.02,-.035,z-.42),(x+.02,.0,z-.62)],.007,'pirinc',6)
        elif k9>1: boru([(x,-.03,z-r9-.015),(x,-.05,z-r9-.06),(x+.05,-.05,z-r9-.09)],.006,'pirinc',6)
    boru([(-L9/2,-.05,-.74),(L9/2,-.05,-.74)],.020,'celik',8);boru([(-L9/2,-.05,-.82),(L9/2,-.05,-.82)],.014,'pirinc',8)
yer(gosterge,-11.36,.55,1.92,math.pi/2)
def olcudolap(n9):      # 19 inçlik ölçü dolabı: yazıcı, osiloskop, düğme sıraları
    ku((0,0,.98),(.60,.62,1.90),'gri',pah=.01,olc=1.);ku((0,-.318,.98),(.52,.012,1.80),'kir',pah=.002,olc=1.);z=.20;R9=np.random.RandomState(n9)
    while z<1.74:
        h9=float(R9.choice((.13,.18,.27)));h9=min(h9,1.86-z);ku((0,-.330,z+h9/2),(.50,.016,h9-.008),('gri','kursun','krem')[R9.randint(3)],pah=.002,olc=.6);t=R9.randint(4)
        if t==0 and h9>.2: tor((-.12,-.338,z+h9/2),(0,-1,0),[(0,.085),(.010,.085),(.014,.075)],'siyah',22);disk((-.12,-.3535,z+h9/2),(0,-1,0),.075,'yesil9' if 'yesil9' in Y else 'zeytin',22)
        elif t==1: [disk((-.16+.16*k9,-.3395,z+h9/2+.01),(0,-1,0),min(.05,h9*.32),'kadran',18) for k9 in range(3)]
        elif t==2 and h9>.2: ku((0,-.341,z+h9/2),(.30,.006,h9-.07),'kagit',pah=0.);boru([(-.15,-.346,z+h9*.4),(-.06,-.346,z+h9*.55),(-.02,-.346,z+h9*.35),(.05,-.346,z+h9*.62),(.15,-.346,z+h9*.48)],.0012,'kirmizi',3)
        _x9=np.linspace(-.20,.20,R9.randint(3,7));_d9=('d_buy','d_kuc','d_buy','d_salt','d_kir','d_sar','d_yes','d_son');[tor((x,-.338,z+.045),(0,-1,0),[(0,.0145),(.013,.0135),(.0135,0)],'siyah',14) for x in _x9];[disk((x,-.3522,z+.045),(0,-1,0),.0135,_d9[R9.randint(8)],18) for x in _x9];[tor((sx*.235,-.338,z+h9/2),(0,-1,0),[(0,.006),(.003,.005),(.004,0)],'krom',7) for sx in(-1,1)];z+=h9
for k,y in enumerate((-2.35,-1.72,-1.09)): yer(lambda k=k:olcudolap(5+k),-11.30,y,0.,math.pi/2)
def cizimm():      # eğik çizim masası, üstünde pafta; paralel cetvel, lamba
    e9=don(-.30,0);ku((0,0,1.02),(1.5,.95,.035),'mese',e9,olc=1.5);n9=e9@np.array((0,0,1.));y9=e9@np.array((0,1.,0));res('harita' if 0 else 'defter',np.array((-.05,0,1.02))+n9*.0195,(1,0,0),y9,1.05,.72);o9=np.array((0,-.12,1.02))+n9*.030;ku(o9,(1.40,.05,.012),'pirinc',e9,olc=1.)
    for sx in(-1,1): boru([(sx*.55,-.36,0),(sx*.55,.0,.98),(sx*.55,.36,0)],.022,'mese',7);boru([(-.55,.18,.45),(.55,.18,.45)],.016,'mese',7)
    boru([(.68,.38,1.14),(.70,.40,1.62),(.35,.10,1.72)],.009,'siyah',7);tor((.33,.08,1.735),(0,.1,-1),[(0,.02),(.03,.05),(.09,.085),(.091,.078),(.04,.03,'isik'),(.0401,0,'isik')],'zeytin',16)
yer(cizimm,-7.4,12.05,0.,0.) if 0 else yer(cizimm,-9.6,-4.6,0.,math.pi/2)
# hava kanalı: sol duvarın üstünde galvaniz, askılı, dört menfezli
ku((-10.35,0,8.35),(.80,24.6,.62),'galvaniz',olc=1.);[ku((-10.35,y,8.35),(.86,.05,.68),'galvaniz',olc=1.) for y in np.arange(-12.,12.4,2.4)];[(ku((-9.94,y,8.30),(.03,.70,.36),'kursun',olc=1.),[ku((-9.915,y,8.18+.055*k9),(.02,.64,.012),'siyah',don(.5,1),pah=0.) for k9 in range(5)]) for y in(-8.4,-3.6,1.2,6.0)];[boru([(x,y,8.66),(x,y,11.9)],.008,'siyah',5) for y in(-10.8,-6.,-1.2,3.6,8.4) for x in(-10.7,-10.0)]
# sağ duvarda ana borular: buhar (sarılı), su, hava; üstlerinde vana ve bilezik
for z,r9,ad in((3.05,.085,'beyaz'),(3.32,.05,'zeytin'),(3.50,.035,'mavi')):
    boru([(11.36,-12.9,z),(11.36,12.9,z)],r9,ad,14);[tor((11.36,y,z),(0,1,0),[(-.03,r9),(-.029,r9+.02),(.03,r9+.02),(.031,r9)],'galvaniz',14) for y in np.arange(-11.7,12.,2.6)]
tor((11.36,-5.8,3.32),(0,1,0),[(-.10,.05),(-.09,.085),(.09,.085),(.10,.05)],'pirinc',14);tor((11.28,-5.8,3.32),(-1,0,0),[(0,.02),(.10,.02),(.101,.10),(.12,.10),(.121,0)],'kirmizi',16)
for y in(-10.4,-2.0,7.2): boru([(11.36,y,3.50),(11.30,y,3.40),(11.30,y,1.25)],.018,'mavi',8);ku((11.27,y,1.18),(.08,.10,.16),'mavi',pah=.01);tor((11.27,y,1.08),(0,0,-1),[(0,.014),(.05,.012),(.051,.02),(.07,.02),(.071,0)],'pirinc',10)
# arka duvarın üstü: iki havalandırma pervanesi (panjurun ardında), kablo tavası, ona inen borular, köşede yağmur borusu
for x in(-6.4,6.6 if 0 else -2.6): tor((x,BY1-.04,8.9),(0,-1,0),[(0,.86),(.16,.86),(.18,.78),(.05,.76)],'galvaniz',36);disk((x,BY1-.050,8.9),(0,-1,0),.77,'siyah',36);[ku((x+.40*math.cos(a),BY1-.12,8.9+.40*math.sin(a)),(.62,.012,.20),'kursun',don(-a,1)@don(.5,0),olc=1.) for a in np.arange(5)*2*math.pi/5+.3];tor((x,BY1-.10,8.9),(0,-1,0),[(0,.13),(.08,.12),(.09,0)],'gri',18);[boru([(x+r9*math.cos(u),BY1-.20,8.9+r9*math.sin(u)) for u in np.linspace(0,2*math.pi,33)],.007,'krom',5,False) for r9 in(.28,.50,.72)];boru([(x,BY1-.06,8.04),(x,BY1-.06,4.52)],.020,'galvaniz',7)
ku((-2.2,BY1-.16,4.46),(18.6,.26,.05),'galvaniz',olc=1.);[ku((-2.2,BY1-.16+s9*.13,4.50),(18.6,.012,.10),'galvaniz',olc=1.) for s9 in(-1,1)];[boru([(-11.4,BY1-.16+.05*k9,4.52+.02*k9),(7.,BY1-.16+.05*k9,4.52+.02*k9)],.018,('siyah','kursun','kirmizi','siyah')[k9+1],6) for k9 in(-1,0,1,2)];[boru([(x,BY1-.05,4.44),(x,BY1-.05,2.9 if x>0 else 2.85)],.020,'galvaniz',7) for x in(-3.6,-2.2,1.9,4.4)];boru([(11.5,BY1-.12,11.8),(11.5,BY1-.12,.10)],.06,'zeytin',10)
# duvar saati (arka duvar), çerçeveli çizim, yangın dolabı
tor((-.0,BY1-.03,6.6),(0,-1,0),[(0,.62),(.10,.62),(.12,.56)],'siyah',40);disk((0,BY1-.1535,6.6),(0,-1,0),.56,'saat9',40)
for x,ad9 in((-3.35,'mavi_a'),(-2.40,'mavi_b')): ku((x,BY1-.035,1.85),(.75,.03,1.42),'mese',olc=1.);res(ad9,(x,BY1-.0515,1.85),(0,0,-1),(1,0,0),1.34,.67)
# yerde: ızgara kapağı, kablo köprüsü, hurda bezi kutusu; masanın altında sandıklar
ku((3.9,-6.2,.006),(.72,.72,.012),'galvaniz',olc=.5);tor((-10.9,-4.0,0),(0,0,1),[(0,0),(.001,.22),(.62,.24),(.64,.26),(.70,.22),(.74,.05),(.76,.05),(.761,0)],'kirmizi',22)
# ---- muayene arabası: motorun yanında, teknisyen +x tarafında durur ve motora bakar. Kaydedici, ibreli alet, kablo ucu kutusu
AX,AY,AZ_=2.75,.6,.90
yer(lambda:araba9(1.72,.58,AZ_-.020),AX,AY,0.);araba2=lambda:araba9(.82,.46,.74,True,False);yer(araba2,AX+.12,AY+1.62,0.,.12);yer(takim9,AX+.12,AY+1.60,.736,math.pi/2+.12)
e_=np.array;up_=e_((.42,0,.907));up_=up_/np.linalg.norm(up_);dik=e_((-up_[2],0,up_[0]));sg_=e_((0,1.,0))      # yüzler teknisyene yatık; teknisyen +x'te durur
D9=np.stack([sg_,-up_,dik],1);D0=np.stack([sg_,e_((-1.,0,0)),e_((0,0,1.))],1);AZ_=AZ_-.006
# ölçü aleti: kendi tel ayağına yaslanır
o1=e_((AX+.215,AY-.03,AZ_+OD*up_[2]+.004));yer(olcer9,*o1,0.,D9);g1=lambda x,y,z:o1+D9@e_((x,y,z))
[boru([tuple(g1(s9*.07,OD,OH*.86)),(g1(0,OD,OH*.86)[0]-.045,AY-.03+s9*.07,AZ_+.003)],.0028,'celik',7) for s9 in(-1,1)];boru([(g1(0,OD,OH*.86)[0]-.045,AY-.03-.07,AZ_+.003),(g1(0,OD,OH*.86)[0]-.045,AY-.03+.07,AZ_+.003)],.0028,'celik',7)
pm=g1((370-112)/512.*OW-OW/2,0,OH-(702-418)/794.*OH);par('OlcIbre','Ibre',pm+up_*.0022,-up_,0,lambda:q([pm+up_*.0026+e_((0,sx,0))*.0011+dik*t for sx,t in((-1,.004),(1,.004),(.25,.068),(-.25,.068))],[bol('siyah',*t) for t in((0,1),(1,1),(1,0),(0,0))]));tor(pm+up_*.0004,up_,[(0,.009),(.0030,.009),(.0031,0)],'siyah',18)
def yum(P,n=7):      # kablo: noktalardan geçen yumuşak eğri (Catmull-Rom)
    P=[e_(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];return [tuple(.5*((2*Q[i])+(Q[i+1]-Q[i-1])*s+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*s*s+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*s**3)) for i in range(1,len(Q)-2) for s in np.linspace(0,1,n,endpoint=False)]+[tuple(P[-1])]
def uc_():      # kırmızı ve siyah uç (resim 02); kabloların başı onlarla gider
    for sy,c in((-1,'uc_siy'),(1,'uc_kir')):
        o=e_((AX+.185,AY+.155+sy*.030,AZ_+.016));n9=e_((-1,0,.15));n9=n9/np.linalg.norm(n9);izt(o,n9,[(0,0),(.0001,.0072),(.012,.0078),(.0125,.0085),(.062,.0085),(.0625,.0072),(.076,.0072),(.0775,.0130),(.0835,.0130),(.0850,.0080),(.0980,.0062)],c,yuk=(0,0,1),m=20,u0=1.,u1=0.)
        for k9 in range(10): a=2*math.pi*k9/10;w=e_((0,math.cos(a),0))+np.cross(n9,e_((0,1.,0)))*math.sin(a);boru([o+n9*.014+w*.0084,o+n9*.061+w*.0084],.0011,'kirmizi' if sy>0 else 'siyah',5)
        tor(o+n9*.098,n9,[(0,.0028),(.062,.0028),(.066,.0018),(.080,.0014),(.092,0)],'celik',10);boru(yum([o,o-n9*.018+e_((0,0,-.002)),o-n9*.045+e_((0,-.006,-.004)),(AX+.247,AY+.135+sy*.026,AZ_+.0035)]),.0030,'kirmizi' if sy>0 else 'siyah',8)
par('Uclar','Uc',(AX+.185,AY+.155,AZ_+.016),(0,0,1),0,uc_)
for sy,c,px in((-1,'siyah',193),(1,'kirmizi',543)):      # aletin yuvasından çıkan kablo, arabanın üstünde kıvrılır
    p=g1((px-112)/512.*OW-OW/2,-.012,OH-(1140-418)/794.*OH);tor(p,up_,[(-.004,.0050),(.012,.0050),(.014,.0032),(.020,.0030)],'pirinc',10);boru(yum([p+up_*.014,p+up_*.034-dik*.006,(p[0]+.034,p[1]+.010,AZ_+.040),(AX+.262,p[1]+.030,AZ_+.0035),(AX+.268,AY+.045+sy*.012,AZ_+.0035),(AX+.250,AY+.085-sy*.020,AZ_+(.0100 if sy>0 else .0035)),(AX+.262,AY+.118+sy*.020,AZ_+.0035),(AX+.247,AY+.135+sy*.026,AZ_+.0035)]),.0030,c,8)
# darbe kaydedici: açık, düz durur; üç ucun ortadaki oynar parçadır (kapak kalkınca titrer), izleri oyun çizer
o2=e_((AX+.19,AY+.52,AZ_));yer(kay9,*o2,0.,D0);IYv=lambda py:.009+(1-(py-985)/370.)*(KD9-.018);par('KayIbre','Ibre',o2+D0@e_((((711-302)/686.-.5)*(KW9-.018),IYv(1062),.0855)),(0,0,1),0,lambda:yer(lambda:kol9(((711-302)/686.-.5)*(KW9-.018),IYv(1062),IYv(1258)),*o2,0.,D0))
par('Kaydedici','Kaydedici',o2+D0@e_((0,KD9+.004,KH9+.002)),(0,1,0),-104,lambda:yer(kay9kapak,*o2,0.,D0))
# bağlantı kutusu ve üç fişi: yolda gevşeyen fiş yarım santim dışarıda durur, altında iğneler görünür
o3=e_((AX+.215,AY-.56,AZ_+BD9*up_[2]+.004));yer(kutu9,*o3,0.,D9);yz3=o3+dik*(BH9/2);[boru([tuple(o3+D9@e_((s9*.17,BD9,BH9*.9))),((o3+D9@e_((s9*.17,BD9,BH9*.9)))[0],AY-.56+s9*.17,AZ_+.002)],.006,'celik',8) for s9 in(-1,1)]
for k in range(3): c=yz3+e_((0,(k-1)*.13,0));par('Kf%d'%k,'Uc3',c+up_*.012,up_,0,lambda c=c:fis9(c+up_*.004,up_,dik))
[boru([yz3+e_((0,(k-1)*.13,0))+dik*.200-up_*.020,yz3+e_((0,(k-1)*.07,0))+dik*.25-up_*.09,(AX-.42,AY-.52+(k-1)*.045,.70),(AX-.75,AY-.46+(k-1)*.045,.66),(AX-1.15,AY-.35+(k-1)*.03,.80)],.0205,'bk_oren',12) for k in range(3)]
# vincin kumanda kutusu: köprüden sarkar, sağ duvar tarafında; tek düğme
par('Kumanda','Kumanda',(8.9,CYK,1.42),(0,0,1),0,lambda:(ku((8.9,CYK,1.42),(.11,.10,.26),'sari',pah=.014,olc=1.),[tor((8.9,CYK-.05,1.48-.09*k),(0,-1,0),[(0,.022),(.014,.020),(.015,0)],('turkuaz','kirmizi')[k],14) for k in range(2)],boru([(8.9,CYK,1.55),(8.9,CYK,RZ+.3)],.012,'siyah',7)))
def sal(ad,x,y,z,n,oda): n=np.array(n,float);t=np.array((-n[1],n[0],0));o=np.array((x,y,z));s_x=lambda a,b_2,c_2:tuple(np.abs(t)*a+np.abs(n)*b_2+np.array((0,0,c_2)));ku(o+n*.004,s_x(.11,.008,.16),'celik');par(ad,'Lamba',o+n*.010,-t,30,lambda:ku(o+n*.016,s_x(.014,.024,.030),'beyaz'),oda=oda)
sal('LmbSalon',-9.1,BY0,1.35,(0,1,0),0)
exec(s_[s_.index('# ================ çıktı'):].replace('SM_SO_','SM_BA_').replace('M_SO_','M_BA_').replace('/tmp/t/so_','/tmp/t/ba_').replace('/tmp/t/so.','/tmp/t/ba.'))
