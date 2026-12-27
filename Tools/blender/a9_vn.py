# KAFES BOMLU KAMYON VİNCİ (ağır kurtarma, resim AgirKurtarma/sahip/03, parça 1). Kamyonu ağır çekicinin aynısıdır (sahibin izni, 28 Aralık 01:11): şasi uzar, beşinci teker kalkar, sarıya boyanır; üstüne döner üst yapı, kafes bom, halatlar, dört ayak gelir.
# Ölçü: çekicinin ölçeği. Bom 12 m, 25 tonluk sınıf KABUL. +X ön, +Y sol, metre, ön dingil x=0, yer z=0.      python3 Tools/blender/a9_vn.py [bak [ad]] [cik]
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_a=list(sys.argv);sys.argv=['x'];exec(compile(open(_d+'/a9_ck.py',encoding='utf-8').read(),'a9_ck','exec'));sys.argv=_a
XC,ZD,SY,SG=-3.55,1.46,'VN_Sari','VN_Gri'      # dönme ekseni ve döner tablanın altı
for k in [k for k in PAR if k.startswith(('Besinci','Hortum','Sase_Arka','Levha_','Stop_','Paspas_Arka','Paspas_Kol','Egzoz','Vinc','Koruma_'))]: bpy.data.objects.remove(PAR.pop(k))
for o in PAR.values():
    for i,m in enumerate(o.data.materials):
        if m.name in('CK_Krem','CK_Boya'): o.data.materials[i]=mal(SY if m.name=='CK_Krem' else SG)
# ---- uzayan şasi ve platform
for s,S in((1,'L'),(-1,'R')): kutu('V_Kiris_'+S,(-6.75,s*.43-.05,.86),(-1.95,s*.43+.05,1.10),SG,.006)
birles('V_Platform',[kutu('p0',(-6.80,-1.20,1.10),(-2.02,1.20,1.135),SG,.004),kutu('p1',(-6.84,-1.22,.98),(-6.79,1.22,1.14),SG,.004)]+[kutu('p%d'%(k+2),(-6.80,s*1.20-.012,1.02),(-2.02,s*1.20+.012,1.138),SG,.002) for k,s in enumerate((1,-1))]+[kutu('ps%d'%k,(-6.75+.02,-1.2+.0,1.1355),(-6.70,1.2,1.1365),'CK_Celik',0) for k in range(1)])
don('V_Tekne',[(1.135,.62),(1.30,.62),(1.30,.70),(1.36,.70),(1.36,.60),(1.44,.60),(1.44,0)],'CK_Gres',56,'z',(XC,0,0));birles('V_Civata',[don('vc%d'%k,[(1.36,.016),(1.378,.016),(1.378,0)],'MP_Pas',6,'z',(XC+.65*math.cos(k*math.pi/16),.65*math.sin(k*math.pi/16),0)) for k in range(32)])
for k,(y,mt) in enumerate(((.95,'MP_Kirmizi'),(.78,'MP_Turuncu'))): ayn(lambda ad:birles(ad,[don('v0',[(-6.84,0),(-6.84,.056),(-6.856,.056),(-6.858,.046)],'MP_Pas',24,'x',(0,y,1.06)),don('v1',[(-6.857,.050),(-6.866,.040),(-6.871,0)],mt,24,'x',(0,y,1.06))]),'V_Stop%d'%k)
birles('V_Merdiven',[boru('m%d'%k,[(-2.30-.36*k,1.22,.62),(-2.30-.36*k,1.22,1.12)],.012,'MP_Pas',8) for k in(0,1)]+[boru('n%d'%k,[(-2.30,1.22,.66+.2*k),(-2.66,1.22,.66+.2*k)],.012,'MP_Pas',8) for k in range(3)])
# ---- dört yana açılan ayak: kiriş (dışa kayar), silindir (iner), pabuç
AY={'OL':(-2.42,1),'OR':(-2.42,-1),'AL':(-6.42,1),'AR':(-6.42,-1)}
for ad,(x,s) in AY.items():
    if s>0: kutu('V_Kovan_'+ad[0],(x-.13,-1.26,.80),(x+.13,1.26,1.00),SG,.008)
    birles('Kiris_'+ad,[kutu('a0',(x-.10,min(s*.10,s*1.36),.825),(x+.10,max(s*.10,s*1.36),.975),SY,.006),kutu('a1',(x-.12,min(s*1.30,s*1.52),.78),(x+.12,max(s*1.30,s*1.52),1.02),SY,.012)]+[kutu('as%d'%j,(x+.1005,s*(.5+.16*j)-.04,.825),(x+.102,s*(.5+.16*j)+.04,.975),'MP_Kara',0) for j in range(4)])
    birles('Pabuc_'+ad,[don('b0',[(.36,0),(.36,.045),(.98,.045),(.98,0)],'MP_Krom',20,'z',(x,s*1.41,0)),don('b1',[(.30,0),(.30,.17),(.325,.17),(.36,.06),(.40,.055),(.40,0)],'CK_Celik',24,'z',(x,s*1.41,0))])
