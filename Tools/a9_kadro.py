# Üs kadrosu: sahibin kadro paftalarındaki (Paketler_2412/kadro) insanlar oyunun iskeletli bedenine giydirilir. Kıyafetin kesimi resimdeki dış çizgiden, dokusu resimden;
# yüz resimden bedenin kendi yüz dokusuna yansıtılır. python3 Tools/a9_kadro.py 31 32 ...     Girdi: /tmp/A9_NN.blend (a9_mh_yap.py çıktısı). Çıktı: Ekip/Beden/{Modeller,Dokular}/A9_3x
import bpy,cv2,json,os,sys,shutil,numpy as np
from mathutils import Vector
from scipy.ndimage import distance_transform_edt,gaussian_filter1d
KK='Kaynak_Varliklar/Ekip/Beden/';PK='Kaynak_Varliklar/Paketler_2412/kadro/asil/';CM=.293
# z: (resim y, model z cm); gov/bac: y -> dış çizgiler; kol: resimdeki omuz, dirsek, bilek ve sıvama yeri (0 omuz, 1 dirsek, 2 bilek); kumas: sırt ve arka için temiz parça
KD={'31':dict(ad='teknisyen',taban='00',resim='02_temizlik_bakim.jpg',ort=850,
  z=[(705,0),(663,11.5),(560,50.4),(440,82.5),(400,96),(335,108.7),(245,135),(195,150),(162,157.5)],
  gov=[(162,815,885),(195,783,915),(245,785,918),(290,783,918),(335,785,915),(400,775,922),(440,771,928)],
  bac=[(440,771,849,850,928),(500,772,838,866,926),(560,772,833,872,926),(620,770,828,877,930),(663,770,821,882,930)],
  bot=(757,817,887,943),ayna=(405,530),kol=((768,205),(752,298),(741,392)),siva=1.30,kolr=[(0,8.6),(.35,7.4),(.9,6.6),(1.2,6.7),(1.29,6.5),(1.31,4.5),(1.6,4.1),(2,3.1)],kumas=(880,470,920,640),sac=[.030,.018,.011],
  yuz=dict(goz=((837.5,106.5),(862.,106.2)),burun=124,agiz=134,cene=152,sac=85),bel=(326,342)),
 '32':dict(ad='hademe',taban='00',resim='02_temizlik_bakim.jpg',ort=206,
  z=[(712,0),(668,11.5),(565,50.4),(457,82.5),(405,96),(345,107),(245,135),(195,150),(165,157.5)],
  gov=[(162,170,245),(195,138,275),(245,141,272),(290,140,270),(340,139,264),(405,131,271),(457,129,273)],
  bac=[(457,129,203,204,273),(510,128,181,210,273),(565,127,177,210,272),(620,123,174,210,270),(668,120,173,210,264)],
  bot=(121,170,210,273),botkay=-15,kol=((132,212),(108,298),(117,392)),siva=1.32,kolr=[(0,8.4),(.35,7.2),(.9,6.5),(1.2,6.5),(1.31,6.3),(1.33,4.4),(1.6,4.),(2,3.1)],kumas=(146,275,192,330),pan=(136,480,168,640),sac=[.075,.055,.040],
  yuz=dict(goz=((200.5,110.5),(226.5,112.)),burun=127,agiz=140,cene=158,sac=92),bel=(338,360))}
def FON(I):                                                                 # resmin gri fonu (resim düzleminde), iki piksel taşar
    m=((I.min(2)>.62)&(I.max(2)-I.min(2)<.05)).astype('uint8');n,l,k,_=cv2.connectedComponentsWithStats(m);b=np.isin(l,[a for a in range(1,n) if k[a,4]>600]).astype('uint8');return cv2.dilate(b,np.ones((5,5),'uint8')).astype('f')
