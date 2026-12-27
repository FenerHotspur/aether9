# 1969 kasabalıları: Epic City Sample Crowds'un yüzü, eli, saçı ve kıyafeti -> oyunun iskeleti ve yuvaları (Deri Dis GozL GozR El Tulum Hair).   python3 Tools/a9_cs_kisi.py [70 71 ...]
# Girdi: laptoptaki depodan alınan /tmp/cs/Insan (FBX) ve /tmp/cs/png (Tools/a9_cs_insan.py). Çıktı: Kaynak_Varliklar/Ekip/Beden (depoya girmez: UE-Only lisans).
# Kot, tişört, telefon, sırt çantası alınmaz. Kumaş renkleri 1960'ların sonudur: hardal, avokado, kiremit, petrol, lacivert, bej.
import sys,json,os
NO=[int(a) for a in sys.argv[1:]] or list(range(70,78));R0='/home/claude/aether9/';KAY=open(R0+'Tools/a9_mh_yap.py',encoding='utf-8').read()
W_,LAC,KOMUR=(236,234,226),(34,42,64),(62,62,66)
#      yüz    saç                        saç rengi(doğrusal)   üst                          alt            ayak        kaş       renkler: malzeme -> sRGB, desen
KISI={
70:('m_004','Hair_S_PulledBack',(.030,.018,.011),'buttonDown_tie','slacks_belt','oxfords','Natural',dict(buttonDown=(W_,''),Suspenders=(LAC,'cizgi'),slacks=(KOMUR,'balik'),oxfords=((44,30,24),''),leatherBelt=((40,28,22),''),socks=((40,40,44),'')),'A9_52'),
71:('m_002','Hair_S_CurlyFade',(.040,.022,.012),'turtleneck_blazer','slacks','loafers','Thick',dict(turtleneck=((196,142,52),'orgu'),blazer=((104,74,52),'balik'),slacks=((168,150,118),''),loafers=((88,48,30),''),socks=((88,70,50),'')),'A9_34'),
72:('m_006','Hair_S_HairLoss',(.20,.18,.16),'buttonDown_tie_vest','slacks_belt','oxfords','Messy',dict(buttonDown=((196,212,226),''),Suspenders=((124,44,38),'cizgi'),vest=((120,124,96),'orgu'),slacks=((96,84,70),'balik'),oxfords=((60,38,26),''),leatherBelt=((58,38,26),''),socks=((60,56,48),'')),'A9_54'),
73:('f_004','Hair_S_Updo',(.075,.036,.018),'buttonDown','skirt','dressFlats','SlightArch',dict(buttonDown=((238,230,208),''),skirt=((44,112,116),''),dressFlats=((40,38,40),'')),'A9_51'),
74:('f_003','Hair_S_LowPonytail',(.15,.085,.040),'turtleneck','slacks_belt','loafers','Thin',dict(turtleneck=((206,104,50),'orgu'),slacks=((224,214,192),''),loafers=((112,64,38),''),leatherBelt=((96,56,34),''),socks=((220,210,190),'')),'A9_53'),
75:('f_005','Hair_M_BobCurly',(.022,.013,.009),'scoopneck_blazer','skirt','dressFlats','Natural',dict(scoopneck=((240,232,214),''),blazer=((206,112,92),'balik'),skirt=((206,112,92),'balik'),dressFlats=((232,220,200),'')),'A9_52'),
76:('m_003','Hair_M_SideSweptFringe',(.16,.095,.045),'buttonDown','slacks_belt','loafers','Full',dict(buttonDown=((116,158,168),'kare'),slacks=((178,164,134),''),loafers=((74,42,28),''),leatherBelt=((70,42,28),''),socks=((160,146,120),'')),'A9_55'),
77:('m_001','Hair_S_AfroFade',(.012,.010,.009),'buttonDown_tie_blazer','slacks','oxfords','Dense',dict(buttonDown=(W_,''),Suspenders=((150,110,44),'cizgi'),blazer=((52,64,84),'balik'),slacks=((52,64,84),'balik'),oxfords=((26,24,24),''),socks=((36,38,46),'')),'A9_34')}
# 78 Aksel Holm: m_002'nin başı, m_006'nın kırışıkları ve dökülmüş saçı; kır saç ve kaş
KISI[78]=('m_002','Hair_S_HairLoss',(.34,.32,.29),'buttonDown_tie_vest','slacks_belt','oxfords','Messy',dict(buttonDown=((232,230,220),''),Suspenders=((48,52,60),'cizgi'),vest=((92,74,58),'orgu'),slacks=((74,74,72),'balik'),oxfords=((40,30,24),''),leatherBelt=((44,32,24),''),socks=((50,50,50),'')),'A9_54');ESKI={78:'m_006'}
if len(NO)>1:
    for n in NO: r=os.system('python3 %s %d > /tmp/cs/k%d.log 2>&1'%(__file__,n,n));print(n,'tamam' if r==0 else 'HATA',flush=True)
    sys.exit()
