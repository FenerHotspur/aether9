"""Kumaş, sahibin kişi resminden: önden görünüş, kolları inmiş modelin üstüne parça parça (gövde, iki kol, iki bacak) giydirilir. Resmin ışığı ayıklanır, kıvrımlar hem renge hem kabartıya geçer.
Elle verilen: yer işaretleri (resim pikseli, kırpılmış karede). Gerisi modelden ölçülür."""
import sys;sys.path.insert(0,'/tmp/cn')
import numpy as np,cv2
from ciz import ras
K=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Florida/Insanlar/sahip/11_tamirci_eddie.jpg')[60:1420,40:660].astype('f');SC=690.;R=2048
z=np.load('/tmp/ek2/m.npz');P=z['P1'];T=z['T'];mi=z['mi'];uv=z['uv'];kol=z['kol'];D0='/tmp/ced/zip4/Kaynak_Varliklar/Ekip/Beden/Dokular/'
ESK=cv2.imread(sys.argv[1] if len(sys.argv)>1 else '/tmp/ek2/eski_BC.png').astype('f')
I=lambda y,L:np.interp(y,[a for a,_ in L],[b for _,b in L])
# --- resim: ışık ayıklanır. kumaşın yavaş değişen parlaklığı (stüdyo ışığı) bölünür, kıvrım ve leke kalır
hsv=cv2.cvtColor(K.astype('uint8'),cv2.COLOR_BGR2HSV);kum=np.zeros(K.shape[:2],'uint8')
cv2.fillPoly(kum,[np.int32([(118,285),(190,262),(285,345),(380,262),(446,285),(505,415),(428,462),(424,590),(150,590),(150,465),(62,420)])],255);cv2.fillPoly(kum,[np.int32([(182,648),(400,648),(410,860),(432,900),(430,1232),(345,1232),(305,900),(284,802),(258,900),(222,1232),(137,1232),(133,900),(160,850)])],255)
kum=((kum>0)&(hsv[...,1]<52)&(hsv[...,2]>60)).astype('f');g=cv2.cvtColor(K.astype('uint8'),6).astype('f')
def yumusak(a,s): return cv2.GaussianBlur(a*kum,(0,0),s)/np.maximum(cv2.GaussianBlur(kum,(0,0),s),1e-3)
ic=cv2.GaussianBlur(cv2.erode((cv2.morphologyEx(kum,cv2.MORPH_CLOSE,np.ones((9,9)))),np.ones((7,7))),(0,0),2.5);L=yumusak(g,34);DET=1+(np.clip(g/np.maximum(L,20),.5,1.4)-1)*ic;DETK=1+(np.clip(g/np.maximum(yumusak(g,15),20),.6,1.35)-1)*ic;ren=np.dstack([yumusak(K[...,c],5) for c in range(3)]);ren=np.nan_to_num(ren/np.maximum(ren.mean(2,keepdims=True),1),nan=1.);ren[ren.sum(2)==0]=1;ort=np.median(K[kum>0],0);print('kumas orta',ort,'pay',kum.mean())
# --- texel başına yer
S=np.zeros((len(T),3,3),'f');S[...,0]=uv[...,0]*R;S[...,1]=(1-uv[...,1])*R;S[mi!=6]=-9;ii,_,bb=ras(S,R,R);m=(ii>=0);m&=mi[np.maximum(ii,0)]==6;t=T[ii[m]];b=bb[m];p=np.einsum('nk,nkc->nc',b,P[t]);kl=np.einsum('nk,nk->n',b,kol[t]);eski=ESK[m]
X=310+p[:,0]*SC;Y=1330-p[:,2]*SC;D=p[:,1]*SC
v=np.unique(T[mi==6]);VX,VY,VD,VK=310+P[v,0]*SC,1330-P[v,2]*SC,P[v,1]*SC,kol[v]
def satirlar(s,y0,y1):      # parçanın satır satır ortası ve yarıçapı
    ys=np.arange(y0,y1+1,8);o=[]
    for y in ys:
        k=s&(np.abs(VY-y)<9)
        if k.sum()<6: o.append([np.nan]*4);continue
        a0,a1=np.percentile(VX[k],[1,99]);d0,d1=np.percentile(VD[k],[1,99]);o.append([(a0+a1)/2,(a1-a0)/2,(d0+d1)/2,(d1-d0)/2])
    o=np.array(o)
    for c in range(4): q=np.isnan(o[:,c]);o[q,c]=np.interp(ys[q],ys[~q],o[~q,c]);o[:,c]=cv2.GaussianBlur(o[:,c].astype('f')[:,None],(1,9),2)[:,0]
    return lambda y:[np.interp(y,ys,o[:,c]) for c in range(4)]