# ---- döner üst yapı
def u(a,b): return ((XC+a[0],a[1],a[2]),(XC+b[0],b[1],b[2]))
levha_=lambda ad,a,b,mt=SY,r=.02:kutu(ad,*u(a,b),mt,r,3)
levha_('U_Taban',(-2.05,-1.12,ZD),(1.20,1.12,ZD+.16),SG,.012);levha_('U_Makine',(-1.95,-1.10,ZD+.16),(-.35,1.10,ZD+1.42),SY,.05);levha_('U_Karsi',(-2.42,-1.12,ZD+.05),(-1.98,1.12,ZD+1.20),SG,.07)
L=[]
for s in(1,-1):
    for k in range(9): L.append(kutu('iz%d%d'%(s,k),(XC-1.62,s*1.102-.006,ZD+.42+.07*k),(XC-.98,s*1.102+.006,ZD+.455+.07*k),'MP_Kara',.002))
    for x in(-1.72,-.86): L.append(kutu('im%d%f'%(s,x),(XC+x-.02,s*1.103-.006,ZD+.70),(XC+x+.02,s*1.103+.012,ZD+.78),'MP_Krom',.003))
birles('U_Izgara',L);birles('U_Kapak_Cizgi',[kutu('kc%d%d'%(s,k),(XC+x-.004,s*1.1015-.002,ZD+.22),(XC+x+.004,s*1.1015+.002,ZD+1.36),'MP_Kara',0) for s in(1,-1) for k,x in enumerate((-1.80,-.92,-.42))])
boru('U_Egzoz',kavis([(XC-1.55,-.62,ZD+1.40),(XC-1.55,-.62,ZD+1.98),(XC-1.75,-.62,ZD+2.10)],[0,.10,0],6),.045,'MP_Egzoz',16)
# A çatı: bom halatlarını taşır
ay=ZD+1.40
for s,S in((1,'L'),(-1,'R')): boru('U_Cati_'+S,[(XC-.45,s*.42,ay-.05),(XC-1.15,s*.36,ZD+2.62)],.050,SY,14);boru('U_Cati_Arka_'+S,[(XC-1.90,s*.42,ay-.05),(XC-1.15,s*.36,ZD+2.62)],.040,SY,12)
boru('U_Cati_Mil',[(XC-1.15,-.44,ZD+2.62),(XC-1.15,.44,ZD+2.62)],.045,'CK_Gres',16);birles('U_Makara_Cati',[don('mk%d'%k,[(-.03,.0),(-.03,.17),(-.012,.150),(.012,.150),(.03,.17),(.03,0)],'CK_Celik',32,'y',(XC-1.15,y,ZD+2.62)) for k,y in enumerate((-.12,-.04,.04,.12))])
# iki tambur: kanca (Tambur_K) ve bom (Tambur_B); kendi milinde döner
TK,TB=(XC+.02,0,ZD+.62),(XC-.18,0,ZD+1.12)
for ad,(x,y,z),r in(('Tambur_K',TK,.16),('Tambur_B',TB,.12)): birles(ad,[don('t0',[(-.42,0),(-.42,r+.14),(-.395,r+.14),(-.395,r),(.395,r),(.395,r+.14),(.42,r+.14),(.42,0)],'CK_Celik',36,'y',(x,y,z))]+[don('th%d'%k,[(-.385+.030*k,r),(-.379+.030*k,r+.020),(-.370+.030*k,r+.026),(-.361+.030*k,r+.020),(-.355+.030*k,r)],'CK_Halat',30,'y',(x,y,z)) for k in range(25)])
for s,S in((1,'L'),(-1,'R')): kesit('U_Yanak_'+S,[(XC-.45,ZD+.16),(XC+.38,ZD+.16),(XC+1.02,ZD+.30),(XC+1.02,ZD+.56),(XC+.86,ZD+.62),(XC+.10,ZD+1.34),(XC-.45,ZD+1.34)],s*.50-.012,s*.50+.012,SG,'y')
# ---- operatör kabini: solda, camlı, eğik ön cam
CX0,CX1,CY0,CY1,CZ0,CZ1=XC-.30,XC+1.12,.54,1.24,ZD+.10,ZD+1.72;fc=lambda z:CX1-(max(z-(CZ0+.62),0))*.20
kes_=[(CX0,CZ0),(CX1,CZ0),(CX1,CZ0+.62),(fc(CZ1),CZ1),(CX0,CZ1)]
for ad,y in(('Ic',CY0),('Dis',CY1)):      # yan duvar: pencere boşluğu dört lama ile
    birles('U_Kabin_'+ad,[kesit('k0',[(CX0,CZ0),(CX1,CZ0),(CX1,CZ0+.62),(CX0,CZ0+.62)],y-.02,y+.02,SY,'y'),kesit('k1',[(CX0,CZ0+.62),(CX0+.10,CZ0+.62),(CX0+.10,CZ1),(CX0,CZ1)],y-.02,y+.02,SY,'y'),kesit('k2',[(CX1-.06,CZ0+.62),(CX1,CZ0+.62),(fc(CZ1),CZ1),(fc(CZ1)-.06,CZ1)],y-.02,y+.02,SY,'y'),kesit('k3',[(CX0,CZ1-.09),(fc(CZ1),CZ1-.09),(fc(CZ1),CZ1),(CX0,CZ1)],y-.02,y+.02,SY,'y'),kesit('k4',[(CX0+.62,CZ0+.62),(CX0+.67,CZ0+.62),(CX0+.67,CZ1),(CX0+.62,CZ1)],y-.02,y+.02,SY,'y')])
    kesit('U_Cam_'+ad,[(CX0+.08,CZ0+.60),(CX1-.04,CZ0+.60),(fc(CZ1-.07)-.04,CZ1-.07),(CX0+.08,CZ1-.07)],y-.003,y+.003,'MP_Cam','y')