IRIS={70:(.50,.55,.55),71:(.50,.50,.50),72:(.85,.70,.55),73:(.35,.50,.55),74:(.75,.62,.45),75:(.42,.42,.42),76:(.80,.68,.52),77:(.32,.32,.32),78:(.80,.74,.62)}[NO[0]]
n=NO[0];AD='A9_%d'%n;YZ,SA,SR,UST,ALT,AYAK,KAS,RENK,GOZ=KISI[n];CI=YZ[0];FB='/tmp/cs/Insan/';PN='/tmp/cs/png/'
sys.argv=['x','/tmp/cs/'+AD,R0+'Kaynak_Varliklar/Ekip/Beden','X'];exec(KAY[:KAY.index('yuz = oku(')]);import cv2;AD='A9_%d'%n;rapor={'ad':AD};rg=np.random.default_rng(n)
g3=lambda a:oku(FB+'%s_tal_nrw_%s.fbx'%(CI,a),'LOD1')
def adlar(a):      # malzeme adları: oku() vermez, dosyadan yeniden okunur
    e=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=FB+'%s_tal_nrw_%s.fbx'%(CI,a),use_anim=False);y=set(bpy.data.objects)-e;o=[o for o in y if o.type=='MESH' and 'LOD1' in o.name][0];L=[m.name.split('.')[0] for m in o.data.materials];[bpy.data.objects.remove(x) for x in y];return L
d=json.load(open(PN+YZ+'_nrw_FaceMesh_LOD2.json'));B_=d['B'];P_=np.array(d['P'])*[1,-1,1];yuz=dict(P=P_,T=np.array(d['T'])[:,::-1],UV=np.array(d['UV'])[:,::-1]*[1,-1]+[0,1],N=None,mi=np.array(d['mi']),W=[{B_[i][0]:g for i,g in w if g>.001} for w in d['W']],B={b[0]:(np.array([b[2],-b[3],b[4]]),B_[b[1]][0] if b[1]>=0 else None) for b in B_})
bed=g3('body');ust,alt,ayak=[g3(a) for a in(UST,ALT,AYAK)];giy,tam=ust,None
if np.abs(ayak['P']).max()>500: ayak['P']=ayak['P']/100.      # oku() 10 cm'den alçak modeli metre sanır
i=KAY.index('KEM = dict(yuz');j=KAY.index('for a in [q for q in (yuz, bed, giy, tam)');PRE=KAY[i:j]
KEM=dict(yuz['B'])
for q in(bed,ust,alt,ayak): KEM.update({k:v for k,v in q['B'].items() if k not in KEM or(q is bed and k in ANA)})
exec(PRE[PRE.index('KON = '):])
for q in(yuz,bed,ust,alt,ayak): q['W']=sade(q['W'],q is yuz)
J={b:np.asarray(KEM[b][0],float) for b in KEM};print('kemik',len(KEM),'bas',J['head'].round(1),'el',J['hand_l'].round(1),'ust',ust['P'].min(0).round(1),ust['P'].max(0).round(1),'yuz',yuz['P'].min(0).round(1),yuz['P'].max(0).round(1))
# ---- kıyafet atlası
R=2048;BC=np.full((R,R,3),120,np.float32);NM=np.zeros((R,R,3),np.float32);NM[:]=(255,128,128)
YER=dict(buttonDown=(0,0,1024),turtleneck=(0,0,1024),scoopneck=(0,0,1024),blazer=(1024,0,1024),slacks=(0,1024,1024),skirt=(0,1024,1024),oxfords=(1024,1024,512),loafers=(1024,1024,512),dressFlats=(1024,1024,512),vest=(1536,1024,512),Suspenders=(1024,1536,512),leatherBelt=(1536,1536,256),socks=(1800,1536,128),BodySynthesized=(1800,1700,128))
E_,F_='f' if CI=='f' else 'm',CI=='f'
DOK=dict(buttonDown=('T_f_tal_nrw_dressShirt' if F_ else 'T_DressShirt'),turtleneck='T_f_tal_nrw_longSleeveTurtleNeck' if F_ else 'T_m_nrw_turtleneck_lod0',scoopneck='T_f_tall_longSleeve_Tee',blazer='T_f_tal_nrw_blazer' if F_ else 'T_m_nrw_blazer',slacks='btm_slacks' if F_ else 'T_m_nrw_slacks',skirt='T_f_tal_nrw_pencilskirt_lod0_mesh',oxfords='T_Unisex_tal_nrw_dressOxford',loafers='T_unisex_loafers',dressFlats='T_f_tal_dressFlats',vest='T_m_tal_nrw_sweaterVest',Suspenders='T_m_tal_nrw_suspenders_RegularTie_SkinnyTie',leatherBelt='T_%s_tal_nrw_leatherBelt'%CI)
def bul(k,L):
    for e in L:
        f=PN+DOK[k].replace('T_m_nrw_blazer','T_m_blazer' if 'A' in e and 'acked' in e else 'T_m_nrw_blazer')+e+'.png'
        if os.path.exists(f): q=cv2.imread(f,-1);return (q>>8).astype(np.uint8) if q.dtype==np.uint16 else q
    print('DOKU YOK',k,L)