def aci(s,A): cx,rx,cy,ry=A(Y[s]);return np.degrees(np.arctan2((X[s]-cx)/np.maximum(rx,4),-(D[s]-cy)/np.maximum(ry,4)))
def yay(th):      # açı -> resimdeki yatay pay: önde gerçek izdüşüm, yanda uzatılır; arka, önün aynası
    a=np.abs(th);a=np.where(a>100,200-a,a);k=np.where(a<52,np.sin(np.radians(a)),.788+(a-52)/48*.17);return np.sign(th)*np.clip(k,0,.97)
def al(u,w,im):
    n=len(u);W_=8192;q=(-n)%W_;a=np.pad(u.astype('f'),(0,q)).reshape(-1,W_);b=np.pad(w.astype('f'),(0,q)).reshape(-1,W_);o=cv2.remap(im,a,b,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);return o.reshape((-1,)+o.shape[2:])[:n]
def kumas(x,y,hx=78.,hy=120.):      # yan ve arka için sürekli kumaş: bacağın temiz bölgelerinden rastgele parçalar, kenarları birbirine erir
    KU=((150,226,880,1190),(330,416,880,1190));o=np.zeros(len(x),'f');w=np.zeros(len(x),'f');w2=w.copy()
    for ox in(0,.5):
        for oy in(0,.5):
            a=x/hx+ox;b_=y/hy+oy;i,j=np.floor(a).astype(int),np.floor(b_).astype(int);fa,fb=a-i,b_-j;q=(np.sin(np.pi*fa)*np.sin(np.pi*fb))**1.6;h=np.abs(np.sin((i*127.1+j*311.7+ox*74.7+oy*51.3))*43758.5453);r1=h%1;r2=(h*7.13)%1;kk=((h*3.7)%1>.5);x0=np.where(kk,KU[0][0],KU[1][0]);x1=np.where(kk,KU[0][1],KU[1][1]);yon=np.where((h*11.9)%1>.5,1,-1)
            u=(x0+x1)/2+yon*(fa-.5)*hx*.95;v_=KU[0][2]+hy/2+r1*(310-hy)+(fb-.5)*hy;o+=q*(al(u,v_,DET)-1);w+=q;w2+=q*q
    return 1+o/np.sqrt(np.maximum(w2,1e-6))*.62
