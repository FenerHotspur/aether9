# GECE GÖĞÜ: 8 Kasım 1968, 19.55 (Doğu saati), Cape. Parlak yıldızlar gerçek yerindedir (ephem yıldız listesi); aradaki sönük yıldızlar dağılımı gerçekçi, yeri uydurma dolgudur.
# -> Paket/Gok/T_EV_GokYildiz.png  4096x1024: yatay pusula yönü 0-360 (kuzey solda), dikey ufuktan (alt) 60 dereceye (üst).   python3 Tools/a9_ev_yildiz.py
import ephem,ephem.stars,numpy as np,cv2,math
W,H=4096,1024;A=np.zeros((H,W,3),'f');r=np.random.default_rng(1968)
REN=dict(Aldebaran=(1.,.72,.48),Capella=(1.,.92,.72),Altair=(.88,.93,1.),Vega=(.80,.88,1.),Hamal=(1.,.80,.58),Menkar=(1.,.74,.52),Mirach=(1.,.76,.54),Diphda=(1.,.82,.62),Kochab=(1.,.78,.56),Deneb=(.84,.90,1.),Fomalhaut=(.86,.92,1.),Elnath=(.78,.87,1.))
def koy(az,al,mag,c=(.9,.94,1.)):
    if not 0<al<59.8: return
    al+=.0167*1/math.tan(math.radians(al+7.31/(al+4.4)));x=az/360*W;y=(1-al/60)*H;g=1/max(math.cos(math.radians(al)),.3);t=10**(-.4*(mag-1.2))*math.exp(-.21*(1/math.sin(math.radians(al+2.2))-1));s=.62 if mag>1.5 else .78
    for j in range(-4,5):
        for i in range(-7,8):
            X,Y=int(math.floor(x))+i,int(math.floor(y))+j
            if 0<=Y<H: A[Y,X%W]+=np.float32(c)*t*1.5*math.exp(-(((X+.5-x)/g)**2+(Y+.5-y)**2)/(2*s*s))
o=ephem.Observer();o.lat='28.45';o.lon='-80.60';o.date='1968/11/9 00:55:00';o.pressure=0;n=0;var=set()
for ad in ephem.stars.stars:
    s=ephem.star(ad);s.compute(o);k=(round(float(s.az),3),round(float(s.alt),3))
    if s.alt>0 and k not in var: var.add(k);koy(math.degrees(s.az),math.degrees(s.alt),float(s.mag),REN.get(ad,(.9,.94,1.)));n+=1
for _ in range(1500):      # 3. ile 5,2. kadir: her kadirde yaklaşık üç kat çok
    m=5.2+math.log10(max(r.random(),1e-3))/.51
    if m>3.1: koy(r.random()*360,math.degrees(math.asin(r.random()*.866)),m,(1.,.9-.1*r.random(),.8) if r.random()<.35 else (.88,.93,1.))
print('gercek yildiz',n,'en parlak',A.max());A=np.clip(A,0,1)**(1/2.2);cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/Gok/T_EV_GokYildiz.png',(A[...,::-1]*255).astype(np.uint8));cv2.imwrite('/tmp/x/yz.png',(np.clip(A[400:,400:1300,::-1]*255,0,255)).astype(np.uint8))
