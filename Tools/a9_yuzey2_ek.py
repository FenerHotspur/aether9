# Sahibinin döşenen yüzeyleri (Paketler_2612/yuzey2/asil 03-07) -> Paket/Yuzey2/{terrazo2,mese2,lino2,siva2,tugla2}.png
# Muşamba resminde derzler iki ayrı ızgara gibi üst üste düşmüş; karoların temiz parçalarından eşit karo dizilir. Ötekiler olduğu gibi.
import cv2,numpy as np
R='/home/claude/aether9/Kaynak_Varliklar/';S=R+'Paketler_2612/yuzey2/asil/';K=R+'Paket/Yuzey2/';o=lambda n:cv2.imread(S+n+'.jpg')
def dikis(a): return float(np.abs(a[:,0].astype(float)-a[:,-1]).mean()),float(np.abs(a[0].astype(float)-a[-1]).mean()),float(np.abs(a[:,300].astype(float)-a[:,301]).mean())
for n,ad in(('03_terrazo','terrazo2'),('04_mese','mese2'),('06_siva','siva2'),('07_tugla','tugla2')): a=o(n);print(ad,a.shape,'dikis %.1f %.1f, icerisi %.1f'%dikis(a));cv2.imwrite(K+ad+'.png',a)
a=o('05_linolyum');KY=[(4,90,78,76)];r=np.random.default_rng(5);N=128;k_=[(0,86,'k',86,84),(86,86,'s',84,82)]
ac=[(91,8,74,72),(262,92,44,72),(346,8,76,72),(432,92,76,72),(604,262,74,72),(690,92,72,72),(860,262,74,72),(90,518,74,74),(346,518,76,74),(432,602,76,72),(860,518,74,74),(690,860,72,72)];ko=[(262,8,44,72),(518,92+128,40,30),(316,92,106,72),(604,92,74,72),(690,8,72,72),(346,346,76,74),(432,262,76,72),(604,346,74,74),(860,346,74,74),(690,518,72,74),(346,602,76,74),(90,860,74,72)]
t=np.zeros((1024,1024,3),np.uint8)
for i in range(8):
    for j in range(8):
        L=ac if (i+j)%2 else ko;x,y,w,h=L[int(r.integers(len(L)))];p=a[y+4:y+h-4,x+4:x+w-4];m=min(p.shape[:2]);p=cv2.resize(p[:m,:m],(N-3,N-3),interpolation=cv2.INTER_CUBIC);p=np.rot90(p,int(r.integers(4))).copy();d=np.minimum.outer(np.minimum(np.arange(N-3),N-4-np.arange(N-3)),np.full(N-3,99));e=np.minimum(d,d.T)
        q=np.full((N,N,3),(74,88,96),np.uint8);q[1:N-2,1:N-2]=np.clip(p*(1-.16*np.exp(-e/2.5))[...,None]*(1+r.uniform(-.05,.05)),0,255);t[i*N:i*N+N,j*N:j*N+N]=q
cv2.imwrite(K+'lino2.png',t);cv2.imwrite('/tmp/x/lino.jpg',cv2.resize(t,(600,600),interpolation=cv2.INTER_AREA))
