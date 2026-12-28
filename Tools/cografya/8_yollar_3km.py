# 3 x 3 km halkasının yolları: 4_yollar.py ile aynı makine, yollar_3km.json. Eski karedeki yollara dokunmaz.
# YOLLAR (3. aşama): yollar.json (1976 paftası) + 3_arazi.py çıktısı -> yolun oturduğu düzeltilmiş arazi, zemin maskesi, yol örgüleri (FBX) ve yerleşimleri.
# Yolun yüksekliği uydurma değildir: arazinin yol koridoru boyunca yumuşatılmış hâlidir, 18 cm dolgu ile (hendek üstünde menfez).
import json,os,sys,cv2,numpy as np
from shapely.geometry import LineString,Polygon,MultiPolygon,box,Point
from shapely.ops import unary_union
import mapbox_earcut as ec
G='/tmp/g3/';C='/home/claude/aether9/Kaynak_Varliklar/Florida/';N=3025;Z0=-.29;ZO=15.;D=json.load(open(C+'yollar_3km.json'));D['yollar']=[(a,k,[(x+450,y+200) for x,y in n]) for a,k,n in D['yollar']]
GEN=dict(ana=7.3,cadde=6.7,sokak=5.5,toprak=3.6);BAN=dict(ana=2.4,cadde=1.5,sokak=.8,toprak=.5);KAT=dict(ana=.020,cadde=.014,sokak=.008,toprak=.002)      # şerit genişliği 12, 11, 9 ft; banket YAKLAŞIK
def egri(p,ar=3.):      # köşeleri yuvarlanmış, eşit aralıklı eksen
    p=np.array(p,float)
    for _ in range(3):
        q=[p[0]]
        for a,b in zip(p[:-1],p[1:]): q+=[a*.75+b*.25,a*.25+b*.75]
        p=np.array(q[:1]+q[2:-1]+[p[-1]])
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(2,int(round(s[-1]/ar))+1);t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])],t
Y_=[(a,k,*egri(p)) for a,k,p in D['yollar']]
R=np.load(G+'son.npz')['R'].astype('f4');R0=R.copy();m=np.zeros((N,N),'u1');b=np.zeros((N,N),'u1')
for a,k,p,t in Y_:
    q=np.int32(np.round(p*16));cv2.polylines(m,[q],False,1,int(round(GEN[k])),shift=4);cv2.polylines(b,[q],False,1,int(round(GEN[k]+2*BAN[k])),shift=4)
