# YAŞAM ALANI HARİTASI: PCG'nin okuduğu yoğunluklar (sahibin isteği, 27 Aralık 2026 20:54). -> Kaynak_Varliklar/Florida/Pcg/T_FL_Habitat.png (1024², R kumul otu, G çalı ve palmetto, B meşe, A palmiye), habitat_onizleme.jpg
# Girdi: 1976 ortofotosundan çıkan zemin maskesi (T_FL_Zemin: G ağaç-çalı, R kum ve deniz, B ıslak, A açık ot), ölçülmüş yükseklik, yollar, bina parselleri.
# Kurallar (Canaveral bariyer adasının bilinen kuşakları, denizden içeri): ön kumul otu -> kıyı çalılığı (palmetto, deniz üzümü) -> meşe ve lahana palmiyesi; çukur ve ıslak yerde palmiye artar, meşe azalır; tuz rüzgârı denize yakın ağacı kısaltır.
# Kuşakların genişliği ölçü değil, YAKLAŞIKTIR: gerçek toprak ve habitat haritası (USDA SSURGO, FWC) 9. aşamada alınacak.
import cv2,numpy as np,json,os
K='/home/claude/aether9/Kaynak_Varliklar/Florida/';N=2017
im=lambda f:cv2.resize(cv2.imread(K+f,-1).astype('f')/255,(N,N),interpolation=cv2.INTER_AREA)
Z=im('T_FL_Zemin.png');Y=im('T_FL_Zemin_Yollu.png');wet,veg,sand,ot=Z[...,0],Z[...,1],Z[...,2],Z[...,3]
h=(np.fromfile(K+'arazi_kasaba.r16','<u2').reshape(N,N).astype('f')-32768)/128*.15
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));yy,xx=np.mgrid[0:N,0:N].astype('f');X=xx-700;V=yy-1500
kara=(h>-.4).astype('uint8');_,lb=cv2.connectedComponents(1-kara);k=lb[1400,2010];deniz=(lb==k).astype('uint8') if k else 1-kara      # okyanus: doğu kenarına değen su
du=cv2.distanceTransform(1-deniz,cv2.DIST_L2,5);su=cv2.distanceTransform(kara,cv2.DIST_L2,5)
yol=((Y[...,2]-Z[...,2])>.25)&(h>-.2);dy=cv2.distanceTransform(1-yol.astype('uint8'),cv2.DIST_L2,5)
yap=np.ones((N,N),'uint8')
E=json.load(open(K+'ev_yer.json'));cv2.circle(yap,(int(E['x']+700),int(E['y']+1500)),30,0,-1)
for x0,x1,y0,y1 in((38,66,76,100),(112,128,70,101),(-2,26,-6,24),(-28,4,-126,-96),(30,190,165,228),(5,106,478,506),(88,104,404,430),(548,578,60,98),(560,640,410,470),(240,270,312,340),(-56,-26,425,452)): cv2.rectangle(yap,(x0+700-6,y0+1500-6),(x1+700+6,y1+1500+6),0,-1)      # KASABA_YERLESIM.md'deki 12 parsel ve payı
dp=cv2.distanceTransform(yap,cv2.DIST_L2,5);bos=sm(3.,7.,dy)*sm(0.,3.,dp)*sm(.2,.7,h)*sm(1.,5.,su)
g=np.random.default_rng(1976);gur=lambda s:(lambda a:(a-a.mean())/a.std())(cv2.GaussianBlur(g.normal(0,1,(N,N)).astype('f'),(0,0),s))
cg=cv2.blur(h,(61,61))-h;cuk=np.clip(sm(.10,.45,cg)+wet+sm(1.3,.8,h),0,1)      # çukur: çevresinden alçak, ıslak ya da denizden 1,3 m'den az yüksek
veg=cv2.GaussianBlur(veg,(0,0),2.);ic=sm(90.,260.,du)      # tuz rüzgârının etkisi azalır
kumul=sm(20.,34.,du)*sm(125.,88.,du)*sm(.9,1.6,h);cali=np.clip(veg*(1-.55*ic)+.75*sm(84.,112.,du)*sm(230.,150.,du)*(1-kumul),0,1);mese=veg*ic*(1-.8*cuk)*np.clip(.75+.35*gur(22),0,1)
palm=np.clip(veg*(.30+.70*cuk)*np.clip(.6+.5*gur(14),0,1)+.16*ot*sm(.6,1.6,gur(9)),0,1)*sm(60.,130.,du)
H=np.dstack([mese,cali,kumul,palm])*bos[...,None]      # BGRA dosya: B meşe, G çalı, R kumul, A palmiye
os.makedirs(K+'Pcg',exist_ok=True);o=cv2.resize(H,(1024,1024),interpolation=cv2.INTER_AREA);cv2.imwrite(K+'Pcg/T_FL_Habitat.png',(np.clip(o,0,1)*255+.5).astype('uint8'))
for ad,m in(('kumul otu',H[...,2]),('çalı',H[...,1]),('meşe',H[...,0]),('palmiye',H[...,3])): print('%-10s %.2f km2'%(ad,(m>.3).sum()/1e6))
z=np.dstack([np.full_like(h,.30),np.full_like(h,.42),np.full_like(h,.46)])*(.8+.05*np.clip(h,-1,4))[...,None];z[h<-.3]=(.45,.32,.12);z[yol]=(.35,.35,.35)
for m,c in((H[...,2],(.35,.85,.95)),(H[...,1],(.25,.62,.45)),(H[...,0],(.10,.32,.12)),(H[...,3],(.35,.85,.25))): z=z*(1-.8*m[...,None])+np.float32(c)*.8*m[...,None]
z[yap==0]=z[yap==0]*.4+np.float32((.55,.6,.95))*.6;cv2.imwrite(K+'Pcg/habitat_onizleme.jpg',(np.clip(z,0,1)*255).astype('uint8')[::2,::2])
# ---- ikinci harita: küçük şeyler. T_FL_Habitat2.png (4096², 0,49 m; R çakıl: yolun bankedi, G kabuk: gelgit çizgisi, B kuru dal: kumulun dibi ve ağaç altı)
b=lambda m,s:cv2.GaussianBlur(m.astype('f'),(0,0),s)
yk=cv2.resize(((Y[...,2]-Z[...,2])).astype('f'),(4096,4096),interpolation=cv2.INTER_CUBIC);yy4=(yk>.25).astype('uint8');d4=cv2.distanceTransform(1-yy4,cv2.DIST_L2,5)*2017/4096;h4=cv2.resize(h,(4096,4096),interpolation=cv2.INTER_CUBIC);p4=cv2.resize(dp,(4096,4096));u4=cv2.resize(du,(4096,4096));s4=cv2.resize(su,(4096,4096))
cak=sm(0.,.25,d4)*sm(2.4,.5,d4)*(h4>.5)*(p4>.5);kab=(np.exp(-((h4-.30)/.14)**2)+.55*np.exp(-((h4+.88)/.10)**2)).clip(0,1)*(u4<90)*(np.mgrid[0:4096,0:4096][1]*2017/4096-700>840)      # yüksek suyun bıraktığı çizgi ve suyun kenarı (oyundaki deniz -1,20 m'de durur)
H4=cv2.resize(H,(4096,4096));dal=np.clip(.9*sm(26.,34.,u4)*sm(60.,44.,u4)+.8*H4[...,0]+.3*H4[...,1],0,1)*sm(1.,3.,d4)*(p4>1)*(h4>.7)
cic=cv2.resize((ot*sm(.35,1.3,gur(7))*sm(.2,.9,gur(2.))).astype('f'),(4096,4096))*sm(.8,2.5,d4)*(p4>1)*(h4>.7)      # kır çiçeği: açık otlukta öbek öbek
cv2.imwrite(K+'Pcg/T_FL_Habitat2.png',(np.dstack([dal,kab,cak,cic])*255+.5).clip(0,255).astype('uint8'))
q=np.argwhere(kab>.5)*2017/4096;print('kabuk şeridi X %.0f..%.0f'%(q[:,1].min()-700,q[:,1].max()-700))
for v in(0,100,200,-300): r=q[np.abs(q[:,0]-1500-v)<1];print('y',v,'X',np.percentile(r[:,1],[5,50,95]).round(1)-700 if len(r) else '-')
r=np.argwhere(H[...,2]>.5);print('kumul X',r[:,1].min()-700,r[:,1].max()-700)
# ---- sokak lambasının çizgisi: yolun kenarından 1,3 m dışarıda, tek yanda. PCG bunun üstüne 40 metrede bir direk koyar. -> Pcg/lamba_yol.json
YL={n:np.float32(p)-(700,1500) for n,_s,p in json.load(open(K+'yollar.json'))['yollar']};al=lambda x,y:d4[int(np.clip((y+1500)*4096/2017,0,4095)),int(np.clip((x+700)*4096/2017,0,4095))];CZ=[]
for ad,yan,kutu in(('Kasaba_bati',1,(-420,45,-60,120)),('Kasaba_dogu',1,(45,520,-60,160)),('A1A_kuzey',-1,(-300,300,-420,300)),('A1A_guneybati',-1,(-300,300,-200,330))):
    p=YL[ad];L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.arange(0,L[-1],4.);q=np.c_[np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])];w=np.ones(9)/9;q=np.c_[np.convolve(np.pad(q[:,0],4,'edge'),w,'valid'),np.convolve(np.pad(q[:,1],4,'edge'),w,'valid')];T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];Nn=np.c_[-T[:,1],T[:,0]]*yan;pr=[]
    for a,n in zip(q,Nn):
        k=next((u for u in np.arange(1.5,14,.25) if al(*(a+n*u))>1.3 and al(*(a+n*(u+.5)))>1.3),None);ok=k is not None and k<13. and kutu[0]<a[0]<kutu[1] and kutu[2]<a[1]<kutu[3] and al(*a)<.5
        if ok: pr.append((a+n*k).round(2).tolist()+[round(float(np.degrees(np.arctan2(-n[1],-n[0]))),1)])
        if (not ok or a is q[-1]) and len(pr)>10: CZ.append(dict(ad=ad,n=pr))
        if not ok: pr=[]
    if len(pr)>10: CZ.append(dict(ad=ad,n=pr))
for c in CZ: print(c['ad'],len(c['n'])*4,'m',c['n'][0],c['n'][-1])
json.dump(CZ,open(K+'Pcg/lamba_yol.json','w'))
