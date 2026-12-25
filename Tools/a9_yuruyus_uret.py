# Gerçek insan yürüyüşünden tek, kusursuz döngü: altı ayrı adım çifti (üç sol, üç sağ başlangıçlı) aynı evreye getirilir, sağlar aynalanır, ortalanır, dört uyumlu dalgaya indirilir.
#   python3 Tools/a9_yuruyus_uret.py <npz klasörü>   -> Content/Data/A9_Hareket.bin sonuna kayıt (tür 4) ve ayak eğrileri (A9YR). Kaynak: a9_hareket_uret.py ile aynı; depoya konmaz.
import numpy as np,sys,os,struct
K=sys.argv[1];C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Content/Data/A9_Hareket.bin';N=60
_s=open(os.path.dirname(os.path.abspath(__file__))+'/a9_hareket_uret.py',encoding='utf-8').read();exec(_s[_s.index('KM=[a+s'):_s.index('o=open(C')])
def rot(q,v): w=q[...,:1];u=q[...,1:];return v+2*np.cross(u,np.cross(u,v)+w*v)
es=lambda n:n[:-2]+('_r' if n.endswith('_l') else '_l') if n[-2:] in('_l','_r') else n
AY=[KM.index(es(n)) for n in KM];CY=[]
for ad,s,a,b in(('17_Walk_TakePlate_SetTable_Sit','l',10,47),('17_Walk_TakePlate_SetTable_Sit','l',47,81),('03_Open_Curtain_and_Window','l',48,84),('17_Walk_TakePlate_SetTable_Sit','r',29,64),('17_Walk_TakePlate_SetTable_Sit','r',64,98),('03_Open_Curtain_and_Window','r',26,67)):
    z=np.load(K+'/%s.npz'%ad);B=[str(x) for x in z['B']];q=z['Q'].astype(float)[:,[B.index(x) for x in KM]];P=z['P'].astype(float);J=z['J'];ix=B.index
    # yön: tur boyunca kalçanın ortalama yatay açısı, düz çizgi
    p=q[:,0];yw=np.unwrap(np.arctan2(2*(p[:,0]*p[:,3]+p[:,1]*p[:,2]),1-2*(p[:,2]**2+p[:,3]**2)));m=np.array([yw[max(0,i-17):i+18].mean() for i in range(len(yw))])
    d=P[b,:2]-P[a,:2];t=np.linspace(a,b,N+1);f=np.floor(t).astype(int);f=np.minimum(f,len(q)-2);k=(t-f)[:,None]
    g=np.interp(t,np.arange(len(m)),m);Y=np.stack([np.cos(-g/2),0*g,0*g,np.sin(-g/2)],-1);X={}
    qa,qb=q[f],q[f+1];qb=qb*np.where((qa*qb).sum(-1,keepdims=True)<0,-1,1);Q=qa*(1-k[...,None])+qb*k[...,None];Q/=np.linalg.norm(Q,axis=-1,keepdims=True);Q=carp(np.repeat(Y[:,None],Q.shape[1],1),Q)
    p=P[f]*(1-k)+P[f+1]*k;L=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1).sum()
    yol=np.stack([np.interp(t,[a,b],[P[a,i],P[b,i]]) for i in(0,1)],1);e=np.concatenate([p[:,:2]-yol,p[:,2:]],1);e=rot(Y,np.concatenate([e[:,:2],0*e[:,2:]],1))+[0,0,1]*e[:,2:]
    F=[]
    for w in 'lr':
        x=rot(Q[:,0],J[ix('thigh_'+w)]-J[0])
        for c,n in(('thigh','calf'),('calf','foot'),('foot','ball')): x=x+rot(Q[:,KM.index(c+'_'+w)],J[ix(n+'_'+w)]-J[ix(c+'_'+w)]);F.append(x) if c!='thigh' else 0
    F=np.stack(F,1)                                             # sol bilek, sol parmak kökü, sağ bilek, sağ parmak kökü (kalçaya göre)
    if s=='r': Q=Q[:,AY]*[1,1,-1,-1];e=e*[-1,1,1];F=F[:,[2,3,0,1]]*[-1,1,1]
    CY.append((Q,e,F,L,(b-a)/30));print(ad[:12],s,a,b,'tur m %.2f sn %.2f hız %.2f'%(L,(b-a)/30,L*30/(b-a)))
