# Fotoğraftan insan -> oyun karakteri: tek iskelet, tek model, yuvalar Deri Dis GozL GozR El Tulum Hair Kirpik.   python3 oyuna.py      Girdi /tmp/cn (hd, saç, elbise), çıktı Kaynak_Varliklar/Ekip/Beden (depoya girmez)
import sys;sys.argv=['x','/tmp/disao/A9_03','/tmp/cn/oyun','HALE'];KAY_=open('/home/claude/aether9/Tools/a9_mh_yap.py',encoding='utf-8').read();exec(KAY_[:KAY_.index('BOY = max(')])
import cv2,ctypes;sys.path.insert(0,'/tmp/cn');from ciz import ras
AD='A9_63';MD='/home/claude/aether9/Kaynak_Varliklar/Ekip/Beden/Modeller/';DD=MD.replace('Modeller','Dokular');CK='/home/claude/aether9/Kaynak_Varliklar/Ekip/Beden/';rapor={'ad':AD}
C='/tmp/cn/';HK=dict(np.load(C+'hd_k.npz'));HN=np.load(C+'hd_n.npz')['N'];HP=HK['P'];J={b:KEM[b][0].copy() for b in KEM}
def tasi(kay,ag,k=4):
    t=cKDTree(kay)
    def f(p):
        d,i=t.query(p,k=k);w=1/(d+.02)**2;o=[]
        for a in range(len(p)):
            z={}
            for q in range(k):
                for b,g in ag[i[a,q]].items(): z[b]=z.get(b,0)+g*w[a,q]
            z=dict(sorted(z.items(),key=lambda x:-x[1])[:4]);T_=sum(z.values());o.append({b:g/T_ for b,g in z.items()})
        return o
    return f
sk=np.unique(yuz['T'][yuz['mi']==0]);yz=tasi(yuz['P'][sk],[yuz['W'][i] for i in sk]);bd=tasi(tam['P'],tam['W'])
# yüz kontrolleri yeni yüze taşınır
hs=np.unique(HK['T'][HK['mi']==0]);ht=cKDTree(HP[hs]);kay=lambda p,n=12:(HN-HP)[hs][ht.query(p,k=n)[1]].mean(0)
goz={}
for m,s in((2,'L'),(3,'R')): q=np.unique(HK['T'][HK['mi']==m]);goz[s]=(HN[q].max(0)+HN[q].min(0))/2
for b in KON:
    J[b]=goz[b[-1]].copy() if b[:3]=='Goz' or 'Kapak' in b else np.asarray(J[b])+kay(np.asarray(J[b]))
PP,TTT,UU,MM,WW,YU,NR,VC=[],[],[],[],[],[],[],[]
def ekle(P,T,UV,W,yuva,N=None,R=None):
    ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T,UV=T[ok],UV[ok]
    v,i=np.unique(T,return_inverse=True);i=i.reshape(T.shape);b=sum(len(q) for q in PP);PP.append(P[v]);TTT.append(i+b);UU.append(UV);WW.extend([W[k] for k in v]);NR.append(N[v] if N is not None else np.zeros((len(v),3)));VC.append(R[v] if R is not None else np.ones((len(v),3)))
    if yuva not in YU: YU.append(yuva)
    MM.extend([YU.index(yuva)]*len(T))
def norm(P,T,kay_=None):
    _,b=np.unique((kay_ if kay_ is not None else P).round(3),axis=0,return_inverse=True);b=b.ravel();f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);a=np.zeros((b.max()+1,3))
    for k in range(3): np.add.at(a,b[T[:,k]],f)
    a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;return a[b]
EL=dict(np.load(C+'elbise.npz'));AO=np.load(C+'AO.npy');SG=np.load(C+'sacgolge.npy')
# --- yüz derisi (elbisenin altında kalan atılır)
T=HK['T'];U=HK['UV'];mi=HK['mi'];vn=norm(HN,T[np.isin(mi,(0,10))],HP);Wh=[None]*len(HP)
def agirlik(idx,f):
    w=f(HP[idx]); 
    for i,q in zip(idx,w): Wh[i]=q
