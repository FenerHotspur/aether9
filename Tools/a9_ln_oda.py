# PORT HALCYON LOKANTASININ İÇİ: ana caddedeki lokanta (SM_KB_Lokanta) kapısından girilir -> Paket/Lokanta/T_LN_Esya.png + /tmp/t/ln.blend
#   python3 Tools/a9_ln_oda.py;  python3 Tools/a9_oda_pisir.py ln pisir     Oda 10,8 x 6,0 x 2,7 m. Eksen kasabanınkidir: +X eve doğru, ön cephe -Y (cadde). Kapı ön duvarda, x = 1,15.
# İç mekân sahibin resmine göredir (Paketler_2612/florida70/asil/05_lokanta_ic.jpg): dama zemin, tezgâh yüzü ve takvimin resmi oradan alınmıştır; yazılar ve markalar bizimdir.
# Müzik kutusu ve kumbaralı telefon sahibin paketinden (isik_rampa/04) biçimce; yazıları bizim. Plaklar oyunun kendi plaklarıdır (Tools/a9_ln_plak.py), çalma A9ExpeditionIndoor.cpp'de.
b0=open('/home/claude/aether9/Tools/a9_br_bar.py',encoding='utf-8').read();i_=b0.index('# ---- kabuk')
exec(b0[:i_].replace("Paket/Bar/","Paket/Lokanta/").replace("T_BA_Esya","T_LN_Esya").replace("HX,HY,ZT=4.7,3.1,2.9","HX,HY,ZT=5.4,3.0,2.7"))
# ---- kendi yüzeyleri (aynı karelerin üstüne)
LI=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/florida70/asil/05_lokanta_ic.jpg').astype('f')
def duzle(P,W,H): return cv2.warpPerspective(LI,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)
def esitle(t,s): o=cv2.GaussianBlur(t,(0,0),s);return t/np.maximum(o,8)*o.mean((0,1))
zp=lambda x,y:(1000+x/1.6,860+y/1.6);t=duzle([zp(866,486),zp(1210,513),zp(1231,813),zp(771,772)],508,1016)                           # 2 x 4 gerçek karo, aşınmış
AK_=int(sum(t[j*254:j*254+254,i*254:i*254+254].mean()*(1 if (i+j)%2 else -1) for j in range(4) for i in range(2))>0)
for j in range(4):
    for i in range(2): a=t[j*254:j*254+254,i*254:i*254+254];kr_m=np.float32((128,156,170)) if (i+j)%2==AK_ else np.float32((44,44,44));b_=cv2.GaussianBlur(a,(0,0),50);t[j*254:j*254+254,i*254:i*254+254]=np.clip(a/np.maximum(b_,8),.4,1.9)*kr_m
kr=np.transpose(t,(1,0,2))[:,:,:].copy();kr=cv2.addWeighted(kr,1.35,cv2.GaussianBlur(kr,(0,0),2.),-.35,0)
yuzey('karo',2560,1536,1016,508,kr,92)
def kare(c,n,d=508,g=.80):                                                            # küçük seramik
    t=np.float32(c[::-1])[None,None]*(1+.03*ncd(d,d,50))[...,None]*np.ones((d,d,1),'f');s=d//n
    for j in range(n):
        for i in range(n): t[j*s:j*s+s,i*s:i*s+s]*=1+.035*rg.normal();t[j*s:j*s+3]*=g;t[:,i*s:i*s+3]*=g
    return t
ad_=np.float32((166,186,172))[None,None]                                               # adaçayı yeşili boya, dibinde el ve süpürge izi
for ad,x_,y_,k_ in(('briket_a',2,1382,.93),('briket_b',514,1382,.93),('briket',2,446,1.)): yuzey(ad,x_,y_,508,508,ad_*k_*(1+.030*ncd(508,508,60)+.016*ncd(508,508,1.6)+.020*ncd(508,508,9))[...,None],176)
yy_,xx_=np.mgrid[0:N,0:N].astype('f');u_=(xx_+yy_)%84.67;v_=(xx_-yy_)%84.67;d_=np.minimum(np.minimum(u_,84.67-u_),np.minimum(v_,84.67-v_));cl=np.float32((184,186,184))[None,None]*(.84+.17*np.clip(d_/26,0,1)+.03*ncd(N,N,60))[...,None];yuzey('lambri',514,446,N,N,cl,64)      # kapitone çelik
b_=esitle(LI[1130:1290,500:752].copy(),16);b_=cv2.resize(b_,(508,323),interpolation=cv2.INTER_CUBIC);b_=np.vstack([b_,b_[::-1]])[:508];tz=np.clip((b_-b_.mean((0,1)))*1.25+np.float32((150,160,162)),40,240)      # benekli gri formika: resmin tezgâhı
yuzey('tezgah',1026,446,N,N,tz,80)
def tahta_(d,e,k):                                                                    # siyah oluklu tahta, takılan beyaz plastik harfler; birkaç harfi eksik
    [d.line([0,y,800,y],fill=(34,35,36),width=2) for y in range(4,240,7)];d.line([400,0,400,240],fill=(120,124,122),width=3)
    for i,L in enumerate(((('HAMBURGER','45'),('HOT DOG','30'),('COFFEE','10'),('SLICE OF PIE','25'),('T-MINUS BREAKFAST','85')),(('DAILY SPECIAL:',''),('MEATLOAF','95'),('SPLASHDOWN CHOWDER','40'),('GROUPER SAND ICH','75'),('MOON PIE, IN SEASON','20')))):
        for j,(a,p) in enumerate(L): d.text((18+402*i,28+45*j),a,font=Fk(34),fill=(238,238,230),anchor='lm');d.text((386+402*i,28+45*j),p,font=Fk(34),fill=(238,238,230),anchor='rm')