def bez(k):
    x,y,b=YER[k];c,ds=RENK.get(k,((150,120,96),''));t=np.float32(c[::-1])[None,None]*np.ones((b,b,1),np.float32);yy,xx=np.mgrid[:b,:b].astype(np.float32)
    ao=np.ones((b,b),np.float32);nr=np.zeros((b,b,3),np.float32);nr[:]=(255,128,128)
    if k in DOK:
        a=bul(k,['_PackedA','_packedA','_AO','_PackedA_Sculpt']);n_=bul(k,['_N','_N_SculptDetail'])
        if a is not None: ao=cv2.resize(a[...,2] if a.ndim==3 else a,(b,b),interpolation=cv2.INTER_AREA).astype('f')/255
        if n_ is not None: nr=cv2.resize(n_[...,:3],(b,b),interpolation=cv2.INTER_AREA).astype('f')
    gen=cv2.GaussianBlur(rg.standard_normal((b,b)).astype('f'),(0,0),b/40.);gen/=gen.std();ince=rg.standard_normal((b,b)).astype('f')
    t*=(1+.020*gen+.022*ince)[...,None]
    s=b/1024.
    if ds=='balik': t*=(1+.055*np.sign(np.sin((xx+np.abs((yy/(9*s))%2-1)*9*s)*2*np.pi/(6*s))))[...,None]
    if ds=='orgu': t*=(1+.09*np.sin(xx*2*np.pi/(7*s))+.035*np.sin(yy*2*np.pi/(5*s)))[...,None]
    if ds=='cizgi': m=(((xx+yy)/(b/22.))%1<.16)[...,None];t=np.where(m,t*.35+np.float32((190,206,214))*.65,t)
    if ds=='kare': m=(((xx/(46*s))%1<.10)|((yy/(46*s))%1<.10))[...,None];t=np.where(m,t*.55+np.float32((236,238,232))*.45,t)
    if k=='BodySynthesized': t=np.float32((112,140,178))[None,None]*np.ones((b,b,1),np.float32)      # naylon çorap
    kr=np.clip((nr[...,0]-200)/55,0,1);BC[y:y+b,x:x+b]=t*((.30+.70*ao)*(.80+.20*kr))[...,None];NM[y:y+b,x:x+b]=nr
PP,TTT,UU,MM,WW,YU=[],[],[],[],[],[]
def ekle(P,T,UV,W,yuva):
    if not len(T): return
    v,i=np.unique(T,return_inverse=True);i=i.reshape(T.shape);b=sum(len(q) for q in PP);PP.append(P[v]);TTT.append(i+b);UU.append(UV);WW.extend([W[k] for k in v])
    if yuva not in YU: YU.append(yuva)
    MM.extend([YU.index(yuva)]*len(T))
