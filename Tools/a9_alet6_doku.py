# Arıza paketi: uyarı lambaları ve yanmış parçalar (sahibin resimleri, Kaynak_Varliklar/Alet/Ariza). python3 Tools/a9_alet6_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
def dolu(ad):                                          # saydam yerler en yakın renkle dolar
    i=cv2.imread(K+'Ariza/aether9_micro_%s.png'%ad,-1);a=i[...,3]<200;return cv2.inpaint(i[...,:3],a.astype(np.uint8),3,cv2.INPAINT_TELEA) if 0 else (i[...,:3],i[...,3])
i,a=dolu('warning_lamps_sheet');P=[]
def kes(i,a,x,y,w,h,W,H):
    r=i[y:y+h,x:x+w].copy();m=a[y:y+h,x:x+w]
    q=r*(m[...,None]>200);v=(m>200).astype(np.uint8)
    for _ in range(40): g=cv2.dilate(q,np.ones((3,3)));q=np.where(q.sum(2,keepdims=True)==0,g,q)
    return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
for n,(x,y) in enumerate([(41,176),(318,176),(594,176),(870,176),(41,452),(318,452),(594,452),(870,452)]): P.append((kes(i,a,x+2,y+2,237,232,256,256),(n%4)*256,(n//4)*256))
kaydet('Uyari',P)
i,a=dolu('damaged_components');P=[]
for x,y,w,h,X,Y in((56,54,97,168,0,0),(210,54,97,168,100,0),(363,70,204,47,200,0),(363,270,204,48,200,60),(852,452,98,170,410,0),(999,452,99,170,510,0),(227,649,68,171,610,0),(50,486,127,127,680,0),(829,695,125,121,810,0),(614,47,240,242,0,180)): P.append((kes(i,a,x,y,w,h,w,h),X,Y))
rg=np.random.default_rng(8);k=cv2.GaussianBlur(rg.random((400,300)).astype(np.float32),(0,0),26);k=(k-k.min())/(k.max()-k.min());yy,xx=np.mgrid[0:400,0:300];k=np.clip(1.25-np.hypot((xx-190)/190,(yy-150)/230)+.5*(k-.5),0,1)[...,None]
P.append(((np.array((150,164,170))*(1-k*.86)+np.array((18,20,24))*k*.86+rg.normal(0,3,(400,300,1))).clip(0,255).astype(np.uint8),260,200));kaydet('ArizaKutu',P)
