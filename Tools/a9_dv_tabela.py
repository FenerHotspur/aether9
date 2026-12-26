# TABELALAR (sahibin tabela paketi, 26 Aralık 12:11): yazılar resmin kendisidir, düzleştirilir -> Paket/Dis/T_DV_Tabela.png + SM_DV_Tb*.fbx.   python3 Tools/a9_dv_tabela.py
# Eksen: yüz -Y'ye bakar, +X sağ (bakana göre), sıfır levhanın ortası, arkası y=0 duvar. Asılılar iki yüzlüdür: duvar x=0, kol +X'e uzar. Üste karşılığı olmayanlar (MOTEL, HARDWARE, AUTO REPAIR, GENERAL STORE) konmadı.
import math,json,numpy as np,cv2
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")]);K='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';G='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/tabela/asil/'
I1,I2,I3=(cv2.imread(G+n+'.jpg') for n in('01_dukkan','02_garaj_depo','03_asili'));S_=2048;A=np.zeros((S_,S_,4),'uint8');A[:]=(74,82,92,190);Y={}
D4=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
P=[('Garage',I2,D4(76,65,694,270),1000,332),('Service',I2,D4(74,528,694,682),1000,250),('Storage',I2,D4(748,88,1270,249),830,256),('Depot',I2,D4(76,309,694,466),1000,254),('Bay2',I2,D4(748,309,1270,462),830,244),('Loading',I2,D4(748,509,1270,616),830,170),('NoSmoke',I2,D4(1054,634,1270,696),420,121),('Bait',I1,[(99,85),(660,125),(660,239),(99,216)],1000,236),('Diner',I1,[(105,547),(622,530),(622,642),(105,675)],1000,250),('Fuel',I3,[(80,353),(262,353),(262,493),(80,488)],420,322),('Open',I3,D4(315,340,523,500),420,323),('Coffee',I3,D4(588,346,796,501),420,313),('Lake',I3,D4(1064,318,1307,438),480,237)]
x=y=sh=0
for ad,I,p,w,h in P:
    if x+w>S_: x=0;y+=sh+4;sh=0
    A[y:y+h,x:x+w,:3]=cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(p),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC);A[y:y+h,x:x+w,3]=165;Y[ad]=(x,y,w,h);x+=w+4;sh=max(sh,h)
y+=sh+4;rg=np.random.default_rng(3)
for i,(ad,c) in enumerate((('pas',(92,58,42)),('ahsap',(132,118,98)),('sirt',(112,108,102)))): t=np.float32(c[::-1])*(1+.12*cv2.GaussianBlur(rg.normal(0,1,(90,120)).astype('f'),(0,0),3)[...,None]*3);A[y:y+90,i*124:i*124+120,:3]=t.clip(0,255);A[y:y+90,i*124:i*124+120,3]=205;Y[ad]=(i*124,y,120,90)
cv2.imwrite(K+'T_DV_Tabela.png',A)
MT=['DV_Tabela'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")])
def levha(ad,w,h,d=.06): ku((0,-d/2,0),(w,d,h),'pas' if ad not in('Service','Bait','Diner') else 'ahsap');y_=-d-.003;q([(-w/2,y_,-h/2),(w/2,y_,-h/2),(w/2,y_,h/2),(-w/2,y_,h/2)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
for ad,w,h,d in(('Garage',3.0,.99,.10),('Service',2.5,.62,.09),('Storage',1.7,.52,.03),('Depot',1.95,.50,.03),('Bay2',1.05,.31,.02),('Loading',1.5,.31,.02),('NoSmoke',.52,.15,.015),('Bait',2.6,.61,.10),('Diner',2.6,.65,.10)): levha(ad,w,h,d);yaz_('SM_DV_Tb'+ad)
def cok(ad,L,x0,z0,w,h):                                                        # iki yüzlü, kenarı kesilmiş levha: L doku payı (0..1), saat yönünün tersi
    for s in(-1,1):
        R=L if s<0 else L[::-1];c=(.5,.5);n=len(R)
        for i in range(n):
            T=[c,R[i],R[(i+1)%n]];q([(x0+w*(u if s<0 else 1-u) if ad!='Lake' else x0+w*u,s*(.012 if ad!='Lake' else .046),z0+h*(1-v)) for u,v in(T if s<0 else [(1-a if ad!='Lake' else a,b) for a,b in T])],[bol(ad,u if (s<0 or ad=='Lake') else u,v) for u,v in T]) if s<0 or ad=='Lake' else q([(x0+w*(1-u),.012,z0+h*(1-v)) for u,v in(c,L[(i+1)%n],L[i])][::-1][::-1],[bol(ad,u,v) for u,v in(c,L[(i+1)%n],L[i])][::-1][::-1])
def kol(w,ren='pas'): bo((0,0,.12),(w+.12,0,.12),.018,ren,6);ku((.01,0,.10),(.02,.06,.40),ren);bo((.01,0,.30),(w*.75,0,.13),.010,ren,5);[bo((x_,0,.12),(x_,0,.0),.006,'pas',4) for x_ in(.16+w*.14,.10+w*.86)]
el=[(.5+.5*math.cos(-t),.5+.5*math.sin(-t)) for t in np.linspace(0,2*math.pi,29)[:-1]];kr=[(0,.14),(0,.86),(.10,.90),(.12,1),(.88,1),(.90,.90),(1,.86),(1,.14),(.90,.10),(.88,0),(.12,0),(.10,.10)]
cok('Fuel',[(0,0),(0,1),(1,1),(1,0)],.12,-.72,.94,.72);kol(.94);yaz_('SM_DV_TbFuel');cok('Open',el,.12,-.50,.66,.50);kol(.66);yaz_('SM_DV_TbOpen');cok('Coffee',kr,.12,-.62,.82,.62);kol(.82);yaz_('SM_DV_TbCoffee')
cok('Lake',[(.0,.16),(.02,.95),(.80,.80),(.99,.44),(.80,.02)],-.45,1.30,.95,.47);ku((0,0,.95),(.10,.085,2.1),'ahsap');yaz_('SM_DV_TbLake');print(Y)