birles('U_Kabin_On',[kutu('o0',(CX1-.02,CY0,CZ0),(CX1+.02,CY1,CZ0+.62),SY,.01),kutu('o1',(CX1-.015,CY0,CZ0+.60),(CX1+.025,CY1,CZ0+.645),'MP_Kaucuk',.006)]);bit('U_Cam_On',[(CX1,CY0+.03,CZ0+.62),(CX1,CY1-.03,CZ0+.62),(fc(CZ1-.05),CY1-.03,CZ1-.05),(fc(CZ1-.05),CY0+.03,CZ1-.05)],[(0,1,2,3)],'MP_Cam',duz=True)
birles('U_Kabin_Tavan',[kutu('t0',(CX0-.04,CY0-.05,CZ1-.01),(fc(CZ1)+.10,CY1+.05,CZ1+.035),SY,.015,3),kutu('t1',(CX0,CY0,CZ1-.035),(fc(CZ1),CY1,CZ1-.012),'CK_Ic',.004)]);birles('U_Kabin_Arka',[kutu('ar0',(CX0-.02,CY0,CZ0),(CX0+.02,CY1,CZ0+.70),SY,.008),kutu('ar1',(CX0-.02,CY0,CZ1-.12),(CX0+.02,CY1,CZ1),SY,.008)]);kutu('U_Kabin_Doseme',(CX0,CY0,CZ0-.01),(CX1,CY1,CZ0+.025),'MP_Paspas',.004)
birles('U_Koltuk',[kutu('q0',(CX0+.20,CY0+.13,CZ0+.36),(CX0+.66,CY1-.13,CZ0+.47),'CK_Vinil',.045,4),kutu('q1',(CX0+.12,CY0+.13,CZ0+.44),(CX0+.24,CY1-.13,CZ0+1.00),'CK_Vinil',.045,4),kutu('q2',(CX0+.26,CY0+.20,CZ0+.02),(CX0+.60,CY1-.20,CZ0+.36),'MP_Sase',.01)])
# kollar: dönüş, bom, kanca; ileri eğim iş yapar. Mandal pedalı ve iki ibre (bom açısı, yük)
KX=CX1-.34;KOL={'Kol_Donus':CY1-.14,'Kol_Bom':(CY0+CY1)/2,'Kol_Kanca':CY0+.14}
kutu('U_Kol_Kutu',(KX-.10,CY0+.05,CZ0+.02),(KX+.12,CY1-.05,CZ0+.42),SG,.012)
for ad,y in KOL.items(): birles(ad,[boru('g0',[(KX,y,CZ0+.40),(KX-.03,y,CZ0+.62),(KX-.07,y,CZ0+.80)],.010,'MP_Krom',10),don('g1',[(CZ0+.785,0),(CZ0+.785,.018),(CZ0+.80,.027),(CZ0+.825,.028),(CZ0+.842,.018),(CZ0+.846,0)],{'Kol_Donus':'MP_Kara','Kol_Bom':'MP_Turuncu','Kol_Kanca':'MP_Kirmizi'}[ad],20,'z',(KX-.07,y,0))])
PX=CX1-.10;birles('U_Pano',[kutu('pn0',(PX-.03,CY0+.06,CZ0+.62),(PX+.05,CY1-.06,CZ0+.86),SG,.012)]+[don('pn%d'%(k+1),[(PX-.030,.078),(PX-.044,.078),(PX-.046,.070),(PX-.034,.069)],'MP_Krom',32,'x',(0,y,CZ0+.74)) for k,y in enumerate((CY1-.19,CY0+.19))])
IB={'Ibre_Aci':(PX-.036,CY1-.19,CZ0+.74),'Ibre_Yuk':(PX-.036,CY0+.19,CZ0+.74)}
for ad,(x,y,z) in IB.items():
    n=40;P=[(x+.003,y,z)]+[(x+.003,y+.069*math.sin(2*math.pi*i/n),z+.069*math.cos(2*math.pi*i/n)) for i in range(n)];h={'Ibre_Aci':5.5,'Ibre_Yuk':4.5}[ad]/12
    nesne('U_Yuz_'+ad[5:],P,[(0,1+(i+1)%n,1+i) for i in range(n)],'VN_Kadran',uv=[(.25 if ad=='Ibre_Aci' else .75,.5)]+[((.25 if ad=='Ibre_Aci' else .75)-.235*math.sin(2*math.pi*i/n),.5+.47*math.cos(2*math.pi*i/n)) for i in range(n)])
    birles(ad,[kesit('ib0',[(y-.0028,z-.016),(y+.0028,z-.016),(y+.0010,z+.056),(y-.0010,z+.056)],x-.002,x-.001,'MP_Ibre'),don('ib1',[(x-.006,0),(x-.006,.006),(x-.001,.007),(x-.001,0)],'MP_Kara',16,'x',(0,y,z))])