# ortak ön yön: gövdenin bakışı -Y (Blender)
W=np.ones(len(CY))/len(CY);R0=CY[0][0]
def ort(L_): r=L_[0];return sum(w*(x*np.where((x*r).sum(-1,keepdims=True)<0,-1,1) if x.shape[-1]==4 else x) for w,x in zip(W,L_))
def dalga(x,h=5): y=x[:-1]+0;c=np.linspace(0,1,N+1)[:-1].reshape((-1,)+(1,)*(x.ndim-1))*0;f=np.fft.rfft(y,axis=0);f[h+1:]=0;y=np.fft.irfft(f,N,axis=0);return np.concatenate([y,y[:1]])
def simetri(Q): S=Q[:-1][:,AY]*[1,1,-1,-1];S=np.roll(S,N//2,0);S=np.concatenate([S,S[:1]]);return ort2(Q,S)
def ort2(a,b): b=b*np.where((a*b).sum(-1,keepdims=True)<0,-1,1);return a+b
Q=ort([c[0] for c in CY]);Q=simetri(Q)
for i in range(1,N+1): Q[i]*=np.where((Q[i]*Q[i-1]).sum(-1,keepdims=True)<0,-1,1)
Q=dalga(Q);Q/=np.linalg.norm(Q,axis=-1,keepdims=True)
e=ort([c[1] for c in CY]);s_=np.roll(e[:-1]*[-1,1,1],N//2,0);e=dalga((e+np.r_[s_,s_[:1]])/2,4);F=ort([c[2] for c in CY]);s_=np.roll(F[:-1][:,[2,3,0,1]]*[-1,1,1],N//2,0);F=dalga((F+np.r_[s_,s_[:1]])/2,6)
L=np.mean([c[3] for c in CY]);T=np.mean([c[4] for c in CY]);A=F+e[:,None]                          # ayak, düz yolun üstündeki kalça noktasına göre
b=A[:,1];on=-A[:,0,1];top=b[:,2].min();hp=np.degrees(np.arctan2(-(F[:,1,2]-F[:,0,2]),np.linalg.norm((F[:,1]-F[:,0])[:,:2],axis=1)));J0=z['J'];pd0=np.degrees(np.arctan2(-(J0[ix('ball_l')]-J0[ix('foot_l')])[2],np.linalg.norm((J0[ix('ball_l')]-J0[ix('foot_l')])[:2])))
egim=hp-pd0;kalk=np.maximum(b[:,2]-np.sort(b[:,2])[:12].mean(),0)
bol=np.where((np.arange(N+1)>30)&(on<=on.min()+.004))[0];hal=int(np.argmin(on));print('tur %.2f m %.2f sn; önde %.2f geride %.2f; havalanma evresi %.2f; kalça iniş çıkış cm %.1f yanal cm %.1f'%(L,T,on.max(),on.min(),hal/N,np.ptp(e[:,2])*100,np.ptp(e[:,0])*100))
print('eğim',egim[::5].round());print('kalkma cm',(kalk[::5]*100).round(1));print('öne cm',(on[::5]*100).round());print('yanal ayak cm',(A[::10,0,0]*100).round(1))
# dosyaya: önceki sonek varsa at
r=open(C,'rb').read();nb,nt=struct.unpack('<II',r[4:12]);at=12+nb*36
kay=[]
for _ in range(nt):
    tur,n=struct.unpack('<II',r[at:at+8]);n2=8+n*nb*8
    if tur!=4: kay.append(r[at:at+n2])
    at+=n2
q=Q*[1,-1,1,-1];w=struct.pack('<II',4,N+1)+(q[...,[1,2,3,0]]*32767).round().astype('<i2').tobytes();bacak=np.linalg.norm(J0[ix('calf_l')]-J0[ix('thigh_l')])+np.linalg.norm(J0[ix('foot_l')]-J0[ix('calf_l')])
G=np.stack([on*100,egim,kalk*100,e[:,2]*100-J0[0,2]*100,e[:,0]*100,-e[:,1]*100],1).astype('<f4')     # ayak öne, eğim, kalkma; kalça yükselme (T duruşuna göre), yana, öne
o=r[:8]+struct.pack('<I',len(kay)+1)+r[12:12+nb*36]+b''.join(kay)+w+b'A9YR'+struct.pack('<Ifff',N+1,L*100,hal/N,bacak*100)+G.tobytes();open(C,'wb').write(o);print(len(r),'->',len(o),'bacak cm',round(bacak*100,1),'kalça ort',(e[:,2].mean()-J0[0,2])*100)
