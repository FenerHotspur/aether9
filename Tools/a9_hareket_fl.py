# Sahibin yürüyüş paketinden (Epic, Game Animation Sample) seçilen hareketler -> Content/Data/A9_Hareket_FL.bin (yalnız Florida'nın insanları okur: A9CrewBody.cpp Takes(Who)). Dosya depoya girmez.
#   python3 Tools/a9_hareket_fl.py <Saved/hareket klasörü>      Biçim A9_Hareket.bin ile aynıdır (a9_hareket_uret.py, a9_yuruyus_uret.py); oturma ve sohbet kayıtları oradan aynen gelir.
import numpy as np,sys,os,struct,json
K=sys.argv[1].rstrip('/')+'/';D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Content/Data/';r=open(D+'A9_Hareket.bin','rb').read()
nb,nt=struct.unpack('<II',r[4:12]);KM=[r[12+i*24:36+i*24].rstrip(b'\0').decode() for i in range(nb)];JT=np.frombuffer(r[12+nb*24:12+nb*36],'<f4').reshape(nb,3).astype(float);at=12+nb*36;ESKI=[]
for _ in range(nt): tur,n=struct.unpack('<II',r[at:at+8]);ESKI.append((tur,r[at:at+8+n*nb*8]));at+=8+n*nb*8
eb,_,_,ebacak=struct.unpack('<Ifff',r[at+4:at+20])
L_,F_,U_=np.eye(3)
def carp(a,b): x,y,z,w=np.moveaxis(np.asarray(a,float),-1,0);X,Y,Z,W=np.moveaxis(np.asarray(b,float),-1,0);return np.stack([w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z],-1)
ters=lambda q:np.asarray(q)*[-1,-1,-1,1]
def rot(q,v): q=np.asarray(q,float);u=q[...,:3];w=q[...,3:];return v+2*np.cross(u,np.cross(u,v)+w*v)
def m2q(M):
    t=np.trace(M)
    if t>0: s=np.sqrt(t+1)*2;q=[(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(M)));j,k=(i+1)%3,(i+2)%3;s=np.sqrt(M[i,i]-M[j,j]-M[k,k]+1)*2;q=[0]*4;q[i]=s/4;q[j]=(M[j,i]+M[i,j])/s;q[k]=(M[k,i]+M[i,k])/s;q[3]=(M[k,j]-M[j,k])/s
    return np.array(q)
nr=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def frame(d,h): x=nr(d);y=nr(h-x*(h@x));return np.stack([x,y,np.cross(x,y)],1)
def bring(d0,h0,d1,h1): return m2q(frame(d1,h1)@frame(d0,h0).T)
def swing(a,b): a,b=nr(a),nr(b);c=np.cross(a,b);q=np.r_[c,1+a@b];return nr(q)
def oku(ad):
    b=open(K+ad+'.a9k','rb').read();n,=struct.unpack('<I',b[:4]);h=json.loads(b[4:4+n]);A=np.frombuffer(b[4+n:],'<f4').reshape(h['kare']+1,len(h['kemik']),7).astype(float);return h,A[0],A[1:]
def fit(B,R):      # A9CrewBody::FitTake ile aynı: paketin duruşu -> kaydın T duruşu
    P={b:R[i,:3] for i,b in enumerate(B)};T=dict(zip(KM,JT));O=[]
    m=lambda a,b:P[b]-P[a];t=lambda a,b:T[b]-T[a]
    for n in KM:
        q=np.array([0,0,0,1.])
        if n[-2:] in('_l','_r') and n in P:
            e=n[-2:];k=n[:-2];S=1. if e=='_l' else -1.
            if k=='clavicle': q=swing(m(n,'upperarm'+e),t(n,'upperarm'+e))
            elif k in('upperarm','lowerarm'):
                u0=m('upperarm'+e,'lowerarm'+e);l0=m('lowerarm'+e,'hand'+e);h0=np.cross(u0,l0);up=k=='upperarm';q=bring(u0 if up else l0,h0,t('upperarm'+e,'lowerarm'+e) if up else t('lowerarm'+e,'hand'+e),np.cross(L_*S,F_))
            elif k=='thigh': q=bring(m(n,'calf'+e),L_,t(n,'calf'+e),L_)
            elif k=='calf': q=bring(m(n,'foot'+e),L_,t(n,'foot'+e),L_)
            elif k in('foot','ball'): q=bring(m('foot'+e,'ball'+e),L_,t('foot'+e,'ball'+e),L_)
            else:
                p0=np.cross(m('hand'+e,'index_01'+e),m('hand'+e,'pinky_01'+e));p0=-p0 if p0@(-L_*S-U_)<0 else p0;q=bring(m('hand'+e,'middle_01'+e),p0,t('hand'+e,'middle_01'+e),-U_)
                if k!='hand' and not k.endswith('_metacarpal'):
                    f,j=k.rsplit('_',1);j=min(int(j),2);a,b='%s_%02d%s'%(f,j,e),'%s_%02d%s'%(f,j+1,e);q=carp(swing(rot(q,m(a,b)),t(a,b)),q)
        O.append(q)
    return np.array(O)
