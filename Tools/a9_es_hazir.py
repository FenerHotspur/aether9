# ESKİ ŞEHİR, 1. adım (bu makinede): oyunun dökümünden (a9.SahneDok, a9.RampaTara) yerleşim listesi, arazi, zemin maskeleri ve bitki haritası.
#   python3 Tools/a9_es_hazir.py <dökümün klasörü>   ->  Kaynak_Varliklar/Florida/EskiSehir/
# Yerleşim ölçülmüştür: her parça oyundaki yerinde ve boyunda kalır. Ay ve Mars'la ilgisi yoktur.
import sys,json,re,os,struct,numpy as np,cv2
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import a9_es_zemin as Z
D=sys.argv[1].rstrip('/')+'/';C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Florida/EskiSehir/';os.makedirs(C,exist_ok=True)
N=2017;AX0,AY0=-700.,-700.      # arazi: x -700..1316, y (yukarı) -700..1316; Unreal'da y aşağıdır
ZEMIN=re.compile(r'^SM_(ED_Zemin\w*|BH_Arazi|DV_GolZemin|DV_Cayir\w*|DV_Kir\w*|EV_Tarla|EV_Avlu|EV_Yol|KB_ParkCim|DV_Marti\w*|ED_Deniz\w*|\w*Ufuk\w*|\w*Gok\w*|\w*Bulut\w*|\w*Duman\w*|\w*Toz\w*|\w*Isik\w*|\w*Hale\w*|\w*Alev\w*|\w*Sis\w*|HV_Roket\w*|EX_\w+)$')
BITKI=re.compile(r'^SM_(?!OY_|DM_)\w*_(Cali|Yulaf|Cicek|Sabal|Palm|Cam\d$|Misir|Kume|Egrelti|Ortanca|Kutucali|Mese|Cinar|Tropik|Hindistan|Degirmen|Yaprak|Trees|Ot$|Cim$|Agac$)|^SM_EV_(Duvar|Kasaba)$|^SM_OY_')
TASIT=dict(SM_TN_Van=0,SM_DV_Tanker=1,SM_DV_Otobus=2,SM_DV_Kamyonet=3,SM_DV_Ismaend=5,SM_DV_May=8)      # oyuncunun sürdükleri: A9Car
ATLA=re.compile(r'^SM_(DV_May(Kapi|Kaput)\w*|BK_(Kadro|Catal|Krank|Teker|Pedal)|DV_GolBitki|DV_Ot\d|KB_Yol|DV_SedanTeker_bos|BH_Huzme|DV_CesmeSu_bos|KB_Kir|DV_Kir|GK_\w+|HV_MkDm(E8|Yolcu|Yemek|Yatak|Gozlem|Bagaj)\w*)$')
KISI=re.compile(r'(Insan|Kisi|Adam|Kadin|Kafa|Govde_|Eldiven|_El$|_El_|Kol$|Sac$|Goz|Yuz)')
def oku():
    G={};yer={};S={}
    for ad in('us','kasaba','ev','ray'):
        f=D+'A9_Sahne_%s.json'%ad
        if not os.path.exists(f): print('eksik',f);continue
        S[ad]=json.load(open(f,encoding='utf-8'))
        for r in S[ad]:
            n=r['m'].split('.')[-1];r['n']=n
            if r['gizli'] or not n.startswith('SM_') or ZEMIN.match(n) or BITKI.search(n) or KISI.search(n) or ATLA.match(n) or '/Engine/' in r['m']: continue
            for q in r['yer']:
                k=(r['m'],round(q[0]/5),round(q[1]/5),round(q[2]/5));yer.setdefault(r['c'],set()).add(k[1:])
                G.setdefault(k,dict(m=r['m'],n=n,mat=r['mat'],golge=r['golge'],kutu=r['kutu'],q=q,c=r['c'],ilk=ad,kac=0))['kac']+=1
    return S,G
