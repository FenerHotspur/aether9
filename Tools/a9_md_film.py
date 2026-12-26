# Televizyonun film şeritleri: kendi filmlerimizden siyah-beyaz, 160x120, saniyede 8 kare -> Paket/Medya/T_MD_Film.png (4096x2048, 25x17 kare).   python3 Tools/a9_md_film.py
# Video çözülmez: ekran malzemesi şeritten kare seçer (Tools/a9_tn_kur.py, M_MD_Ekran, Resim >= 10). Hepsi canlandırmadır ve üstünde yazar.
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.abspath(__file__))+'/../';W,H,C,N=160,120,25,80;r=np.random.default_rng(69)
F=[('02',0,.0,'THE PAD, BEFORE DAWN'),('03',160,.0,'LAUNCH CONTROL'),('04',160,.0,'THE CREW'),('18',160,.0,'HOW IT BEGAN: 1957'),('16',0,.0,'20 JULY 1969')]
fo=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',9);S=np.zeros((2048,4096),'uint8')
for k,(ad,x0,_,yazi) in enumerate(F):
    c=cv2.VideoCapture(R+'Content/Movies/A9_Klip_%s.mp4'%ad);n=int(c.get(7));E=Image.new('L',(W*4,H*4),0);d=ImageDraw.Draw(E);f4=fo.font_variant(size=32);d.text((W*2,H*4-52),yazi,font=f4,fill=255,anchor='mm');d.text((W*2,H*4-22),'FILM  -  RECONSTRUCTION',font=fo.font_variant(size=24),fill=255,anchor='mm');E=np.asarray(E.resize((W,H),Image.LANCZOS)).astype('f')/255;gol=cv2.dilate(E,np.ones((3,3)))
    for i in range(N):
        c.set(1,min(int(i*n/N),n-1));ok,a=c.read();g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)[:,x0:x0+960];g=cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA).astype('f')/255
        if i==0: lo,hi=0,0
        if i%40==0: lo2,hi2=np.percentile(g,[2,98]);lo,hi=(lo2,max(hi2,.35))
        g=np.clip((g-lo)/(hi-lo),0,1)**.82;g=cv2.addWeighted(g,1.5,cv2.GaussianBlur(g,(0,0),1.1),-.5,0);g=np.clip(g*(1+.05*r.normal())+r.normal(0,.03,(H,W)),0,1)       # poz oynar, gren
        if r.random()<.25: x=int(r.integers(4,W-4));g[:,x]=np.clip(g[:,x]+.22,0,1)
        if r.random()<.3: cv2.circle(g,(int(r.integers(W)),int(r.integers(H))),1,float(r.random()),-1)
        g=g*(1-.65*gol)+E*(1-.0)*.95*(E>0);j=k*N+i;S[(j//C)*H:(j//C+1)*H,(j%C)*W:(j%C+1)*W]=(np.clip(g,0,1)*235+10).astype('uint8')
cv2.imwrite(R+'Kaynak_Varliklar/Paket/Medya/T_MD_Film.png',S)
j=[0,40,85,130,165,225,250,290,318,330,370,395];cv2.imwrite('/tmp/film2.jpg',cv2.resize(np.vstack([np.hstack([S[(q//C)*H:(q//C+1)*H,(q%C)*W:(q%C+1)*W] for q in j[a:a+4]]) for a in(0,4,8)]),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