det=np.ones(len(p),'f');rk=np.ones((len(p),3),'f');MOD=[(205,212),(300,322),(440,440),(560,560),(603,598),(628,650),(878,802),(1000,960),(1280,1232)]
yp=I(Y,MOD);kolm=kl>.5;bel=Y>615
# gövde: ortadan sola gerçek, sağ yarı miğferin altında kaldığı için aynası
s=~kolm&~bel;A=satirlar(VK<.5,205,615);th=aci(s,A);k=yay(th);cen=I(yp[s],[(210,285),(602,281)]);sol=I(yp[s],[(210,205),(262,175),(290,122),(340,137),(400,150),(470,150),(540,156),(602,152)])
u=cen-np.abs(k)*(cen-sol);ger=((k>0)&(yp[s]<345))|(np.abs(k)<.17);u=np.where(ger,cen+np.abs(k)*(cen-sol),u)
arka=np.clip((np.abs(th)-62)/22,0,1);arka=arka*arka*(3-2*arka);yy9=np.radians(th)*np.maximum(A(Y[s])[1],40);ua=I(yp[s]*0+np.abs(np.where(np.abs(th)>90,180-np.abs(th),90)),[(0,238),(90,150)]);ya=880+(yp[s]-210)*.86      # sırt: cepsiz kumaş, bacağın kıvrımlarından
ic_=al(u,yp[s],ic);arka=np.maximum(arka,1-np.clip(ic_*1.25,0,1));det[s]=al(u,yp[s],DET)*(1-arka)+kumas(yy9+1000,Y[s])*arka;rk[s]=al(u,yp[s],ren)*(1-arka[:,None])+arka[:,None]*np.median(ren[kum>0],0)
# bacaklar
for sg in(-1,1):
    s=~kolm&bel&((X-310)*sg>0);A=satirlar((VK<.5)&((VX-310)*sg>0),615,1290);ys=yp[s];th=aci(s,A);k=yay(th)
    if sg<0: d,i_=[(648,184),(760,166),(800,164),(850,158),(900,137),(1000,136),(1100,131),(1232,139)],[(648,281),(800,281),(850,268),(900,258),(1000,244),(1100,238),(1200,228),(1232,222)]
    else: d,i_=[(648,400),(760,396),(800,398),(850,404),(900,430),(1000,428),(1100,430),(1232,424)],[(648,285),(800,286),(850,298),(900,306),(1000,319),(1100,324),(1200,337),(1232,344)]
    a_,b_=I(ys,d),I(ys,i_);dis=k*sg;u=(a_+b_)/2+(a_-b_)/2*dis
    # kasıktan yukarıda iki bacak tek gövdedir: yatay yer doğrudan izdüşümden
    kal=np.clip((880-Y[s])/60,0,1);cx=310;rxx=I(Y[s],[(628,131),(760,148),(880,146)]);ud=I(ys,[(648,283),(800,284)])+np.clip((X[s]-cx)/rxx,-1,1)*np.abs(a_-I(ys,[(648,283),(800,284)]));u=u*(1-kal)+ud*kal
    onu=-(D[s]-A(Y[s])[2])/np.maximum(A(Y[s])[3],4);ar1=np.clip((np.abs(th)-60)/24,0,1);ar2=np.clip((.12-onu)/.34,0,1);arka=ar1*(1-kal)+ar2*kal;arka=arka*arka*(3-2*arka);ic_=al(u,ys,ic);arka=np.maximum(arka,1-np.clip(ic_*1.25,0,1));det[s]=al(u,ys,DET)*(1-arka)+kumas(np.radians(th)*70+sg*2000+3000,Y[s])*arka;rk[s]=al(u,ys,ren)*(1-arka[:,None])+arka[:,None]*np.median(ren[kum>0],0)
# kollar: resimdeki sağ kol; öbürü aynası
for sg in(-1,1):
    s=kolm&((X-310)*sg>0);A=satirlar((VK>.5)&((VX-310)*sg>0),250,480);cx,rx,cy,ry=A(Y[s]);th=np.degrees(np.arctan2((X[s]-cx)*sg/np.maximum(rx,4),-(D[s]-cy)/np.maximum(ry,4)));k=(yay(th)+1)/2      # 1 dış
    y0,y1=np.percentile(Y[s],[1,99]);tt=np.clip((Y[s]-y0)/(y1-y0),0,1);a=np.stack([110-48*tt,292+126*tt],1);b_=np.stack([140+8*tt,340+120*tt],1);q=b_+(a-b_)*k[:,None];arka=np.clip((np.abs(th)-95)/25,0,1);man=np.clip((tt-.80)/.04,0,1);ic_=al(q[:,0],q[:,1],ic);arka=np.maximum(arka,1-np.clip(ic_*1.25,0,1));man=man*np.clip(ic_*2,0,1);det[s]=(1+(al(q[:,0],q[:,1],DETK)-1)*.68)*(1-arka*(1-man))+kumas(np.radians(th)*45+sg*900+7000,Y[s])*arka*(1-man);rk[s]=np.median(ren[kum>0],0)
