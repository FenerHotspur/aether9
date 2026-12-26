# Üs çalışanlarının yüz dokusu: küçük pafta resminden yansıtılan bulanık göz, gözlük ve gölge yerine bedenin kendi keskin yüz dokusu; kişinin ten rengi korunur, kaş, sakal gölgesi, çil ve yaş çizgisi kişiye göre çizilir.
# python3 Tools/a9_kadro_yuz.py [no ...]      Eski hâli Beden/Dokular/yuz_ilk/ altında durur (Beden klasörü depoya konmaz).
import cv2,numpy as np,os,re,sys,shutil
D='/home/claude/aether9/Kaynak_Varliklar/Ekip/Beden/Dokular/';os.makedirs(D+'yuz_ilk',exist_ok=True);s=''.join(open('/home/claude/aether9/Tools/'+a,encoding='utf-8').read() for a in('a9_kadro.py','a9_kb_halk.py','a9_kb_halk2.py'))
#            kaş kalınlığı, sakal, çil, yaş, kızarıklık
KI={'31':(1.15,.35,0,.35,.6),'32':(1.0,.55,0,.8,.8),'33':(.95,.10,0,.15,.4),'34':(1.1,.2,0,.3,.5),'35':(.85,.05,.8,.1,.7),'36':(1.0,.25,0,1.,.5),'37':(1.25,.8,0,.5,.7),'38':(1.05,.45,0,.4,.6),'39':(1.1,.6,.3,.5,.6),'40':(.9,.3,0,.7,.6),'41':(.75,0,.35,0,.5),'42':(.75,0,.3,.45,.6),'51':(.8,0,.1,.1,.4),'52':(.9,0,.15,0,.45),'53':(.8,0,.3,.1,.5),'54':(1.25,.9,0,1.,.9),'55':(1.05,.15,.1,0,.5),'56':(.75,0,.3,.5,.6),'57':(1.,.12,0,.35,.4),'58':(1.1,.3,0,.75,.6),'59':(.8,0,.2,.45,.55),'60':(1.1,.5,0,.2,.5)}
for no in(sys.argv[1:] or KI):
    m_=re.search(r"'%s':dict\(ad='\w+',taban='(\d+)'"%no,s);tb=m_[1];blk=s[m_.start():m_.start()+2600];sac=[float(v) for v in re.search(r"sac=\[([^\]]+)\]",blk)[1].split(',')]
    f=D+'T_A9_%s_Yuz_BC.png'%no;y=D+'yuz_ilk/T_A9_%s_Yuz_BC.png'%no
    if not os.path.exists(y): shutil.copy(f,y)
    E=cv2.resize(cv2.imread(D+'T_A9_%s_Yuz_BC.png'%tb),(1024,1024),interpolation=cv2.INTER_AREA).astype('f')/255;S=cv2.resize(cv2.imread(y),(1024,1024)).astype('f')/255;rg=np.random.default_rng(int(no));kb,sk,ci,ya,kz=KI[no]
    # ten: eski dokunun yüz dışındaki rengi, yüzün içine yumuşakça taşınır
    mk=np.ones((1024,1024),'f');cv2.ellipse(mk,(512,500),(345,400),0,0,360,0,-1);mk[:30]=0;g=lambda a,q:cv2.GaussianBlur(a,(0,0),q) if q<40 else cv2.resize(cv2.GaussianBlur(cv2.resize(a.astype('f'),(256,256),interpolation=cv2.INTER_AREA),(0,0),q/4),(1024,1024),interpolation=cv2.INTER_CUBIC)
    R=np.dstack([g(g(S[...,c],14)/np.maximum(g(E[...,c],14),.02)*mk,190)/np.maximum(g(mk,190),1e-6) for c in range(3)]);R=np.clip(R,.4,2.2);dis=np.dstack([g(S[...,c],14)/np.maximum(g(E[...,c],14),.02) for c in range(3)]);w=g(mk,24)[...,None];R=R*(1-w)+np.clip(dis,.4,2.4)*w
    a=E.copy();gr=a@np.float32((.11,.59,.30));lo=np.dstack([g(a[...,c],9) for c in range(3)]);or_=np.median(a[430:560,300:380].reshape(-1,3),0)      # yanağın ortası
    leke=np.zeros((1024,1024),'f');cv2.ellipse(leke,(512,480),(330,330),0,0,360,1,-1);leke=g(leke,50)[...,None]*(1-kz)*.55;dud=np.clip((a[...,2]-a[...,1]-(or_[2]-or_[1])-.06)*9,0,1);dud=g(dud*(np.abs(np.mgrid[:1024,:1024][0]-600)<70),3)[...,None];flt=a*(or_*(gr[...,None]/(or_@np.float32((.11,.59,.30))))/np.maximum(a,.02));a=a*(1-leke*(1-dud))+flt*leke*(1-dud)
    # kaş: açık kaşın yeri önce tene döner, sonra tek tek kıl çizilir
    KA=[(472,328),(440,312),(400,304),(350,312),(318,324),(300,342)] if tb in('00',) else None;sr=np.clip(np.float32(sac[::-1]),0,1)**(1/2.2)
    if tb=='00':
        t=np.linspace(0,1,60);P=np.array(KA,float);u=np.linspace(0,1,len(P));cx=np.interp(t,u,P[:,0]);cy=np.interp(t,u,P[:,1]);cx=np.convolve(np.pad(cx,4,'edge'),np.ones(9)/9,'valid');cy=np.convolve(np.pad(cy,4,'edge'),np.ones(9)/9,'valid')
        tmz=np.zeros((1024,1024),'f')
        for ay in(0,1):
            X=cx if not ay else 1024-cx;[cv2.circle(tmz,(int(x),int(q)),15,1,-1) for x,q in zip(X,cy)]
        tm=g(tmz,5)[...,None];skn=np.dstack([g(a[...,c]*(1-tmz),26)/np.maximum(g(1-tmz,26),1e-3) for c in range(3)]);a=a*(1-tm)+skn*(a/np.maximum(lo,.02))*tm
        BG=np.zeros((4096,4096),'uint8')
        for ay in(0,1):
            for _ in range(int(430*kb)):
                k=rg.beta(1.25,1.25);i=int(k*59);kal=(8.5*kb)*(1-.72*k**1.6)*(.25+.75*min(k/.16,1));o=rg.uniform(-1,1)*kal;x0,y0=cx[i],cy[i]+o;yon=np.radians(np.interp(k,(0,.15,.5,1),(100,140,172,200))+rg.normal(0,9)+(-o*1.6));L=rg.uniform(9,17)*(1-.35*k);x1=x0+L*np.cos(yon);y1=y0-L*np.sin(yon);xm=(x0+x1)/2;ym=(y0+y1)/2-1.6
                pt=np.array([((1-q)**2*x0+2*q*(1-q)*xm+q*q*x1,(1-q)**2*y0+2*q*(1-q)*ym+q*q*y1) for q in np.linspace(0,1,5)]);pt[:,0]=pt[:,0] if not ay else 1024-pt[:,0];cv2.polylines(BG,[np.int32(pt*4)],False,int(rg.uniform(120,235)),int(rg.integers(3,6)),cv2.LINE_AA)
        h=cv2.resize(BG,(1024,1024),interpolation=cv2.INTER_AREA).astype('f')/255;h=np.clip(h*1.35,0,1)[...,None]*.92
    else: h=None
    b=np.clip(a*R,0,1)
    if h is not None: b=b*(1-g(h[...,0],5)[...,None]*.25);b=b*(1-h)+(sr*(.85+.3*rg.random((1024,1024,1)).astype('f')))*h
    Yy,Xx=np.mgrid[:1024,:1024].astype('f');X_=np.abs(Xx-512)
    if sk:                                                                 # sakal gölgesi: çene, bıyık ve yanak altı; kıl dipleri
        al=np.clip((Yy-545)/60,0,1)*np.clip((800-Yy)/70,0,1)*np.clip((300-X_)/90,0,1)*(1-np.clip(1-((X_/95)**2+((Yy-602)/38)**2),0,1)**.4);al=al*(1-.6*np.exp(-((Yy-520)/30)**2));al=g(al,8);nk=np.clip(rg.normal(0,1,(1024,1024)).astype('f')-1.25,0,1.4);b=b*(1-(al*sk*.20)[...,None])+np.float32((.30,.29,.28))*b.mean(2,keepdims=True)*2*(al*sk*.10)[...,None];b=b*(1-(np.clip(g(nk,.55)*2.3,0,1)*al*sk*.62)[...,None])
    if ci:
        n=np.zeros((1024,1024),'f');[cv2.circle(n,(int(512+rg.normal(0,120)),int(470+rg.normal(0,45))),int(rg.integers(1,3)),float(rg.uniform(.3,1)),-1,cv2.LINE_AA) for _ in range(int(420*ci))];b=b*(1-g(n,.8)[...,None]*np.float32((.34,.25,.12)))
    if ya:                                                                 # alın ve göz kenarı çizgileri
        n=np.zeros((1024,1024),'f')
        for q in(196,226,254): 
            for _ in range(4): x0=rg.uniform(385,585);pt=np.array([(x,q+rg.uniform(-3,3)*0+5*np.sin((x-512)/48.+q)+((x-512)/150.)**2*6) for x in np.linspace(x0,x0+rg.uniform(40,95),20)]);cv2.polylines(n,[np.int32(pt*8)],False,float(rg.uniform(.35,.8)),1,cv2.LINE_AA,3)
        for ay in(-1,1): [cv2.polylines(n,[np.int32(np.array([(512+ay*(236+j*5),386+(k-1)*17*(.6+j*.12)) for j in range(9)])*8)],False,.8,1,cv2.LINE_AA,3) for k in range(3)]
        for ay in(-1,1): cv2.polylines(n,[np.int32(np.array([(512+ay*(88+44*np.sin(t*1.5)),505+t*120) for t in np.linspace(0,1,20)])*8)],False,1.,2,cv2.LINE_AA,3)
        b=b*(1-(g(n,2.2)*2.6*ya*.13).clip(0,.2)[...,None])
    cv2.imwrite(f,(np.clip(b,0,1)*255+.5).astype('uint8'));print(no,tb,'ten',np.round(np.median(b[430:560,300:380].reshape(-1,3),0),2),'kaş',np.round(sr,2))