# ---- kafes bom: yatık kurulur (+X), ayağında döner
BX,BZ,BL=XC+.92,ZD+.46,12.0;W0,W1,WM=.50,.17,.36
def yw(t): return np.interp(t,[0,.16,.84,1],[W0,WM,WM,W1])
def zh(t): return np.interp(t,[0,.16,.84,1],[.09,WM,WM,.13])
def kose(t,i): sy,sz=((1,1),(1,-1),(-1,-1),(-1,1))[i];return (BX+BL*t,sy*yw(t),BZ+sz*zh(t))
T=[0,.16]+list(np.linspace(.16,.84,16)[1:])+[1.];L=[boru('bk%d'%i,[kose(t,i) for t in(0,.16,.84,1)],.036,SY,10) for i in range(4)]
for k,(a,b) in enumerate(zip(T[:-1],T[1:])):
    for i in range(4):
        j=(i+1)%4;L.append(boru('bd%d_%d'%(k,i),[kose(a,i) if k%2 else kose(a,j),kose(b,j) if k%2 else kose(b,i)],.016,SY,7))
        if k: L.append(boru('bt%d_%d'%(k,i),[kose(a,i),kose(a,j)],.014,SY,7))
L+=[kutu('bu%d'%s,(BX+BL-.10,s*.155-.012,BZ-.24),(BX+BL+.34,s*.155+.012,BZ+.22),SY,.01) for s in(1,-1)]+[boru('bm%d'%k,[(BX+BL+x,-.17,BZ+z),(BX+BL+x,.17,BZ+z)],.028,'CK_Gres',14) for k,(x,z) in enumerate(((.18,-.06),(.02,.14)))]
L+=[boru('bf%d'%s,[(BX,s*W0-.10*(s>0)+.0,BZ),(BX,s*W0+.10*(s<0)+.0,BZ)],.075,SY,18) for s in(1,-1)]+[boru('bo',[(BX,-.52,BZ),(BX,.52,BZ)],.036,'CK_Gres',16)];birles('Bom',L)
birles('Bom_Makara',[don('ms%d'%k,[(-.03,0),(-.03,.20),(-.012,.178),(.012,.178),(.03,.20),(.03,0)],'CK_Celik',36,'y',(BX+BL+.18,y,BZ-.06)) for k,y in enumerate((-.09,0,.09))]);boru('Bom_Lamba',[(BX+BL*.72,-.05,BZ-WM-.05),(BX+BL*.72,.05,BZ-WM-.05)],.06,'MP_Kara',16)
# ---- kanca bloğu (merkezi makara mili)
KZ=2.4;KXX=BX+BL+.36;birles('Kanca_Blok',[kesit('h%d'%k,kavis([(KXX-.21,KZ+.26),(KXX+.21,KZ+.26),(KXX+.25,KZ),(KXX+.13,KZ-.34),(KXX-.13,KZ-.34),(KXX-.25,KZ)],.06),y-.010,y+.010,SY,'y') for k,y in enumerate((-.135,-.045,.045,.135))]+[don('hm%d'%k,[(-.028,0),(-.028,.19),(-.010,.168),(.010,.168),(.028,.19),(.028,0)],'CK_Celik',32,'y',(KXX,y,KZ)) for k,y in enumerate((-.09,0,.09))]+[boru('hp',[(KXX,-.17,KZ),(KXX,.17,KZ)],.032,'CK_Gres',14)]+[kesit('hs%d%d'%(s,k),[(KXX-.20+.11*k,KZ-.14),(KXX-.14+.11*k,KZ-.14),(KXX-.08+.11*k,KZ+.10),(KXX-.14+.11*k,KZ+.10)],s*.146-.001,s*.146+.001,'MP_Kara','y') for s in(1,-1) for k in range(3)])
ha=[math.radians(q) for q in range(100,-151,-10)];birles('Kanca',[don('k0',[(-.50,0),(-.50,.05),(-.44,.075),(-.40,.075),(-.34,.055),(-.34,0)],'CK_Celik',24,'z',(KXX,0,KZ)),boru('k1',[(KXX,0,KZ-.48),(KXX,0,KZ-.56)]+[(KXX+.105*math.cos(q),0,KZ-.68+.105*math.sin(q)) for q in ha],[.040,.040]+[.040+.016*math.sin(math.pi*i/(len(ha)-1)) if i<len(ha)-6 else .040-.005*(i-len(ha)+6) for i in range(len(ha))],'CK_Celik',14),boru('k2',[(KXX-.035,0,KZ-.545),(KXX-.115,0,KZ-.665)],.006,'MP_Pas',6)])
don('Halat',[(0,.0),(0,.011),(1.,.011),(1.,0)],'CK_Halat',8,'x');birles('Askı_Halkasi'.replace('ı','i'),[boru('ah',[(.09*math.cos(q),0,.13*math.sin(q)) for q in np.linspace(0,2*math.pi,25)],.017,'CK_Celik',10,False)])
print('VİNÇ parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons))
UST=lambda k:k.startswith(('U_','Tambur_','Kol_','Ibre_Aci','Ibre_Yuk'))
if 'cik' in sys.argv:
    from a9_cikis import cikar
    CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/vinc/';os.makedirs(CK,exist_ok=True);G={};kul=set()
    def ekle(ad,L,pv,ust='Govde'): L=[k for k in L if k in PAR and k not in kul];assert L,ad;kul.update(L);G[ad]=(L,tuple(map(float,pv)),ust)
    ekle('Bom',['Bom','Bom_Makara','Bom_Lamba'],(BX,0,BZ),'Ust')
    for ad,p in(('Tambur_K',TK),('Tambur_B',TB)): ekle(ad,[ad],p,'Ust')
    for ad,y in KOL.items(): ekle(ad,[ad],(KX,y,CZ0+.40),'Ust')
    for ad,p in IB.items(): ekle(ad,[ad],p,'Ust')
    for ad in AY: ekle('Kiris_'+ad,['Kiris_'+ad],(0,0,0));ekle('Pabuc_'+ad,['Pabuc_'+ad],(0,0,0))
    ekle('Kanca_Blok',['Kanca_Blok','Kanca'],(KXX,0,KZ),'');ekle('Halat',['Halat'],(0,0,0),'');ekle('Aski_Halkasi',['Aski_Halkasi'],(0,0,0),'');ekle('Teker_On',['Teker_On'],(0,0,0),'');ekle('Teker_Arka',['Teker_Arka_Dis'],(0,0,0),'')
    ekle('Ust_Cam',[k for k in PAR if k.startswith('U_Cam')],(XC,0,0),'Ust');ekle('Ust',[k for k in PAR if UST(k)],(XC,0,0))
    ekle('Camlar',[k for k in PAR if [m.name for m in PAR[k].data.materials]==['MP_Cam']],(0,0,0));ekle('Kabin',[k for k in PAR if k.startswith(('Doseme','Paspas_S','Yan_Ic','Arka_Ic','Tavan_Ic','Tavan_L','Direk_Ic','Gogus','Gosterge','Etiket','Kontak','Radyo','Kolon','Vites','ElFreni','Koltuk','Telsiz','Kapi_Pervaz','Sc_','Ibre_','Dugme','Salter','Direksiyon','Sinyal_Kolu','Pedal','Torpido','Uyari','Anahtar','Guneslik','Kapi_Ic','Kolcak','Kapi_Ac','Cam_Kolu'))],(0,0,0))
    ekle('Govde',[k for k in PAR],(0,0,0),'')
    TEK=[('Teker_On',0,IZ,RT,0),('Teker_On',0,-IZ,RT,1)]+[('Teker_Arka_Dis',x,s_*y,RT,(s_>0)==(y<1)) for x in(A1,A2) for s_ in(1,-1) for y in(1.06,.745)]
    kisa={k:PAR.pop(k) for k in('Halat','Aski_Halkasi')};PAR.update(kisa)
    cikar(PAR,G,TEK+[('Halat',0,0,-5,0),('Aski_Halkasi',0,0,-5,0)],'VN',CK,'A9_VN.json',dict(dingil=[0,A1*100,A2*100],iz=[IZ*100,106,74.5],yaricap=RT*100,donme=[XC*100,0,ZD*100],bom=[BX*100,0,BZ*100,BL*100],uc=[(BL+.18)*100,0,-6],cati=[(XC-1.15)*100,0,(ZD+2.62)*100],goz=[(CX0+.42)*100,-(CY0+CY1)*50,(CZ0+1.20)*100],ayak={k:[v[0]*100,-v[1]*141] for k,v in AY.items()},kanca=68.),('MP_Cam','MP_FarCam','MP_GostergeCam'))
if 'bak' in sys.argv:
    src=open(_d+'/a9_ck.py',encoding='utf-8').read();i=src.index("        REN=dict(");REN=eval(src[i+12:src.index('\n',i)]);REN.update(VN_Sari=((.56,.36,.035),.45,0),VN_Gri=((.075,.085,.072),.5,0),VN_Kadran=((.02,.02,.02),.5,0),MP_Egzoz=((.12,.08,.06),.7,.5))
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.64,.66,1)
    for t,x,y,z,ters in [('Teker_On',0,IZ,RT,0),('Teker_On',0,-IZ,RT,1)]+[('Teker_Arka_Dis',x,s_*y,RT,(s_>0)==(y<1)) for x in(A1,A2) for s_ in(1,-1) for y in(1.06,.745)]: q=PAR[t].copy();q.location=(x,y,z);q.rotation_euler=(0,.3*x,math.pi if ters else 0);s.collection.objects.link(q)
    for k in('Teker_On','Teker_Arka_Dis','Halat','Aski_Halkasi'): PAR[k].hide_render=True
    aci=math.radians(58);M=Mx.Translation((BX,0,BZ))@Mx.Rotation(-aci,4,'Y')@Mx.Translation((-BX,0,-BZ));D_=Mx.Translation((XC,0,0))@Mx.Rotation(math.radians(28),4,'Z')@Mx.Translation((-XC,0,0));uc=M@V((BX+BL+.18,0,BZ-.06))
    for k in('Bom','Bom_Makara','Bom_Lamba'): PAR[k].data.transform(D_@M)
    for k in('Kanca_Blok','Kanca'): PAR[k].data.transform(D_@Mx.Translation((uc.x+.2-KXX,0,2.6)))
    for k in PAR:
        if UST(k): PAR[k].data.transform(D_)
    for y in(-.09,0,.09): boru('hh%f'%y,[tuple(D_@V((uc.x+.2,y,uc.z))),tuple(D_@V((uc.x+.2,y,KZ+2.6)))],.011,'CK_Halat',6)
    for y in(-.12,.12): boru('hg%f'%y,[tuple(D_@V((XC-1.15,y,ZD+2.72))),tuple(D_@(M@V((BX+BL,y,BZ+.14))))],.011,'CK_Halat',6)
    bpy.ops.mesh.primitive_plane_add(size=80);bpy.context.object.data.materials.append(mal('MP_Yer'))
    for ad,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,r_,me_=REN.get(ad,((.8,0,.8),.5,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r_;q.inputs['Metallic'].default_value=me_
    for p,e,en in(((6,9,12),4200,6),((-9,-8,9),2200,7),((4,-9,8),1800,7)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((-3,0,3))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=640;c.clip_start=.02
    eye=D_@V((CX0+.42,(CY0+CY1)/2,CZ0+1.20));ile=D_@V((XC+6,(CY0+CY1)/2-.3,CZ0+1.6))
    KAM=dict(uc=((9.5,11,3.6),(-2.2,.6,4.6),32),arka=((-13,8.,4.4),(-3,.6,4.2),34),ust=((1.2,6.2,4.4),(-3.6,.4,2.3),40),kab=(tuple(eye),tuple(ile),18),blok=(tuple(D_@V((uc.x+3,1.8,5.2))),tuple(D_@V((uc.x+.2,0,4.75))),45))
    for k in([a for a in sys.argv if a in KAM] or ['uc','ust','kab']):
        p,h,f=KAM[k];co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=f
        for q in PAR:
            if [m.name for m in PAR[q].data.materials]==['MP_Cam']: PAR[q].hide_render=k=='kab'
        s.render.filepath='/tmp/vn_%s.png'%k;bpy.ops.render.render(write_still=True)
