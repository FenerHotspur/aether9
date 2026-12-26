# Ateşleme odasının görevlileri 43 (yönetmen), 44 (güdüm), 45 (yaşam desteği): kadronun bedenlerinden (33, 33, 41) türetilir; yüzü, saçı ve kıyafetinin rengi kendinindir.
# python3 Tools/a9_ao_kadro.py   -> Ekip/Beden/Dokular/T_A9_4{3,4,5}_{Yuz_BC,Tulum_BC[,Yama]}.png (depoya konmaz). Oyuna: Tools/a9_ao_kadro_kur.py
import re,os,sys,shutil,cv2,numpy as np
D='/home/claude/aether9/Kaynak_Varliklar/Ekip/Beden/Dokular/'
#        kaynak, saç (doğrusal), kaş saç rengi, yüz (kaş, sakal, çil, yaş, kızarıklık)
YENI={'43':('33',[.24,.23,.215],(1.05,.15,0,1.,.55)),'44':('33',[.016,.011,.009],(1.2,.45,0,.25,.35)),'45':('41',[.035,.018,.010],(.8,0,.15,.25,.35)),'46':('42',[.10,.085,.07],(.8,0,.1,.7,.6))}
k=open('/home/claude/aether9/Tools/a9_kadro_yuz.py',encoding='utf-8').read();kad=open('/home/claude/aether9/Tools/a9_kadro.py',encoding='utf-8').read();ek='';KI2={}
for n,(o,sac,y) in YENI.items():
    m=re.search(r"'%s':dict\(ad='(\w+)',taban='(\d+)'"%o,kad);ek+="\n'%s':dict(ad='ao%s',taban='%s',sac=[%s],"%(n,n,m[2],','.join('%.3f'%(v*(1.6 if n=='43' else 1.)) for v in sac));KI2[n]=y
    s0=D+'yuz_ilk/T_A9_%s_Yuz_BC.png'%o;shutil.copy(s0,D+'yuz_ilk/T_A9_%s_Yuz_BC.png'%n);shutil.copy(s0,D+'T_A9_%s_Yuz_BC.png'%n)
sys.argv=['x']+list(YENI);exec(k.replace("encoding='utf-8').read()\n","encoding='utf-8').read()+EK\n",1).replace("for no in(sys.argv[1:] or KI):","KI.update(KI2)\nfor no in sys.argv[1:]:",1),dict(EK=ek,KI2=KI2,__name__='x'))
def oku(n): I=cv2.imread(D+n,cv2.IMREAD_UNCHANGED);return I,I[...,:3][...,::-1].astype('f')/255
def yazd(n,I,X): J=I.copy();J[...,:3]=(np.clip(X,0,1)[...,::-1]*255+.5).astype('uint8');cv2.imwrite(D+n,J)
yum=lambda w:cv2.GaussianBlur(np.clip(w,0,1).astype('f'),(0,0),1.1)[...,None]
I,X=oku('T_A9_33_Tulum_BC.png');yazd('T_A9_43_Tulum_BC.png',I,X*np.float32((1.,.975,.93)))
l=X.mean(2);kr=X.max(2)-X.min(2);w=yum((l-.42)/.12)*yum((.11-kr)/.04);yazd('T_A9_44_Tulum_BC.png',I,X*(1-w)+X*np.float32((.66,.80,.98))*w)   # gömlek açık mavi
for p in('Tulum_BC','Yama'):                                                 # elbise: haki yerine gece mavisi; ten ve ayakkabı aynı kalır
    I,X=oku('T_A9_41_%s.png'%p);c=X/(X.sum(2,keepdims=True)+1e-4);w=yum((.098-(c[...,0]-c[...,1]))/.022)*yum((c[...,0]-c[...,2]-.05)/.03);L=X@np.float32((.3,.59,.11));yazd('T_A9_45_%s.png'%p,I,X*(1-w)+L[...,None]*np.float32((.36,.49,.74))*w);print(p,'boyanan %.2f'%w.mean())
for p in('Tulum_BC','Yama'):                                                 # aşçı: petrol yeşili elbise beyaz iş önlüğüne döner
    if not os.path.exists(D+'T_A9_42_%s.png'%p): continue
    I,X=oku('T_A9_42_%s.png'%p);c=X/(X.sum(2,keepdims=True)+1e-4);w=yum((c[...,2]-c[...,0]-.02)/.04);L=X@np.float32((.3,.59,.11));yazd('T_A9_46_%s.png'%p,I,X*(1-w)+np.clip(.42+L[...,None]*1.35,0,.93)*np.float32((1.,.985,.94))*w);print('asci',p,'boyanan %.2f'%w.mean())
