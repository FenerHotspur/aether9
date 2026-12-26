# Sahibin karşıdan çekilmiş duvar, zemin ve tavan resimlerinden (Paketler_2612/yuzey/asil, git dışında) odalarda kullanılan kareler -> Paket/Yuzey2/*.png.   python3 Tools/a9_yz_parca.py
# Işık düzleştirilir (ışığı oda verir), yan kenarlar birbirine karıştırılır. Ölçü: briket 40 cm, sac oluğu 20 cm, tavan karosu 60 cm, yer karosu 30 cm, akustik çerçeve 1,2 m.
import cv2,numpy as np,os
R='/home/claude/aether9/Kaynak_Varliklar/';D=R+'Paketler_2612/yuzey/asil/';O=R+'Paket/Yuzey2/';os.makedirs(O,exist_ok=True);P={};rg=np.random.default_rng(26)
o=lambda n:cv2.imread(D+n+'.jpg').astype('f')
def duz(g,s=170,k=.9): q=cv2.resize(g,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(q,(0,0),s/8),(g.shape[1],g.shape[0]),interpolation=cv2.INTER_LINEAR);m=g.mean((0,1));return g*(1-k)+g/(b+1)*m*k
def yaz(ad,g,W,H): p=np.uint8(np.clip(cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA),0,255));cv2.imwrite(O+ad+'.png',p);P[ad]=p
def dikis(g,n=26):                                                               # sağ kenarın devamı sol kenara karışır: yan yana gelince ek görünmez (g: istenenden n piksel geniş)
    w=g.shape[1]-n;a=np.linspace(0,1,n)[None,:,None];q=g[:,:w].copy();q[:,:n]=q[:,:n]*a+g[:,w:]*(1-a);return q
# 1 briket: iki sıra tuğla genişliği x dört sıra = 0,8 x 0,8 m; derz ortasından kesilir
b=o('01_briket');b[:726]=duz(b[:726],200);b[726:1328]=duz(b[726:1328],200)
for i,x in enumerate((890,1422)): yaz('briket_ust%d'%i,b[57:57+534 if i else 591,x:x+532],508,508)
for i,x in enumerate((355,1155,2020)): yaz('briket_alt%d'%i,b[727+4:727+4+534,x:x+532],508,508)
yaz('supurge',dikis(b[1330:1412,300:1326]),1016,82)
# 2 oluklu çelik: on oluk = 2 m. sac: gövde; etek: altı beton (1,25 m); kiriş; beton
c=o('02_oluklu_celik');c[:1226]=duz(c[:1226],220);c[1226:1396]=duz(c[1226:1396],220)
yaz('sac0',c[462:1222,1580:2432],508,508);yaz('sac1',c[0:318,1070:1922],508,254);yaz('etek',c[862:1396,1580:2432],1016,636);yaz('etek1',c[862:1396,1150:2002],1016,636);yaz('kiris',c[338:452,880:2460],1016,74);yaz('kutu',c[576:922,746:964],218,346)
# 3 ceviz lambri (1 m = 780 px), üst çıta, süpürgelik, sıva
w=o('03_ceviz_siva');w[:655]=duz(w[:655],260,.8);w[655:]=duz(w[655:],260,.8);yaz('lambri',w[730:1322,327:1373],1016,575);yaz('cita',dikis(w[662:728,60:1550]),1016,45);yaz('ahsap_supurge',dikis(w[1324:1436,300:1700]),1016,82)
s=w[0:640,0:1500];s=dikis(s,160);s=dikis(s.transpose(1,0,2),120).transpose(1,0,2);yaz('siva',s,1016,394);yaz('anahtar',w[488:634,1560:1712],152,146)
# 4 akustik panel: çelik çıtadan çelik çıtaya 1,2 x 1,16 m
a=duz(o('04_akustik'),240);yaz('akustik',a[232:1192,776:1772],1016,980);yaz('kablo_kanali',dikis(a[1214:1382,300:1480]),1016,146)
# 5 tavan karoları, armatür, menfez
t=duz(o('05_tavan'),300,.7)
for i,(x,y) in enumerate(((416,942),(1278,942),(847,70),(1709,942))): yaz('tavan%d'%i,t[y:y+431,x:x+431],254,254)
r=o('05_tavan');yaz('armatur',r[519:934,435:1280],508,250);yaz('menfez',r[519:934,1728:2141],254,254)
# 6 garaj betonu: üç plaka, sarı şerit (eğikliği düzeltilir)
z=duz(o('06_garaj_zemin'),260,.75)
yaz('beton0',z[815:1445,850:1375],512,614);yaz('beton1',z[590:1445,20:640][:, ::-1],512,614);yaz('beton2',np.rot90(z[40:570,1010:1645]).copy(),512,614);yaz('beton3',np.rot90(z[20:480,1700:2270]).copy(),512,614)
Q=np.float32([(0,366),(2576,1000),(2576,1113),(0,476)]);sr=cv2.warpPerspective(z,cv2.getPerspectiveTransform(Q,np.float32([(0,0),(2040,0),(2040,84),(0,84)])),(2040,84),flags=cv2.INTER_AREA);yaz('serit',sr[:,:1016],1016,84);yaz('serit1',sr[:,1016:2032],1016,84)
# 7 dama: karolar resimde eşit aralıklı değildi; tek tek kesilip düzgün 4 x 4 (1,2 m) dizilir
k=duz(o('07_karo'),300);X=[0,107,214,322,429,537,644,751,859,966,1073,1181,1288,1395,1502,1610,1717,1825];Yk=[0,121,241,362,483,603,724,845,966,1087,1207,1328];acik,koyu=[],[]
for j in range(len(Yk)-1):
    for i in range(len(X)-1): q=cv2.resize(k[Yk[j]:Yk[j+1],X[i]:X[i+1]],(127,127),interpolation=cv2.INTER_AREA);(acik if q[20:107,20:107].mean()>160 else koyu).append(q)
