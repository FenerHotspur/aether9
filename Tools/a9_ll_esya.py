# LOKANTANIN EŞYASI, sahibin 6-10. resimlerinden (27 Aralık 2026 20:18). a9_ll_ust.py'nin sonunda çalışır (doku yazılmadan önceki bölüm: RESIM, sonraki bölüm: BICIM).
# Resim önden görünüştür: dönel eşya çizgisinden (siluet) tornalanır, kasa ve kutu profilinden, müzik kutusu ve yemek yükseklik alanından kurulur; resim önden/üstten izdüşürülür.
#RESIM
GR={}
def gor(ad,dosya,kut,x,y,w,h,al,kab=.5,mm=1.,kes=True):      # kut: resimde x0,y0,x1,y1 (2048 ölçüsünde)
    r=cv2.imread(K+'sahip/'+dosya+'.jpg');s=r.shape[0]/2048;x0,y0,x1,y1=[int(v*s) for v in kut];p=14;c=r[max(y0-p,0):y1+p,max(x0-p,0):x1+p].copy()
    if kes:
        m=np.full(c.shape[:2],cv2.GC_PR_FGD,'uint8');m[:5]=m[-5:]=0;m[:,:5]=m[:,-5:]=0;zem=np.median(np.vstack([c[:4].reshape(-1,3),c[:,:4].reshape(-1,3)]),0);f_=np.abs(c.astype('f')-zem).max(2);m[f_<5]=cv2.GC_PR_BGD;m[cv2.erode((f_>40).astype('uint8'),np.ones((5,5)))>0]=1
        cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);mk=((m==1)|(m==3)).astype('uint8');mk=cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((15,15)));k_,lb,st,_=cv2.connectedComponentsWithStats(mk);mk=(lb==1+st[1:,4].argmax()).astype('uint8');ys,xs=np.where(mk);b0,b1,a0,a1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        ic=cv2.erode(mk,np.ones((7,7)));dl=c.astype('f')*ic[...,None];wt=ic.astype('f')      # kenarın dışı eşyanın kendi rengiyle dolar: gri saçak kalmaz
        for q_ in(9,33,121,401): d1=cv2.blur(dl,(q_,q_));w1=cv2.blur(wt,(q_,q_));bos=(wt==0)&(w1>1e-4);dl[bos]=d1[bos]/w1[bos][:,None];wt[bos]=1
        c=dl[b0:b1,a0:a1];mk=mk[b0:b1,a0:a1]
    else: c=c[p:-p,p:-p].astype('f');mk=np.ones(c.shape[:2],'uint8')
    H_,W_=mk.shape;L_=np.array([np.where(q_)[0][0]/W_ if q_.any() else .5 for q_ in mk]);R_9=np.array([(np.where(q_)[0][-1]+1)/W_ if q_.any() else .5 for q_ in mk]);GR[ad]=dict(L=L_,R=R_9,oran=W_/H_)
    t_=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA);yuzey(ad,x,y,w,h,t_,al);eg(x,y,ayr(t_,.6,5.)*kab,mm)