cizim('tabela',1300,960,800,240,(20,21,22),tahta_,150)
def takvim(d,e,k):
    d.rectangle([0,176,260,340],fill=(238,234,220));d.text((130,190),'JULY 1969',font=Fk(25),fill=(40,60,96),anchor='mm');[d.text((22+36*i,210),g,font=Fk(13),fill=(150,40,34) if i in(0,6) else (60,60,64),anchor='mm') for i,g in enumerate('SMTWTFS')]
    for g in range(1,32): c=(g+1)%7;r_=(g+1)//7;x,y=22+36*c,228+23*r_;d.text((x,y),str(g),font=Fk(19),fill=(170,40,34) if c in(0,6) else (34,34,38),anchor='mm');g==16 and d.ellipse([x-13,y-11,x+13,y+11],outline=(190,40,30),width=2)
def secici(d,e,k):                                                                    # müzik kutusunun seçim tahtası: oyunun üç plağı ve kalabalık olsun diye değil, okunan şeritler
    d.rectangle([0,0,470,300],fill=(204,206,200))
    S=(('A1','TIDE TABLE','The Low Causeway'),('A2','SLOW ORBIT','Mae & the Meridians'),('A3','PORCHLIGHT BOSSA','The Night Shift Four'),('B1','(out of order)','since Tuesday'),('B2','(out of order)','so is B1'),('B3','SILENCE, 3 MIN','by request of the cook'))
    for i,(n_,a,b_) in enumerate(S):
        x=14+226*(i//3);y=12+92*(i%3);d.rectangle([x,y,x+214,y+82],fill=(240,236,218),outline=(170,40,34),width=3);d.rectangle([x,y+36,x+214,y+46],fill=(196,44,36));d.text((x+107,y+20),a,font=Fk(26),fill=(30,30,34),anchor='mm');d.text((x+107,y+64),b_,font=GA(17),fill=(60,60,66),anchor='mm');d.text((x+8,y+41),n_,font=Fk(16),fill=(250,240,220),anchor='lm')
cizim('pano',3348,0,470,300,(204,206,200),secici,26)
def ilan(d,e,k):                                                                      # kasanın yanındaki el yazısı kâğıtlar
    r=np.random.default_rng(9)
    for i,(s,a) in enumerate((('CREW EATS FREE','until they come back. Then too.'),('ROOF SEATS','launch day. Bring own chair'),('LOST: ONE DOG','answers to Vostok'),('HELP WANTED','must like people. or pie'),('BUS TO CAUSEWAY','5 am. It will be full'),('THOMAS M.','you left your hat')) ):
        x,y=10+204*(i%3),12+162*(i//3);w=int(r.integers(180,196));d.rectangle([x,y,x+w,y+146],fill=((240,234,214),(246,234,168),(224,234,238))[(i+i//3)%3]);d.text((x+w/2,y+30),s,font=Fk(25),fill=(150,40,34) if i%2==0 else (36,44,60),anchor='mm');L=a.split();m=len(L)//2+1;[d.text((x+w/2,y+72+26*j),t,font=GA(19),fill=(50,50,58),anchor='mm') for j,t in enumerate((' '.join(L[:m]),' '.join(L[m:])))];d.rectangle([x+w/2-16,y-6,x+w/2+16,y+8],fill=(214,206,170))
cizim('harita',2724,0,620,340,(206,226,220),ilan,190)
def izg(d,e,k): [d.line([x,0,x-60,340],fill=(150,130,96) if (x//7)%2 else (96,78,54),width=3) for x in range(0,340,7)];[d.line([0,y,260,y],fill=(120,100,70),width=1) for y in range(0,340,6)]
cizim('fiyat',2104,960,260,340,(120,98,66),izg,200)                                      # hoparlör kumaşı
def plk(d,e,k): d.ellipse([2,2,197,197],fill=(16,16,17));[d.ellipse([r_,r_,199-r_,199-r_],outline=(40,40,42)) for r_ in range(8,62,5)];d.ellipse([62,62,137,137],fill=(196,60,44));d.ellipse([92,92,107,107],fill=(210,205,190));d.text((100,78),'HALCYON',font=Fk(15),fill=(240,230,210),anchor='mm')
cizim('altlik',3140,960,200,200,(178,150,96),plk,90)
for i,(ad,c,p) in enumerate((('yesil_',(72,156,158),84),('sari_',(222,178,74),120))): koy(ad,c,(3+i)*254,1808,250,208,p,.02,.05,None)
yuzey('tavan',2050,446,N,N,A[446:446+N,2050:2050+N,:3].astype('f')*np.float32((1.42,1.28,1.18)),220)
t_=duzle([(202,114),(341,152),(346,300),(207,272)],260,176);cizim('takvim',2380,1084,260,340,(238,234,220),takvim,200);x_,y_=Y['takvim'][:2];A[y_:y_+176,x_:x_+260,:3]=np.clip(t_,0,255)
cv2.imwrite(K+'T_LN_Esya.png',A[:2048])
exec(b0[i_:b0.index("dose_('karo'")])
# ---- kabuk: taban, tavan, pencereli ön duvar
W0,W1,DK=.92,2.22,1.15                                                                # pencere alt ve üst, kapının ortası
dose_('karo',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,1.2,.6);izgara('tavan',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,1.2)
def duvar(o,u,L,z0=0,z1=ZT):
    o=np.array(o,float)
    for ad,a,b_,h_ in(('briket_a',0,1.0,1.0),('briket',1.0,ZT,1.7)):
        lo,hi=max(a,z0),min(b_,z1)
        if hi>lo+.001: dose_(ad,o+(0,0,lo),u,(0,0,1),L,hi-lo,1.0 if ad=='briket_a' else 1.7,h_)
duvar((HX,HY,0),(-1,0,0),2*HX);duvar((HX,-HY,0),(0,1,0),2*HY)                              # arka, sağ
SP=((-HX+.25,-.15),(2.25,HX-.25));x=-HX                                               # ön cephenin gözleri
for a,b_ in((-HX+.25,-.15),(DK-.55,DK+.55),(2.25,HX-.25)):
    duvar((x,-HY,0),(1,0,0),a-x);
    if a==DK-.55: duvar((a,-HY,0),(1,0,0),b_-a,2.16)
    else: duvar((a,-HY,0),(1,0,0),b_-a,0,W0);duvar((a,-HY,0),(1,0,0),b_-a,W1)
    x=b_
duvar((x,-HY,0),(1,0,0),HX-x)
duvar((-HX,HY,0),(0,-1,0),3.9);duvar((-HX,-.9,0),(0,-1,0),1.85,0,W0);duvar((-HX,-.9,0),(0,-1,0),1.85,W1);duvar((-HX,-2.75,0),(0,-1,0),.25)      # sol: ön köşede yan pencere
for a,b_ in SP:                                                                        # çelik doğramalar ve denizlik
    n=max(1,round((b_-a)/1.62))
    for i in range(n+1): ku((a+(b_-a)*i/n,-HY-.05,(W0+W1)/2),(.06,.10,W1-W0),'celik')
    ku(((a+b_)/2,-HY-.05,W1),(b_-a,.10,.06),'celik');ku(((a+b_)/2,-HY-.02,W0-.01),(b_-a+.06,.22,.04),'celik');ku(((a+b_)/2,-HY-.05,W0+.86),(b_-a,.05,.035),'celik')
for y in(-.9,-1.825,-2.75): ku((-HX-.05,y,(W0+W1)/2),(.10,.06,W1-W0),'celik')
ku((-HX-.05,-1.825,W1),(.10,1.85,.06),'celik');ku((-HX-.02,-1.825,W0-.01),(.22,1.9,.04),'celik')
for s in(-1,1): ku((DK+s*.53,-HY-.04,1.08),(.06,.12,2.16),'celik')
ku((DK,-HY-.04,2.14),(1.12,.12,.06),'celik')
for x_ in(-.44,.44): ku((DK+x_,-HY-.05,1.05),(.09,.05,2.05),'beyaz')                         # camlı kapı: çerçeve, itme çubuğu
ku((DK,-HY-.05,.16),(.88,.05,.30),'celik');ku((DK,-HY-.05,2.02),(.88,.05,.10),'beyaz');boru([(DK-.42,-HY-.005,1.02),(DK+.42,-HY+.0,1.02)],.017,'celik',8);res('cikis',[(DK+.20,-HY+.012,2.24),(DK-.20,-HY+.012,2.24),(DK-.20,-HY+.012,2.39),(DK+.20,-HY+.012,2.39)][::-1] if 0 else [(DK-.20,-HY+.012,2.24),(DK+.20,-HY+.012,2.24),(DK+.20,-HY+.012,2.39),(DK-.20,-HY+.012,2.39)][::1] if 0 else [(DK+.20,-HY+.012,2.24),(DK-.20,-HY+.012,2.24),(DK-.20,-HY+.012,2.39),(DK+.20,-HY+.012,2.39)])
for o,u,L in(((HX,HY-.012,0),(-1,0,0),2*HX),((HX-.012,-HY,0),(0,1,0),2*HY),((-HX+.012,HY,0),(0,-1,0),2*HY),((-HX,-HY+.012,0),(1,0,0),HX+DK-.55),((DK+.55,-HY+.012,0),(1,0,0),HX-DK-.55)): dose_('supurgelik',o,u,(0,0,1),L,.12,1.5,.12)
for z in(): ku((0,HY-.012,z),(2*HX,.02,.018),'celik');ku((HX-.012,0,z),(.02,2*HY,.018),'celik');ku((-HX+.012,1.05,z),(.02,3.9,.018),'celik')
q([(-.3,-1.3,ZT-.004),(.3,-1.3,ZT-.004),(.3,-1.9,ZT-.004),(-.3,-1.9,ZT-.004)],[bol('menfez',*t) for t in((0,0),(1,0),(1,1),(0,1))])
# ---- arka tezgâh, mutfak penceresi, levhalar
CX0,CX1=-4.7,3.7
ku(((CX0+CX1)/2,HY-.30,.45),(CX1-CX0,.60,.90),'celik');ku(((CX0+CX1)/2,HY-.31,.915),(CX1-CX0+.04,.64,.04),'celik')
for i in range(12): ku((CX0+.35+.70*i,HY-.608,.46),(.64,.014,.72),'gri');ku((CX0+.35+.70*i,HY-.622,.76),(.20,.018,.018),'celik')
dose_('lambri',(CX1+.1,HY-.010,.94),(-1,0,0),(0,0,1),CX1-CX0+.2,.86,.86,.86);dose_('celik',(CX1+.1,HY-.010,1.80),(-1,0,0),(0,0,1),CX1-CX0+.2,ZT-1.80,1.2,.9);ku(((CX0+CX1)/2,HY-.016,1.80),(CX1-CX0+.2,.014,.022),'celik');[ku((CX0-.05+.105*i,HY-.013,2.25),(.010,.008,.88),'gri') for i in range(82)]
ku((2.45,HY-.33,.955),(1.05,.62,.05),'siyah');ku((2.45,HY-.05,1.10),(1.05,.05,.30),'celik');[ku((2.45,HY-.645,.80),(1.05,.03,.12),'celik')];[tor((2.05+.16*i,HY-.665,.80),(0,-1,0),[(0,.025),(.025,.022),(.026,.001)],'siyah',10) for i in range(6)];[tor((2.2+.42*i,HY-.36,.98),(0,0,1),[(0,.11),(.13,.115),(.135,.12),(.12,.10)],'celik',18) for i in range(2)];ku((2.45,HY-.30,1.98),(1.15,.60,.30),'celik')      # ızgara ve davlumbaz
def ast(ad,x,w,z,h): ku((x,HY-.02,z+h/2),(w+.06,.03,h+.06),'celik');res(ad,[(x-w/2,HY-.038,z),(x+w/2,HY-.038,z),(x+w/2,HY-.038,z+h),(x-w/2,HY-.038,z+h)])
ast('tabela',-1.55,2.3,1.86,.69);ast('saat',.45,.40,2.10,.40);q([(-3.67,HY-.03,1.62),(-3.15,HY-.03,1.62),(-3.15,HY-.03,2.30),(-3.67,HY-.03,2.30)],[bol('takvim',*t) for t in((0,1),(1,1),(1,0),(0,0))])
ku((.35,HY-.17,1.52),(1.5,.30,.02),'celik');[ku((x,HY-.15,1.46),(.02,.24,.12),'celik') for x in(-.35,1.05)]
for x,n_ in((-.22,9),(.02,4),(.22,7),(.44,8),(.66,5),(.90,7)): [tor((x,HY-.17,1.531+.013*i),(0,0,1),[(0,.05),(.010,.10),(.013,.10),(.006,.045)],'beyaz',16) for i in range(n_)]
for i in range(5): ku((-.15+.24*i,HY-.325,1.455),(.06,.003,.11),'kagit')
# arka tezgâhın eşyası: kahve kazanı, iki demlik, süt karıştırıcı, bardak dizisi, tost makinesi, turta kubbesi
def kazan(x):
    for d_ in(-.20,.20): tor((x+d_,HY-.30,.935),(0,0,1),[(0,.15),(.02,.16),(.52,.16),(.56,.13),(.60,.03),(.64,.02,'siyah'),(.65,.002)],'celik',22);boru([(x+d_,HY-.47,1.06),(x+d_,HY-.53,1.05),(x+d_,HY-.53,1.00)],.012,'siyah',6);tor((x+d_,HY-.468,1.22),(0,-1,0),[(0,.012),(.006,.012),(.007,.001)],'cam',8)
kazan(-3.9)
for x in(-3.15,-2.85): tor((x,HY-.34,.935),(0,0,1),[(0,.09,'gri'),(.03,.09,'gri'),(.031,.075,'kahve'),(.10,.085,'kahve'),(.101,.084,'cam'),(.15,.055,'cam'),(.18,.05,'siyah'),(.195,.05),(.196,.002)],'cam',16);boru([(x-.07,HY-.38,1.09),(x-.15,HY-.42,1.07),(x-.14,HY-.42,.99)],.011,'siyah',6)
for x in(-2.35,-2.12): ku((x,HY-.30,.96),(.15,.20,.05),'gri');ku((x,HY-.22,1.14),(.07,.06,.34),'gri');ku((x,HY-.29,1.33),(.10,.20,.09),'gri');tor((x,HY-.35,.985),(0,0,1),[(0,.035),(.17,.050),(.17,.047),(.02,.032)],'celik',14);boru([(x,HY-.35,1.29),(x,HY-.35,1.05)],.005,'celik',5)
ku((-1.55,HY-.30,1.03),(.30,.18,.19),'celik');[ku((-1.55+d_,HY-.30,1.127),(.03,.14,.006),'siyah') for d_ in(-.09,-.03,.03,.09)]
for i in range(9): tor((-1.1+.105*(i%5),HY-.24-.12*(i//5),.935),(0,0,1),[(0,.030),(.12,.040),(.12,.037),(.01,.028)],'cam',12)
for i in range(4): tor((-.45,HY-.32,.935+.018*i),(0,0,1),[(0,.06),(.012,.125),(.016,.125),(.008,.05)],'beyaz',20)
for i in range(6): bardak(.05+.11*(i%3),HY-.24-.12*(i//3),.935)
def turta(x,y,z,c,dil): 
    tor((x,y,z),(0,0,1),[(0,.05,'celik'),(.10,.02,'celik'),(.11,.15,'celik'),(.115,.15,'celik')],'celik',20);n=dil
    P_=[(.13*math.cos(a),.13*math.sin(a)) for a in np.linspace(0,5.3,14)]
    for a,b_ in zip(P_[:-1],P_[1:]): q([(x,y,z+.165),(x+a[0],y+a[1],z+.165),(x+b_[0],y+b_[1],z+.165)],[bol(c,.5,.5),bol(c,.2,.2),bol(c,.8,.2)]);q([(x+a[0],y+a[1],z+.118),(x+b_[0],y+b_[1],z+.118),(x+b_[0]*1.05,y+b_[1]*1.05,z+.17),(x+a[0]*1.05,y+a[1]*1.05,z+.17)],[bol('mantar',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for a in(P_[0],P_[-1]): P=[(x,y,z+.118),(x+a[0],y+a[1],z+.118),(x+a[0],y+a[1],z+.165),(x,y,z+.165)];q(P,[bol(c,.5,.5)]*4);q(P[::-1],[bol(c,.5,.5)]*4)
# ---- asıl tezgâh ve tabureler
TY0,TY1=.62,1.22;TX0,TX1=-4.6,3.4
ku(((TX0+TX1)/2,(TY0+TY1)/2+.06,.48),(TX1-TX0-.10,TY1-TY0-.14,.96),'beyaz');dose_('tezgah',(TX0+.05,TY0+.128,.14),(1,0,0),(0,0,1),TX1-TX0-.10,.84,.84,.84);ku(((TX0+TX1)/2,TY0+.12,.07),(TX1-TX0-.12,.03,.14),'siyah')
n=10
for i in range(n): a,b_=TX0+(TX1-TX0)*i/n,TX0+(TX1-TX0)*(i+1)/n;q([(a,TY0,1.03),(b_,TY0,1.03),(b_,TY1,1.03),(a,TY1,1.03)],[bol('tezgah',*t) for t in((0,1),(1,1),(1,.25),(0,.25))]);q([(a,TY1,.98),(b_,TY1,.98),(b_,TY0,.98),(a,TY0,.98)],[bol('gri',*t) for t in((0,1),(1,1),(1,0),(0,0))])
for z in(.985,1.004,1.023): ku(((TX0+TX1)/2,TY0-.004,z),(TX1-TX0+.02,.016,.013),'celik');[ku((x,(TY0+TY1)/2,z),(.016,TY1-TY0+.01,.013),'celik') for x in(TX0-.004,TX1+.004)];ku(((TX0+TX1)/2,TY1+.004,z),(TX1-TX0+.02,.016,.013),'celik')
boru([(TX0+.1,TY0+.02,.20),(TX1-.1,TY0+.02,.20)],.022,'celik',8);[boru([(x,TY0+.02,.20),(x,TY0+.13,.20)],.014,'celik',6) for x in np.arange(TX0+.4,TX1,1.2)]
def tabure_():
    tor((0,0,0),(0,0,1),[(0,.19),(.02,.18),(.06,.06),(.08,.042),(.62,.042),(.64,.10)],'celik',20);tor((0,0,.64),(0,0,1),[(0,.175,'celik'),(.05,.185,'celik'),(.052,.180),(.10,.175),(.118,.13),(.122,.002)],'deri',24)
TB=[-4.0+1.02*i for i in range(7)]
for x in TB: yer(tabure_,x,.20)
def pecelik(x,y,z=1.03): ku((x,y,z+.075),(.10,.12,.15),'celik');[ku((x,y+s*.061,z+.08),(.06,.004,.10),'beyaz') for s in(1,-1)]
def soslu(x,y,z,c): tor((x,y,z),(0,0,1),[(0,.030),(.12,.030),(.15,.012),(.19,.004,'beyaz'),(.191,.001)],c,12)
def tuzluk(x,y,z): tor((x,y,z),(0,0,1),[(0,.018,'cam'),(.055,.016,'cam'),(.058,.018,'celik'),(.075,.012,'celik'),(.076,.001)],'cam',10)
def seker(x,y,z): tor((x,y,z),(0,0,1),[(0,.036,'beyaz'),(.08,.036,'beyaz'),(.081,.036,'cam'),(.12,.034,'cam'),(.121,.036,'celik'),(.145,.02,'celik'),(.146,.001)],'cam',12)
for x in(-3.5,-1.45,.6,2.45): pecelik(x,1.08);soslu(x+.12,1.10,1.03,'kirmizi');soslu(x+.20,1.08,1.03,'sari_');tuzluk(x-.11,1.10,1.03);tuzluk(x-.16,1.06,1.03);seker(x-.23,1.10,1.03)
bardak(-2.98,.80,1.03);kul(-.93,.86,1.031);bardak(.08,.82,1.03);tor((1.10,.84,1.03),(0,0,1),[(0,.05),(.010,.105),(.014,.105),(.007,.05)],'beyaz',20);ku((1.10,.84,1.05),(.09,.05,.02),'sari_')
# kasa: pirinç düğmeli, tezgâhın kapı ucunda; yanında naneler ve bir kavanoz bozukluk
ku((3.02,.95,1.14),(.36,.38,.22),'gri');ku((3.02,.84,1.28),(.34,.14,.14),'gri',np.array(((1,0,0),(0,.90,-.43),(0,.43,.90))));ku((3.02,1.02,1.36),(.30,.12,.12),'gri');ku((3.02,.958,1.37),(.22,.012,.07),'beyaz');[tor((2.90+.06*i,.765+.0*j,1.235+.045*j),(0,-1,.45),[(0,.013),(.012,.013),(.013,.001)],'beyaz' if j else 'kirmizi',8) for i in range(5) for j in range(3)]
tor((2.62,.80,1.03),(0,0,1),[(0,.05,'pirinc'),(.05,.055,'pirinc'),(.051,.055,'cam'),(.14,.055,'cam'),(.141,.058,'celik'),(.155,.002,'celik')],'cam',14)
# ---- caddeye bakan bölmeler: ikişer koltuk, aralarında masa
def koltuk_(x,yon):                                                                   # yon +1: +X'e bakar
    y0,y1=-HY+.03,-1.80;ym=(y0+y1)/2;L=y1-y0
    ku((x,ym,.20),(.46,L-.04,.40),'siyah');ku((x+yon*.02,ym,.44),(.52,L,.12),'deri');ku((x-yon*.22,ym,.78),(.12,L,.62),'deri')
    for k_ in(1,-1): X_=x-yon*.22+k_*.0615;P=[(X_,ym-.34,1.075),(X_,ym+.34,1.075),(X_,ym+.17,.66),(X_,ym-.17,.66)];u=[bol('yesil_',.5,.5)]*4;q(P if k_>0 else P[::-1],u)      # sırtta turkuaz kama
    ku((x-yon*.22,ym,1.10),(.13,L,.03),'deri');ku((x-yon*.22,y1+.008,.62),(.13,.016,.94),'celik')
def bolme(x):
    koltuk_(x-.80,1);koltuk_(x+.80,-1);y0,y1=-HY+.05,-1.86
    ku((x,(y0+y1)/2,.735),(.72,y1-y0,.03),'gri');q([(x-.36,y0,.7515),(x+.36,y0,.7515),(x+.36,y1,.7515),(x-.36,y1,.7515)],[bol('tezgah',*t) for t in((0,1),(.7,1),(.7,0),(0,0))]);[ku((x+s*.364,(y0+y1)/2,.735),(.012,y1-y0,.045),'celik') for s in(-1,1)];ku((x,y1+.004,.735),(.735,.012,.045),'celik')
    tor((x,-2.25,0),(0,0,1),[(0,.22),(.02,.20),(.05,.04),(.70,.04),(.72,.14)],'celik',16);pecelik(x-.10,-2.84,.752);soslu(x+.02,-2.86,.752,'kirmizi');tuzluk(x+.10,-2.85,.752);tuzluk(x+.15,-2.85,.752);seker(x+.23,-2.85,.752)
BX=(-4.05,-1.62,3.75)
for x in BX: bolme(x)
kul(-4.22,-2.1,.752);bardak(-3.92,-2.35,.752);bardak(3.62,-2.2,.752);bardak(3.95,-2.45,.752);tor((-1.75,-2.3,.752),(0,0,1),[(0,.05),(.010,.115),(.014,.115),(.007,.05)],'beyaz',20)
ku((3.78,-2.05,.756),(.20,.28,.006),'kagit');ku((-1.45,-2.15,.756),(.21,.16,.005),'kagit')
# ---- müzik kutusu: sağ duvarda, odaya (-X) bakar. Ön yüzü M'dir
MX_,MY_=HX-.36,-.55
def kutu_():                                                                           # yerel: +Y öne bakar, x sağ; döndürülüp konur
    g,d_=.86,.62
    ku((0,-.02,.06),(g-.06,d_-.10,.12),'gri');ku((0,-.02,.46),(g-.04,d_-.06,.70),'ceviz')
    for s in(-1,1): ku((s*(g/2-.02),0,.62),(.045,d_,1.04),'celik');ku((s*(g/2-.045),-.10,1.28),(.03,d_-.20,.40),'ceviz')
    ku((0,d_/2-.045,.45),(g-.09,.02,.62),'siyah');res('fiyat',[(g/2-.10,d_/2-.033,.16),(-g/2+.10,d_/2-.033,.16),(-g/2+.10,d_/2-.033,.74),(g/2-.10,d_/2-.033,.74)]);[ku((x,d_/2-.026,.45),(.018,.014,.60),'celik') for x in(-.14,.14)];[ku((0,d_/2-.022,z),(g-.10,.02,.03),'celik') for z in(.145,.755)]
    P=[(.38,d_/2+.01,.80),(-.38,d_/2+.01,.80),(-.38,d_/2-.12,1.04),(.38,d_/2-.12,1.04)];res('pano',P);ku((0,d_/2+.015,.785),(g,.05,.05),'celik');ku((0,d_/2-.13,1.06),(g,.05,.04),'celik')
    for i in range(10): ku((-.27+.06*i,d_/2+.045,.79),(.035,.02,.022),'beyaz' if i%2 else 'kirmizi')
    ku((0,-d_/2+.06,1.28),(g-.10,.03,.42),'sari_');[ku((-.33+.06*i,-d_/2+.078,1.28),(.012,.010,.40),'isik') for i in range(12)]                      # içi aydınlık
    ku((0,-.06,1.08),(g-.08,d_-.18,.02),'celik');tor((-.06,-.04,1.09),(0,0,1),[(0,.17),(.02,.17),(.021,.165,'siyah')],'gri',24);q([(-.06+.16*s,-.04+.16*t_,1.1115) for s,t_ in((-1,-1),(1,-1),(1,1),(-1,1))],[bol('altlik',*t) for t in((0,1),(1,1),(1,0),(0,0))]);boru([(.26,-.18,1.10),(.26,-.18,1.17),(.06,.02,1.135)],.010,'celik',6);ku((.06,.02,1.125),(.03,.05,.02),'beyaz')
    A_=[(-.18+.40*math.cos(a)*.62,1.08+.44*math.sin(a)) for a in np.linspace(0,1.57,8)]
    for s in(-1,1): boru([(s*(g/2-.03),d_/2-.12-(1-math.cos(a))*.34,1.06+.42*math.sin(a)) for a in np.linspace(0,1.57,8)]+[(s*(g/2-.03),-d_/2+.05,1.48)],.018,'celik',7)
    ku((0,-.13,1.485),(g-.02,.30,.02),'celik')
yer(kutu_,MX_,MY_,0,math.pi/2)
# ---- kumbaralı telefon: sağ duvarda, arkada; altında rehber
def ankes():
    ku((0,.07,1.36),(.20,.14,.50),'siyah');ku((0,.145,1.42),(.17,.012,.34),'celik');tor((-.01,.152,1.40),(0,1,0),[(0,.055,'siyah'),(.010,.052,'siyah'),(.011,.026,'beyaz'),(.012,.001,'beyaz')],'siyah',18);[tor((-.01+.038*math.cos(a),.164,1.40+.038*math.sin(a)),(0,1,0),[(0,.008),(.001,.007)],'beyaz',8) for a in np.arange(.5,5.8,.53)]
    ku((-.04,.152,1.55),(.05,.012,.03),'siyah');ku((.05,.152,1.55),(.03,.012,.03),'gri');ku((0,.148,1.19),(.12,.012,.10),'celik')
    boru([(.115,.19,1.47),(.115,.205,1.38),(.115,.19,1.29)],.018,'siyah',8);[tor((.115,.175,z),(0,1,0),[(0,.030),(.035,.028),(.036,.001)],'siyah',12) for z in(1.475,1.285)]
    boru([(.115,.18,1.26),(.12,.16,1.02),(.02,.15,.90),(-.08,.14,1.02),(-.09,.12,1.15)],.006,'celik',6);ku((0,.16,.86),(.34,.30,.03),'ceviz');ku((.02,.17,.89),(.22,.27,.035),'sari_')
yer(ankes,HX,1.15,0,math.pi/2);
# ilanlar, resimler, askılık
def sag(ad,y,w,z,h): ku((HX-.012,y,z+h/2),(.02,w+.05,h+.05),'ceviz');res(ad,[(HX-.025,y-w/2,z),(HX-.025,y+w/2,z),(HX-.025,y+w/2,z+h),(HX-.025,y-w/2,z+h)][::-1] if 0 else [(HX-.025,y+w/2,z),(HX-.025,y-w/2,z),(HX-.025,y-w/2,z+h),(HX-.025,y+w/2,z+h)])
def sol(ad,y,w,z,h): ku((-HX+.012,y,z+h/2),(.02,w+.05,h+.05),'ceviz');res(ad,[(-HX+.025,y-w/2,z),(-HX+.025,y+w/2,z),(-HX+.025,y+w/2,z+h),(-HX+.025,y-w/2,z+h)])
sag('harita',2.05,1.20,1.42,.66);sag('cizim0',-2.05,.70,1.45,.51);sag('cizim3',-.55,.60,1.72,.44);sol('cizim1',.10,.74,1.45,.54);sol('cizim2',1.15,.74,1.45,.54)
tor((4.72,-2.6+0,0),(0,0,1),[(0,.0)],'celik',3) if 0 else None
tor((2.02,-2.72,0),(0,0,1),[(0,.17),(.03,.16),(.04,.02),(1.72,.016),(1.76,.03),(1.78,.003)],'celik',14);[boru([(2.02,-2.72,1.62),(2.02+.10*math.cos(a),-2.72+.10*math.sin(a),1.66),(2.02+.14*math.cos(a),-2.72+.14*math.sin(a),1.74)],.009,'celik',5) for a in(.4,1.97,3.54,5.1)];tor((2.02+.13,-2.66,1.70),(0,0,1),[(0,.15,'gri'),(.012,.15),(.02,.09),(.11,.08),(.12,.002)],'gri',16)      # Thomas'ın unuttuğu şapka
# ---- lambalar: tezgâhın üstünde emaye çanlar, bölmelerin üstünde süt camı küreler
ISK=[]
for x,y in((-3.4,.35),(-.6,.35),(2.2,.35),(-2.6,-1.55),(3.0,-1.55)):                     # çift tüplü açık floresan
    ku((x,y,ZT-.05),(1.30,.16,.07),'beyaz');[boru([(x-.60,y+o,ZT-.115),(x+.60,y+o,ZT-.115)],.019,'isik',8) for o in(-.05,.05)];[ku((x+s_*.62,y,ZT-.11),(.03,.17,.07),'beyaz') for s_ in(-1,1)]
    ISK+=[(x-.32,y,ZT-.17,.5),(x+.32,y,ZT-.17,.5)]
def stor(a,b_,y,yan_=0):                                                               # ahşap jaluzi: üçte biri inik, altta toplanmış
    P=lambda c,z:(c,y,z) if not yan_ else (y,c,z);B_=lambda L,k,h:(L,k,h) if not yan_ else (k,L,h);m=(a+b_)/2;L=b_-a-.04
    ku(P(m,W1-.02),B_(L,.06,.05),'kagit');[ku(P(m,W1-.075-.042*i),B_(L,.036,.005),'kagit') for i in range(9)];ku(P(m,W1-.475),B_(L,.045,.07),'ahsap');[ku(P(a+(b_-a)*t,W1-.25),B_(.018,.040,.44),'kagit') for t in(.12,.5,.88)]
for a,b_ in SP:
    n_=max(1,round((b_-a)/1.62));[stor(a+(b_-a)*i/n_,a+(b_-a)*(i+1)/n_,-HY+.035) for i in range(n_)]
for a,b_ in((-2.75,-1.825),(-1.825,-.9)): stor(a,b_,-HX+.035,1)
# buzdolabı ve ızgara: arka tezgâhın sağ ucu; çelik turta dolabı tezgâhın üstünde
ku((4.25,HY-.36,.98),(.74,.70,1.96),'celik');ku((4.25,HY-.715,1.10),(.62,.012,1.50),'cam');[ku((4.25,HY-.725,z),(.60,.02,.018),'celik') for z in(.55,.90,1.25,1.60)];ku((3.93,HY-.74,1.1),(.025,.04,.5),'celik')
for k_,z in enumerate((.56,.91,1.26,1.61)): [tor((4.02+.085*i,HY-.70,z),(0,0,1),[(0,.026),(.12,.026),(.16,.011),(.20,.011),(.201,.001)],('sise0','sise2','sise1','kirmizi')[(i//2+k_)%4],8) for i in range(6)]
def dolapt(x,y,z):
    for s_ in(-1,1):
        for t_ in(-1,1): ku((x+s_*.33,y+t_*.20,z+.27),(.025,.025,.54),'celik')
    ku((x,y,z+.035),(.70,.44,.07),'celik');ku((x,y,z+.55),(.72,.46,.04),'celik');[ku((x,y,z+h_),(.64,.38,.008),'cam') for h_ in(.22,.38)]
    for i,h_ in enumerate((.08,.232,.392)):
        for o in(-.17,.17): tor((x+o,y,z+h_),(0,0,1),[(0,.05,'beyaz'),(.010,.125,'beyaz'),(.012,.11,'mantar'),(.045,.115,'mantar'),(.052,.095,('sari_','mantar','kirmizi')[(i+int(o>0))%3]),(.066,.002)],'mantar',18)
    ku((x,y,z+.525),(.5,.06,.012),'isik')
dolapt(-2.72+.0,HY-.29,.935) if 0 else dolapt(1.72,.98,1.03)
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_LN_Oda").replace("M_AO_Esya","M_LN_Esya").replace("/tmp/t/ao.blend","/tmp/t/ln.blend"))
json.dump(ISK,open('/tmp/t/ln_isik.json','w'))
