# Mars gemisinin iç eşyaları (sahibin ikinci paketi): bilgisayar dolabı, yaşam destek rafı, hava kilidi kapısı. python3 Tools/a9_alet2_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
_o=oku;oku=lambda n:_o('indoor_'+n)
# --- bilgisayar 62 x 190 x 50
i=oku('mainframe_rack');o=duz(i,[(161,106),(603,60),(601,1078),(163,1032)],460,950);y=ton(duz(i,[(604,62),(714,128),(711,1000),(602,1076)],300,950));kaydet('Bilgisayar',[(o,0,0),(y,470,0)])
# --- yaşam destek 62 x 200 x 45
i=oku('life_support_rack');b=duz(i,[(322,88),(641,128),(640,230),(322,206)],600,190);p=duz(i,[(470,216),(640,231),(640,446),(470,441)],360,440)
d=duz(i,[(644,150),(668,152),(668,985),(644,985)],50,950);q=duz(i,[(326,705),(434,705),(434,905),(326,905)],200,430)
X=np.arcsin(np.linspace(-.97,.97,200));u=np.linspace(-np.pi/2,np.pi/2,200);mx=np.interp(np.sin(u),np.linspace(-1,1,200),np.arange(200)).astype(np.float32);q=cv2.remap(q,np.tile(mx,(430,1)),np.tile(np.arange(430,dtype=np.float32)[:,None],(1,200)),cv2.INTER_LINEAR);q=ton(q,(150,152,152));q=np.hstack([q,q[:,::-1]])
w=ton(duz(i,[(236,560),(283,560),(283,640),(236,640)],200,300));kaydet('Yasam',[(b,0,0),(p,610,0),(d,972,0),(q,0,200),(w,410,460)])
# --- kapı 165 x 200
i=oku('airlock_hatch');F=[(148,38),(883,92),(883,938),(148,1000)];o=duz(i,F,780,950);M=cv2.getPerspectiveTransform(np.array(F,np.float32),np.array([[0,0],[780,0],[780,950],[0,950]],np.float32));x,z=cv2.perspectiveTransform(np.array([[(525.,549.)]],np.float32),M)[0,0].astype(int);print('cark',x,z)
m=np.zeros(o.shape[:2],np.float32);cv2.ellipse(m,(x-8,z+22),(118,128),0,0,360,1,-1);r=np.random.default_rng(4);H,W=m.shape
# çarkın ve gölgesinin yeri: soldan ve sağdan boyayla dolar
g=o.astype(np.float32)
for yy in range(z-104,z+148):
    k=np.flatnonzero(m[yy]);a,c=k[0],k[-1];t=np.linspace(0,1,c-a+1)[:,None];g[yy,a:c+1]=o[yy,a-14:a-2].mean(0)*(1-t)+o[yy,c+2:c+14].mean(0)*t
g=np.where(m[...,None]>0,cv2.blur(g,(1,25))+cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),2.5)[...,None]*9,g);ms=cv2.GaussianBlur(m,(0,0),4)[...,None];o=np.clip(g*ms+o*(1-ms),0,255).astype(np.uint8)
o[:92,:86]=o[:92,692:778][:,::-1];kaydet('Kapi',[(o,0,0)])
# Kapının sol üst köşesindeki yama: sağ üst köşenin aynası
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Kaynak_Varliklar/Alet/Doku/T_AL_Kapi.png');_i=cv2.imread(_p,-1);_a=_i[:100,630:726][:,::-1].copy();_w=np.ones((100,96),np.float32);_w[-10:]*=np.linspace(1,0,10)[:,None];_w[:,-10:]*=np.linspace(1,0,10)[None];_w=_w[...,None];_i[:100,:96]=(_a*_w+_i[:100,:96]*(1-_w)).astype(np.uint8);cv2.imwrite(_p,_i)
