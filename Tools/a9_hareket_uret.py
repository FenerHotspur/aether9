# Gerçek insan hareketi (Anderson Rohr, "Free mocap pack 01: Everyday Actions"; ticari kullanım serbest, tek başına yeniden dağıtmak yasak) -> Content/Data/A9_Hareket.bin
# python3 Tools/a9_hareket_uret.py <npz klasörü>      npz: her kemiğin T duruşuna göre dünya dönüşü, 30 kare/sn. Kayıt ve .bin depoya konmaz (.gitignore).
import numpy as np,sys,os,struct
K=sys.argv[1];C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Content/Data/A9_Hareket.bin'
# tür: 0 ayakta bekler, 1 oturur (eller kucakta / dizde), 2 masada, 3 konuşur, 5 oturarak konuşur
P=[(0,'04_Open_Window',228,346),(0,'03_Open_Curtain_and_Window',372,456),(0,'08_Open_Door',140,195),(0,'11_Greet_Visitor_Door',212,292),(1,'12_Sit',312,438),(1,'16_Watch_TV_v2',285,436),(1,'14_Sit_Sofa',335,518),(2,'17_Walk_TakePlate_SetTable_Sit',660,926),(3,'11_Greet_Visitor_Door',170,420)]
# Paket 03 "Talking and Interacting" ve 07 "Everyday Actions 2" (aynı sanatçı, aynı izin; sahibi indirdi, 26 Aralık): etrafa bakış, ayakta sohbet, oturarak sohbet (tür 5), daktilo
P+=[(0,'01_Standing_Looking_Around',95,255),(0,'01_Standing_Looking_Around',905,1070),(3,'02_Standing_Conversation_01',65,280),(3,'03_Standing_Conversation_02',45,430),(3,'03_Standing_Conversation_02',460,745),(3,'03_Standing_Conversation_02',865,1290),(3,'03_Standing_Conversation_02',1290,1455),(5,'10_Sitting_Chair_Conversation_Gesturing',45,515),(5,'19_Seated_Conversation',45,520),(2,'17_Seated_Typing',45,445)]
KM=[a+s for s in('_l','_r') for a in ['clavicle','upperarm','lowerarm','hand']+[f+k for f in('index','middle','ring','pinky') for k in('_metacarpal','_01','_02','_03')]+['thumb_01','thumb_02','thumb_03']]
KM=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','neck_02','head']+KM+['thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']
def carp(a,b): w,x,y,z=np.moveaxis(a,-1,0);W,X,Y,Z=np.moveaxis(b,-1,0);return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
o=open(C,'wb');o.write(struct.pack('<4sII',b'A9HR',len(KM),len(P)))
for b in KM: o.write(b.encode().ljust(24,b'\0'))
z=np.load(K+'/12_Sit.npz');BK=[str(b) for b in z['B']]
# T duruşundaki eklemler (cm), model ekseni: sol +X, ön +Y (Blender'da ön -Y)
J=z['J']*[100,-100,100];J=J-J[0]*[1,1,0];o.write(np.array([J[BK.index(b)] for b in KM],'<f4').tobytes())
for tur,ad,f0,f1 in P:
    z=np.load(K+'/%s.npz'%ad);B=[str(b) for b in z['B']];q=z['Q'][f0:f1,[B.index(b) for b in KM]].astype(np.float64)
    # kişinin önü: kalçanın yatay yönü her karede çıkarılır (yavaş kısmı), gövde yerinde kalır
    p=q[:,0];fx=2*(p[:,1]*p[:,2]-p[:,0]*p[:,3]);fy=1-2*(p[:,1]**2+p[:,3]**2);a=np.unwrap(np.arctan2(fx,fy));g=np.convolve(np.pad(a,30,'edge'),np.ones(61)/61,'valid')
    y=np.stack([np.cos(-g/2),0*g,0*g,np.sin(-g/2)],-1) if 0 else np.stack([np.cos(g/2),0*g,0*g,np.sin(g/2)],-1);q=carp(np.repeat(y[:,None],q.shape[1],1),q)
    f=carp(q[:,0],np.zeros((len(q),4))+0) if 0 else None
    for i in range(1,len(q)): q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    # Blender -> model ekseni: y aynalanır: (w,x,y,z) -> (w,-x,y,-z)
    q=q*[1,-1,1,-1];q/=np.linalg.norm(q,axis=-1,keepdims=True);o.write(struct.pack('<II',tur,len(q)));o.write((q[...,[1,2,3,0]]*32767).round().astype('<i2').tobytes())
    v=2*(q[0,0,1]*q[0,0,0]);print(tur,ad,len(q),'kalça yönü derece',np.degrees(a[[0,len(a)//2,-1]]).round(),'sonra',np.degrees(np.arctan2(2*(q[:,0,1]*q[:,0,2]-q[:,0,0]*q[:,0,3]),1-2*(q[:,0,1]**2+q[:,0,3]**2)))[[0,len(q)//2,-1]].round(1))
o.close();print(os.path.getsize(C)//1024,'KB')