YM='10_diner_food_white_plates';EK_='08_1960s_diner_equipment_set';SF='09_diner_table_set_condiments';o9=2048/1932
B=lambda *k:[v*o9 for v in k]
gor('kazan_r',EK_,B(280,150,690,895),1026,446,508,508,62);gor('kasa_r',EK_,B(190,1145,780,1790),2050,446,508,508,62);gor('tost_r',EK_,B(1130,1278,1768,1772),2,1382,508,424,62);gor('mikser_r',EK_,B(1285,145,1612,900),514,1382,508,424,62)
for i,(n_,k9,al) in enumerate((('seker_r',(815,345,1118,905),50),('ket_r',(1362,240,1658,908),110),('har_r',(275,1040,570,1705),110),('tuz_r',(835,1210,1098,1705),50),('bib_r',(1378,1210,1642,1705),50))): gor(n_,SF,B(*k9),3582+170*(i%3),960+256*(i//3),168,254,al)
gor('pecete_r',SF,B(240,285,606,905),3070,446,428,508,62)
for i,(n_,k9) in enumerate((('burger_r',(182,180,893,889)),('turta_r',(1038,180,1747,889)),('yumurta_r',(183,1049,891,1758)),('kahve_r',(1185,1195,1600,1612)))): gor(n_,YM,B(*k9),2562+254*(i%2),446+254*(i//2),252,252,92,.9,1.05,kes=False)
# müzik kutusu: 950 x 1600 resim noktası; şeritlere oyunun kendi plakları yazılır
JR=cv2.imread(K+'sahip/07_1960s_jukebox_chrome_glass.jpg');js=JR.shape[0]/1932;JI=Image.fromarray(JR[:,:,::-1]);jd=ImageDraw.Draw(JI)
JS=['TIDE TABLE','SLOW ORBIT','PORCHLIGHT BOSSA','OUT OF ORDER','SILENCE, 3 MIN','SO IS B1']
for i,(a_,b_) in enumerate(((738,826),(868,956),(976,1064),(1106,1194))):
    for j in range(6): jd.text(((a_+b_)/2*js,(711+24.3*j)*js),JS[(j+i*2)%6] if i else JS[j],font=Fk(int(11*js)),fill=(70,24,22),anchor='mm')
JX0,JX1,JY0,JY1=490,1442,182,1782;t_=np.asarray(JI)[int(JY0*js):int(JY1*js),int(JX0*js):int(JX1*js),::-1].astype('f');t_=cv2.resize(t_,(WS,WS),interpolation=cv2.INTER_AREA);jy,jx=np.mgrid[0:WS,0:WS].astype('f');jx=JX0+(jx+.5)/WS*(JX1-JX0);jy=JY0+(jy+.5)/WS*(JY1-JY0)
def jtup(X,Y):      # dış ışık borusu ve alttaki U boru: borunun ortasından uzaklık (0-1), değilse 9
    r=np.where(Y<640,np.hypot(X-966,Y-640),np.abs(X-966));d1=np.abs(r-388)/64;d1=np.where((Y<1385)&~((Y>672)&(Y<832))&~((Y<345)&(np.abs(X-966)<125)),d1,9.)
    r2=np.where(Y>1360,np.hypot(X-966,Y-1360),np.abs(X-966));d2=np.abs(r2-207)/42;d2=np.where((Y>1028)&~((Y>1355)&(Y<1372))&~((np.abs(X-966)<18)&(Y>1450)),d2,9.);return d1,d2
d1,d2=jtup(jx,jy);par_=((d1<.98)|(d2<.98)|((np.abs(jx-966)<98)&(jy>905)&(jy<955)))&(t_.max(2)>120);al=np.where(par_,24,np.where((t_.max(2)-t_.min(2)<34),62,84)).astype('uint8');al=cv2.medianBlur(al,5);x_,y_=2,3074;yuzey('kutu_r',x_,y_,WS,WS,t_*np.where(par_,.92,.95)[...,None],0);A[y_:y_+WS,x_:x_+WS,3]=al;eg(x_,y_,ayr(t_,.7,5.)*np.where(par_,.3,1.8),1.2)
#BICIM
def sil(ad,v): g=GR[ad];i=min(int(v*(len(g['L'])-1)),len(g['L'])-1);return g['L'][i],g['R'][i]
def donme(ad,x,y,z,H,k=20,n=26,rmax=9.,ust='krom'):      # resmin çizgisinden torna; resim önden ve arkadan izdüşer
    W=GR[ad]['oran']*H;e=np.array([sil(ad,v) for v in np.linspace(0,1,81)]);cx=np.median((e[:,0]+e[:,1])/2);vs=[0.]
    rr_=lambda v:min(max(abs(sil(ad,v)[1]-sil(ad,v)[0])/2*W,.0008),rmax);so=0.
    for v in np.linspace(0,1,n*4+1)[1:-1]:      # yalnız çizginin kırıldığı yerde halka
        if abs(rr_(v)-rr_(so))>.0022 or v-so>1.6/n: vs.append(v);so=v
    vs.append(1.);P=[]
    for v in vs: r=rr_(min(max(v,.004),.996));P.append([((x+r*math.cos(2*math.pi*j/k),y+r*math.sin(2*math.pi*j/k),z+(1-v)*H),bol(ad,cx+r/W*math.cos(2*math.pi*j/k)*.985,v)) for j in range(k)])
    for a,b in zip(P,P[1:]):
        for j in range(k): L_=[b[j],b[(j+1)%k],a[(j+1)%k],a[j]];q([l[0] for l in L_],[l[1] for l in L_])
    q([l[0] for l in P[0]],[l[1] for l in P[0]])
def onden(ad,x,y,z,H,prof,arka,yan='krom',v0=0.,v1=1.):      # prof: (v, y): öne (-Y) bakan yüzün profili; yanlar ve arka düz
    W=GR[ad]['oran']*H;R9=[]
    for v,yo in prof: l,r=sil(ad,min(max(v,.006),.994));R9.append((x+(l-.5)*W,x+(r-.5)*W,y+yo,z+(1-v)*H,v,l,r))
    for a,b in zip(R9,R9[1:]):
        q([(b[0],b[2],b[3]),(b[1],b[2],b[3]),(a[1],a[2],a[3]),(a[0],a[2],a[3])],[bol(ad,b[5]+.01,b[4]),bol(ad,b[6]-.01,b[4]),bol(ad,a[6]-.01,a[4]),bol(ad,a[5]+.01,a[4])]);ya=y+arka;u=lambda y_,z_:bol(yan,.5+(y_-y),.9-(z_-z))
        q([(b[1],b[2],b[3]),(b[1],ya,b[3]),(a[1],ya,a[3]),(a[1],a[2],a[3])],[u(b[2],b[3]),u(ya,b[3]),u(ya,a[3]),u(a[2],a[3])]);q([(b[0],ya,b[3]),(b[0],b[2],b[3]),(a[0],a[2],a[3]),(a[0],ya,a[3])],[u(ya,b[3]),u(b[2],b[3]),u(a[2],a[3]),u(ya,a[3])]);q([(b[1],ya,b[3]),(b[0],ya,b[3]),(a[0],ya,a[3]),(a[1],ya,a[3])],[bol(yan,.6,.6),bol(yan,.2,.6),bol(yan,.2,.3),bol(yan,.6,.3)])
    a=R9[0];q([(a[0],a[2],a[3]),(a[1],a[2],a[3]),(a[1],y+arka,a[3]),(a[0],y+arka,a[3])],[bol(yan,.2,.6),bol(yan,.6,.6),bol(yan,.6,.3),bol(yan,.2,.3)])
def tabak(ad,x,y,z,C,fn,a=0.,n=26):      # üstten resim: tabak ve yemek tek yükseklik alanı; kenarı aşağı iner
    c,s=math.cos(a),math.sin(a);HH={}
    def nk(i,j):
        if (i,j) not in HH: u,v=i/n*2-1,j/n*2-1;d=max(abs(u),abs(v),1e-6)/max(math.hypot(u,v),1e-6);u,v=u*d,v*d;r=math.hypot(u,v);h=.006+.010*float(sm(.60,.95,np.float32(r)))-.004*float(sm(.95,1.,np.float32(r)))+fn(u,v);X,Y_=u*C/2,-v*C/2;HH[i,j]=((x+c*X-s*Y_,y+s*X+c*Y_,z+h),bol(ad,.5+u*.496,.5+v*.496))
        return HH[i,j]
    for i in range(n):
        for j in range(n): L_=[nk(i,j+1),nk(i+1,j+1),nk(i+1,j),nk(i,j)];q([l[0] for l in L_],[l[1] for l in L_])
    ke=[(i,n) for i in range(n)]+[(n,j) for j in range(n,0,-1)]+[(i,0) for i in range(n,0,-1)]+[(0,j) for j in range(n)]
    for a_,b_ in zip(ke,ke[1:]+ke[:1]): p,r=nk(*a_)[0],nk(*b_)[0];ic=lambda t_:(x+(t_[0]-x)*.60,y+(t_[1]-y)*.60,z);q([ic(p),ic(r),r,p],[bol('emaye',.4,.6),bol('emaye',.5,.6),bol('emaye',.5,.5),bol('emaye',.4,.5)])
def _burger(u,v): r=math.hypot(u+.07,v+.26)/.57;r2=math.hypot(u-.0,v+.02)/.70;return max(.058*math.sqrt(max(0,1-r*r))**.8 if r<1 else 0,.020*float(sm(1.,.86,np.float32(r2))))
def _turta(u,v):      # dilimin üç köşesi resimden
    P=((-.52,.50),(-.05,-.78),(.78,.0));d=9.
    for (a,b),(c,e) in zip(P,P[1:]+P[:1]): L_=math.hypot(c-a,e-b);d=min(d,((c-a)*(v-b)-(e-b)*(u-a))/L_)
    return .036*float(sm(-.04,.07,np.float32(d)))
def _yum(u,v): return .003*float(sm(.80,.66,np.float32(math.hypot(u+.02,v)/1.)))+max(0,.012*(1-((u-.12)**2+(v+.30)**2)/.034),.012*(1-((u+.33)**2+(v-.12)**2)/.034),.007*float(sm(.10,.05,np.float32(abs((u-.42)*.80+(v-.30)*.60-.0)))) if -.45<(v-.30)-(u-.42)<.9 and u>-.2 and v>-.3 else 0)
def fincan(x,y,z,a=0.):      # ağır lokanta fincanı ve tabağı; kahvenin yüzü resimden
    tor((x,y,z),(0,0,1),[(0,.045),(.004,.050),(.010,.074),(.013,.077),(.012,.070),(.007,.045),(.007,.002)],'emaye',28,False);tor((x,y,z+.006),(0,0,1),[(0,.026),(.004,.030),(.012,.037),(.040,.0415),(.070,.0425),(.0725,.0412),(.071,.0385),(.060,.0370)],'emaye',26,False)
    R9=[(x+.0374*math.cos(2*math.pi*j/22),y+.0374*math.sin(2*math.pi*j/22),z+.066) for j in range(22)];q(R9,[bol('kahve_r',.5+.43*math.cos(2*math.pi*j/22),.5-.43*math.sin(2*math.pi*j/22)) for j in range(22)])
    boru([(x+math.cos(a)*r,y+math.sin(a)*r,z+h) for r,h in((.040,.064),(.058,.062),(.066,.050),(.062,.034),(.040,.026))],.0055,'emaye',8)
def bardak(x,y,z): fincan(x,y,z,.6+(x*7.3)%5)
def pecelik(x,y,z=1.03):
    H=.165;onden('pecete_r',x,y-.055,z-.075 if z>1.05 else z,H,[(.0,.012),(.03,.0),(.965,.0),(1.,.004)],.055)
    n0=len(V);onden('pecete_r',0,-.055,0,H,[(.0,.012),(.03,.0),(.965,.0),(1.,.004)],.055)      # öteki yüz
    for i in range(n0,len(V)): p=V[i];V[i]=(x-p[0],y-p[1],(z-.075 if z>1.05 else z)+p[2])
def soslu(x,y,z,c): donme('ket_r' if c=='kirmizi' else 'har_r',x,y,z,.205,16,20)
TZ_=[0]
def tuzluk(x,y,z): TZ_[0]+=1;donme('tuz_r' if TZ_[0]%2 else 'bib_r',x,y,z,.095,8,16)
def seker(x,y,z): donme('seker_r',x,y,z,.155,18,20)
def kutu3():      # müzik kutusu: yerelde +Y öne bakar; ışık boruları yarım silindir, pencere içeride, seçim tahtası öne çıkık
    G9,H9=.90,1.52;sx=G9/(JX1-JX0);sz=H9/(JY1-JY0);yo=.18
    def yk(X,Y):
        a,b=jtup(np.float32(X),np.float32(Y));a,b=float(a),float(b);h=0.
        if a<1: h=.052*math.sqrt(1-a*a)
        if b<1: h=.036*math.sqrt(1-b*b)
        k9=abs(X-966)
        if 672<=Y<=832 and k9>296: h=.066*math.sqrt(max(0,1-((k9-384)/98)**2))**.7+.010*(int((Y-672)/40)%2==0)
        if 1385<=Y<=1655 and k9>300: h=.058*math.sqrt(max(0,1-((k9-384)/92)**2))**.6
        if Y<345 and k9<125: h=.060
        if Y<642 and math.hypot(X-966,Y-642)<262: h=-.045
        if 1040<Y<1440 and k9<158: h=.006
        return h
    ny,nx=78,56;gy=np.concatenate([JY0+4+(640-JY0-4)*(1-np.cos(np.linspace(0,math.pi/2,33))),np.linspace(640,JY1-3,ny-31)[1:]])
    def en(Y): return math.sqrt(max(456**2-(640-Y)**2,9.)) if Y<640 else 456+18*float((sm(664,672,np.float32(Y))-sm(832,840,np.float32(Y)))+(sm(1378,1388,np.float32(Y))-sm(1655,1662,np.float32(Y))))
    def nk(j,i): Y=gy[j];X=966+en(Y)*math.sin(math.pi/2*(i/nx*2-1))**1 if 0 else 966+en(Y)*(i/nx*2-1);return ((966-X)*sx,yo+yk(X,Y),(JY1-Y)*sz),bol('kutu_r',(X-JX0)/(JX1-JX0),(Y-JY0)/(JY1-JY0))
    ar=lambda p:(p[0],-.30,p[2]);cv=lambda p,b:bol('ceviz',.1+.8*((p[2]*.9+p[0]*.3)%1),b)
    for j in range(ny):
        for i in range(nx): L_=[nk(j,i+1),nk(j,i),nk(j+1,i),nk(j+1,i+1)];q([l[0] for l in L_],[l[1] for l in L_])
        for i,s_ in((0,1),(nx,-1)): p,r=nk(j,i)[0],nk(j+1,i)[0];P=[r,p,ar(p),ar(r)];U_=[cv(r,.1),cv(p,.1),cv(p,.9),cv(r,.9)];q(P[::-1] if s_<0 else P,U_[::-1] if s_<0 else U_)
    p,r=nk(0,0)[0],nk(0,nx)[0];q([p,r,ar(r),ar(p)],[cv(p,.1),cv(r,.1),cv(r,.9),cv(p,.9)])
def kutu_sec():      # seçim tahtası ve para yeri: basılan parça
    G9,H9=.90,1.52;sx=G9/(JX1-JX0);sz=H9/(JY1-JY0);yo=.18
    for x0,y0,x1,y1,d0,d1_ in((692,668,1240,872,.030,.062),(708,872,1224,1022,.050,.046)):
        P=[((966-X)*sx,yo+d,(JY1-Y)*sz) for X,Y,d in((x1,y1,d1_),(x0,y1,d1_),(x0,y0,d0),(x1,y0,d0))];uv=[bol('kutu_r',(X-JX0)/(JX1-JX0),(Y-JY0)/(JY1-JY0)) for X,Y in((x1,y1),(x0,y1),(x0,y0),(x1,y0))];q(P[::-1],uv[::-1])
        for a,b in((0,1),(1,2),(2,3),(3,0)): p,r=P[a],P[b];q([p,r,(r[0],yo-.01,r[2]),(p[0],yo-.01,p[2])],[bol('krom',*w_) for w_ in((.2,.2),(.6,.2),(.6,.4),(.2,.4))])
def kasa_govde(x,y,z):      # üst gövde; çekmece ayrı parçadır (resmin %73-96'sı)
    H=.46;onden('kasa_r',x,y-.20,z,H,[(0,.13),(.012,.115),(.185,.10),(.20,.085),(.26,.055),(.34,.035),(.43,.030),(.56,.020),(.655,.012),(.665,.0),(.728,-.0)],.40);onden('kasa_r',x,y-.20,z,H,[(.955,.0),(1.,.0)],.40)
    W=GR['kasa_r']['oran']*H
    for s_ in(1,-1): ku((x+s_*(W/2-.012),y,z+.074),(.024,.40,.108),'krom')
    ku((x,y,z+.018),(W-.03,.39,.008),'krom')
def kasa_goz():      # çekmece: yerelde ortası sıfır
    H=.46;W=GR['kasa_r']['oran']*H-.052;y0=-.203;z0,z1=-.050,.050;l,r=.055,.945
    q([(-W/2,y0,z0),(W/2,y0,z0),(W/2,y0,z1),(-W/2,y0,z1)],[bol('kasa_r',l,.945),bol('kasa_r',r,.945),bol('kasa_r',r,.742),bol('kasa_r',l,.742)]);ku((0,y0+.007,0),(W,.012,.10),'krom');ku((0,0,-.044),(W,.36,.008),'krom')
    for s_ in(1,-1): ku((s_*(W/2-.004),0,-.012),(.008,.36,.068),'krom')
    ku((0,.18,-.012),(W,.008,.068),'krom');[ku((x_,-.09,-.02),(.006,.17,.05),'siyah') for x_ in(-.09,0,.09)];[ku((x_,.08,-.034),(.065,.14,.010),'kagit') for x_ in(-.135,-.045,.045,.135)]
def mikser(x,y,z):      # iki kulaklı ayak, arkada sütun, yumurta biçimli motor, altında çelik bardak (08 numaralı resme göre)
    yas((x,y+.02,z+.022),(.17,.17,.036),.017,'krom',2,(0,0,.006),2)
    for s_ in(1,-1): tor((x+s_*.062,y-.075,z),(0,0,1),[(0,.013,'siyah'),(.008,.014,'siyah'),(.012,.018,'krom'),(.026,.020,'krom'),(.036,.013,'krom'),(.040,.001,'krom')],'krom',14)
    yas((x,y+.075,z+.19),(.062,.040,.33),.018,'krom',2,(0,0,0),1);yas((x,y+.040,z+.355),(.050,.10,.036),.014,'krom',2,(0,0,0),1)
    tor((x,y,z+.300),(0,0,1),[(0,.022),(.010,.036),(.028,.048),(.050,.0535),(.062,.0545),(.064,.0565),(.074,.0565),(.076,.0545),(.092,.052),(.112,.043),(.126,.030),(.134,.014),(.137,.001)],'krom',26)
    tor((x,y,z+.285),(0,0,1),[(0,.012),(.018,.014)],'krom',12);boru([(x,y,z+.29),(x,y,z+.12)],.0035,'krom',6);tor((x,y,z+.072),(0,0,1),[(0,.030),(.004,.034),(.165,.046),(.168,.048),(.170,.046),(.165,.044),(.012,.032),(.010,.001)],'celik',22,False);tor((x,y,z+.073),(0,0,1),[(0,.033)]*1+[(.0005,.001)],'celik',22,False)
def demlik(x,y,z,a=2.4):      # cam demlik: içinde kahve, çelik bilezik, siyah kulp
    tor((x,y,z),(0,0,1),[(0,.080,'krom'),(.012,.082,'krom'),(.014,.076,'krom')],'krom',22);tor((x,y,z+.016),(0,0,1),[(0,.070),(.020,.083),(.045,.087),(.066,.083),(.067,.001)],'siyah',22)
    tor((x,y,z+.015),(0,0,1),[(0,.074),(.020,.087),(.045,.091),(.075,.086),(.105,.066),(.125,.048)],'cam',22,False);tor((x,y,z+.138),(0,0,1),[(0,.049),(.012,.050),(.014,.054),(.022,.056),(.024,.050),(.028,.001)],'krom',20,False)
    c,s=math.cos(a),math.sin(a);boru([(x+c*.050,y+s*.050,z+.146),(x+c*.110,y+s*.110,z+.148),(x+c*.128,y+s*.128,z+.128),(x+c*.124,y+s*.124,z+.062),(x+c*.110,y+s*.110,z+.050)],.0095,'siyah',8)
def dolap3(x,y):      # cam kapılı içecek dolabı: gerçek boşluk, raf, şişe
    W,D,H=.74,.70,1.96;t_=.05
    for s_ in(1,-1): ku((x+s_*(W/2-t_/2),y,H/2),(t_,D,H),'celik')
    ku((x,y,H-.09),(W-2*t_,D,.18),'celik');ku((x,y,.16),(W-2*t_,D,.32),'celik');q([(x-W/2+t_,y+D/2-t_,.32),(x+W/2-t_,y+D/2-t_,.32),(x+W/2-t_,y+D/2-t_,H-.18),(x-W/2+t_,y+D/2-t_,H-.18)],[bol('emaye',*k_) for k_ in((0,1),(1,1),(1,0),(0,0))]);yf=y-D/2
    for z in(.34,.70,1.06,1.42):
        for j in range(5): boru([(x-W/2+t_,yf+.08+.12*j,z),(x+W/2-t_,yf+.08+.12*j,z)],.004,'krom',5)
        for i in range(6):
            for j in range(2): tor((x-.27+.108*i,yf+.12+.15*j,z+.004),(0,0,1),[(0,.030),(.13,.030),(.18,.013),(.225,.012),(.226,.015,'krom'),(.236,.014,'krom'),(.237,.001,'krom')],('sise0','sise2','sise1','kirmizi')[(i//2+int(z*3))%4],10)
    ku((x,yf-.012,1.76),(W-.02,.03,.05),'krom');ku((x,yf-.012,.36),(W-.02,.03,.05),'krom');[ku((x+s_*(W/2-.03),yf-.012,1.06),(.05,.03,1.45),'krom') for s_ in(1,-1)];ku((x,yf-.012,1.06),(W-.12,.006,1.36),'cam');boru([(x-W/2+.03,yf-.05,.90),(x-W/2+.03,yf-.05,1.25)],.010,'krom',8)
