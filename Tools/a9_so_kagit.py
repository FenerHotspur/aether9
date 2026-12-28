"""Siren odasının okunan kâğıtları: camlı kutudaki mektup, nöbet defteri, menzil notu. El yazısı ve baskı bizimdir, kişiler kurgudur.  python3 Tools/a9_so_kagit.py -> SirenOda/T_SO_K_*.png"""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2
K='/home/claude/aether9/Kaynak_Varliklar/Florida/SirenOda/';FB='/root/.fonts/barlow-condensed-latin-600-normal.ttf';FC='/root/.fonts/Caveat.ttf';r=np.random.default_rng(4)
def kagit(ad,W,H,renk,fn):
    im=Image.new('RGB',(W,H),renk);fn(ImageDraw.Draw(im));a=np.asarray(im).astype('f');n=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f'),(0,0),40);n/=n.std();f=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f'),(0,0),1.2);f/=f.std();yy,xx=np.mgrid[0:H,0:W];k=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy)).astype('f');a*=(1+.016*n+.010*f-.10*np.exp(-k/28.))[...,None]
    for c in(W//2,): a[:,c-1:c+2]*=.965
    for c in(H//3,2*H//3): a[c-1:c+2]*=.955
    cv2.imwrite(K+'T_SO_K_%s.png'%ad,np.clip(a[:,:,::-1],0,255).astype('uint8'));print(ad)
def satir(d,L,x,y,b,h,c,f=FC):
    fo=ImageFont.truetype(f,b)
    for s in L: d.text((x+int(r.integers(-3,4)),y+int(r.integers(-2,3))),s,font=fo,fill=c);y+=h
    return y
MV=(34,50,112)
kagit('Mektup',1024,1408,(238,230,208),lambda d:(satir(d,('If you are reading this','you broke the glass.','Please sweep it up.',''),110,110,74,86,MV),satir(d,('Everything important is already','on the wall. Cover. Selector. Button.','','What the wall does not say:','people do not look up at the siren.','They look at each other.','So be loud, and be on time,','and then go home to yours.','','The plant drinks on Fridays.','','Ruth Hale','','P.S. Leave the light on.'),110,440,56,66,MV)))
def defter(d):
    d.text((512,90),'SIREN No. 1   DUTY LOG',font=ImageFont.truetype(FB,60),fill=(50,50,54),anchor='mm');d.line([80,135,944,135],fill=(150,44,34),width=4);[d.line([80,205+62*i,944,205+62*i],fill=(176,188,198),width=2) for i in range(19)]
    satir(d,('Mon 12:00  38 s. Good. Wind NE.','Gulls annoyed. No complaints.','Mon 12:00  38 s. Good.','Boy on the dock covered his ears.','Mon 12:00  38 s. Good.','Same boy. Waved.','Mon 12:00  37 s. I sneezed.','Mon 12:00  38 s. Good.','Mrs. Ortega says it is her favorite song.','Mon 12:00  38 s. Nobody looked up.','That is the job. If it ever works,','nobody will have been hurt, and nobody','will remember why.','Tue  Launch tomorrow. Not on my list','but I went out and watched the lights.','','Leave the light on.   R.H.'),96,150,46,62,MV)
kagit('Defter',1024,1408,(236,232,218),defter)
# bakkalın veresiye defteri ve kapının yanındaki ilan (python3 Tools/a9_so_kagit.py ikisini de yazar)
KB_='/home/claude/aether9/Kaynak_Varliklar/Florida/Bakkal/'
def veresiye(d):
    d.text((512,86),'ON THE BOOK',font=ImageFont.truetype(FB,70),fill=(150,44,34),anchor='mm');d.text((512,140),'pay when you can. you know who you are.',font=ImageFont.truetype(FC,46),fill=MV,anchor='mm');fo=ImageFont.truetype(FC,48)
    for i,(a,b) in enumerate((('Hale, R.   coffee, plant food','1.12'),('Pad 9, night shift   everything','14.60'),('J. (no last name)   one orange','.12'),('Fisherman, one glove   the other glove','.80'),('Mrs. Dole   bread, talk','.23'),("Somebody's boy   candy",'a shell'),('The boy again   candy','better shell'),('Crew.   When they are back.','---'),('Crew.   When they are back.','---'),('Crew.','paid'),('Their wives   flowers','no charge'),('Man who fixed the fan','coffee, always'),('Me   for the broken jar','.40'))):
        y=212+78*i;d.line([70,y+34,954,y+34],fill=(178,190,200),width=2);d.text((80,y),a,font=fo,fill=MV,anchor='lm');d.text((948,y),b,font=fo,fill=MV,anchor='rm')
    d.text((512,1290),'Nobody on this page is late.',font=ImageFont.truetype(FC,56),fill=(150,44,34),anchor='mm')
K=KB_;kagit('Veresiye',1024,1408,(238,232,214),veresiye)