def oku(yol): return cv2.imread(yol).astype('f')/255.
def bolge(V,T,UV,S,Q):                                                     # üçgenleri doku düzlemine serer; Q: köşe başına nitelikler
    A=np.zeros((S,S,Q.shape[-1]+1),'f')
    for t in range(len(T)):
        uv=UV[t]*[S,-S]+[0,S];x0,y0=np.maximum(np.floor(uv.min(0)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(uv.max(0)).astype(int)+1,S-1)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(uv[1,1]-uv[2,1])*(uv[0,0]-uv[2,0])+(uv[2,0]-uv[1,0])*(uv[0,1]-uv[2,1])
        if abs(d)<1e-9: continue
        a=((uv[1,1]-uv[2,1])*(X-uv[2,0])+(uv[2,0]-uv[1,0])*(Y-uv[2,1]))/d;b=((uv[2,1]-uv[0,1])*(X-uv[2,0])+(uv[0,0]-uv[2,0])*(Y-uv[2,1]))/d;c=1-a-b;q=(a>-.03)&(b>-.03)&(c>-.03);q_=Q[T[t]]
        A[y0:y1+1,x0:x1+1][q]=np.c_[(a[...,None]*q_[0]+b[...,None]*q_[1]+c[...,None]*q_[2])[q],np.ones(q.sum())]
    return A
def karo(I,k,x,y,ol):                                                      # temiz kumaş parçası, aynalı döşeme; büyük lekeler tekrarlanmasın diye alçak frekansı yumuşar
    x0,y0,x1,y1=k;p=I[y0:y1,x0:x1];p=cv2.resize(p,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);dus=cv2.GaussianBlur(p,(0,0),50);p=p/np.maximum(dus,.03)*p.reshape(-1,3).mean(0)*(.55+.45*dus/dus.mean());h,w=p.shape[:2]
    u=np.abs((x/ol*4)%(2*w-2)-(w-1));v=np.abs((y/ol*4)%(2*h-2)-(h-1));a=cv2.remap(p.astype('f'),u.astype('f'),v.astype('f'),cv2.INTER_LINEAR);u2=np.abs((x*.83/ol*4+y*.21*4+371)%(2*w-2)-(w-1));v2=np.abs((y*.87/ol*4-x*.19*4+533)%(2*h-2)-(h-1));b=cv2.remap(p.astype('f'),u2.astype('f'),v2.astype('f'),cv2.INTER_LINEAR)
    g=np.clip(.5+1.1*(np.sin(x*.052+1.3*np.sin(y*.031))+np.sin(y*.043+1.7*np.sin(x*.027)))/2,0,1)[...,None];return a*g+b*(1-g)      # iki döşeme karışır: ayna deseni göze batmaz
def yap(no):
    C=KD[no];I=oku(PK+C['resim']);tb=C['taban'];bpy.ops.wm.open_mainfile(filepath='/tmp/A9_%s.blend'%tb);ao=bpy.data.objects['root'];ob=[o for o in bpy.data.objects if o.type=='MESH'][0];me=ob.data
    J={b.name:np.array(b.head_local) for b in ao.data.bones};mn=[m.name.split('.')[0].replace('MH_','') for m in me.materials]
    import bmesh;bm=bmesh.new();bm.from_mesh(me);ya=mn.index('Yama');bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==ya],context='FACES');bm.to_mesh(me);bm.free()
    P=np.array([v.co for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);L=np.array([t.loops[:] for t in me.loop_triangles]);M=np.array([t.material_index for t in me.loop_triangles]);UV=np.array([d.uv[:] for d in me.uv_layers[0].data])[L]
    tu=np.zeros(len(P),bool);tu[np.unique(T[M==mn.index('Tulum')])]=1;G={g.index:g.name for g in ob.vertex_groups}
    kw=np.array([sum(g.weight for g in v.groups if any(a in G[g.group] for a in('upperarm','lowerarm','hand'))) for v in me.vertices]);yz=lambda z:np.interp(z,[b for a,b in C['z']],[a for a,b in C['z']]);
    # ---- kol: 0 omuz, 1 dirsek, 2 bilek; e: eksenden uzaklık, o: önden bakışta dışa doğru pay
    def kolda(P):
        s=np.where(P[:,0]>0,1,-1);Q=P*[1,1,1];Q=np.c_[np.abs(P[:,0]),P[:,1:]];a,b,c=[J[k+'_l'] for k in('upperarm','lowerarm','hand')];r=[]
        for p,q,t0 in((a,b,0),(b,c,1)):
            d=q-p;t=(Q-p)@d/(d@d);t=np.clip(t,-.6 if t0==0 else 0,1 if t0==0 else 1.25);e=Q-(p+t[:,None]*d);r.append((t+t0,e,np.linalg.norm(e,axis=1),d/np.linalg.norm(d)))
        k=r[1][2]<r[0][2];t=np.where(k,r[1][0],r[0][0]);e=np.where(k[:,None],r[1][1],r[0][1]);d=np.where(k[:,None],r[1][3],r[0][3]);o=np.stack([d[:,2],0*d[:,2],-d[:,0]],1);o/=np.linalg.norm(o,axis=1,keepdims=True);o*=np.sign(-o[:,2:3])*-1   # o: dışa ve yukarı
        return t,e,np.linalg.norm(e,axis=1),(e*o).sum(1),s
    t,e,r,o,s=kolda(P);ka=tu&(kw>.55);hz=np.interp(t,[a for a,b in C['kolr']],[b for a,b in C['kolr']]);B=np.linspace(-.3,2.1,40);ort=np.array([np.median(r[ka&(np.abs(t-b)<.08)]) if (ka&(np.abs(t-b)<.08)).any() else np.nan for b in B]);ort=np.interp(B,B[~np.isnan(ort)],ort[~np.isnan(ort)])
    N0=P.copy();or_=hz/np.interp(t,B,ort);pay=np.clip((kw-.55)/.35,0,1)*tu*np.clip((t-.05)/.25,0,1);or_=1+(np.clip(or_,.45,1.6)-1)*pay;e2=e*(or_-1)[:,None];P=P+np.c_[e2[:,0]*s,e2[:,1:]]
    # ---- gövde ve bacak: resimdeki kesim
    y=yz(N0[:,2]);gd=tu&(kw<.55);zk=C['bac'][0][0];tg=np.interp(y,[a for a,_,_ in C['gov']],[(c-b)/2*CM for _,b,c in C['gov']])
    dis=np.interp(82,[50.4,96.5],[J['calf_l'][0],J['thigh_l'][0]])+((C['bac'][1][2]-C['bac'][1][1])+(C['bac'][1][4]-C['bac'][1][3]))/4*CM;tg=np.where(y>C['bel'][1],np.minimum(tg,np.interp(y,[C['bel'][1],zk],[tg.max()*0+np.interp(C['bel'][1],[a for a,_,_ in C['gov']],[(c-b)/2*CM for _,b,c in C['gov']])+1.2,dis+.6])),tg)
    ust=gd&(y<=zk);Bz=np.linspace(78,158,40);mw=np.array([np.abs(N0[ust&(np.abs(N0[:,2]-b)<2.2)][:,0]).max() if (ust&(np.abs(N0[:,2]-b)<2.2)).any() else 17 for b in Bz]);mw=gaussian_filter1d(mw,1.5)
    q=np.clip(tg/np.interp(N0[:,2],Bz,mw),.9,1.45);q=1+(q-1)*np.clip((149-N0[:,2])/9,0,1)*np.clip((.5-kw)/.3,0,1);oy=-2.5
    P[ust,0]=N0[ust,0]*q[ust];P[ust,1]=oy+(N0[ust,1]-oy)*(1+(q[ust]-1)*.75)
    alt=gd&(y>zk);sg=np.where(N0[:,0]>0,1,-1);bx=np.interp(N0[:,2],[8.7,50.4,96.5],[J[k+'_l'][0] for k in('foot','calf','thigh')]);by=np.interp(N0[:,2],[8.7,50.4,96.5],[J[k+'_l'][1] for k in('foot','calf','thigh')])-1.
    hw=np.interp(y,[a[0] for a in C['bac']],[((a[2]-a[1])+(a[4]-a[3]))/4*CM for a in C['bac']]);rr=np.hypot(np.abs(N0[:,0])-bx,N0[:,1]-by);Bz=np.linspace(10,83,40);mr=np.array([np.percentile(rr[alt&(np.abs(N0[:,2]-b)<2.)],80) if (alt&(np.abs(N0[:,2]-b)<2.)).any() else 8 for b in Bz]);mr=gaussian_filter1d(mr,1.2)
    q=np.clip(hw/np.interp(N0[:,2],Bz,mr),.95,2.);bz=11.0;q=np.where(N0[:,2]<bz,1.10,q);q=1+(q-1)*np.clip((86-N0[:,2])/14,0,1)
    q0=np.clip((tg/np.interp(N0[:,2],np.linspace(78,158,40),mw)),.9,1.45);gz=np.clip((85-N0[:,2])/13,0,1);gz=gz*gz*(3-2*gz);tam=sg*(bx+(np.abs(N0[:,0])-bx)*q);tamy=by+(N0[:,1]-by)*q;bas=N0[:,0]*np.interp(82.5,np.linspace(78,158,40),1/mw)*(dis+.6)
    P[alt,0]=(bas*(1-gz)+tam*gz)[alt];P[alt,1]=((oy+(N0[:,1]-oy)*1.12)*(1-gz)+tamy*gz)[alt]
    # paça botun üstüne düşer
    pc=alt&(N0[:,2]>=bz)&(N0[:,2]<15);P[pc,2]-=(15-N0[pc,2])*.9
    E_=np.array([e.vertices[:] for e in me.edges]);E_=E_[tu[E_].all(1)];dg=np.bincount(E_.ravel(),minlength=len(P)).clip(1);yw=(tu&(kw<.3))*np.clip((N0[:,2]-62)/10,0,1)*np.clip((100-N0[:,2])/10,0,1)*.6
    for _ in range(26): Y_=np.zeros_like(P);np.add.at(Y_,E_[:,0],P[E_[:,1]]);np.add.at(Y_,E_[:,1],P[E_[:,0]]);P=P+(Y_/dg[:,None]-P)*yw[:,None]        # kalça ile bacağın birleştiği yer yumuşar
    me.vertices.foreach_set('co',P.ravel());me.update();N=np.array([v.normal[:] for v in me.vertices])
    # ---- kumaş dokusu
    S=1024;t,e,r,o,s=kolda(P);sel=M==mn.index('Tulum');A=bolge(P,T[sel],UV[sel],S,np.c_[N0,N,kw,P]);v=A[...,-1]>.5;F=A.reshape(-1,A.shape[-1]);p0=F[:,:3];n=F[:,3:6];k_=F[:,6];on=-n[:,1]
    y=yz(p0[:,2]);X=F[:,7]
    # önden bakışta, o yükseklikteki gerçek kenarlara göre yer
    def kenar(mask,z,x):
        B=np.linspace(0,160,81);a=np.array([x[mask&(np.abs(z-b)<1.6)].max() if (mask&(np.abs(z-b)<1.6)).any() else np.nan for b in B]);i=~np.isnan(a);return B[i],gaussian_filter1d(a[i],1.)
    vf=v.ravel();ug=vf&(k_<.4)&(y<=zk);B1,W1=kenar(ug,p0[:,2],np.abs(X));gx=np.clip(X/np.interp(p0[:,2],B1,W1),-1,1)
    sl=np.interp(y,[a[0] for a in C['gov']],[a[1] for a in C['gov']]);sr=np.interp(y,[a[0] for a in C['gov']],[a[2] for a in C['gov']]);ox=C['ort'];px=np.where(gx<0,ox+gx*(ox-sl)*.95,ox+gx*(sr-ox)*.95)
    lb=vf&(k_<.4)&(y>zk);bx_=np.interp(p0[:,2],[8.7,50.4,96.5],[J[k+'_l'][0] for k in('foot','calf','thigh')]);d=np.abs(X)-bx_;B2,W2=kenar(lb,p0[:,2],np.abs(d));dx=np.clip(d/np.interp(p0[:,2],B2,W2),-1,1);c_=[np.interp(y,[a[0] for a in C['bac']],[a[j] for a in C['bac']]) for j in(1,2,3,4)]
    pb=np.where(X<0,(c_[0]+c_[1])/2-dx*(c_[1]-c_[0])/2*.87,(c_[2]+c_[3])/2+dx*(c_[3]-c_[2])/2*.88);bt=y>C['z'][1][0];b0,b1,b2,b3=C['bot'];pb=np.where(bt,np.where(X<0,(b0+b1)/2-dx*(b1-b0)/2*.86,(b2+b3)/2+dx*(b3-b2)/2*.86),pb);px=np.where(y>zk,pb,px);py=np.where(bt&(X>0),y+C.get('botkay',0),y)
    if 'ayna' in C: q_=(X<0)&(y>C['ayna'][0])&(y<C['ayna'][1]);px=np.where(q_,2*ox-px,px)       # elindeki eşya pantolona geçmesin: öbür bacaktan alınır
    # kol
    tk,ek,rk,ok,sk=kolda(F[:,7:10]);O=np.array(C['kol'],float);jx=np.interp(tk,[0,1,2],O[:,0]);jy=np.interp(tk,[0,1,2],O[:,1]);hr=np.interp(tk,[a for a,b in C['kolr']],[b for a,b in C['kolr']])/CM
    dd=np.where(tk[:,None]<1,(O[1]-O[0])/np.linalg.norm(O[1]-O[0]),(O[2]-O[1])/np.linalg.norm(O[2]-O[1]));u=np.clip(ok/np.maximum(hr*CM,1),-1,1);ku=k_>.4;qx=jx-(-dd[:,1])*0-u*hr*.86*np.abs(dd[:,1]);qy=jy-u*hr*.86*dd[:,0]*np.sign(dd[:,1])
    px=np.where(ku,qx,px);py=np.where(ku,qy,py)
    sh=(S,S);mx,my=px.reshape(sh).astype('f'),py.reshape(sh).astype('f');BG=cv2.resize(I,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC);re=cv2.remap(BG,mx*3+1,my*3+1,cv2.INTER_AREA)
    gf=I[60:140,20:60].reshape(-1,3).mean(0);FM=FON(I);fon=cv2.remap(FM,mx,my,cv2.INTER_LINEAR)>.3
    ka_=C['kumas'];pa_=C.get('pan',ka_);D3=F[:,7:10].reshape(S,S,3);kx=np.where(ku,np.arctan2(ek[:,1],ok)*7.,F[:,7]).reshape(sh);ky=np.where(ku,-tk*28,-p0[:,2]).reshape(sh)
    arka=karo(I,ka_,kx/CM+300,ky/CM+900,1.);arp=karo(I,pa_,kx/CM+300,ky/CM+900,1.);bl=((y>(C['bel'][0]+C['bel'][1])/2)&~ku).reshape(sh);arka=np.where(bl[...,None],arp,arka)
    ten=cv2.GaussianBlur(BG,(0,0),4)[int(O[1:,1].mean()*3)+30,int(O[1:,0].mean()*3)];ko=(ku&(tk>C['siva'])).reshape(sh);tn=np.ones((S,S,3),'f')*ten
    arka=np.where(ko[...,None],tn*(.94+.06*np.sin(tk*9).reshape(sh)[...,None]),arka);bo=(bt&~ku).reshape(sh);br=np.median(I[668:690,(b0+b1)//2-15:(b0+b1)//2+15].reshape(-1,3),0);arka=np.where(bo[...,None],br*(.85+.15*karo(I,ka_,kx*9,ky*9,1.).mean(2,keepdims=True)/max(I[ka_[1]:ka_[3],ka_[0]:ka_[2]].mean(),.05)),arka)
    if 'pan' in C:                                                         # kemer arkada da sürer
        km=((y>C['bel'][0]+3)&(y<C['bel'][1]-2)&~ku).reshape(sh);arka=np.where(km[...,None],np.float32((.045,.065,.10)),arka)
    w=np.clip((on+np.where(y<205,.75,.05))/.35,0,1).reshape(sh);w=np.where(ku.reshape(sh),np.clip((on+.75)/.35,0,1).reshape(sh),w);w=(np.where(fon,0,w)*v).astype('f');w=cv2.GaussianBlur(w,(0,0),1.5)/np.maximum(cv2.GaussianBlur(v.astype('f'),(0,0),1.5),1e-3)
    son=arka*(1-w[...,None])+re*w[...,None];dk=(.5+.5*np.sin((kx+ky)*2*np.pi/.42));son=np.where((ko|bo)[...,None],son,son*(.965+.05*dk[...,None]))
    i=distance_transform_edt(~v,return_distances=False,return_indices=True);son=son[i[0],i[1]];f=KK+'Dokular/T_A9_%s_'%no;cv2.imwrite(f+'Tulum_BC.png',(np.clip(son,0,1)*255).astype('uint8'))
    l=cv2.cvtColor(np.clip(son,0,1).astype('f'),cv2.COLOR_BGR2GRAY);l=np.clip(l/np.maximum(cv2.GaussianBlur(l,(0,0),18),.02),.5,1.6);l=cv2.GaussianBlur(l,(0,0),.8);nx,ny=cv2.Sobel(l,cv2.CV_32F,1,0),cv2.Sobel(l,cv2.CV_32F,0,1);nn=np.dstack([-nx*1.1,ny*1.1,np.ones_like(l)]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);cv2.imwrite(f+'Tulum_N.png',((nn*.5+.5)[:,:,::-1]*255).astype('uint8'))
    # ---- yüz
    q=C['yuz'];E=oku(KK+'Dokular/T_A9_%s_Yuz_BC.png'%tb);S2=E.shape[0];sel=M==mn.index('Deri');A=bolge(P,T[sel],UV[sel],S2,np.c_[P,N]);v=A[...,-1]>.5;x,yy,z=A[...,0],A[...,1],A[...,2];on=-A[...,4];dv=np.unique(T[sel]);pv=P[dv];go=(J['Goz_L']+J['Goz_R'])/2;gen=J['Goz_L'][0]-J['Goz_R'][0];ag=(J['Dudak_L'][2]+J['Dudak_R'][2])/2
    or2=pv[np.abs(pv[:,0])<.8];bz_=or2[np.argmin(or2[:,1]),2];ce=or2[(or2[:,1]<J['Dudak_L'][1]+2.8)&(or2[:,2]<ag)][:,2].min();(gx0,gy0),(gx1,gy1)=q['goz'];sc=(gx1-gx0)/gen
    zy=np.interp(z,[ce-2,ce,ag,bz_-1.2,go[2],go[2]+9],[q['cene']+2*sc,q['cene'],q['agiz'],q['burun'],(gy0+gy1)/2,(gy0+gy1)/2-9*sc]);eg=(gy1-gy0)/(gx1-gx0);mx=(gx0+gx1)/2+(x-go[0])*sc;my=zy+(mx-(gx0+gx1)/2)*eg;re=cv2.remap(BG,(mx*3+1).astype('f'),(my*3+1).astype('f'),cv2.INTER_CUBIC)
    w=np.clip((6.6-np.abs(x-go[0]))/1.2,0,1)*(1-cv2.remap(cv2.GaussianBlur(cv2.dilate(FM,np.ones((3,3),'uint8')),(0,0),1.),mx.astype('f'),my.astype('f'),cv2.INTER_LINEAR))*np.clip((on-.30)/.35,0,1)*np.clip((my-q['sac'])/5,0,1)*np.clip((q['cene']+3-my)/5,0,1)*v;yk=w>.6;rn=np.median(re[yk&(np.abs(my-q['burun'])<12)],0)/np.median(E[yk&(np.abs(my-q['burun'])<12)],0);ren=E*rn;nb=v&(z<160)&(z>154);bo_=np.median(I[int(q['cene'])+4:int(q['cene'])+10,int(mx[yk].mean())-10:int(mx[yk].mean())+10].reshape(-1,3),0)*1.12/np.median(ren[nb],0);gb=np.clip((ce+1-z)/3.5,0,1)[...,None];ren=ren*(1-gb+gb*bo_);re=np.where(v[...,None],re,ren)
    yuk=E/np.maximum(cv2.GaussianBlur(E,(0,0),4),.02);re=re*np.clip(yuk,.75,1.25);w=(cv2.GaussianBlur(w.astype('f'),(0,0),5)/np.maximum(cv2.GaussianBlur(v.astype('f'),(0,0),5),1e-3))[...,None]*v[...,None];son=ren*(1-w)+re*w;i=distance_transform_edt(~v,return_distances=False,return_indices=True);son=np.where(v[...,None],son,ren);cv2.imwrite(f+'Yuz_BC.png',(np.clip(son,0,1)*255).astype('uint8'));q_=v&(z<161)&(z>154);print('boyun',np.median(E[q_],0),np.median(son[q_],0),'yüz',np.median(E[yk],0),np.median(son[yk],0));print('ten oranı',rn,'çene',ce,'ağız',ag,'burun',bz_,'göz',go[2],'px/cm',sc)
    el=oku(KK+'Dokular/T_A9_%s_El_BC.png'%tb);d_=el.reshape(-1,3);d_=d_[d_.sum(1)>.3];cv2.imwrite(f+'El_BC.png',(np.clip(el*np.median(E[yk],0)*rn/np.median(d_,0)*.96,0,1)*255).astype('uint8'))
    for x_ in('Yuz_N','Yuz_SRMF','El_N','GozL','GozR','Dis_BC','Hair','Mustache'):
        if os.path.exists(KK+'Dokular/T_A9_%s_%s.png'%(tb,x_)): shutil.copy(KK+'Dokular/T_A9_%s_%s.png'%(tb,x_),f+x_+'.png')
    R=json.load(open(KK+'renk.json'));R['A9_'+no]=C['sac'];json.dump(R,open(KK+'renk.json','w'))
    ob.name='SK_A9_'+no;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);ao.select_set(True)
    bpy.ops.export_scene.fbx(filepath=KK+'Modeller/SK_A9_%s.fbx'%no,use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_tspace=False,primary_bone_axis='Y',secondary_bone_axis='X',apply_unit_scale=True)
if __name__=='__main__':
    for no in sys.argv[1:] or KD: yap(no)