yaka=lambda p:np.where(p[:,1]<1.5,136.2+.0125*np.abs(p[:,0])**3,144.2+.004*np.abs(p[:,0])**3)
c=HN[T].mean(1);S=(mi==0)&(c[:,2]>np.minimum(yaka(c),150)-2.2)&~((np.abs(c[:,0])>12)&(c[:,2]<149));agirlik(np.unique(T[S]),yz)
gv=np.ones((len(HP),3));uv1=np.zeros((len(HP),2));uv1[T.ravel()]=U.reshape(-1,2);gv[:,0]=SG[np.clip(((1-uv1[:,1])*1024).astype(int),0,1023),np.clip((uv1[:,0]*1024).astype(int),0,1023)];ekle(HN,T[S],U[S],Wh,'Deri',vn,gv)
# --- diş: az çokgenli
KN=np.load(C+'uy2.npz')['P'];S=yuz['mi']==1;ekle(KN,yuz['T'][S],yuz['UV'][S],yuz['W'],'Dis',norm(KN,yuz['T'][S]))
for m,y in((2,'GozL'),(3,'GozR')): S=mi==m;ekle(HN,T[S],U[S],[{'Goz_'+y[-1]:1.}]*len(HN),y,norm(HN,T[S]))
# --- beden: LOD1; elbisenin altı atılır
B=np.load(C+'bd_tam_LOD1.npz');s=(B['UV'][...,0].min(1)>=.999);BP=B['P'];BT=B['T'][s];BU=B['UV'][s]-[1,0]
d,i=cKDTree(HP).query(BP);BN=BP+(HN-HP)[i]*(BP[:,2:]>130);c=BN[BT].mean(1);kol=(((np.abs(c[:,0])-15.5)*.584+(137-c[:,2])*.811)>9.5)&(np.abs(c[:,0])>17+0*c[:,0]);gor=((c[:,2]<73)&(np.abs(c[:,0])<26))|kol|((c[:,2]>yaka(c)-5.5)&(np.abs(c[:,0])<13)&(c[:,2]>129));gor&=~((c[:,2]<1.0)&False);Wb=bd(BP);ekle(BN,BT[gor],BU[gor],Wb,'El',norm(BN,BT,BP))
# --- elbise dokusu: 2048 atlas. Üst beden ön/arka, kollar kendi yerinde, etek silindir, kemer ve ayakkabı şerit
R=2048;EV,ET=EL['V'],EL['TV'];n_=norm(EV,ET);c=EV[ET].mean(1);on=n_[ET].mean(1)[:,1]<0;olc=15.6      # px/cm
ub=np.where(on[:,None],510+EV[ET][...,0]*olc,1530-EV[ET][...,0]*olc)/R;vb=1-(20+(151.5-EV[ET][...,2])*olc)/R;UB=np.stack([ub,vb],-1)
SE,TE=EL['E'],EL['TE'];S72=72;nz=len(SE)//S72;j=TE%S72;h=TE//S72;j=np.where((j.max(1)-j.min(1)>S72//2)[:,None]&(j==0),S72,j);zt,zb=SE[:,2].max(),SE[:,2].min();UE=np.stack([(8+j/S72*2030)/R,1-(720+(zt-SE[TE][...,2])*15.6)/R],-1)
KMv,TK=EL['KM'],EL['TK'];j=TK%S72;h=TK//S72;j=np.where((j.max(1)-j.min(1)>S72//2)[:,None]&(j==0),S72,j);UK=np.stack([(8+j/S72*2030)/R,1-(1400+h*18)/R],-1)
Av,TA=EL['A2'],EL['TA'];sg=(Av[TA].mean(1)[:,0]>0);UA=np.stack([(60+np.where(sg,0,500)[:,None]+(np.abs(Av[TA][...,0])-8)*24)/R,1-(1480+(Av[TA][...,1]+24)*17)/R],-1)
BC=np.zeros((R,R,3),np.float32);HG=np.zeros((R,R),np.float32);dolu=np.zeros((R,R),bool);import open3d as o3d;Tn=o3d.core.Tensor
sc=o3d.t.geometry.RaycastingScene()
for v,t in((EV,ET),(SE,TE),(KMv,TK),(BN,BT)): sc.add_triangles(Tn(v.astype('f')),Tn(t.astype(np.uint32)))
rg=np.random.default_rng(2)
def ao(p,n,M=40):
    o=np.zeros(len(p))
    for _ in range(M): d=rg.standard_normal((len(p),3));d/=np.linalg.norm(d,axis=1,keepdims=True);d=d+n*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True);h=sc.cast_rays(Tn(np.hstack([p+n*.25+d*.05,d]).astype('f')))['t_hit'].numpy();o+=np.clip(h/14.,0,1)**.6
    return o/M