RAY=(12800.,-45500.)      # hattın yeni yeri: kasabanın doğusunda, ana sokağa paralel; istasyonun ortası. Eski oyunda hat ayrı bir bölgedeydi (x 200, y 3108 m)
YOLLAR=[[(84,300),(86,360),(83,430),(86,520),(84,606),(66,618),(50,619)],[(12,300),(9,380),(12,470),(9,560),(14,607),(30,617),(46,618)],[(84,455),(100,456),(116,455)],[(84,300),(66,290),(50,289)],[(12,300),(30,291),(46,290)],[(86,520),(150,560),(215,640),(300,720)],[(9,380),(-40,400),(-110,380),(-190,420)],[(116,455),(114,400),(116,330),(120,262),(112,236)]]
def yurur(S):      # tek parçanın yeri dökümden döküme değişiyorsa o şey hareket ediyordur (trafik): sokağın ortasında donmuş araba kalmasın
    Y={}
    for a,R in S.items():
        for r in R:
            if len(r['yer'])==1 and not r['gizli']: Y.setdefault((r['c'],r['m']),set()).add(tuple(round(v/20) for v in r['yer'][0][:2]))
    return {k for k,v in Y.items() if len(v)>1 and 'DV_Vagon' not in k[1]}      # vagonlar durur: aynı adlı üç parça üç ayrı yerdedir
