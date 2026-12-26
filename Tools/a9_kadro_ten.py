# Üs kadrosunun ten rengi: giysi dokusundaki kol ve boyun teni (resimden gelir, gölgeli ve turuncudur) ellerin rengine çekilir; kıvrım ve gölge ayrıntısı kalır.
# python3 Tools/a9_kadro_ten.py [31 32 ...]    ilk hâller Ekip/Beden/Dokular/ten_ilk/ içinde durur (depoya konmaz); her çalışma ilk hâlden başlar.
import os,sys,shutil,cv2,numpy as np
D='/home/claude/aether9/Kaynak_Varliklar/Ekip/Beden/Dokular/';os.makedirs(D+'ten_ilk',exist_ok=True);L=[]
EL={'43':'33','44':'33','45':'41','46':'42'}
YOK={"51","52","53"}                                                       # uzun kollu ve kıyafeti ten rengine yakın olanlar: dokunulmaz (54 şapkası da)
for n in(sys.argv[1:] or [str(i) for i in range(31,47)]):
    if n in YOK: continue
    el=cv2.imread(D+'T_A9_%s_El_BC.png'%EL.get(n,n))
    if el is None: print(n,'el dokusu yok');continue
    e=el[60:200,140:372].reshape(-1,3).astype('f');hedef=np.median(e,0)
    if n=='37': y_=cv2.imread(D+'T_A9_37_Yuz_BC.png').astype('f');hedef=np.median(y_[260:420,330:690].reshape(-1,3),0)      # elinde eldiven var: yüzünden
    es=.29 if n=='39' else .185                                             # korucunun pantolonu tene yakındır
    for p in('Tulum_BC','Yama'):
        f=D+'T_A9_%s_%s.png'%(n,p);i=D+'ten_ilk/T_A9_%s_%s.png'%(n,p)
        if not os.path.exists(f) or (n=='54' and p=='Yama'): continue
        if not os.path.exists(i): shutil.copy(f,i)
        I=cv2.imread(i,-1);X=I[...,:3].astype('f');B,G,R=X[...,0],X[...,1],X[...,2];o=(R-G)/np.maximum(R,1);s=lambda x:np.clip(x,0,1)
        w=s((o-es)/.045)*s((R-62)/26)*s((G-B-1)/8)*s((R/np.maximum(B,1)-1.22)/.12);w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((3,3)));w=cv2.GaussianBlur(w,(0,0),1.)
        S=30*X.shape[0]/1024;lo=cv2.GaussianBlur(X*w[...,None],(0,0),S)/np.maximum(cv2.GaussianBlur(w,(0,0),S),1e-3)[...,None];y=X.mean(2)/np.maximum(lo.mean(2),1);Z=hedef*(np.clip(y,.45,1.25)[...,None]**.75)
        X=X*(1-w[...,None])+Z*w[...,None];J=I.copy();J[...,:3]=np.clip(X+.5,0,255);cv2.imwrite(f,J);print(n,p,'ten %.3f'%w.mean(),hedef[::-1].round())
        if p=='Tulum_BC': L.append(np.hstack([cv2.resize(I[...,:3],(300,300),interpolation=cv2.INTER_AREA),cv2.resize(J[...,:3],(300,300),interpolation=cv2.INTER_AREA)]));cv2.putText(L[-1],n,(6,24),0,.8,(0,0,255),2)
while len(L)%3: L.append(np.zeros_like(L[0]))
cv2.imwrite('/tmp/ten.jpg',np.vstack([np.hstack(L[k:k+3]) for k in range(0,len(L),3)]))