def boya(V,T,U,cins):
    n=norm(V,T);mer=V.mean(0) if cins!=3 else np.stack([np.sign(V[:,0])*np.abs(V[:,0]).mean(),V[:,1]*.7-2,np.full(len(V),1.5)],1);n=n if ((n*(V-mer)*[1,1,.5 if cins==3 else 0]).sum()>0) else -n;a=np.maximum(ao(V,n),.55 if cins==3 else 0);S=np.zeros((len(T),3,3),np.float32);S[...,0]=U[...,0]*R;S[...,1]=(1-U[...,1])*R;i,_,b=ras(S,R,R);m=i>=0;t=T[i[m]];p=np.einsum('nk,nkc->nc',b[m],V[t]);g=np.einsum('nk,nk->n',b[m],a[t]);KB=109.;z=p[:,2]
    if cins<2:
        r=np.array([54,52,204.]);dk=np.abs(np.abs(p[:,0])-(7.6+np.where(z>KB,(z-KB)*.045,(KB-z)*.055)));dik=np.exp(-(dk/.07)**2);do=(1-.42*dik+.10*np.exp(-((dk-.20)/.10)**2))*(1-.30*np.exp(-((z-70.4)/.05)**2)*(z<75));do*=1-.35*np.exp(-np.maximum(np.abs(z-KB)-1.45,0)/.6);h=-dik
        if cins==0: ya=np.abs(z-np.minimum(yaka(p),150)+.9);do*=1-.28*np.exp(-(ya/.05)**2)*(np.abs(p[:,0])<9)
    else: r=np.array([206,218,224.]) if cins==2 else np.array([176,204,220.]);do=np.ones(len(p));h=0*do
    BC[m]=r*(do*(.45+.55*g))[:,None];HG[m]=h;dolu[m]=True
boya(EV,ET,UB,0);boya(SE,TE,UE,1);boya(KMv,TK,UK,2);boya(Av,TA,UA,3)
y,x=np.mgrid[:R,:R].astype(np.float32);dok=(np.sin(x*2*np.pi/6.)*np.sin(y*2*np.pi/6.)+.7*cv2.GaussianBlur(rg.standard_normal((R,R)).astype('f'),(0,0),1.2)*2);kr=(y<1390)[...,None];gen=cv2.GaussianBlur(rg.standard_normal((R,R)).astype('f'),(0,0),22);gen/=gen.std()
BC*=1+kr*(.055*dok[...,None]+.030*gen[...,None]);k=cv2.dilate(BC,np.ones((9,9)));BC=np.where(dolu[...,None],BC,k);cv2.imwrite(DD+'T_%s_Tulum_BC.png'%AD,np.clip(BC,0,255).astype(np.uint8))
H=HG*1.6+kr[...,0]*dok*.16+cv2.GaussianBlur(gen,(0,0),4)*.5;gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)*.22;gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)*.22;nn=np.dstack([np.ones_like(gx),gy,-gx])      # BGR: z, y, x
nn/=np.linalg.norm(nn,axis=2,keepdims=True);cv2.imwrite(DD+'T_%s_Tulum_N.png'%AD,((nn*.5+.5)*255+.5).astype(np.uint8))
Wv=bd(EV);ekle(EV,ET,UB,Wv,'Tulum',norm(EV,ET))
def etek(P):
    o=[]
    for p in P:
        h=np.clip((100-p[2])/32,0,1)*.62;s=np.clip(p[0]/14*.5+.5,0,1);s=s*s*(3-2*s);o.append({'pelvis':1-h,'thigh_l':h*s,'thigh_r':h*(1-s)})
    return o
isr=1 if J['thigh_l'][0]>0 else -1
def etek2(P): return etek(P*[isr,1,1])
def dis(P,T):
    n=norm(P,T);return n if (n*(P-P.mean(0))*[1,1,0]).sum()>0 else -n
