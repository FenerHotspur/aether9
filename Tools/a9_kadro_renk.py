# Kadro kıyafetinde sırt kumaşı öndeki resmin rengine eşitlenir: yanda renk dikişi kalmaz. python3 Tools/a9_kadro_renk.py 41     (bir kez; sonuç yerine yazılır, asıl Beden/Once içinde kalır)
import sys,os,shutil,cv2,numpy as np
K='Kaynak_Varliklar/Ekip/Beden/Dokular/T_A9_%s_%s_BC.png'
AYAR={'41':((187,140,80),(172,147,102))}                          # sırtta ölçülen renk -> önde ölçülen renk (sRGB)
for no in sys.argv[1:]:
    a,b=(np.array(x,'f')/255. for x in AYAR[no])
    for p in('Tulum','Yama'):
        y=K%(no,p)
        if not os.path.exists(y): y=y.replace('_BC','')
        if not os.path.exists(y): print('yok',y);continue
        o=y.replace('/Dokular/','/Once/')
        os.makedirs(os.path.dirname(o),exist_ok=True)
        if not os.path.exists(o): shutil.copy(y,o)
        I=cv2.imread(o,cv2.IMREAD_UNCHANGED);X=I[...,:3][...,::-1].astype('f')/255.;t=X.sum(2,keepdims=True)+1e-4;c=X/t;ca=a/a.sum();cb=b/b.sum()
        e=(ca-cb);w=((c-cb)@e/(e@e))[...,None]                       # 0 önün rengi, 1 sırtın rengi (renk tonu çizgisi üstünde)
        uz=np.abs(c-cb-w*e).sum(2,keepdims=True);w=np.clip(w,0,1.25)*np.clip(1-(uz-.03)/.03,0,1)*(t>.35)      # ten ve ayakkabı bu çizgide değil
        w=cv2.GaussianBlur(w,(0,0),1.2)[...,None];Y=np.clip(X*(1+(b/a-1)*w),0,1)
        J=I.copy();J[...,:3]=(Y[...,::-1]*255+.5).astype('uint8');cv2.imwrite(y,J);print(y,J.shape,'değişen %.0f%%'%(100*(w>.3).mean()))