def kayit(ad):
    h,R,A=oku(ad);B=h['kemik'];ix=B.index;k0=ix('root');Rr,Ar=R[k0],A[:,k0]
    yer=lambda X,o:rot(ters(o[...,None,3:]),X[...,:3]-o[...,None,:3]);don=lambda X,o:carp(np.broadcast_to(ters(o[...,None,3:]),X[...,3:].shape),X[...,3:])
    Pr,Qr=yer(R,Rr),don(R,Rr);Pa,Qa=yer(A,Ar),don(A,Ar);yk=np.array([ix(n) if n in B else -1 for n in KM]);FT=fit(B,np.c_[Pr,Qr]);Q=np.zeros((len(A),nb,4));Q[...,3]=1
    for i,j in enumerate(yk):
        if j>=0: Q[:,i]=carp(carp(Qa[:,j],np.broadcast_to(ters(Qr[j]),(len(A),4))),np.broadcast_to(ters(FT[i]),(len(A),4)))
    for i in range(1,len(Q)): Q[i]*=np.where((Q[i]*Q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    return h,B,Pr,Pa,Ar,Q
yaz=lambda tur,Q:struct.pack('<II',tur,len(Q))+(Q/np.linalg.norm(Q,axis=-1,keepdims=True)*32767).round().astype('<i2').tobytes()
if __name__=='__main__':
    out=[]
    for ad in ['M_Relaxed_Stand_Idle_Loop']+['M_Relaxed_Stand_Idle_Break_v%02d'%i for i in range(1,13) if i not in(3,)]:
        if not os.path.exists(K+ad+'.a9k'): print('YOK',ad);continue
        h,B,Pr,Pa,Ar,Q=kayit(ad);s=[np.ptp(Pa[:,B.index('foot_'+e)],0).max() for e in 'lr'];print('%-34s %5.1f sn, ayak oynaması cm %.1f %.1f, kök yolu %.0f'%(ad[2:],h['sn'],*s,np.linalg.norm(Ar[-1,:3]-Ar[0,:3])));out.append((0,yaz(0,Q)))
    # yürüyüş: tek tur, sol topuğun yere değdiği andan; kök yolu adım boyudur
    h,B,Pr,Pa,Ar,Q=kayit('M_Relaxed_Walk_Loop_F');ix=B.index;v=np.linalg.norm(Ar[-1,:3]-Ar[0,:3])/h['sn'];x=Pa[:,ix('ball_l'),1];n=len(x)-1;c=x[:n]-x[:n].mean();ac=np.array([(c*np.roll(c,-k)).sum() for k in range(n)]);aday=[k for k in range(20,n+1) if (ac[k%n]>.9*ac[0]) and ac[k%n]>=ac[(k-1)%n] and ac[k%n]>=ac[(k+1)%n]];T=aday[0] if aday else n
    print('yürüyüş hızı cm/sn %.1f, kayıt %d kare, tur %d kare = %.2f sn, adım çifti %.0f cm'%(v,n,T,T/30,v*T/30))
    dx=np.gradient(np.r_[x[:n],x[:n],x[:n]])[n:2*n]*30;y0=Pa[:n,ix('foot_l'),2];st=next(i%n for i in range(int(np.argmax(x[:n])),int(np.argmax(x[:n]))+n) if abs(dx[i%n]+v)<.25*v);N=60;t=st+np.linspace(0,T,N+1);f=np.floor(t).astype(int);k=(t-f)[:,None];al=lambda A:(lambda a,b,kk:a*(1-kk)+b*kk)(A[f%n],A[(f+1)%n],k.reshape((-1,)+(1,)*(A.ndim-1)))
    qa,qb=Q[f%n],Q[(f+1)%n];qb=qb*np.where((qa*qb).sum(-1,keepdims=True)<0,-1,1);W=qa*(1-k[...,None])+qb*k[...,None];W/=np.linalg.norm(W,axis=-1,keepdims=True)
    for i in range(1,N+1): W[i]*=np.where((W[i]*W[i-1]).sum(-1,keepdims=True)<0,-1,1)
    p=al(Pa);pel=p[:,ix('pelvis')];on=p[:,ix('ball_l'),1]-pel[:,1].mean();fl,bl=p[:,ix('foot_l')],p[:,ix('ball_l')];eg=lambda a,b:np.degrees(np.arctan2(-(b-a)[...,2],np.linalg.norm((b-a)[...,:2],axis=-1)));egim=eg(fl,bl)-eg(Pr[ix('foot_l')],Pr[ix('ball_l')]);kalk=np.maximum(bl[:,2]-np.sort(bl[:,2])[:12].mean(),0);hal=int(np.argmin(on))
    bacak=np.linalg.norm(Pr[ix('calf_l')]-Pr[ix('thigh_l')])+np.linalg.norm(Pr[ix('foot_l')]-Pr[ix('calf_l')]);G=np.stack([on,egim,kalk,pel[:,2]-Pr[ix('pelvis'),2],pel[:,0]-pel[:,0].mean(),pel[:,1]-pel[:,1].mean()],1).astype('<f4');L=v*T/30
    print('önde %.0f geride %.0f, havalanma %.2f, kalkma %.1f, kalça z %.1f..%.1f, eğim %.0f..%.0f, bacak %.1f (ortak dosya %.1f)'%(on.max(),on.min(),hal/N,kalk.max(),G[:,3].min(),G[:,3].max(),egim.min(),egim.max(),bacak,ebacak))
    kal=[b for t_,b in ESKI if t_ not in(0,4)];T_=[b for _,b in out]+kal+[yaz(4,W)]
    o=r[:8]+struct.pack('<I',len(T_))+r[12:12+nb*36]+b''.join(T_)+b'A9YR'+struct.pack('<Ifff',N+1,L,hal/N,bacak)+G.tobytes();open(D+'A9_Hareket_FL.bin','wb').write(o);print(len(o)//1024,'KB',len(T_),'kayıt')