bl=lambda a,s:cv2.GaussianBlur(a.astype('f4'),(0,0),s);ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
gec=R>.35;w=bl((b>0)&gec,13);Z=np.where(w>1e-4,bl(np.where((b>0)&gec,R,0),13)/np.maximum(w,1e-4),R);Z=bl(Z,2.5)+.18                    # yolun üst yüzü
u=cv2.distanceTransform((b==0).astype('u1'),cv2.DIST_L2,5);ic=cv2.distanceTransform(b,cv2.DIST_L2,5);R2=np.where(b>0,Z-.03-.09*ss(1.,2.4,ic-0*u),R);yam=ss(7,0,u)*(b==0);R2=np.where(b>0,R2,R*(1-yam)+(Z-.03)*yam).astype('f4');ys_=np.arange(N);ds=np.maximum(np.maximum(450-ys_,ys_-2466),0)[None,:]+np.maximum(np.maximum(200-ys_,ys_-2216),0)[:,None];wk=ss(0,9,ds.astype('f4'));R2=np.where(ds==0,R0,R0*(1-wk)+R2*wk).astype('f4');Z=np.where(ds<14,cv2.GaussianBlur(R0,(0,0),1.2)+.03,Z)*1.+0;np.save(G+'yollu.npy',R2)
np.clip(np.round((R2+Z0)*100/ZO*128+32768),0,65535).astype('<u2').tofile(C+'arazi_3km_yollu.r16')
mk=cv2.resize(cv2.imread(C+'T_FL3_Zemin.png',-1),(4096,4096),interpolation=cv2.INTER_CUBIC).astype('f4')/255;bk=cv2.resize(ss(2.2,0,u)*(1-.0),(4096,4096),interpolation=cv2.INTER_AREA);mk[...,2]=np.maximum(mk[...,2]*(1-0*bk),bk*.95);mk[...,:2]*=(1-bk)[...,None];mk[...,3]*=(1-bk);ex_=(np.arange(4096)+.5)*3025/4096;es_=cv2.remap(cv2.imread(C+'T_FL_Zemin_Yollu.png',-1).astype('f4')/255,np.tile(((ex_-450)*2048/2017-.5).astype('f4'),(4096,1)),np.tile(((ex_-200)*2048/2017-.5).astype('f4')[:,None],(1,4096)),cv2.INTER_LINEAR);ic_=(ex_>450)&(ex_<2467);iy_=(ex_>200)&(ex_<2217);mk[np.ix_(iy_,ic_)]=es_[np.ix_(iy_,ic_)];cv2.imwrite(C+'T_FL3_Zemin_Yollu.png',(np.clip(mk,0,1)*255).astype('u1'))
def z(x,y): return cv2.remap(Z.astype('f4'),np.float32([np.atleast_1d(x)]),np.float32([np.atleast_1d(y)]),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
# --- örgüler: her parça ~150 m; u = enine metre, v = boyuna metre. Malzeme yuvaları: 0 asfalt, 1 toprak, 2 beyaz çizgi
P=[];sek={}
for a,k,p,t in Y_: sek[a]=(k,LineString(p).buffer(GEN[k]/2,cap_style=2))
sira=['toprak','sokak','cadde','ana']
def parca(ad,yuva,V,F,UV): P.append((ad,yuva,np.array(V,float),F,np.array(UV,float)))
def serit(ad,p,t,sol,sag,yuva,dz,n=2):
    d=np.gradient(p,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];nr=np.c_[-d[:,1],d[:,0]];V=[];UV=[];F=[]
    for j in range(n+1):
        o=sol+(sag-sol)*j/n;q=p+nr*o;V.append(np.c_[q,z(q[:,0],q[:,1])+dz]);UV.append(np.c_[np.full(len(p),o),t])
    V=np.concatenate(V);UV=np.concatenate(UV);L=len(p)
    for j in range(n):
        for i in range(L-1): A,B,E,H=j*L+i,j*L+i+1,(j+1)*L+i+1,(j+1)*L+i;F+=[(A,E,B),(A,H,E)]
    parca(ad,yuva,V,F,UV)
top=0
for a,k,p,t in Y_:
    top+=t[-1];adim=50
    for i in range(0,len(p)-1,adim):
        s=slice(i,min(i+adim,len(p)-1)+1);h=GEN[k]/2;serit('%s_%02d'%(a,i//adim),p[s],t[s],-h,h,1 if k=='toprak' else 0,KAT[k],4)
    if k in('ana','cadde'):      # orta çizgi: kesik; kavşakta kesilir. 1960'ların kuralı: beyaz (MUTCD 1961); sarı 1971'den sonra
        yas=unary_union([g.buffer(2.) for n_,(kk,g) in sek.items() if n_!=a and kk!='toprak' and (sira.index(kk)>=sira.index(k) or kk=='cadde')] or [Point(-999,-999)]);n=0;V=[];F=[];UV=[]
        for s0 in np.arange(6,t[-1]-8,12.19):      # 15 ft çizgi, 25 ft boşluk = 40 ft
            ts=np.linspace(s0,s0+4.57,3);q=np.c_[np.interp(ts,t,p[:,0]),np.interp(ts,t,p[:,1])]
            if yas.intersects(LineString(q)): continue
            d=q[-1]-q[0];d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*.051;o=len(V)
            for c in q: 
                for e in(-1,1): r=c+nr*e;V.append((*r,float(z(*r)[0])+KAT[k]+.006));UV.append((e*.051,0))
            for j in(0,2): F+=[(o+j,o+j+3,o+j+2),(o+j,o+j+1,o+j+3)]
            if len(V)>1500: parca('%s_cizgi_%02d'%(a,n),2,V,F,UV);V=[];F=[];UV=[];n+=1
        if V: parca('%s_cizgi_%02d'%(a,n),2,V,F,UV)
# --- kavşak köşeleri: 7,5 m yarıçaplı dolgu
asf=unary_union([g for k,g in sek.values() if k!='toprak']);kos=asf.buffer(7.5,quad_segs=6).buffer(-7.5,quad_segs=6).difference(asf.buffer(.02));kk=[g for g in(kos.geoms if isinstance(kos,MultiPolygon) else [kos]) if g.area>.3]
for i,g in enumerate(kk):
    g=g.buffer(.12).simplify(.05);g=g if isinstance(g,Polygon) else max(g.geoms,key=lambda q:q.area)
    if g.interiors or g.area>400: continue
    v=np.array(g.exterior.coords)[:-1];f=ec.triangulate_float64(v,np.array([len(v)],'uint32')).reshape(-1,3);V=np.c_[v,z(v[:,0],v[:,1])+.004];ar=lambda f:(lambda a,b:a[0]*b[1]-a[1]*b[0])(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    parca('kose_%03d'%i,0,V,[tuple(x) if ar(x)<0 else (x[0],x[2],x[1]) for x in f],v*0+np.c_[np.zeros(len(v)),v[:,1]])
print('yol %.1f km, %d parça, %d üçgen, %d köşe; dolgu en çok %.2f, kazı en çok %.2f m'%(top/1000,len(P),sum(len(q[3]) for q in P),len(kk),(R2-R)[b>0].max(),-(R2-R)[b>0].min()))
for a,k,p,t in Y_: 
    zz=z(p[:,0],p[:,1]);e=np.abs(np.gradient(zz,t));
    if e.max()>.05: print('egim',a,'%.1f%%'%(e.max()*100),p[e.argmax()].round())
np.savez(G+'yol_parca.npz',ad=[q[0] for q in P],yuva=[q[1] for q in P],V=np.array([q[2] for q in P],object),F=np.array([np.array(q[3]) for q in P],object),UV=np.array([q[4] for q in P],object))
