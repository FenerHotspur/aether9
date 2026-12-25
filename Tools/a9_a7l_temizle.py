# Sahibin A7L paketi: gerçek kurum işaretleri ve bayrak çıkar, kumaş dokusu kalır; yerine Aether9 yaması ve yazısı gelir.
# python3 Tools/a9_a7l_temizle.py <asıl klasör>  ->  Kaynak_Varliklar/Paketler_2412/apollo_a7l/temiz
import cv2,numpy as np,sys,os
A=sys.argv[1]+'/';C='Kaynak_Varliklar/Paketler_2412/apollo_a7l/temiz/';S=1728/1659
YAMA=cv2.imread('Kaynak_Varliklar/Alet/Doku/T_AL_Isaret.png')[8:416,8:416]      # sahibin görev yaması
def kutu(x0,y0,x1,y1): return [int(v*S) for v in(x0,y0,x1,y1)]
def sil(a,m,ornek):
    """m: silinecek yer (0/255). ornek: aynı kumaştan temiz kare (x,y,boy)."""
    m=cv2.dilate(m,np.ones((15,15)));k=cv2.resize(a,None,fx=.25,fy=.25,interpolation=3);d=cv2.inpaint(k,cv2.resize(m,(k.shape[1],k.shape[0]),interpolation=0),9,cv2.INPAINT_TELEA)
    d=cv2.resize(cv2.GaussianBlur(d,(0,0),3),(a.shape[1],a.shape[0]),interpolation=2).astype('f')
    x,y,b=ornek;p=a[y:y+b,x:x+b].astype('f');p-=cv2.GaussianBlur(p,(0,0),1.6);q=np.vstack([np.hstack([p,p[:,::-1]]),np.hstack([p[::-1],p[::-1,::-1]])])
    q=np.tile(q,(a.shape[0]//(2*b)+1,a.shape[1]//(2*b)+1,1))[:a.shape[0],:a.shape[1]]
    w=cv2.GaussianBlur(m,(0,0),3).astype('f')[...,None]/255.;return np.clip(a*(1-w)+(d+q)*w,0,255).astype('uint8')
def renk(a,k,sat=70):
    x0,y0,x1,y1=k;h=cv2.cvtColor(a[y0:y1,x0:x1],cv2.COLOR_BGR2HSV);m=np.zeros(a.shape[:2],'uint8')
    z=(h[...,1]>sat).astype('uint8')*255;z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((25,25)));m[y0:y1,x0:x1]=z;return m
def cok(a,P):
    m=np.zeros(a.shape[:2],'uint8');cv2.fillPoly(m,[np.int32(np.float32(P)*S)],255);return m
def yama(a,mx,my,rx,ry,aci=0.):
    n=YAMA.shape[0];s=np.float32([[0,0],[n,0],[n,n]]);c,z=np.cos(aci),np.sin(aci)
    u=lambda x,y:[(mx+x*rx*c-y*ry*z)*S,(my+x*rx*z+y*ry*c)*S]
    M=cv2.getAffineTransform(s,np.float32([u(-1,-1),u(1,-1),u(1,1)]));w=cv2.warpAffine(YAMA,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_AREA)
    if YAMA.shape[2]==4: al=w[...,3:].astype('f')/255
    else:
        d=np.zeros((n,n),'uint8');cv2.circle(d,(n//2,n//2),n//2-7,255,-1);al=cv2.warpAffine(d,M,(a.shape[1],a.shape[0]))[...,None].astype('f')/255
    g=cv2.GaussianBlur(cv2.cvtColor(a,6),(0,0),5).astype('f')[...,None]/225.
    return np.clip(a*(1-al)+w[...,:3]*np.clip(g,.4,1.05)*al,0,255).astype('uint8')
def yazi(a,metin,x,y,boy,kay,renk_=(92,90,88)):
    t=np.zeros(a.shape[:2],'uint8');cv2.putText(t,metin,(0,60),cv2.FONT_HERSHEY_DUPLEX,boy,255,2,cv2.LINE_AA)
    M=np.float32([[.8,0,x*S],[kay,1,y*S-60]]);t=cv2.warpAffine(t,M,(a.shape[1],a.shape[0]))[...,None].astype('f')/255*.8
    return np.clip(a*(1-t)+np.float32(renk_)*t,0,255).astype('uint8')
if __name__=='__main__':
    os.makedirs(C,exist_ok=True);R=lambda n:cv2.imread(A+n+'.jpg');W=lambda n,a:cv2.imwrite(C+n+'.jpg',a,[1,92])
    a=R('01_dolap');o=kutu(700,1330,0,0)[:2]+[60]
    m=renk(a,kutu(765,780,845,860))|renk(a,kutu(908,780,972,858),45)|cok(a,[(983,757),(998,762),(1040,824),(1016,832),(984,790)]);a=sil(a,m,(int(850*S),int(1010*S)-0,44));a=yama(a,939,819,29,34)
    k=cok(a,[(945,722),(985,750),(1012,775),(1034,812),(1052,850),(1120,850),(1120,700),(945,700)]);w=cv2.GaussianBlur(k,(0,0),1.2).astype('f')[...,None]/255;a=(a*(1-w)+R('01_dolap')*w).astype('uint8')      # omuzun dışı asıl resimdir
    b=cok(a,[(990,750),(1016,775),(1040,812),(1048,835),(1030,835),(985,765)])[...,None]/255.;g=cv2.cvtColor(a,6)[...,None]*np.float32([.93,.98,1.]);d=np.clip((a.max(2)-a.min(2)-26)/20.,0,1)[...,None];g=np.maximum(g,140);a=np.clip(a*(1-b*d)+g*b*d,0,255).astype('uint8')
    m=cok(a,[(180,556),(291,556),(291,735),(180,735)])|cok(a,[(180,362),(208,352),(208,434),(180,434)])|cok(a,[(1330,718),(1400,718),(1400,732),(1330,732)]);a=sil(a,m,(int(215*S),int(850*S),60))
    for i,(t,b) in enumerate((('AETHER-9',.95),('PERSONAL',.8),('EQUIPMENT',.8),('PEL-A9-03',.95))): a=yazi(a,t,190,602+i*36,b*.8,-.10)
    W('01_dolap',a)
    a=R('02_giysi');m=cok(a,[(990,572),(1080,538),(1112,560),(1140,592),(1152,622),(1041,650)])|renk(a,kutu(828,612,928,702))|renk(a,kutu(640,612,667,702))|cok(a,[(566,612),(584,588),(602,572),(600,592),(580,622),(566,628)])
    a=sil(a,m,(int(890*S),int(1330*S),60));a=yama(a,874,656,36,38);W('02_giysi',a)
    a=R('03_sogutma');a=sil(a,cok(a,[(784,286),(876,286),(876,316),(820,318),(788,312)]),(int(800*S),int(195*S),22));W('03_sogutma',a)
    a=R('04_tulum');a=sil(a,renk(a,kutu(636,340,768,450),105),(int(900*S),int(700*S),70));a=yama(a,700,395,50,50);W('04_tulum',a)
    W('05_kask',R('05_kask'))
