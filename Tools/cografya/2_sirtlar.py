import cv2,numpy as np
G=np.nan_to_num(np.load('/tmp/dem.npy'));N=2017;H=G[200:200+N,450:450+N].astype('f4');orm=np.load('/tmp/gt/orman.npy').astype('f4')
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
Y,X=np.mgrid[0:N,0:N].astype('f4');su=H<-.6
def pol(*p,k=6): m=np.zeros((N,N),'u1');[cv2.fillPoly(m,[np.int32(q)],1) for q in p];return cv2.dilate(m,np.ones((2*k+1,2*k+1),'u1'))>0
# 1960'larda olmayanlar (1976 paftasında yok): yığınlar, göletler, hendek dizisi, liman girintisi, kumsaldaki ölçüm izi
yok=pol([(195,640),(420,640),(420,1050),(200,1050)],[(80,910),(205,910),(205,1050),(130,1050)],[(1365,700),(1600,690),(1600,790),(1480,870),(1430,895),(1370,870)],[(1615,610),(1770,620),(1765,745),(1690,750),(1620,720)],[(1615,455),(1750,515),(1740,535),(1615,535)],[(1030,1015),(1610,1005),(1610,1050),(1030,1055)],[(1600,925),(1665,925),(1735,1000),(1735,1090),(1640,1080),(1600,1010)],[(60,1080),(165,1080),(165,1190),(60,1190)],[(1345,550),(1420,550),(1420,615),(1345,615)],[(235,575),(500,575),(500,630),(235,630)],[(1370,235),(1415,235),(1415,290),(1370,290)])
kum=pol([(1820,1215),(1935,1200),(1935,1290),(1880,1440),(1820,1440)],k=3)
# --- sırtların yönü 1951 eşyükselti eğrilerinden: batıda 7,6, doğuda 19 derece
def egik(A,ters=False):
    a=np.tan(np.radians(7.6));b=(np.tan(np.radians(19.))-a)/730.;c=(1000.-Y)      # x = x0 + egim(x0)*(1000-y)
    if ters: x0=(X-(a-b*830.)*c)/(1.+b*c);return cv2.remap(A,x0.astype("f4"),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(A,(X+(a+b*(X-830.))*c).astype("f4"),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
gen=cv2.GaussianBlur(H,(0,0),30);iyi=(~yok)&(~su)&(~kum)&(np.abs(H-gen)<1.3)
w=egik(iyi.astype('f4'));h=egik(np.where(iyi,H,0).astype('f4'))
sy=55.;hb=cv2.GaussianBlur(h,(0,0),sigmaX=2.2,sigmaY=sy);wb=cv2.GaussianBlur(w,(0,0),sigmaX=2.2,sigmaY=sy);h2=cv2.GaussianBlur(h,(0,0),sigmaX=9,sigmaY=160);w2=cv2.GaussianBlur(w,(0,0),sigmaX=9,sigmaY=160)
k=ss(.03,.18,wb);S=k*hb/np.maximum(wb,1e-4)+(1-k)*h2/np.maximum(w2,1e-4);sirt=egik(S.astype('f4'),True)
dog=pol([(1085,460),(1290,460),(1290,600),(1240,900),(1085,900)],[(500,600),(830,620),(810,900),(430,900),(430,800),(500,780)],[(440,1560),(740,1560),(720,1830),(440,1830)],k=0)      # bugün de doğal: ölçüm aynen kalır
orman=cv2.GaussianBlur(cv2.morphologyEx((orm>.5).astype('u1'),cv2.MORPH_CLOSE,np.ones((25,25),'u1')).astype('f4'),(0,0),8)
kiyi=cv2.distanceTransform((~su).astype('u1'),cv2.DIST_L2,5)
m=np.maximum(ss(.35,.75,orman)*(~dog)*(X>820)*ss(150,230,kiyi)*(Y>450),0);m=np.maximum(m,cv2.GaussianBlur(yok.astype('f4'),(0,0),7));m=cv2.GaussianBlur(m.astype('f4'),(0,0),3)
R=H*(1-m)+sirt*m
R=np.where(kum&(~su),cv2.inpaint(np.clip((H+1)*40,0,255).astype('u1'),kum.astype('u1'),9,cv2.INPAINT_TELEA)/40.-1,R)
np.save('/tmp/gt/R.npy',R.astype('f4'));np.save('/tmp/gt/m.npy',m)
def g(A):
    gy,gx=np.gradient(cv2.GaussianBlur(A.astype('f4'),(0,0),1.));l=np.clip(.62+(-gx*.7-gy*.7)*4,.1,1.5);t=np.clip((A+.9)/6,0,1);h=(np.clip(l*(.45+.55*t),0,1)*255).astype('u1');h=cv2.cvtColor(h,cv2.COLOR_GRAY2BGR);h[A<-.5]=(150,110,50);return h
cv2.imwrite('/tmp/gt/once_sonra.jpg',cv2.resize(np.hstack([g(H),g(R)]),(2400,1200),interpolation=cv2.INTER_AREA));print('degisen pay %.2f'%(m>.5).mean(),R.min(),R.max(),np.abs(R-H)[m>.5].mean())
# --- deniz dibi: 1951 paftasının derinlik eğrileri (kıyıdan 6 ft: 200 m, 12 ft: 345 m). Liman kanalı: taranmış; derinliği YAKLAŞIK
D=cv2.distanceTransform((R<-.6).astype('u1'),cv2.DIST_L2,5);kanal=(Y<260)&(R<-.6)&(X<1990);dip=np.interp(D,[0,12,60,200,345,700],[0,-.35,-.85,-1.83,-3.66,-5.5]);kd=np.interp(D,[0,3,14,30,400],[0,-1.5,-6.,-8.5,-9.])
R=np.where(R<-.6,np.where(kanal,-.91+kd,-.91+dip),R).astype('f4');np.save('/tmp/gt/R.npy',R)
print('son',R.min(),R.max());print('dogu kenari',R[600,-1],R[1400,-1],R[1990,-1])
