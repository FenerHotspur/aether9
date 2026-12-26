# RECOVERY ONE'ın insanları (sahibin recovery_one/04-06 paftaları): 61 kapsül mürettebatı, 62 dalgıç, 63 vinççi. a9_kb_halk2.py ile aynı yol.  python3 Tools/a9_kb_halk3.py [61 ...]
import sys;AR=sys.argv[1:];sys.argv=[sys.argv[0]]
exec(open('/home/claude/aether9/Tools/a9_kb_halk.py',encoding='utf-8').read().split("KW='")[0].replace("import sys;sys.argv,AR=[sys.argv[0]],sys.argv[1:]\n",""))
RC='Kaynak_Varliklar/Paketler_2612/recovery_one/asil/'
def FON(I): return cv2.dilate((np.abs(I-196/255.).max(2)<.006).astype('uint8'),np.ones((5,5),'uint8')).astype('f')
def ayikla(ad,yol,kutu,cx,yb,olc=1.,x0=0,y0=0):                              # paftadan tek kişi: fon düz griye boyanır; olc: büyütme
    a=cv2.imread(RC+yol);k_=1344*olc/a.shape[1];a=cv2.resize(a,None,fx=k_,fy=k_,interpolation=cv2.INTER_AREA);a=a[y0:y0+756,x0:x0+1344];b_=np.full((756,1344,3),225,'uint8');b_[:a.shape[0],:a.shape[1]]=a;a=b_;H,W=a.shape[:2];k=np.full((H,W),cv2.GC_BGD,'uint8');X0,Y0,X1,Y1=kutu;k[Y0:Y1,X0:X1]=cv2.GC_PR_FGD;k[yb+90:yb+300,cx-40:cx+40]=cv2.GC_FGD;k[yb-10:yb+60,cx-22:cx+22]=cv2.GC_FGD;k[yb-24:yb-8,cx-18:cx+18]=cv2.GC_FGD
    b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(a,k,None,b,f,8,cv2.GC_INIT_WITH_MASK);q=((k==1)|(k==3)).astype('uint8');n,l,s,_=cv2.connectedComponentsWithStats(q);M=(l==1+np.argmax(s[1:,4])).astype('uint8');al=cv2.GaussianBlur(M.astype('f'),(0,0),.8)[...,None];cv2.imwrite(KK+ad,(a*al+196*(1-al)).astype('uint8'))
ayikla('insanlar61.png','05_kapsul_murettebati.jpg',(48,40,318,724),184,80);ayikla('insanlar62.png','04_dalgic.jpg',(48,30,340,735),196,80)
B_='../../../Ekip/Beden/';KE=[(0,8.8),(.4,8.),(.8,7.4),(1.2,6.6),(1.6,5.9),(1.93,5.6),(2.,3.4)]
KD={
 '61':dict(ad='kapsulcu',taban='00',resim=B_+'insanlar61.png',ort=184,z=[(718,0),(680,11.5),(555,50.4),(440,82.5),(330,108.7),(240,135),(178,150),(152,157.5)],
  gov=[(152,158,210),(178,108,260),(240,114,252),(290,112,255),(330,112,256),(380,108,259),(440,106,263)],bac=[(440,106,183,185,263),(500,107,173,195,259),(555,105,166,203,255),(620,105,158,207,255),(680,104,151,214,264)],
  bot=(88,147,219,274),kol=((100,205),(74,310),(64,385)),siva=1.86,kolr=KE,kumas=(124,470,166,540),pan=(112,480,160,660),kemer=0,sac=[.05,.035,.025],yuz=dict(goz=((172,98.5),(197.5,98.5)),burun=114,agiz=129.5,cene=147,sac=78),bel=(322,342),
  sapka=dict(x=185,h=[(50,4),(54,18),(62,29),(74,36),(84,37)])),
 '62':dict(ad='dalgic',taban='00',resim=B_+'insanlar62.png',ort=195,z=[(712,0),(672,11.5),(545,50.4),(430,82.5),(330,108.7),(245,135),(188,150),(158,157.5)],
  gov=[(158,168,222),(188,112,280),(245,128,264),(290,130,262),(330,126,264),(380,124,268),(430,122,270)],bac=[(430,122,194,196,270),(490,124,180,212,268),(545,124,172,220,268),(600,122,163,226,266),(672,130,156,234,262)],
  bot=(92,158,236,300),kol=((114,215),(84,320),(76,390)),siva=2.05,kolr=KE,kumas=(136,340,156,380),pan=(140,440,176,500),kemer=0,sac=[.10,.055,.030],yuz=dict(goz=((183,112),(209,112)),burun=128,agiz=140.5,cene=158,sac=101),bel=(300,302),sapka=dict(x=195,h=[(56,4),(60,20),(68,29),(80,33),(92,34),(100,33)])),
}
if __name__=='__main__':
    for no in AR or KD: yap(no)
