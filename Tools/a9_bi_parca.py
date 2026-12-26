# Bilgisayar odasının ayrı parçaları: dönen iki makara, saatin kolları (Paket/Bilgisayar, T_BI_Makara.png) ve kontrol binasının doğu yüzündeki yangın kapısı (SM_BI_Kapi + Paket/Dis/T_DV_Bil.png).   python3 Tools/a9_bi_parca.py
_s=open('/home/claude/aether9/Tools/a9_el_parca.py',encoding='utf-8').read().replace('Paket/Elektrik/','Paket/Bilgisayar/');exec(_s[:_s.index("B4=[")]);B4=[(0,1),(1,1),(1,0),(0,0)]
MK='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/mimari_kiti/asil/';B=cv2.imread(MK+'10_bant_dolabi.jpg')[147:1001,188:602]
T=np.zeros((256,520,3),'uint8');T[:]=(30,30,30);k_=.76/414
for i,(cx,cy,r) in enumerate(((118.5,143.5,80.),(292.,144.,80.))):
    M=cv2.getRotationMatrix2D((cx,cy),0,127/r);M[:,2]+=(128-cx,128-cy);T[:,256*i:256*i+256]=cv2.warpAffine(B,M,(256,256),flags=cv2.INTER_CUBIC)
    n=40;q([(r*k_*math.cos(2*math.pi*j/n),0,r*k_*math.sin(2*math.pi*j/n)) for j in range(n)],[((256*i+128+125*math.cos(2*math.pi*j/n))/520,(128-125*math.sin(2*math.pi*j/n))/256) for j in range(n)]);yaz('SM_BI_Makara%s'%'AB'[i],'BI_Makara')
T[:,512:]=(26,26,26);cv2.imwrite(K+'T_BI_Makara.png',T);u=[(516/520,.5)]*4
for ad,L,w in(('Akrep',.088,.0085),('Yelkovan',.128,.0055)): q([(-w,0,-.022),(w,0,-.022),(w*.55,0,L),(-w*.55,0,L)],u);yaz('SM_BI_'+ad,'BI_Makara')
# ---- kapı: ortası sıfır, yüzü -X'e (dışarı)
S=1024;A=np.zeros((S,S,4),'uint8');A[:]=(120,116,108,150)
def koy(ad,x,y,t,p=140): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
P=cv2.imread(MK+'02_yangin_kapisi.jpg');koy('kapi',2,2,cv2.resize(P[180:1326,176:678],(420,959),interpolation=cv2.INTER_AREA));koy('sove',424,2,cv2.resize(P[182:1320,146:172],(24,960)))
I=eld.Yz(np.full((210,560,3),(40,42,40),'uint8'));I.d.rectangle([8,8,551,201],outline=(210,206,190),width=4);I(280,66,'COMPUTER ROOM',62,(226,224,212));I(280,124,'DOOR IS HEAVY.  SO IS THE COMPUTER.',28,(226,224,212));I(280,166,'CONTROL, EAST SIDE',24,(206,170,90));koy('tabela',454,2,I.al())
for i,(ad,c,p) in enumerate((('celik',(150,152,150),90),('koyu',(46,48,48),150),('cam',(222,214,190),110),('gri',(104,112,118),150))): koy(ad,454+136*i,420,np.full((130,130,3),c[::-1],'f')*(1+.04*cv2.GaussianBlur(np.random.default_rng(i).normal(0,3,(130,130,1)).astype('f'),(0,0),4)[...,None]),p)
cv2.imwrite(R+'Kaynak_Varliklar/Paket/Dis/T_DV_Bil.png',A)
_g=_s[_s.index("def bol(ad):"):_s.index("ku((-.03,0,1.06)")];exec(_g)
ku((-.03,0,1.06),(.05,.98,2.08),'gri');yuz(-.056,-.48,.48,.02,2.10,'kapi')
for s in(-1,1): ku((-.05,s*.53,1.08),(.12,.10,2.16),'gri')
ku((-.05,0,2.17),(.12,1.16,.10),'gri');ku((-.35,0,.03),(.70,1.40,.06),'cam');ku((-.11,.38,1.02),(.03,.15,.025),'celik');ku((-.08,.40,1.02),(.05,.06,.16),'celik')
ku((-.03,0,2.52),(.04,1.30,.50),'koyu');yuz(-.053,-.63,.63,2.29,2.75,'tabela');ku((-.10,0,2.92),(.20,.05,.05),'koyu');ku((-.20,0,2.88),(.14,.16,.05),'koyu');ku((-.20,0,2.82),(.10,.11,.09),'cam')
yaz('SM_BI_Kapi','DV_Bil')
