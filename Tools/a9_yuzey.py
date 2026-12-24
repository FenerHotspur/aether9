# Sahibin yüzey resimleri (24.12.2026) -> oyun dokusu: _C renk (A: pürüz), _N kabartma (R,G normal, B oyuk). 2048, dikişsiz.
import cv2,numpy as np,os
K='Kaynak_Varliklar/Yuzey/'
def sar(a,s):
    if s>20: n=a.shape[0];q=int(s//6);return cv2.resize(sar(np.tile(cv2.resize(a,(n//q,n//q),interpolation=3),(1,1)),s/q),(n,n),interpolation=1)
    p=int(s*4)+1
    b=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_WRAP);return cv2.GaussianBlur(b,(0,0),s)[p:-p,p:-p]
def dikis(a,w=40):                                        # kenar farkı küçükse yumuşat
    a=a.copy()
    for ax in(0,1):
        a=np.swapaxes(a,0,ax);d=(a[0]-a[-1])/2;t=np.linspace(1,0,w)[:,None,None]**2;a[:w]-=d[None]*t;a[-w:]+=d[None]*t[::-1];a=np.swapaxes(a,0,ax)
    return a
for ad,guc,pr,pk,dz in(('percinli_aluminyum',1.5,.42,.5,.55),('altin_folyo',2.6,.28,.25,.35),('boyali_panel',1.5,.50,.4,.75),('isi_kalkani',1.6,.88,.15,.6),('zemin_sac',2.2,.46,.35,.5),('fircali_aluminyum',.7,.34,.45,.8),('eski_boya',1.6,.52,.35,.8),('kumas',2.4,.95,.1,.7),('lastik',2.0,.80,.2,.5),('altin_folyo2',2.6,.28,.25,.35),('kokpit_boya',1.5,.58,.25,.8),('kule_celigi',2.0,.70,.2,.55),('yanik_beton',2.6,.90,.1,.55),('burusuk_boya',2.4,.62,.3,.7),('kapitone',2.0,.92,.1,.5),('buzlu_metal',1.8,.55,.2,.6),('galvaniz',1.0,.42,.35,.6),('eski_beton',2.0,.88,.1,.7),('ates_tuglasi',2.4,.78,.3,.5)):
    a=cv2.resize(cv2.imread(K+'Asil/%s.jpg'%ad),(2048,2048),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);e=[np.abs(a[0]-a[-1]).mean(),np.abs(a[:,0]-a[:,-1]).mean(),np.abs(a[0]-a[1]).mean()];a=dikis(a)
    g=a.mean(2)/255;ge=sar(g,220);a=a*(1+(ge.mean()/np.maximum(ge,.02)-1)[:,:,None]*dz)                         # büyük ölçekli ton farkı azalır, tekrar göze batmaz
    h=(g-sar(g,24))*.7+(g-sar(g,4))*.9;h=sar(h,.8)
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*guc*6;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*guc*6;n=np.sqrt(dx*dx+dy*dy+1);oy=np.clip(1-np.maximum(sar(g,9)-g,0)*5,0,1)
    R=np.clip(pr-(g-sar(g,30))*pk*2+(1-oy)*.25,.08,1)
    cv2.imwrite(K+'Doku/T_YZ_%s_C.png'%ad,np.dstack([np.clip(a,0,255),R*255]).astype(np.uint8));cv2.imwrite(K+'Doku/T_YZ_%s_N.png'%ad,np.dstack([oy*255,(dy/n*.5+.5)*255,(dx/n*.5+.5)*255]).astype(np.uint8));print(ad,[round(float(x),1) for x in e])