ekle(SE,TE,UE,etek2(SE),'Tulum',dis(SE,TE));ekle(KMv,TK,UK,[{'pelvis':.55,'spine_01':.45}]*len(KMv),'Tulum',dis(KMv,TK));ekle(Av,TA,UA,bd(Av),'Tulum',norm(Av,TA))
# --- saç ve kirpik
SC=dict(np.load(C+'sac.npz'));p=SC['P'];a1=np.clip((160-p[:,2])/9,0,1);a2=np.clip((150-p[:,2])/9,0,1);sp='spine_05' if 'spine_05' in KEM else 'spine_04';WS=[{k_:v_ for k_,v_ in(('head',1-a),('neck_01',a*(1-b)),(sp,a*b)) if v_>0} for a,b in zip(a1,a2)]
sy=SC['UV'][SC['T']].copy();sy[...,1]=1-sy[...,1];ekle(p,SC['T'],sy,WS,'Hair',SC['N'],np.stack([SC['G'],np.clip(SC['kat'],0,1),SC['s']],1))
KP=dict(np.load(C+'kirpik.npz'));lt=cKDTree(HN[hs]);kw=yz(HP[hs][lt.query(KP['P'])[1]]);ekle(KP['P'],KP['T'],np.full((len(KP['T']),3,2),.5),kw,'Kirpik',np.tile([0,-1.,0],(len(KP['P']),1)))
# --- dokular
cv2.imwrite(DD+'T_%s_Hair.png'%AD,cv2.imread(C+'sac_a.png',-1));cv2.imwrite(DD+'T_%s_Kirpik.png'%AD,np.full((16,16,4),255,np.uint8))
y=cv2.imread(C+'T_BC.png').astype(np.float32);a=cv2.resize(AO,(2048,2048))[...,None];y*=np.concatenate([a**.75,a**.62,a**.45],2);cv2.imwrite(DD+'T_%s_Yuz_BC.png'%AD,np.clip(y,0,255).astype(np.uint8));cv2.imwrite(DD+'T_%s_Yuz_N.png'%AD,cv2.imread('/tmp/disao/A9_03/T_Head_LOD3_N.png'));cv2.imwrite(DD+'T_%s_Yuz_SRMF.png'%AD,cv2.resize(cv2.imread('/tmp/disao/A9_03/T_Head_LOD3_SRMF.png'),(1024,1024),interpolation=cv2.INTER_AREA))
cv2.imwrite(DD+'T_%s_El_BC.png'%AD,cv2.resize(cv2.imread(C+'T_Beden.png'),(2048,2048),interpolation=cv2.INTER_AREA));cv2.imwrite(DD+'T_%s_El_N.png'%AD,cv2.resize(cv2.imread('/tmp/disao/A9_03/T_Body_N.png'),(2048,2048),interpolation=cv2.INTER_AREA));cv2.imwrite(DD+'T_%s_Dis_BC.png'%AD,cv2.resize(cv2.imread('/tmp/disao/A9_03/T_Teeth_BC.png'),(512,512),interpolation=cv2.INTER_AREA))
np.random.default_rng(0);g=open(C+'cekh.py').read();ns={'np':np,'cv2':cv2,'d':'/tmp/disao/A9_03/'};a0=g.index("exec(open('/tmp/cn/bak3.py')");q=open(C+'bak3.py').read();u=open(C+'uydur.py').read();exec(u[u.index('def goz(s)'):u.index("D={0:")],ns);exec(q[q.index('def goz2'):q.index('GM={m:')],ns);r=ns['goz2']('R');cv2.imwrite(DD+'T_%s_GozR.png'%AD,np.clip(cv2.resize(r,(1024,1024)),0,255).astype(np.uint8));cv2.imwrite(DD+'T_%s_GozL.png'%AD,np.clip(cv2.resize(r[:,::-1],(1024,1024)),0,255).astype(np.uint8))
# --- ağ, iskelet, FBX: a9_mh_yap'ın kuyruğu; ek olarak normal ve köşe rengi
k=KAY_[KAY_.index("P = np.concatenate(PP); T = np.concatenate(TTT)"):];k=k.replace("ob = bpy.data.objects.new('SK_'+AD, me)","""NN_=np.concatenate(NR);bos=np.linalg.norm(NN_,axis=1)<.5;NN_[bos]=[0,0,1];me.normals_split_custom_set_from_vertices([tuple(q) for q in NN_/np.linalg.norm(NN_,axis=1,keepdims=True)])
vc_=me.color_attributes.new('Col','BYTE_COLOR','CORNER');cc=np.concatenate(VC)[T.reshape(-1)];vc_.data.foreach_set('color_srgb',np.column_stack([cc,np.ones(len(cc))]).ravel().astype(np.float32))
ob = bpy.data.objects.new('SK_'+AD, me)""",1).replace("apply_unit_scale=True)","apply_unit_scale=True,colors_type='LINEAR')")
exec(k)
