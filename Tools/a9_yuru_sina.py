"""Odada yürünür mü?  python3 Tools/a9_yuru_sina.py cv      Oyuncunun kapsülü (yarıçap .28 m, pay .02, basamak .42 m) bütün kapılar açıkken her odaya varabilmelidir.
Oyundaki parçalardan yalnız Kapi ve Kayan oyuncuyu tutar (A9House); onlar açık sayılır. Çıktı: /tmp/yuru_<kod>.png; varılamayan oda varsa çıkış kodu 1."""
import bpy,sys,json,numpy as np,cv2
KOD=sys.argv[1];R=float(sys.argv[2]) if len(sys.argv)>2 else .30
ODALAR=dict(cv=dict(bas=(-2.35,2.05),hedef=dict(oturma=(-1.0,-1.6),mutfak=(-.9,.15),banyo=(3.2,1.6),arka_kapi=(1.35,3.0),on_kapi=(-.45,-3.0),radyo=(-4.0,-1.9),giysi=(-4.4,1.0)),bosluk=[(-.45,-3.55,.42),(1.45,3.55,.42)]),
  lh=dict(bas=(0.,-.4),hedef={},bosluk=[]),ba=dict(bas=(0.,-12.),hedef={},bosluk=[]),hg=dict(bas=(0.,0.),hedef={},bosluk=[]))[KOD]
bpy.ops.wm.open_mainfile(filepath='/tmp/t/%s.blend'%KOD);o=[o for o in bpy.data.objects if o.name.endswith('_Oda')][0];me=o.data
at=me.attributes.get('parca');P=np.zeros(len(me.polygons),np.int32);at.data.foreach_get('value',P);Y=json.load(open('/tmp/t/%s_parca.json'%KOD)) if __import__('os').path.exists('/tmp/t/%s_parca.json'%KOD) else json.load(open({'cv':'Kaynak_Varliklar/Florida/Ciftlik/parca.json','lh':'Kaynak_Varliklar/Florida/RihtimKulubesi/parca.json','ba':'Kaynak_Varliklar/Florida/Bay3/parca.json','hg':'Kaynak_Varliklar/Florida/AgirGaraj/parca.json'}[KOD]))
V=np.array([v.co[:] for v in me.vertices]);V=V/100 if abs(V).max()>60 else V;x0,y0=V[:,0].min()-.3,V[:,1].min()-.3;x1,y1=V[:,0].max()+.3,V[:,1].max()+.3;S=100;W,H=int((x1-x0)*S),int((y1-y0)*S);G=np.zeros((H,W),np.uint8)
for f in me.polygons:
    if P[f.index]>0: continue      # oynayan parçalar: kapılar açık, ötekiler oyuncuyu tutmaz
    T=V[list(f.vertices)];zl,zh=T[:,2].min(),T[:,2].max()
    if zh<.46 or zl>1.75: continue      # basamak kadar alçak olanın üstüne çıkılır; ama aralıkta kalanlar tutar
    # yüzün .46-1.75 arasında kalan parçası
    Q=[]
    for i in range(len(T)):
        a,b=T[i],T[(i+1)%len(T)];Q+= [a] if .46<=a[2]<=1.75 else []
        for zc in(.46,1.75):
            if (a[2]-zc)*(b[2]-zc)<0: t=(zc-a[2])/(b[2]-a[2]);Q.append(a+(b-a)*t)
    if not Q: Q=list(T)
    q=np.round((np.array(Q)[:,:2]-(x0,y0))*S).astype(np.int32);cv2.fillConvexPoly(G,cv2.convexHull(q),255);[cv2.line(G,tuple(map(int,q[i])),tuple(map(int,q[(i+1)%len(q)])),255,1) for i in range(len(q))]
for x,y,r in ODALAR['bosluk']: cv2.rectangle(G,(int((x-r-x0)*S),int((y-.25-y0)*S)),(int((x+r-x0)*S),int((y+.25-y0)*S)),0,-1)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*R*S)|1,)*2);D=cv2.dilate(G,k);F=(D==0).astype(np.uint8);n,L=cv2.connectedComponents(F);px=lambda p:(int((p[0]-x0)*S),int((p[1]-y0)*S))
def en(p,m=.30):      # noktanın yakınındaki yürünebilir parça
    a,b=px(p);r=int(m*S);C=L[max(b-r,0):b+r,max(a-r,0):a+r];C=C[C>0];return set(np.unique(C)) if len(C) else set()
B=en(ODALAR['bas']);kal=[k_ for k_,p in ODALAR['hedef'].items() if not(en(p)&B)]
I=np.dstack([G//2+60]*3);I[np.isin(L,list(B))&(L>0)]=(90,200,90);I[(D>0)&(G==0)]=(70,70,110)
for k_,p in list(ODALAR['hedef'].items())+[('BAS',ODALAR['bas'])]: cv2.circle(I,px(p),7,(0,0,255) if k_ in kal else (255,255,255),-1)
cv2.imwrite('/tmp/yuru_%s.png'%KOD,I[::-1]);print(KOD,'varılamayan:',kal or 'yok');sys.exit(1 if kal else 0)