# --- eskiden kalanlar: kemer, bot, fanila; yaka yalnız kumaş dokusu alır
eg=eski.mean(1);sat=(eski.max(1)-eski.min(1))/np.maximum(eski.max(1),1);kahve=(sat>.17)|(eg<75);fan=(eg>172);yaka=(~kolm)&(Y<332)&(np.abs(X-310)<118)&(np.abs(X-310)>-1)
yy=np.clip((334-Y)/16,0,1)*np.clip((124-np.abs(X-310))/14,0,1)*(~kolm)*1.
BC=np.zeros((R,R,3),'f');yeni=ort*(np.where(det<1,det**.55,det**.7))[:,None]*np.clip(rk/np.median(rk,0),.5,1.8)**.8;ks_=(~((sat>.17)|(eg<75)|(eg>172)));
# yaka: ayrı parça olarak bulunur; gölgesi ve dikişi yeni yerinden hesaplanır (eski boyadaki gölge, dar yakanın dışında çizgi bırakıyordu)
import scipy.sparse as sp,scipy.sparse.csgraph as cg
from scipy.spatial import cKDTree
R0=z['P0']*100;_,ku=np.unique(np.round(R0*50).astype(int),axis=0,return_inverse=True);ku=ku.ravel();Tt=ku[T[mi==6]];NN=ku.max()+1;_,lb=cg.connected_components(sp.coo_matrix((np.ones(len(Tt)*2),(np.r_[Tt[:,0],Tt[:,1]],np.r_[Tt[:,1],Tt[:,2]])),shape=(NN,NN)),directed=False);say=np.bincount(lb[np.unique(Tt)]);cid=np.argsort(-say)[1]
yt=Tt[lb[Tt[:,0]]==cid];rep=np.zeros((NN,3));rep[ku]=R0;YKA=lb[ku[t[:,0]]]==cid;kn=np.sort(np.concatenate([yt[:,[0,1]],yt[:,[1,2]],yt[:,[2,0]]]),1);kn,sy=np.unique(kn,axis=0,return_counts=True);w=np.linspace(0,1,9)[:,None,None];sik=lambda e:(rep[e[:,0]]*(1-w)+rep[e[:,1]]*w).reshape(-1,3)
p0=np.einsum('nk,nkc->nc',b,R0[t]);yk_=np.zeros(len(p),bool);yk_[:]=(Y<345)&~kolm;uz=np.full(len(p),9.);uz[yk_]=cKDTree(sik(kn)).query(p0[yk_])[0];ke=np.full(len(p),9.);q9=yk_&YKA;ke[q9]=cKDTree(sik(kn[sy==1])).query(p0[q9])[0]
taban=ort*np.where(YKA,1.05*(1-.30*np.exp(-((ke-.55)/.07)**2)*(np.sin(p0[:,0]*14+p0[:,2]*14)>-.4))*(1-.25*np.exp(-(ke/.10)**2)),1-.50*np.exp(-(np.maximum(uz-.15,0)/.75)))[:,None];dt=kumas(X*1.4+D*.6,Y*1.4);yeni=yeni*(1-yy[:,None])+taban*(dt**.6)[:,None]*yy[:,None]
vf=(~YKA)&(~kolm)&(p0[:,1]<0)&(Y<347);va=vf&(np.abs(X-310)<(346-Y)*.60+1);fr=np.median(eski[fan&(Y<330)],0)*1.08 if (fan&(Y<330)).any() else np.array([196,205,208.]);kv=np.clip(((346-Y)*.60+1-np.abs(X-310))/2.2,0,1)[va];golg=1-.42*np.exp(-np.maximum(uz[va]-.1,0)/.9)-.25*np.exp(-((346-Y[va])*.60+1-np.abs(X[va]-310))/5.)
yeni[va]=yeni[va]*(1-kv[:,None])*1+(fr*golg[:,None]*(1+.05*np.sin((Y[va]-262)*.9)*(Y[va]<275))[:,None]*(dt[va]**.25)[:,None])*kv[:,None]
kor=(kahve|(fan&~va))&~YKA|((Y>600)&(Y<631)&~kolm);yeni[kor]=eski[kor]
# kemer: resimdeki koyu deri, tokası ve delikleriyle; yanda ve arkada temiz bölümü yinelenir
s=(Y>597)&(Y<634)&~kolm&(kahve|((Y>601)&(Y<630)));A=satirlar(VK<.5,585,645);th=aci(s,A);a=np.abs(th);ug=275+np.sign(th)*np.where(a<34,np.sin(np.radians(a))*128,0);ha=((a-34)*1.9)%92;ug=np.where(a<34,ug,205+np.minimum(ha,92-ha)*.95);vg=np.interp(Y[s],[602,630],[605,641]);yeni[s]=al(ug,vg,K)*1.05;kor=kor|s
# botlar: önden ve yandan görünüş, bakış açısına göre karışır
KY=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Florida/Insanlar/sahip/11_tamirci_eddie.jpg')[60:1420,760:1300].astype('f')
for sg in(-1,1):
    s=(Y>1281)&((X-310)*sg>0)&~kolm;q=(VY>1284)&((VX-310)*sg>0);x0,x1=np.percentile(VX[q],[.5,99.5]);d0,d1=np.percentile(VD[q],[.5,99.5]);on=np.clip((X[s]-x0)/(x1-x0),0,1);bo=np.clip((D[s]-d0)/(d1-d0),0,1);h=np.clip((Y[s]-1281)/61,0,1)
    fx=(107+on*112) if sg<0 else (346+on*106);f_=al(fx,1240+h*86,K);y_=al(86+(1-bo)*(276-86),1246+h*88,KY);yan=np.clip((np.abs(on-.5)*2-.62)/.25,0,1);yan=np.maximum(yan,np.clip((bo-.30)/.2,0,1));zem=lambda c:((c.max(1)-c.min(1))<26)&(c.mean(1)>78)
    c_=f_*(1-yan[:,None])+y_*yan[:,None];tb=h>.80;kot=zem(f_)&(yan<.98)|zem(y_)&(yan>.02);c_[kot&tb]=np.array([38,42,46.]);c_[kot&~tb]=np.array([42,58,88.]);yeni[s]=c_*1.02;kor=kor|s