print('karo açık',len(acik),'koyu',len(koyu))
for n in range(3): yaz('karo%d'%n,np.vstack([np.hstack([(acik if (i+j)%2 else koyu)[int(rg.integers(len(acik) if (i+j)%2 else len(koyu)))] for i in range(4)]) for j in range(4)]),508,508)
# 8 taş zemin, pirinç çizgili: 2,4 x 1,2 m
e=duz(o('08_terrazzo'),260);yaz('terrazzo',e[294:1155,428:2148],1016,508);yaz('terrazzo1',e[294:1155,428:2148][::-1,::-1],1016,508)
# 9-12 dış duvarlar. Kalıp izli beton: bağ delikleri 60 cm arayla, resim 7,2 x 3,7 m; "SECTOR 02" yazısı ve bozuk arma yan levhanın aynı satırlarıyla kapatılır (yazı ayrı konur)
f=o('09_kalip_beton');f[528:596,655:1275]=f[528:596,10:630];f=duz(f,260,.75);f[0:26,615:670]=f[26:52,615:670][::-1];f[0:26,1905:1960]=f[26:52,1905:1960][::-1];yaz('kalip',dikis(f[0:1326,0:2576],24),1792,1004)
g=duz(o('10_dis_celik'),260,.75);yaz('dis_celik',g[165:1272,1860-1430:1860],1016,786);yaz('dis_etek',dikis(g[1276:1449,300:2100]),1016,98)
h=o('11_ofis_cephe');yaz('dis_briket',duz(h,240)[118:990,0:636][:, :],432,592);yaz('ofis_pencere',h[222:992,738:1840],1016,710)
m=o('12_kulube_beton');yaz('panjur',m[410:1050,570:1242],508,484);yaz('kablo_flans',m[532:984,1748:2208],508,499);yaz('kulube',duz(m,260,.75)[0:1449,1240:1760],368,1024)
# 13-16 zeminler: parke (resim yanlara dikişsiz; tahta 7 cm), yükseltilmiş zemin karosu 60 cm, asfalt, çakıl
yaz('parke',o('13_parke')[0:1397,0:2576],1016,551);v=duz(o('14_yukseltilmis_zemin'),260,.7)
for n,(x,y) in enumerate(((742,363),(1470,363),(374,725),(1834,0))): yaz('ykaro%d'%n,v[y:y+362,x:x+366],254,254)
as_=duz(o('15_asfalt'),260,.7);yaz('asfalt',as_[380:1140,930:1690],1016,1016);yaz('cakil',dikis(duz(o('16_cakil_toprak'),260,.6)[20:1449,0:1500],90),1016,1016)
if __name__=='__main__':
    C=np.zeros((16000,2060,3),'uint8');y=x=0;hh=0
    for n,p in P.items():
        if x+p.shape[1]>2060: x=0;y+=hh+6;hh=0
        C[y:y+p.shape[0],x:x+p.shape[1]]=p;cv2.putText(C,n,(x+6,y+30),0,1.,(0,0,255),2);x+=p.shape[1]+6;hh=max(hh,p.shape[0])
    C=C[:y+hh];cv2.imwrite('/tmp/x/yz.jpg',cv2.resize(C,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA));print(C.shape)
