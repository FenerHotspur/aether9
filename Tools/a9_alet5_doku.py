# Ay üssünün dışı: küre tank, ikmal ünitesi, vanalı kapı, sigorta kutusu. python3 Tools/a9_alet5_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
i=oku('moonbase_spherical_tank');o=cv2.resize(i[40:740,170:854],(900,900),interpolation=cv2.INTER_CUBIC);p=ton(duz(i,[(148,425),(186,425),(186,770),(152,770)],80,700),(98,100,100));kaydet('Kure',[(o,0,0),(p,910,0)])
i=oku('fuel_dispenser_unit');F=[(360,190),(795,138),(772,898),(362,1050)];o=duz(i,F,640,900);y=ton(duz(i,[(76,130),(358,190),(360,1048),(96,870)],370,900))
M=cv2.getPerspectiveTransform(np.array(F,np.float32),np.array([[0,0],[640,0],[640,900],[0,900]],np.float32));q=lambda a:cv2.perspectiveTransform(np.array([[a]],np.float32),M)[0,0].astype(int)
x0,z0=q((615,858));x1,z1=q((725,828));sil(o,x0-8,min(z0,z1)-16,x1+8,max(z0,z1)+16,14,buyut=5);yaz(o,'LUNAR GROUND SUPPORT',(x0+x1)//2,(z0+z1)//2,20)
y[640:900]=y[380:640][::-1];kaydet('Ikmal',[(o,0,0),(y,650,0)])
i=oku('moonbase_valve_airlock_door');o=cv2.resize(i[40:986,140:886],(752,952),interpolation=cv2.INTER_CUBIC);g=o.astype(np.float32)
def kapat(cx,cy,rx,ry):                                  # 3B parçanın altındaki boyalı eşi boyayla örtülür
    global g
    m=np.zeros(g.shape[:2],np.float32);cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,1,-1);h=g.copy()
    for yy in np.flatnonzero(m.any(1)):
        k=np.flatnonzero(m[yy]);a,c=k[0],k[-1];t=np.linspace(0,1,c-a+1)[:,None];h[yy,a:c+1]=g[yy,a-14:a-2].mean(0)*(1-t)+g[yy,c+2:c+14].mean(0)*t
    h=cv2.blur(h,(1,21))+cv2.GaussianBlur(np.random.default_rng(4).normal(0,1,m.shape).astype(np.float32),(0,0),2.5)[...,None]*11;s=cv2.GaussianBlur(m,(0,0),3)[...,None];g=np.where(cv2.dilate(m,np.ones((9,9)))[...,None]>0,h*s+g*(1-s),g)
kapat(366,486,150,152);kaydet('UsKapi',[(np.clip(g,0,255).astype(np.uint8),0,0)])
i=oku('moonbase_indoor_power_breaker');o=duz(i,[(200,188),(764,226),(762,924),(203,980)],620,860);y=ton(duz(i,[(106,216),(200,190),(203,978),(108,936)],200,860));kaydet('Sigorta',[(o,0,0),(y,630,0)])