BC[m]=yeni;H=np.zeros((R,R),'f');h=np.log(np.clip(det,.5,1.5));h[kor]=0;h=h*(1-yy);H[m]=h;W=m.astype('f')
def dol(a,n=10):
    o=a.copy();d=m.copy()
    for _ in range(n):
        w=cv2.blur(d.astype('f'),(3,3));c=cv2.blur(o*(d[...,None] if o.ndim==3 else d),(3,3))/np.maximum(w[...,None] if o.ndim==3 else w,1e-6);y=~d&(w>0);o[y]=c[y];d|=y
    return o
BC=dol(BC);H=dol(H);cv2.imwrite('/tmp/ek2/BC.png',np.clip(BC,0,255).astype('uint8'))
N=cv2.imread('/tmp/ek2/eski_N.png').astype('f')/127.5-1;hh=cv2.GaussianBlur(H,(0,0),.8)*.55+cv2.GaussianBlur(H,(0,0),3)*1.0;gx=cv2.Sobel(hh,cv2.CV_32F,1,0)*1.25;gy=cv2.Sobel(hh,cv2.CV_32F,0,1)*1.25      # B: z, G: y, R: x
kk=np.zeros((R,R),'f');kk[m]=(kor*1.);kk=dol(kk);n=np.dstack([np.ones_like(gx),gy,-gx]);n=n*(1-kk[...,None])+N*kk[...,None];n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite('/tmp/ek2/N.png',((n*.5+.5)*255+.5).astype('uint8'))
