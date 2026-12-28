"""FIRLATMA RAMPASI, 2. adım: yeni haritadaki setin beton döşemesi, alev kanalı, paletli yolu, asfaltı ve kendi arazisine oturan yakıt tankları. Kule, köprü ve roket eski üssün modelleridir (değişmeden).
Eksen: rampanın ortası sıfır, z deniz seviyesinden metre; Blender y'si Unreal'in tersi. -> Kaynak_Varliklar/Florida/Rampa/SM_RP_*.fbx     python3 Tools/a9_rp_mesh.py"""
import os,sys,json,ast
_b=os.path.dirname(os.path.abspath(__file__));KF=_b+'/../Kaynak_Varliklar/Florida/'
_s=open(_b+'/a9_ks_mesh.py',encoding='utf-8').read().split('Z=28.5;KX,KY')[0];exec(_s.replace("'..','Kaynak_Varliklar','EarthSide','Yuruyus'","'..','Kaynak_Varliklar','Florida','Rampa'").replace("BURA=os.path.dirname(os.path.abspath(__file__))","BURA=_b"))
import numpy as np,shapely.geometry as G,shapely,mapbox_earcut as ec
KIR,CEL,BET,TAN,GAL,SAR,YES,KOY,TEL,TAB,PRJ='ED_Kule','ED_Celik','ED_Beton','ED_Tank','ED_KuleKorkuluk','ED_SariBoya','ED_Yesil','ED_Koyu','ED_Tel','ED_Tabela','ED_Projektor'
YER=json.load(open(KF+'Rampa/yer.json'));CX,CY=YER['merkez'];T=YER['tepe'];_h=(np.fromfile(KF+'arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)/128*.15
def zem(x,y):
    X,Y=CX+x+1150,CY-y+1700;i,j=int(X),int(Y);u,v=X-i,Y-j;return float((_h[j,i]*(1-u)+_h[j,i+1]*u)*(1-v)+(_h[j+1,i]*(1-u)+_h[j+1,i+1]*u)*v)
# eski üssün tank, köprü, pompa çizen işlevleri: metinleri okunur, dosya çalıştırılmaz
_t=open(_b+'/a9_hal_mesh.py',encoding='utf-8').read();TU=dict(lox=(0,430/1024,1000/2048,730/1024),lh2=(1010/2048,430/1024,2010/2048,730/1024))
for d in ast.parse(_t).body:
    if isinstance(d,ast.FunctionDef) and d.name in('merdiven','kure','kopru','pompa','dolap','bina'): exec(ast.get_source_segment(_t,d))
def alan(p,poly,z,n,ol=4.,yuk=True):      # düz ya da z(x,y) yüzey; uv metreden
    zf=z if callable(z) else (lambda x,y:z)
    for q in(poly.geoms if hasattr(poly,'geoms') else [poly]):
        if q.area<.01: continue
        R=[np.array(q.exterior.coords)[:-1]]+[np.array(r.coords)[:-1] for r in q.interiors];V=np.concatenate(R);I=ec.triangulate_float64(V,np.cumsum([len(r) for r in R]).astype('uint32')).reshape(-1,3)
        for t in I:
            a=V[t];s=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[1,1]-a[0,1])*(a[2,0]-a[0,0]);t=t if (s>0)==yuk else t[::-1];p.yuz([(V[i][0],V[i][1],zf(*V[i])) for i in t],n,[(V[i][0]/ol,V[i][1]/ol) for i in t])
def duvar(p,L,z0,z1,n,ol=4.):      # dik yüz: L boyunca, z0(x,y)..z1(x,y); soldan bakılır
    u=0.
    for a,b in zip(L,L[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]);f=lambda z,q:z(*q) if callable(z) else z;A0,A1,B0,B1=f(z0,a),f(z1,a),f(z0,b),f(z1,b);p.yuz([(*a,A0),(*b,B0),(*b,B1),(*a,A1)],n,[(u/ol,A0/ol),((u+d)/ol,B0/ol),((u+d)/ol,B1/ol),(u/ol,A1/ol)]);u+=d
# ================================================= beton döşeme, alev kanalı, saptırıcı
p=P();r=100.;k=r*2/(1.02*math.sqrt(2))-r;sek=G.Polygon([(r,k),(k,r),(-k,r),(-r,k),(-r,-k),(-k,-r),(k,-r),(r,-k)]);BA,SO,YA=-46.,157.,9.;TABAN=lambda x,y=0:float(np.interp(x,[BA,SO],YER['taban']))
kanal=G.box(BA,-YA,SO,YA);sahan=sek.difference(kanal);IZG=9.
for i in range(-12,12):      # levha levha: her köşede köşe noktası olsun, ışık ve leke düzgün dağılsın
    for j in range(-12,12):
        q=sahan.intersection(G.box(i*IZG,j*IZG,(i+1)*IZG,(j+1)*IZG))
        if not q.is_empty: alan(p,q if q.geom_type in('Polygon','MultiPolygon') else G.Polygon(),T,'RP_Beton')
dis=[c for c in sek.exterior.coords];dis=[a if a is not None else a for a in dis]
if not G.LinearRing(dis).is_ccw: dis=dis[::-1]
duvar(p,dis,T-.9,T,'RP_Beton')
bas=lambda x,y=0:T if x<=100 else max(T-(x-104)/3.+.45,TABAN(x)+.5) if x>104 else T      # duvarın başı setin yamacını izler
xs=[BA]+[float(v) for v in range(-40,101,10)]+[104.]+[float(v) for v in range(112,157,8)]+[SO]
for s in(-1,1):
    L=[(x,s*YA) for x in xs];L=L if s>0 else L;L=L[::-1] if s>0 else L;duvar(p,L[::-1] if s<0 and False else L,lambda x,y:TABAN(x)-.2,bas,'RP_Tugla')
    for a,b in zip(xs,xs[1:]):
        if b<=100: continue
        a=max(a,99.);A=[(a,s*YA),(b,s*YA),(b,s*(YA+2.6)),(a,s*(YA+2.6))];A=A if s>0 else A[::-1];p.yuz([(x,y,bas(x)) for x,y in A],'RP_Beton',[(x/4,y/4) for x,y in A]);D=[(a,s*(YA+2.6)),(b,s*(YA+2.6))];D=D[::-1] if s>0 else D;duvar(p,D,lambda x,y:bas(x)-2.2,bas,'RP_Beton')
    D=[(SO,s*YA),(SO,s*(YA+2.6))];duvar(p,D if s>0 else D[::-1],TABAN(SO)-1.5,bas(SO),'RP_Beton')
duvar(p,[(BA,YA),(BA,-YA)],TABAN(BA)-.2,T,'RP_Tugla')
for a,b in zip(xs,xs[1:]): A=[(a,-YA),(b,-YA),(b,YA),(a,YA)];p.yuz([(x,y,TABAN(x)) for x,y in A],'RP_Tugla',[(x/4,y/4) for x,y in A])
# tek yönlü saptırıcı: alevi doğuya çevirir. Eğri çelik kasa üstünde refrakter kaplama
E=[(-15.+u*33.,TABAN(0)+.3+(T-2.6-TABAN(0))*(1-math.sin(u*math.pi/2))**1.35) for u in np.linspace(0,1,13)]
for (a,za),(b,zb) in zip(E,E[1:]): p.yuz([(a,-8.4,za),(b,-8.4,zb),(b,8.4,zb),(a,8.4,za)],'RP_Tugla',[(a/4,-2.1),(b/4,-2.1),(b/4,2.1),(a/4,2.1)])
for s in(-1,1):
    for (a,za),(b,zb) in zip(E,E[1:]): q=[(a,s*8.4,TABAN(a)),(b,s*8.4,TABAN(b)),(b,s*8.4,zb),(a,s*8.4,za)];p.yuz(q if s<0 else q[::-1],CEL)
p.yuz([(E[0][0],8.4,TABAN(-15)),(E[0][0],-8.4,TABAN(-15)),(E[0][0],-8.4,E[0][1]),(E[0][0],8.4,E[0][1])],CEL)
for y in(-6.3,-2.1,2.1,6.3): p.boru((E[0][0]-.4,y,TABAN(-15)),(E[0][0]-6.,y,TABAN(-20)),.0001,CEL,3) if 0 else p.boru((E[0][0],y,E[0][1]-.4),(E[0][0]-6.,y,TABAN(-20)),.26,CEL,8)
for s in(-1,1):      # su perdesi borusu: saptırıcıya ve kanala su basar
    p.boru((BA+1,s*(YA-.5),T-1.6),(SO-58,s*(YA-.5),T-1.6),.34,GAL,10)
    for x in range(-40,98,6): p.boru((x,s*(YA-.5),T-1.6),(x+.25,s*(YA-1.2),T-2.1),.11,GAL,6)
    korkuluk(p,(BA-.4,s*(YA+.45)),(-14.,s*(YA+.45)),T,1.07,SAR);korkuluk(p,(16.,s*(YA+.45)),(99.,s*(YA+.45)),T,1.07,SAR)
korkuluk(p,(BA-.4,-YA-.45),(BA-.4,YA+.45),T,1.07,SAR)
for s in(-1,1): merdiven(p,60.,s*(YA-.12),TABAN(60),T+1.,0,1)
for a in range(8):      # döşemenin kenarı: alçak beton babalar arasında zincir yerine boru korkuluk; paletli yolu, araç yolu ve kanal açık
    A,B=[np.array(sek.exterior.coords[q][:2]) for q in(a,a+1)];n=int(np.hypot(*(B-A))//6)
    for i in range(n):
        u,v=A+(B-A)*i/n,A+(B-A)*(i+1)/n;m=(u+v)/2
        if (m[0]<-95 and -36<m[1]<26) or (m[0]>95 and abs(m[1])<13): continue
        korkuluk(p,u*.994,v*.994,T,1.07,GAL)
p.yaz('SM_RP_Doseme')
# ================================================= paletli yolu: iki şerit ırmak taşı, ortası çim
p=P();ys=[(8.,20.5),(-20.5,-8.)];X=[float(v) for v in np.arange(610-CX,-98.9,6.)]+[-99.]
for y0,y1 in ys:
    for a,b in zip(X,X[1:]):
        z=lambda x,y:max(zem(x,y),zem(x,(y0+y1)/2)-.05)+.16 if x<-103 else T+.02
        for c,d in((y0,(y0+y1)/2),((y0+y1)/2,y1)): A=[(a,c),(b,c),(b,d),(a,d)];p.yuz([(x,y,z(x,y)) for x,y in A],'RP_IrmakTasi',[(x/4,y/4) for x,y in A])
    for y,s in((y0,-1),(y1,1)):
        for a,b in zip(X,X[1:]): D=[(a,y),(b,y)];D=D if s<0 else D[::-1];duvar(p,D,lambda x,y:zem(x,y)-.4,lambda x,y:max(zem(x,y),zem(x,(y0+y1)/2)-.05)+.16 if x<-103 else T+.02,'RP_IrmakTasi')
p.yaz('SM_RP_PaletYolu')
# ================================================= araç yolu
p=P();A=np.array([(a-CX,CY-b) for a,b,_ in YER['arac']]);u=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))];t=np.arange(0,u[-1]+.1,3.);L=np.c_[np.interp(t,u,A[:,0]),np.interp(t,u,A[:,1])]
for _ in range(3): L[1:-1]=(L[:-2]+2*L[1:-1]+L[2:])/4
L=np.r_[L,[[-99.,L[-1,1]]]];D=np.gradient(L,axis=0);D/=np.hypot(*D.T)[:,None];N_=np.c_[-D[:,1],D[:,0]]
def yz(q): return max(zem(*q),0)+.10 if q[0]<-103 else T+.02
for (a,na),(b,nb) in zip(zip(L,N_),zip(L[1:],N_[1:])):
    for c,d in((-3.4,0.),(0.,3.4)): q=[a+na*c,b+nb*c,b+nb*d,a+na*d];p.yuz([(*v,yz(v)) for v in q],'RP_Asfalt',[(v[0]/4,v[1]/4) for v in q])
    for c,s in((-3.4,-1),(3.4,1)): q=[a+na*c,b+nb*c];q=q if s<0 else q[::-1];duvar(p,q,lambda x,y:zem(x,y)-.4,lambda x,y:yz((x,y)),'RP_Asfalt')
p.yaz('SM_RP_AracYolu')
# ================================================= yakıt: tek küre, pompa, boru köprüsü setin yamacını tırmanıp döşemeye çıkar
for ad,yer_,yz_,uc in(('SM_RP_TankLox',YER['lox'],'lox',(-40.,60.)),('SM_RP_TankLh2',YER['lh2'],'lh2',(46.,-52.))):
    p=P();cx,cy=yer_[0]-CX,CY-yer_[1];yon=math.atan2(-cy,-cx);kure(p,cx,cy,9.6,yz_,yon+.15);w=Vector((-cx,-cy)).normalized();q=Vector((cx,cy))+w*15;kopru(p,q,(uc[0]*1.55,uc[1]*1.55));kopru(p,(uc[0]*1.55,uc[1]*1.55),uc)
    e=Vector((-w.y,w.x));a=Vector((cx,cy))+w*13+e*7;pompa(p,a.x,a.y,yon);a=Vector((cx,cy))+w*13-e*7;pompa(p,a.x,a.y,yon);a=Vector((cx,cy))+w*6-e*17;[dolap(p,a.x+i*3.6,a.y,0.,n) for i,n in enumerate((YES,CEL,YES))];p.yaz(ad)