if __name__=='__main__':
    S,G=oku();Y=yurur(S);L=[g for g in G.values() if (g['c'],g['m']) not in Y];print('hareketli',sorted({k[1].split('.')[-1] for k in Y}));KY=[tuple(s_[0]['yer'][0][:2]) for s_ in [[r for r in S.get('kasaba',[]) if r['n']=='SM_KB_Yol']] if s_]
    for g in L:      # demiryolu ve istasyon yeni yerine
        if 'MkDm' in g['n']: q=g['q'];g['q']=[q[0]-20000.+RAY[0],q[1]-310700.+RAY[1],q[2]-120.]+q[3:]
    ic=[g for g in L if -52000<g['q'][0]<100000 and -131600<g['q'][1]<70000 and -2600<g['q'][2]<9000 and not(g['n']=='SM_DV_May' and abs(g['q'][0]-12800)>50) and not('MkDmHat' in g['n'] and g['q'][1]>-24500)]
    say={}
    for g in ic: say[g['n']]=say.get(g['n'],0)+1
    print('parça',len(L),'alanın içinde',len(ic),'model',len(say));json.dump(sorted(say.items(),key=lambda x:-x[1]),open('/tmp/es_model.json','w'))
    json.dump(TASIT,open(C+'arac_sira.json','w'));json.dump([47.25,-292.,.12,-90.],open(C+'baslangic.json','w'));json.dump([dict(m=g['m'],n=g['n'],mat=g['mat'],g=g['golge'],q=g['q'],kutu=g['kutu']) for g in ic],open(C+'yerlesim.json','w'),separators=(',',':'))
    P,H=[Z.oku(D+'A9_Plan_%s.raw'%a,D+'A9_Plan_%s.r16'%a) for a in('us','kasaba') if os.path.exists(D+'A9_Plan_%s.r16'%a)],None
    plan=P[0][0].copy()
    for p,_ in P[1:]: plan|=p
    yuk=P[0][1]
    if len(P)>1: yuk=np.where(np.abs(P[1][1])>np.abs(yuk),P[1][1],yuk)
    # planın düzeltmesi: kasabanın yer örtüsü tek parça çimdi, döşeme sayılmıştı. Gerçek kaldırım ve sokak SM_KB_Yol'un kendi yüzlerinden çizilir.
    ix=lambda x:int((x-Z.X0)/Z.HU);iy=lambda y:int((y-Z.Y0)/Z.HU);k_=(slice(iy(130),iy(680)),slice(ix(-76),ix(170)));pu=P[0][0].copy();pu[iy(192):]&=~np.uint8(4);plan[k_]=(plan[k_]&~np.uint8(4))|(pu[k_]&4);yp=json.load(open(C+'yol_plan.json'));sok=np.zeros(plan.shape,np.uint8);kal=sok.copy()
    for ad,hd in(('EV_Yol',sok),('KB_Bina',kal)):
        for f in yp[ad]: cv2.fillPoly(hd,[np.int32([((47.25-y-Z.X0)/Z.HU,(354.5+x-Z.Y0)/Z.HU) for x,y in f])],1)
    plan[kal>0]|=4;sok=(sok>0)&(kal==0)
    g_=(slice(iy(-137),iy(-72)),slice(ix(40),ix(128)));isk=plan[iy(-106.2):iy(-103.8),ix(55.7):ix(67.8)].copy();plan[g_]=0;plan[iy(-106.2):iy(-103.8),ix(55.7):ix(67.8)]=isk|5      # gölün sazı ve ağacı katı sayılmıştı; iskele kalır
    kap=nd.binary_closing((plan&1)>0,iterations=2);dol=nd.binary_fill_holes(kap)&~kap;et,n=nd.label(dol);al=nd.sum(dol,et,range(1,n+1))*.25;ic_=np.isin(et,1+np.nonzero((al>4)&(al<900))[0]);plan[ic_]|=7      # yapının içi: döşeme ve çatı
    for g in ic:      # ray ve istasyon yeni yerinde
        if 'MkDm' not in g['n']: continue
        X,Y_=g['q'][0]*.01,-g['q'][1]*.01
        if 'Hat' in g['n']: plan[iy(Y_-.2):iy(Y_+9.8),ix(X-1.4):ix(X+1.4)+1]|=8
        elif 'Peron' in g['n']: plan[iy(Y_-9.7):iy(Y_+.1),ix(X-6.6):ix(X-1.7)]|=4
        elif 'Gar' in g['n']: plan[iy(Y_-14):iy(Y_+14),ix(X-6):ix(X+6)]|=3
    K,U,ar=Z.zemin(plan,yuk,[dict(m=g['m'],gizli=0,yer=[g['q']]) for g in ic],sok,YOLLAR);print('uğrak',len(U),'araç',len(ar))
    # arazi: ölçülmüş zemin; döşemenin ve yapının altında 6 cm aşağıda, aynı düzlemde iki yüzey kalmasın
    a=np.zeros((N,N),np.float32);kapa=cv2.resize(nd.binary_dilation((plan&5)>0,iterations=1).astype(np.float32),(Z.W//2,Z.H//2),interpolation=cv2.INTER_AREA)
    h=yuk-.06*np.minimum(kapa*2,1);jy=np.clip(np.arange(N)+int(AY0-Z.Y0),0,Z.H//2-1);jx=np.clip(np.arange(N)+int(AX0-Z.X0),0,Z.W//2-1);a=h[np.ix_(jy,jx)][::-1]      # satır 0: Unreal'ın en küçük y'si
    np.clip(a/.15*128+32768,0,65535).round().astype('<u2').tofile(C+'arazi_es.r16')
    def kare(x):      # 0,5 m plan -> arazinin karesi, 4096
        y0,x0=int((AY0-Z.Y0)*2),int((AX0-Z.X0)*2);jy=np.clip(np.arange(4032)+y0,0,Z.H-1);jx=np.clip(np.arange(4032)+x0,0,Z.W-1);return cv2.resize(np.uint8(np.clip(x,0,1)*255)[np.ix_(jy,jx)][::-1],(4096,4096),interpolation=cv2.INTER_LINEAR)
    b=lambda *k:np.dstack([kare(K[i]) for i in k]);cv2.imwrite(C+'T_ES_Zemin1.png',b('kum','nem','top','bak'));cv2.imwrite(C+'T_ES_Zemin2.png',b('cak','yap','uzun','yag'))
    ds=nd.distance_transform_edt(~(sok|(K['yt']>.45)))*.5;bos=(1-K['kapa'])*(ds>.9)*(1-K['yag']);dk=nd.distance_transform_edt((plan&1)==0)*.5;dd=nd.distance_transform_edt((plan&4)==0)*.5;dr=nd.distance_transform_edt((plan&8)==0)*.5 if (plan&8).any() else dk*0+99;ot=K['uzun']*bos*(1-K['top']);kisa=K['bak']*bos*(1-K['top'])
    ag=((dk>4.5)&(dk<26)&(dd>3.2)&(dr>7)&(ds>4.5)).astype(np.float32)*(1-K['top'])*.9+((dk>=26)&(dd>6)&(dr>9)&(ds>6))*.35*(Z.pus(plan.shape,60.,21)>.55);cal=((dk>.9)&(dk<2.2)&(dd>1.6)&(dr>4))*(1-K['top'])*bos*(Z.pus(plan.shape,5.,22)>.45)      # ağaç: arka bahçede ve boş arsada; çalı: duvar dibinde, kapının önünde değil
    H_=np.dstack([kare(x) for x in(cal,kisa,ot,ag)]);cv2.imwrite(C+'T_ES_Bitki.png',H_)      # R uzun ot, G biçilmiş çim, B çalı, A ağaç
    o=Z.onizle(K,None);o[(plan&4)>0]=(98,96,94);o[(plan&1)>0]=(62,60,70);o[(plan&3)==3]=(96,104,150);o[(plan&8)>0]=(60,70,120);[cv2.circle(o,(x,y),2,(0,220,255),-1) for y,x,_ in U];cv2.imwrite('/tmp/es_plan.png',o[::-1])
