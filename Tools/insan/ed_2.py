# Eddie 2: tabanın 478 noktası üç boyuta alınır, dört resmin kameraları ve nokta kaymaları birlikte çözülür, bütün kafa yumuşak alanla taşınır.   cd /tmp/ced; python3 ed_2.py
import sys,numpy as np,cv2;sys.path.insert(0,'/tmp/cn')
from ciz import *
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix;from scipy.sparse.linalg import spsolve;from scipy.spatial import cKDTree;from scipy.interpolate import RBFInterpolator as RB
d='/tmp/disao/A9_00/';_s=open('/home/claude/aether9/Tools/insan/ed_1.py',encoding='utf-8').read();exec("K=dict(np.load('kafa.npz'))"+_s.split("K=dict(np.load('kafa.npz'))")[1].split("s=np.isin(K['mi']")[0])
s=K['mi']==0;KD=dict(T=K['T'][s],UV=K['UV'][s],mi=K['mi'][s]);n=np.cross(P[KD['T'][:,1]]-P[KD['T'][:,0]],P[KD['T'][:,2]]-P[KD['T'][:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;TOP=np.zeros((478,3));AG=np.zeros(478)
_o=np.load('t_0.npy')[:,0]-400
for y in(-55,-30,0,30):
    L=np.load('t_%d.npy'%y);i,z,b=ras(kam(P,y,0,34.,400,460,MER,150.)[KD['T']],800,1040);a=np.radians(y)
    for k,(u,v,_) in enumerate(L):
        X,Y=int(np.clip(u,0,799)),int(np.clip(v,0,1039));t=i[Y,X]
        if t>=0 and not(y>0 and _o[k]>25) and not(y<0 and _o[k]<-25): w=max(abs(n[t]@np.array([np.sin(a),np.cos(a),0])),0)**6;TOP[k]+=w*(b[Y,X]@P[KD['T'][t]]);AG[k]+=w
TB=TOP/np.maximum(AG,1e-9)[:,None];iyi=AG>.02
_L=np.load('t_0.npy');_d=np.unique(KD['T']);_e=kam(P,0,0,34.,400,460,MER,150.)      # iç dudak: ışın aralığa düşer
for grup in((13,82,312,81,311,80,310,191,415,78,308),(14,87,317,178,402,88,318,95,324)):
    for k_ in grup:
        u=_e[_d];f=np.hypot(u[:,0]-_L[k_,0],u[:,1]-_L[k_,1]);ad=np.where(f<16)[0]
        if len(ad): w=np.exp(-(f[ad]/7)**2)*np.exp(-(u[ad,2]-u[ad,2].min())/.25);p_=(P[_d[ad]]*w[:,None]).sum(0)/w.sum();TB[k_]=[(_L[k_,0]-400)/34.*(1+(p_[1]-MER[1])/150),p_[1],MER[2]-(_L[k_,1]-460)/34.*(1+(p_[1]-MER[1])/150)];iyi[k_]=True
iyi[468:478]=False;Kx=[]
for sg in(1,-1): e=_d[(P[_d,0]*sg>7.2)&(P[_d,1]>-3.5)&(P[_d,1]<4)&(P[_d,2]>tp-21)&(P[_d,2]<tp-9)];q=P[e];Kx+=[q[q[:,2].argmax()],q[q[:,2].argmin()],q[q[:,1].argmax()]]
print('kulak',np.round(Kx,1).tolist(),'tepe',tp);TB=np.vstack([TB,Kx]);iyi=np.append(iyi,[True]*6);TB[[10,152]]*=[0,1,1]
OL=dict(on=2.,g=2.6,u=2.6,y=2.9);G={k:np.vstack([np.load('e_%s.npy'%k)[:,:2]/OL[k],np.zeros((6,2))]) for k in('on','g','u')}
PR={151:(757,390),9:(770,440),168:(746,505),6:(753,528),197:(768,565),195:(785,590),5:(800,612),4:(814,635),1:(815,642),19:(805,652),94:(778,658),2:(772,664),164:(768,685),0:(770,710),17:(758,760),18:(745,798),200:(750,830),199:(750,858),152:(725,890),33:(617,517),61:(670,742),481:(325,483),482:(375,685),483:(275,540)}
G['y']=np.zeros((484,2))
for k,v in PR.items(): G['y'][k]=np.array(v)/OL['y']
ks=['on','g','u','y'];GO=dict(on=1.6,g=.5,u=1.,y=1.6);idx=np.where(iyi)[0];M=len(idx);B=TB[idx];_,kom=cKDTree(B).query(B,7);kom=kom[:,1:];ayd,ay=cKDTree(B).query(B*[-1,1,1]);AY=ayd<.6;UZ=180.
def pro(X,c):
    q=X-MER;a,b_,r=c[:3];ca,sa=np.cos(a),np.sin(a);x=q[:,0]*ca-q[:,1]*sa;y=q[:,0]*sa+q[:,1]*ca;z=q[:,2];cb,sb=np.cos(b_),np.sin(b_);y,z=y*cb-z*sb,y*sb+z*cb;k=c[3]*UZ/(UZ+y);x,z=x*k,z*k;cr,sr=np.cos(r),np.sin(r);return np.stack([c[4]+x*cr-z*sr,c[5]-(x*sr+z*cr)],1)
def gor(yaw): a=np.radians(yaw);yon=np.stack([B[:,0],B[:,1]-B[:,1].max()-3.],1);yon/=np.linalg.norm(yon,axis=1,keepdims=True);return np.clip(-(yon[:,0]*np.sin(a)+yon[:,1]*np.cos(a))*1.6+.1,0,1)
WG=dict(on=gor(0)*(idx<478),g=gor(0)*(idx<478),u=gor(-35)*(idx<478),y=np.isin(idx,list(PR))*1.)
bas=lambda k,yaw:[np.radians(yaw),0,0,12.,*(G[k][idx][WG[k]>.3].mean(0)+[0,-20])]
x=np.concatenate([bas('on',0),bas('g',0),bas('u',-35),bas('y',80)]);Dl=np.zeros((M,3))
kay=lambda x,Dl:np.concatenate([((pro(B+Dl,x[6*j:6*j+6])-G[k][idx])*(WG[k]*GO[k])[:,None]).ravel() for j,k in enumerate(ks)]+[np.array([x[0]*3000,x[1]*400,(x[3]-12.)*60])])
for tur in range(30):
    x=least_squares(lambda q:kay(q,Dl),x,x_scale=np.tile([.02,.02,.02,.3,3,3],4),max_nfev=60).x;h=1e-3;R_,C_,V_,Yv=[],[],[],[];sat=0;lam=max(2.2,9.-tur*.3)
    for j,k in enumerate(ks):
        c=x[6*j:6*j+6];p0=pro(B+Dl,c);J=[(pro(B+Dl+np.eye(3)[q]*h,c)-p0)/h for q in range(3)];e=G[k][idx]-p0;w=WG[k]*GO[k]
        for a in(0,1):
            for q in range(3): R_.append(sat+np.arange(M));C_.append(np.arange(M)*3+q);V_.append(J[q][:,a]*w)
            Yv.append((e[:,a]+sum(J[q][:,a]*Dl[:,q] for q in range(3)))*w);sat+=M
    for q in range(3):
        for m in range(6): R_+=[sat+np.arange(M)]*2;C_+=[np.arange(M)*3+q,kom[:,m]*3+q];V_+=[np.full(M,lam),np.full(M,-lam)];Yv.append(np.zeros(M));sat+=M
        R_.append(sat+np.arange(M));C_.append(np.arange(M)*3+q);V_.append(np.full(M,.5));Yv.append(np.zeros(M));sat+=M
    ii=np.where(AY)[0]
    for q,sg in((0,1.),(1,-1.),(2,-1.)): R_+=[sat+np.arange(len(ii))]*2;C_+=[ii*3+q,ay[ii]*3+q];V_+=[np.full(len(ii),7.),np.full(len(ii),7.*sg)];Yv.append(np.zeros(len(ii)));sat+=len(ii)
    S_=coo_matrix((np.concatenate(V_),(np.concatenate(R_),np.concatenate(C_))),shape=(sat,3*M)).tocsr();Dl=spsolve((S_.T@S_).tocsc(),S_.T@np.concatenate(Yv)).reshape(M,3)
for j,k in enumerate(ks): e=(pro(B+Dl,x[6*j:6*j+6])-G[k][idx])[WG[k]>.3];print(k,'yaw %.1f pitch %.1f roll %.1f olcek %.2f'%(*np.degrees(x[6*j:6*j+3]),x[6*j+3]),'hata px',np.hypot(*e.T).mean().round(2))
print('kayma ort',np.linalg.norm(Dl,axis=1).mean().round(2),'en cok',np.linalg.norm(Dl,axis=1).max().round(2))
# bütün kafaya yayılır; boynun altı ve tepe tabanda kalır
al=_d[(P[_d,2]<tp-31)|(P[_d,2]>tp-2.)|(P[_d,1]>7.5)];rn=np.random.default_rng(1).choice(al,min(500,len(al)),False);KY=np.vstack([B,P[rn]]);KD_=np.vstack([Dl,np.zeros((len(rn),3))]);u,i_=np.unique(KY.round(2),axis=0,return_index=True)
f=RB(KY[i_],KD_[i_],kernel='thin_plate_spline',smoothing=.05,neighbors=90);N=P+f(P)
for m in(2,3): v=np.unique(K['T'][K['mi']==m]);N[v]=P[v]+(f(P[v])).mean(0)      # göz küresi yuvarlak kalır
np.savez('uy.npz',N=N,x=x,ks=ks,MER=MER,B=B,Dl=Dl,idx=idx);np.save('OL.npy',[OL[k] for k in ks])
s=np.isin(K['mi'],(0,1,2,3));KG=dict(T=K['T'][s],UV=K['UV'][s],mi=K['mi'][s]);A=[]
for j,k in enumerate(ks):
    c=x[6*j:6*j+6].copy();im=cv2.imread('e_%s.png'%k);im=cv2.resize(im,None,fx=1/OL[k],fy=1/OL[k],interpolation=cv2.INTER_AREA);E=np.zeros_like(N);E[:,:2]=pro(N,c);a,b_=c[:2];q=N-MER;yy=q[:,0]*np.sin(a)+q[:,1]*np.cos(a);E[:,2]=yy*np.cos(b_)-q[:,2]*np.sin(b_);o,_,_=resim(KG,E,D,im.shape[1],im.shape[0]);A+=[cv2.resize(t,(360,480)) for t in(im,o,cv2.addWeighted(im,.5,o,.5,0))]
cv2.imwrite('uy.jpg',np.vstack([np.hstack(A[:6]),np.hstack(A[6:])]))
