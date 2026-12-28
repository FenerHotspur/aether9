"""MEŞE YOLU, ağaçlar yeniden (sahip, 28 Aralık 2026 06:14: "O ağaçlar hiç olmamış orada, onları kaldır, daha renkli açık yeşil ince ağaçlar koy. Yolun ortasına kadar yaprakları var.").
Ağır meşeler kalkar; yerlerine ince gövdeli, açık yeşil karaağaç ve kızıl akçaağaç dikilir. Her ağacın yönü ve yoldan uzaklığı modelin GERÇEK köşelerinden hesaplanır:
yerden 6,5 m'ye kadar hiçbir yaprak asfaltın üstüne geçmez; daha yukarıda en çok 1,2 m sarkar.   Önce: a9_my_hazir.py, Saved/A9_AgacNokta.json (Tools/a9_agac_olc.py).   python3 Tools/a9_my_ince.py <A9_AgacNokta.json>"""
import numpy as np,json,struct,sys
C='/home/claude/aether9/Kaynak_Varliklar/Florida/MeseYolu/';HW=5.25;N={k:np.array(v,float)/100 for k,v in json.load(open(sys.argv[1])).items() if v};Z=np.load('/tmp/my.npz');A,NR,L=Z['A'],Z['NR'],float(Z['L']);r=np.random.default_rng(1969)
b=open(C+'bitki.bin','rb').read();p=0;BT={}
while p<len(b): ad,n=struct.unpack_from('<16sI',b,p);p+=20;BT[ad.rstrip(b'\0').decode()]=np.frombuffer(b,'<f4',5*n,p).reshape(-1,5).copy();p+=20*n
if 'Mese0' not in BT: sys.exit('bitki.bin zaten yeni: önce a9_my_hazir.py')
for k in('Elm09','Elm10','Maple10','Maple11'): v=N[k];print(k,'boy %.1f'%v[:,2].max(),'taç yarıçapı %.1f'%np.hypot(v[:,0],v[:,1]).max(),'en alçak dal %.1f'%v[np.hypot(v[:,0],v[:,1])>1.2][:,2].min())
eski=np.concatenate([BT.pop('Mese0'),BT.pop('Mese1'),BT.pop('Elm10'),BT.pop('Maple10')]);d=np.hypot(eski[:,None,0]-A[None,::4,0],eski[:,None,1]-A[None,::4,1]);i=d.argmin(1)*4;d=d.min(1);kem=(d<11)&(eski[:,4]>1.15)
hv=eski[:,2];Y={k:[] for k in('Elm09','Elm10','Maple10','Maple11')};KA=('Elm10','Maple10','Elm09','Maple10','Elm10','Maple11');tas=[]
def sig(v,s,yw,x,y,k):      # köşelerin yol eksenine uzaklığı (k çevresindeki eksen parçasına)
    c,q=np.cos(yw),np.sin(yw);P=np.c_[x+s*(v[:,0]*c-v[:,1]*q),y+s*(v[:,0]*q+v[:,1]*c)];K=slice(max(0,k-14),min(len(A),k+15),2);return np.hypot(P[:,None,0]-A[None,K,0],P[:,None,1]-A[None,K,1]).min(1),v[:,2]*s
sira=np.nonzero(kem)[0];sira=sira[np.argsort(i[sira])];son={1:-99,-1:-99}
for j in sira:
    k=int(i[j]);yan=1 if (eski[j,:2]-A[k])@NR[k]>0 else -1
    if k-son[yan]<8.5: continue
    son[yan]=k;ad=KA[r.integers(len(KA))];v=N[ad][::3];s=r.uniform(11.5,15.)/N[ad][:,2].max();en=None
    for of in np.arange(HW+3.6,HW+9.1,.6):
        q=A[k]+NR[k]*yan*of
        for yw in r.uniform(0,6.283)+np.arange(12)*.5236:
            u,z=sig(v,s,yw,*q,k);al=(HW+.25-u[z<6.5]).max(initial=-9);us=(HW-1.2-u[z>=6.5]).max(initial=-9);kot=max(al,us)
            if en is None or kot<en[0]: en=(kot,yw,q,of)
        if en[0]<=0: break
    tas.append(en[0]);Y[ad].append((*en[2],hv[j],np.degrees(en[1]),s))
print('yol boyu ağaç',len(tas),'asfalta taşan',int(np.sum(np.array(tas)>0)),'en çok %.2f m'%max(tas))
for j in np.nonzero(~kem)[0]:      # arkadaki koruluk: üçte biri seyrelir, ışık aşağı insin
    if r.random()<.34: continue
    ad=KA[r.integers(len(KA))];s=r.uniform(8.5,14.)/N[ad][:,2].max()
    if d[j]<HW+N[ad][:,0:2].max()*s*.55+3: continue
    Y[ad].append((eski[j,0],eski[j,1],hv[j],r.uniform(0,360),s))
for k,v in Y.items(): BT[k]=np.array(v,'<f4')
with open(C+'bitki.bin','wb') as f:
    for k,v in BT.items(): f.write(struct.pack('<16sI',k.encode(),len(v))+v.astype('<f4').tobytes())
print({k:len(v) for k,v in BT.items()})
