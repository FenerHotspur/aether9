# Dokunulan eşyaların sesleri: sac kasa, plastik kasa vuruşu; sallanınca içindeki (kahve, gevşek pil, bant makarası, cam tüp). Tamamı burada hesaplanır.
import numpy as np
exec(open(__file__.replace('a9_dk_ses','a9_ln_ses')).read().split('for i in range(3):')[0]);P=P.replace('/Oda/','/Dokunma/');os.makedirs(P,exist_ok=True);r=np.random.default_rng(21)
def bant(x,a,b): f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(f*np.exp(-(a/np.maximum(q,1))**4)*np.exp(-(q/b)**4),len(x))
def topla(sure,L):
    x=np.zeros(int(sure*SR))
    for t0,g,y in L: i=int(t0*SR);n=min(len(y),len(x)-i);x[i:i+n]+=g*y[:n]
    return x
for i in range(3):
    c=1+.06*(i-1)
    yaz('SW_DK_Sac_%d'%(i+1),vur([(172*c,1.,.075),(318*c,.8,.060),(545*c,.6,.045),(1130*c,.32,.032),(2210*c,.16,.020)],.45,.0012,.35,.006),.75)
    yaz('SW_DK_Celik_%d'%(i+1),vur([(2140*c,1.,.17),(5630*c,.55,.10),(3480*c,.30,.13),(9100*c,.22,.05),(760*c,.25,.02)],.7,.0006,.35,.003),.62)                    # dövme çelik alet: serbest çubuk titreşimi (1 : 2,76 : 5,4 oranına yakın)
    yaz('SW_DK_Plastik_%d'%(i+1),vur([(410*c,1.,.016),(820*c,.7,.012),(1510*c,.45,.008),(2900*c,.2,.005)],.25,.0006,.5,.003),.6)
    t=np.arange(int(.5*SR))/SR;su=bant(r.normal(0,1,len(t)),240,1500)*np.exp(-((t-.12)/.07)**2)                                                      # kahve: yumuşak dalga + iki küçük kabarcık
    for k in range(3): t0=.08+.07*k+r.uniform(0,.03);f=r.uniform(520,900);q=np.maximum(t-t0,0);su+=.5*np.sin(2*np.pi*(f*q+f*1.6*q*q))*np.exp(-q/.018)*(t>t0)
    yaz('SW_DK_Su_%d'%(i+1),su,.35)
    yaz('SW_DK_Pil_%d'%(i+1),topla(.4,[(.02+r.uniform(0,.01),1,vur([(690*c,1.,.010),(1720*c,.6,.007)],.1,.0004,.4,.002)),(.11+r.uniform(0,.03),.6,vur([(740*c,1.,.009),(1840*c,.6,.006)],.1,.0004,.4,.002))]),.5)
    yaz('SW_DK_Makara_%d'%(i+1),topla(.5,[(.02+k*.045+r.uniform(0,.012),.9*np.exp(-k/3),vur([(1180*c,1.,.007),(2450*c,.7,.005),(520*c,.5,.010)],.08,.0004,.5,.002)) for k in range(6)]),.45)
    yaz('SW_DK_Cam_%d'%(i+1),topla(.5,[(.02+k*.08+r.uniform(0,.03),.8**k,vur([(3150*c,1.,.05),(4820*c,.6,.035),(7100*c,.3,.02)],.3,.0004,.15,.002)) for k in range(3)]),.28)
    n=int(.32*SR);t=np.arange(n)/SR;g=r.normal(0,1,n)
    yaz('SW_DK_Kagit_%d'%(i+1),bant(g,700,5200)*np.exp(-t/.022)+.5*bant(np.roll(g,99),1400,7800)*np.exp(-((t-.055-.01*i)/.02)**2),.3)                      # defter, fotoğraf: kısa hışırtı
    h=np.zeros(n)
    for k in range(26): j=int(abs(r.normal(0,.055))*SR);q=int(.004*SR);h[j:j+q]+=r.uniform(.3,1)*r.normal(0,1,min(q,n-j))*np.exp(-np.arange(min(q,n-j))/(.0009*SR))
    yaz('SW_DK_Folyo_%d'%(i+1),bant(h,1100,9000)+.35*bant(g,180,520)*np.exp(-t/.03),.34)                                                                   # folyo poşet: çıtırtı ve yumuşak gövde
    if i==0:
        n=int(.42*SR);h=np.zeros(n)
        for k in range(150): j=int((k/150)**1.15*.30*SR);q=int(.003*SR);h[j:j+q]+=r.uniform(.3,1)*r.normal(0,1,q)*np.exp(-np.arange(q)/(.0007*SR))
        yaz('SW_DK_Cirt_1',bant(h,900,7500),.4)                                                                                                             # cırt cırt açılması
# uzak yazıcı: satır başına ~46 vuruş/s yerine daha seyrek duyulan mekanik tıkırtı, satır sonunda silindir
if 1:
    P2=P.replace('/Dokunma/','/Imza/');L=[];t0=.35;q=np.random.default_rng(3)
    for sat in range(5):
        for k in range(int(q.integers(13,22))): L.append((t0,q.uniform(.5,.9),vur([(q.uniform(1500,1900),1.,.006),(q.uniform(3300,3900),.6,.004),(310,.7,.012)],.05,.0003,.6,.002)));t0+=.043*q.uniform(.8,1.2)
        L.append((t0+.03,1.,vur([(240,1.,.03),(690,.6,.02),(1300,.3,.01)],.14,.0008,.5,.008)));t0+=.22
    P=P2;yaz('SUN_Teleks',topla(t0+.4,L),.5)
