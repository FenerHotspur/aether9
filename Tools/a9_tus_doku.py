# Sahibin v2 tuş işaretleri (Paketler_2412/tuslar) -> tek atlas T_A9_Tus + C++ tablosu.
# Çalıştır: python3 Tools/a9_tus_doku.py
import os,cv2,numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=K+'/Kaynak_Varliklar/Paketler_2412/tuslar/aether9_ui_%s_keys_v2.png'
AD=dict(xbox='A B X Y LB RB LT RT LS RS View Menu D-PAD'.split(),
 ps5='Triangle Circle Cross Square L1 R1 L2 R2 L3 R3 Options Touchpad PS-PAD'.split(),
 keyboard='E F R Q TAB ESC W SHIFT CTRL SPACE A S D LMB RMB'.split())
H=80;W=1024;Y=512;T=np.zeros((Y,W,4),np.float32);x,y=2,2;tab=[]
def koy(ad,c,s):
    global x,y
    w=round(c.shape[1]*H/c.shape[0]*s);h=round(H*s)
    if x+w+2>W: x=2;y+=H+4
    c=c.astype(np.float32)/255.;c[...,:3]*=c[...,3:];c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA);oy=y+(H-h)//2
    T[oy:oy+h,x:x+w]=c;tab.append((ad,x,y,w,H));x+=w+4
for k,adlar in AD.items():
    i=cv2.imread(B%k,-1);a=(i[...,3]>60).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9)))
    n,l,s,_=cv2.connectedComponentsWithStats(a);q=[tuple(map(int,s[j])) for j in range(1,n) if s[j][4]>5000]
    q=sorted(q,key=lambda r:(round((r[1]+r[3]/2)/60),r[0]));assert len(q)==len(adlar),(k,len(q),q)
    for ad,(X,Z,w,h,_) in zip(adlar,q):
        p=6;c=i[max(0,Z-p):Z+h+p,X-p:X+w+p].copy()
        if k=='keyboard' and ad in 'WASD': ad+='k'
        koy(ad,c,1.)
        if ad=='Wk':                      # boş tuş: harfin olduğu sütunların yerine kenara yakın düz sütun
            b=c.copy();o=c.shape[1]//2;sut=c[:,24:27].mean(1,keepdims=True);b[:,26:c.shape[1]-26]=sut;bos=b
koy('BOS',bos,1.)
a=T[...,3:];T[...,:3]=np.where(a>1e-3,T[...,:3]/np.maximum(a,1e-3),0)
cv2.imwrite(K+'/Kaynak_Varliklar/UI/T_A9_Tus.png',(np.clip(T,0,1)*255+.5).astype(np.uint8))
kl={'A':1,'S':1,'D':1,'W':1}
with open(K+'/Source/Aether9/Private/UI/A9KeyGlyphs.inl','w',encoding='utf-8') as f:
    f.write('// Tools/a9_tus_doku.py üretir, elle değiştirme. Ad, tür (0 Xbox, 1 PlayStation, 2 klavye), x, y, en, boy; atlas %dx%d.\n'%(W,Y))
    for j,(ad,X,Z,w,h) in enumerate(tab): f.write('{ TEXT("%s"), %d, %d.f, %d.f, %d.f, %d.f },\n'%({'PS-PAD':'D-PAD'}.get(ad,ad[:-1] if len(ad)==2 and ad[1]=='k' else ad),0 if j<13 else 1 if j<26 else 2,X,Z,w,h))
print(tab[-1],y)
