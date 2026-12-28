# İSMÆND'İN GÜNÜ: üç dondurma arabasının gerçek yollardan geçen günlük turu (sahip, 29 Aralık 00:28) -> Content/Data/Florida/ismaend.json.   python3 Tools/a9_is_yol.py [harita.png]
# Yol ağı ölçülmüş yollardan kurulur (yollar.json, yollar_3km.json); araç sağ şeritten gider, durakta sağa yanaşır: satış penceresi kaldırım yanındadır. Nokta: dünya, metre.
import json,math,heapq,sys,numpy as np
R='/home/claude/aether9/Kaynak_Varliklar/Florida/';OX,OY=700.,1500.;SERIT=dict(ana=2.6,cadde=1.9,sokak=1.5)
Y=[]
for f in('yollar.json','yollar_3km.json'):
    for r in json.load(open(R+f))['yollar']:
        ad,tur,P=(r['ad'],r['tur'],r['nokta']) if isinstance(r,dict) else r[:3]
        if tur in SERIT: Y.append((ad,tur,[(x-OX,y-OY) for x,y in P]))
N=[];E={}
def dug(p,yol): N.append((p[0],p[1],yol));E[len(N)-1]=[];return len(N)-1
for k,(ad,tur,P) in enumerate(Y):
    son=None
    for a,b in zip(P,P[1:]):
        L=math.dist(a,b);n=max(1,int(L/8.))
        for i in range(0 if son is None else 1,n+1):
            q=dug((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),k)
            if son is not None: d=math.dist(N[son][:2],N[q][:2]);E[son].append((q,d));E[q].append((son,d))
            son=q
A=np.array([(x,y) for x,y,_ in N]);K=np.array([k for *_,k in N])
for i in range(len(N)):
    d=np.hypot(*(A-A[i]).T)
    for k in set(K[(d<11.)&(K!=K[i])]): j=int(np.where(K==k,d,1e9).argmin());E[i].append((j,float(d[j])+3.));E[j].append((i,float(d[j])+3.))
def yakin(x,y): d=np.hypot(A[:,0]-x,A[:,1]-y);i=int(d.argmin());return i,float(d[i])
def git(s,t):
    D={s:0.};O={};H=[(0.,s)]
    while H:
        d,u=heapq.heappop(H)
        if u==t: break
        if d>D[u]: continue
        for v,w in E[u]:
            if d+w<D.get(v,1e18): D[v]=d+w;O[v]=u;heapq.heappush(H,(d+w,v))
    if t not in D: return None,None
    p=[t]
    while p[-1]!=s: p.append(O[p[-1]])
    return p[::-1],D[t]
def serit(p):      # sağ şerit: gidiş yönünün sağına kaydır; dünya +Y güney olduğu için sağ = (-dy, dx)
    Q=[]
    for i,u in enumerate(p):
        a=A[p[max(0,i-1)]];b=A[p[min(len(p)-1,i+1)]];d=b-a;d=d/max(np.hypot(*d),1e-6);Q.append(A[u]+np.array((-d[1],d[0]))*SERIT[Y[K[u]][1]])
    S=[Q[0]]      # aynı çizgide kalan ara noktalar atılır
    for i in range(1,len(Q)-1):
        v,w=Q[i]-S[-1],Q[i+1]-Q[i]
        if np.hypot(*v)<4.: continue
        if abs(math.atan2(v[0]*w[1]-v[1]*w[0],v@w))>.03 or np.hypot(*v)>60.: S.append(Q[i])
    return [[round(float(x),2),round(float(y),2)] for x,y in S+[Q[-1]]]
TUR=dict(Sahil=dict(saat=[10.5,17.5],durak=[('Sahil yolu, kasabanın ucu',760,300),('Sahil yolu, park kapısı',925,-330),('Liman yolu, iskele',1040,-1185)]),
 Okul=dict(saat=[11.,18.],durak=[('Okul caddesi',538,470),('Evin sokağı',700,112),('Lokanta',57,96),('Kasaba batı',-120,40)]),
 Liman=dict(saat=[13.,20.],durak=[('Rıhtım, vincin önü',-250,-1282),('Rıhtım doğu',150,-1320),('Liman yolu, üs kapısı',400,-900)]))
O=dict(araba=[]);print(len(N),'düğüm')
for ad,t in TUR.items():
    D=[];uz=0.
    for n,x,y in t['durak']: i,d=yakin(x,y);D.append((n,i,d))
    B=[]
    for (n,i,d),(m,j,_) in zip(D,D[1:]+D[:1]):
        p,L=git(i,j);print(ad,n,'->',m,'yol' if p else 'YOL YOK',L and round(L),'durağa uzaklık %.0f'%d,Y[K[i]][0]);assert p;uz+=L;B.append(dict(durak=n,yol=serit(p)))
    O['araba'].append(dict(ad=ad,saat=t['saat'],tur_m=round(uz),bacak=B))
json.dump(O,open('/home/claude/aether9/Content/Data/Florida/ismaend.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
import cv2
g=np.full((1500,1500,3),235,'uint8');px=lambda p:(int((p[0]+1100)/2),int((p[1]+1600)/2))
for ad,tur,P in Y: [cv2.line(g,px(a),px(b),(170,170,170),2,cv2.LINE_AA) for a,b in zip(P,P[1:])]
for a,c in zip(O['araba'],((60,60,220),(40,150,60),(200,110,30))):
    for b in a['bacak']: [cv2.line(g,px(p),px(q),c,3,cv2.LINE_AA) for p,q in zip(b['yol'],b['yol'][1:])];cv2.circle(g,px(b['yol'][0]),9,c,-1,cv2.LINE_AA)
cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else '/tmp/is_yol.png',g)