SAH=o3d.t.geometry.RaycastingScene()
for q in(ust,alt,ayak): SAH.add_triangles(o3d.core.Tensor(q['P'].astype(np.float32)),o3d.core.Tensor(q['T'].astype(np.uint32)))
def normal(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);n_=np.zeros_like(P);[np.add.at(n_,T[:,k],f) for k in range(3)];return n_/(np.linalg.norm(n_,axis=1,keepdims=True)+1e-9)
def altta(P,T,uz):      # kıyafetin altında kalan ten: üç köşesinden de dışarı bakınca kumaşa çarpan yüz atılır
    n_=normal(P,T);h=np.zeros(len(P),bool)
    for s in(1.,):
        r=SAH.cast_rays(o3d.core.Tensor(np.hstack([P+n_*.02,n_*s]).astype(np.float32)))['t_hit'].numpy();h|=r<uz
    return h[T].all(1)
# ---- yüz
for m_ in np.unique(yuz['mi']):
    S=yuz['mi']==m_;v=np.unique(yuz['T'][S]);c=yuz['P'][v].mean(0);boy=np.ptp(yuz['P'][v],axis=0).max();U_=yuz['UV'][S].reshape(-1,2);print('yuz parca',m_,int(S.sum()),c.round(1),round(float(boy),1),U_.min(0).round(2),U_.max(0).round(2))
DE=[m_ for m_ in np.unique(yuz['mi']) if np.ptp(yuz['P'][np.unique(yuz['T'][yuz['mi']==m_])],axis=0).max()>25][0]
S=yuz['mi']==DE;T_=yuz['T'][S];kal=~altta(yuz['P'],T_,7.)|((yuz['P'][T_][:,:,2].min(1)>J['neck_01'][2]-3.5)&(np.hypot(yuz['P'][T_][:,:,0],yuz['P'][T_][:,:,1]-J['neck_01'][1]).max(1)<8.2));ekle(yuz['P'],T_[kal],yuz['UV'][S][kal],yuz['W'],'Deri')
for m_,y in((1,'Dis'),(3,'GozL'),(4,'GozR')): S=yuz['mi']==m_;ekle(yuz['P'],yuz['T'][S],yuz['UV'][S],yuz['W'] if y=='Dis' else [{'Goz_'+y[-1]:1.}]*len(yuz['P']),y)
kal=~altta(bed['P'],bed['T'],5.);ekle(bed['P'],bed['T'][kal],bed['UV'][kal]-np.floor(bed['UV'][kal].mean(1,keepdims=True)),bed['W'],'El')
# ---- kıyafet
for a,q in((UST,ust),(ALT,alt),(AYAK,ayak)):
    L=adlar(a)
    for k,m in enumerate(L):
        S=q['mi']==k
        if not S.any(): continue
        kk=next((x for x in YER if m.endswith(x) or x.lower() in m.lower()),None);print('parca',a,m,'->',kk,int(S.sum()))
        if a==ALT and kk=='slacks' and '_belt' not in a and False: pass
        u=q['UV'][S].copy();u-=np.floor(u.mean(1,keepdims=True)+[[[0,0]]]);tas=((u<-.002)|(u>1.002)).any((1,2)).sum()
        if tas: print('  tasan yuz',tas)
        u=np.clip(u,0,1);x,y,b=YER[kk];U2=np.empty_like(u);U2[...,0]=(x+2+u[...,0]*(b-4))/R;U2[...,1]=1-(y+2+(1-u[...,1])*(b-4))/R;ekle(q['P'],q['T'][S],U2,q['W'],'Tulum');bez(kk)
# ---- saç
HL=[(l,FB+'%s_%s_CardsMesh_Group0_LOD%d.fbx'%(ESKI.get(n,YZ),SA,l)) for l in range(4)];SC=None
for l,f in HL:
    if not os.path.exists(f): continue
    SC=oku(f);e_=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f,use_anim=False);y_=set(bpy.data.objects)-e_;m_=[o for o in y_ if o.type=='MESH'][0].data;m_.calc_loop_triangles();ul=m_.uv_layers[-1];SC['UV']=np.array([ul.data[k].uv[:] for t in m_.loop_triangles for k in t.loops]).reshape(-1,3,2);[bpy.data.objects.remove(x) for x in y_]      # ilk UV ışık haritasıdır
    if len(SC['T'])<=9000: break
if n in ESKI:      # başkasının saçı: kafatası kutusundan kafatası kutusuna
    e6=np.array(json.load(open(PN+ESKI[n]+'_nrw_FaceMesh_LOD2.json'))['P'])*[1,-1,1];ku=lambda P:(lambda Z:(P[Z].min(0),P[Z].max(0)))(P[:,2]>P[:,2].max()-13.);(a0,a1),(b0,b1)=ku(e6),ku(yuz['P']);SC['P']=(SC['P']-(a0+a1)/2)*((b1-b0)/(a1-a0)).clip(.9,1.12)*1.012+(b0+b1)/2;kz=SC['P'][SC['T']][:,:,2].max(1)<b1[2]+.35;print('tepe kesilen',int((~kz).sum()));SC['T']=SC['T'][kz];SC['UV']=SC['UV'][kz]
print('sac LOD',l,len(SC['T']),SC['P'].min(0).round(1),SC['P'].max(0).round(1),SC['UV'].reshape(-1,2).min(0).round(2),SC['UV'].reshape(-1,2).max(0).round(2))
SP=SC['P'];dn,di=cKDTree(ust['P']).query(SP);a_=np.clip((J['neck_01'][2]+4-SP[:,2])/8,0,1);WS=[{'head':1-float(t),'neck_01':float(t)} if t>0 else {'head':1.} for t in a_];ekle(SP,SC['T'],SC['UV'],WS,'Hair')
def hd(e):
    for q in([SA] if SA!='Hair_S_Pixie' else['Hair_S_Clean']):
        f=PN+q+'_CardsAtlas_'+e+'.png'
        if os.path.exists(f): return cv2.imread(f,-1)
cv_=hd('Coverage');at=cv2.imread(PN+SA+'_CardsAtlas_Attribute.png',-1);print('sac doku',cv_.shape,at.shape,[int(at[...,k].mean()) for k in range(at.shape[2])],[int(cv_[...,k].mean()) for k in range(cv_.shape[2] if cv_.ndim==3 else 1)]);cv_=cv2.resize(cv_[...,0] if cv_.ndim==3 else cv_,(1024,1024),interpolation=cv2.INTER_AREA);at=cv2.resize(at[...,:3],(1024,1024),interpolation=cv2.INTER_AREA);H_=np.dstack([at[...,0],at[...,1],at[...,2],cv_]);cv2.imwrite(DD+'T_%s_Hair.png'%AD,H_)
# ---- dokular
i_=int(YZ[-1])-1+(8 if CI=='m' else 0);ks=[(0,0),(0,1),(0,2),(0,3),(1,0),(1,1)]
tile=lambda ad,YZ=YZ:(lambda A,r,c:A[r*2048:(r+1)*2048,c*2048:(c+1)*2048,:3])(cv2.imread(PN+ad+'.png'),ks[int(YZ[-1])-1][0]+(2 if CI=='m' else 0),ks[int(YZ[-1])-1][1])
Y=cv2.resize(tile('FaceColorAtlas'),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32);ao=cv2.imread(PN+'MH_head_occlusion_map.png',-1);ao=cv2.resize(ao[...,2] if ao.ndim==3 else ao,(1024,1024)).astype('f')/255;Y*=np.dstack([ao**.8,ao**.65,ao**.5])
# saçın dibi: kart yakınındaki deri saç rengine döner, arada ten parlamaz
s8=lambda c:np.where(np.asarray(c)<=.0031308,np.asarray(c)*12.92,1.055*np.asarray(c)**(1/2.4)-.055)*255;SB=np.float32(s8(SR)[::-1])
T_=yuz['T'][yuz['mi']==DE];U_=yuz['UV'][yuz['mi']==DE];Q=yuz['P'][T_];al=np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1);ix=rg.choice(len(T_),900000,p=al/al.sum());b_=rg.dirichlet((1,1,1),900000);pt=(Q[ix]*b_[...,None]).sum(1);uv=(U_[ix]*b_[...,None]).sum(1)
CP=SC['P'][SC['T']];ca=np.linalg.norm(np.cross(CP[:,1]-CP[:,0],CP[:,2]-CP[:,0]),axis=1);ci=rg.choice(len(CP),200000,p=ca/ca.sum());cb=rg.dirichlet((1,1,1),200000);dd=cKDTree((CP[ci]*cb[...,None]).sum(1)).query(pt,distance_upper_bound=4.)[0]
w=np.clip((1.15-dd)/.8,0,1)*(pt[:,2]>J['neck_02'][2]);gz=J['Goz_L'][2];w*=1-np.clip((-pt[:,1]-5.6)/1.2,0,1)*np.clip((gz+4.2-pt[:,2])/1.2,0,1)      # perçemin gölgesi alına ve yanağa boya olmaz
if CI=='m':      # yanlar ve ense: kısa kesilmiş saç (deride gölge). Kulak dışarıda kalır.
    yk=lambda v,a,b:np.clip((v-a)/(b-a),0,1);x_,y_,z_=pt.T;ku=((uv[:,0]-np.where(uv[:,0]<.5,.150,.850))/.050)**2+((1-uv[:,1]-.475)/.125)**2<1;w=np.maximum(w,.80*np.where(ku,0,np.maximum.reduce([yk(z_,gz+.6,gz+1.8)*yk(y_,-4.4,-3.2),yk(z_,gz+3.2,gz+4.8)*yk(y_,-7.4,-6.0)*(np.abs(x_)>4.6),yk(y_,1.6,2.8)*yk(z_,gz-8.5,gz-5.5),yk(z_,gz-3.4,gz-2.0)*yk(y_,-2.6,-1.9)*(y_<-.2)])))
M=np.zeros((512,512),np.float32);C=M.copy();r_=np.clip(((1-uv[:,1])*512).astype(int),0,511);c_=np.clip((uv[:,0]*512).astype(int),0,511);np.add.at(M,(r_,c_),w.astype('f'));np.add.at(C,(r_,c_),1.);M=cv2.GaussianBlur(M,(0,0),2.2)/np.maximum(cv2.GaussianBlur(C,(0,0),2.2),1e-3);M=cv2.resize(M,(1024,1024),interpolation=cv2.INTER_CUBIC)
M=np.clip(M*(1+.25*cv2.GaussianBlur(rg.standard_normal((1024,1024)).astype('f'),(0,0),1.2)*3),0,1)*(.86 if SA!='Hair_S_HairLoss' else .45);Y=Y*(1-M[...,None])+SB*.80*M[...,None]
kf=cv2.resize(cv2.imread(PN+'Eyebrows_M_%s_baked.png'%KAS,-1)[...,3],(1024,1024),interpolation=cv2.INTER_AREA).astype('f')/255 if os.path.exists(PN+'Eyebrows_M_%s_baked.png'%KAS) else 0*M
kf=np.clip(kf*1.5,0,.92);Y=Y*(1-kf[...,None])+SB*.55*kf[...,None];cv2.imwrite(DD+'T_%s_Yuz_BC.png'%AD,np.clip(Y,0,255).astype(np.uint8))
cv2.imwrite(DD+'T_%s_Yuz_N.png'%AD,cv2.resize(tile('FaceNormalAtlas',ESKI.get(n,YZ)),(1024,1024),interpolation=cv2.INTER_AREA));cv2.imwrite(DD+'T_%s_El_BC.png'%AD,cv2.resize(tile('BodyColorAtlas'),(1024,1024),interpolation=cv2.INTER_AREA));G_=DD+'T_%s_'%GOZ
import shutil
for g_ in('GozL','GozR'):      # iris: camın altında kalan göz koyudur
    e_=cv2.imread(G_+g_+'.png').astype('f');yy,xx=np.mgrid[:e_.shape[0],:e_.shape[1]];rr=np.hypot(xx/e_.shape[1]-.5,yy/e_.shape[0]-.5);k_=np.clip((.172-rr)/.012,0,1)[...,None];e_=e_*(1-k_)+e_*np.float32(IRIS)*k_;e_*=(.80+.20*np.clip((.33-rr)/.1,0,1))[...,None];cv2.imwrite(DD+'T_%s_%s.png'%(AD,g_),np.clip(e_,0,255).astype(np.uint8))
for a,b in(('El_N','El_N'),('Dis_BC','Dis_BC'),('Yuz_SRMF','Yuz_SRMF')): shutil.copy(G_+a+'.png',DD+'T_%s_%s.png'%(AD,b))
cv2.imwrite('/tmp/cs/d/%s_maske.png'%AD,(M*255).astype(np.uint8));cv2.imwrite(DD+'T_%s_Tulum_BC.png'%AD,np.clip(BC,0,255).astype(np.uint8));cv2.imwrite(DD+'T_%s_Tulum_N.png'%AD,np.clip(NM,0,255).astype(np.uint8))
RJ=json.load(open(CK+'renk.json'));RJ[AD]=list(SR);json.dump(RJ,open(CK+'renk.json','w'));YK=set(KON)
exec(KAY[KAY.index("P = np.concatenate(PP); T = np.concatenate(TTT)"):])
