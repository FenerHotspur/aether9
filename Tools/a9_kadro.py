# Üs kadrosu: sahibin kadro paftalarındaki (Paketler_2412/kadro) insanlar oyunun iskeletli bedenine giydirilir. Kıyafetin kesimi resimdeki dış çizgiden, dokusu resimden;
# yüz resimden bedenin kendi yüz dokusuna yansıtılır. python3 Tools/a9_kadro.py 31 32 ...     Girdi: Beden/Kalip/A9_NN.blend (a9_mh_yap.py çıktısı). Çıktı: Ekip/Beden/{Modeller,Dokular}/A9_3x
import bpy,cv2,json,os,sys,shutil,numpy as np
from mathutils import Vector
from scipy.ndimage import distance_transform_edt,gaussian_filter1d
KK='Kaynak_Varliklar/Ekip/Beden/';PK='Kaynak_Varliklar/Paketler_2412/kadro/asil/';CM=.293
# z: (resim y, model z cm); gov/bac: y -> dış çizgiler; kol: resimdeki omuz, dirsek, bilek ve sıvama yeri (0 omuz, 1 dirsek, 2 bilek); kumas: sırt ve arka için temiz parça
KD={'31':dict(ad='teknisyen',taban='00',resim='02_temizlik_bakim.jpg',ort=850,
  z=[(705,0),(663,11.5),(560,50.4),(440,82.5),(400,96),(335,108.7),(245,135),(195,150),(162,157.5)],
  gov=[(162,815,885),(195,783,915),(245,785,918),(290,783,918),(335,785,915),(400,775,922),(440,771,928)],
  bac=[(440,771,849,850,928),(500,772,838,866,926),(560,772,833,872,926),(620,770,828,877,930),(663,770,821,882,930)],
  bot=(757,817,887,943),ayna=(405,530,-1),kol=((768,205),(752,298),(741,392)),siva=1.30,kolr=[(0,8.6),(.35,7.4),(.9,6.6),(1.2,6.7),(1.29,6.5),(1.31,4.5),(1.6,4.1),(2,3.1)],kumas=(880,470,920,640),sac=[.030,.018,.011],
  yuz=dict(goz=((837.5,106.5),(862.,106.2)),burun=124,agiz=134,cene=152,sac=85),bel=(326,342)),
 '32':dict(ad='hademe',taban='00',resim='02_temizlik_bakim.jpg',ort=206,
  z=[(712,0),(668,11.5),(565,50.4),(457,82.5),(405,96),(345,107),(245,135),(195,150),(165,157.5)],
  gov=[(162,170,245),(195,138,275),(245,141,272),(290,140,270),(340,139,264),(405,131,271),(457,129,273)],
  bac=[(457,129,203,204,273),(510,128,181,210,273),(565,127,177,210,272),(620,123,174,210,270),(668,120,173,210,264)],
  bot=(121,170,210,273),botkay=-15,kol=((132,212),(108,298),(117,392)),siva=1.32,kolr=[(0,8.4),(.35,7.2),(.9,6.5),(1.2,6.5),(1.31,6.3),(1.33,4.4),(1.6,4.),(2,3.1)],kumas=(146,275,192,330),pan=(136,480,168,640),sac=[.075,.055,.040],
  yuz=dict(goz=((200.5,110.5),(226.5,112.)),burun=127,agiz=140,cene=158,sac=92),bel=(338,360)),
 '33':dict(ad='muhendis',taban='00',resim='01_istasyon_muze.jpg',ort=182,
  z=[(726,0),(685,11.5),(555,50.4),(447,82.5),(350,108.7),(247,135),(190,150),(158,157.5)],
  gov=[(162, 160, 208), (190, 112, 260), (247, 114, 255), (290, 114, 250), (350, 119, 248), (400, 112, 256), (447, 110, 256)],
  bac=[(447, 110, 182, 183, 256), (500, 110, 174, 189, 255), (555, 112, 163, 200, 255), (620, 112, 157, 206, 253), (685, 112, 152, 207, 255)],
  bot=(98, 152, 215, 265),kol=((115, 208), (93, 305), (85, 395)),siva=0.72,kolr=[(0,8.4),(.4,7.7),(0.71,7.3),(0.73,5.2),(1,5.),(1.3,4.6),(1.6,4.),(2,3.)],kumas=(125, 285, 158, 335),pan=(116, 470, 156, 640),sac=[0.045, 0.028, 0.017],
  yuz=dict(goz=((170, 107), (195, 107)),burun=124,agiz=135.6,cene=151,sac=76),bel=(343, 364),ayna=(345,445,1),beyaz=(80,160,285,350)),
 '34':dict(ad='guvenlik',taban='02',resim='01_istasyon_muze.jpg',ort=508,
  z=[(726,0),(685,11.5),(555,50.4),(444,82.5),(350,108.7),(244,135),(189,150),(158,157.5)],
  gov=[(162, 475, 544), (190, 434, 589), (244, 441, 585), (290, 441, 578), (350, 441, 582), (400, 439, 584), (444, 437, 584)],
  bac=[(444, 437, 508, 509, 584), (500, 436, 496, 520, 584), (555, 436, 490, 525, 584), (620, 436, 488, 529, 584), (685, 434, 486, 532, 585)],
  bot=(423, 477, 543, 594),kol=((438, 205), (417, 306), (403, 399)),siva=0.68,kolr=[(0,9.),(.4,8.6),(.66,8.2),(.69,6.3),(1,5.6),(1.3,5.2),(1.6,4.4),(2,3.3)],kumas=(470, 290, 500, 335),pan=(446,470,480,640),sac=[0.012, 0.01, 0.009],
  yuz=dict(goz=((497, 108), (523, 108)),burun=124,agiz=136,cene=155,sac=99),bel=(344, 368),sapka=dict(x=508,h=[(45,4),(48,24),(60,45),(72,47),(82,38),(94,34),(99,33)],siper=5)),
 '35':dict(ad='biletci',taban='00',resim='01_istasyon_muze.jpg',ort=1166,
  z=[(727,0),(686,11.5),(555,50.4),(447,82.5),(361,108.7),(247,135),(190,150),(164,157.5)],
  gov=[(162, 1143, 1191), (190, 1103, 1234), (247, 1103, 1230), (290, 1101, 1232), (350, 1101, 1232), (400, 1094, 1237), (447, 1092, 1239)],
  bac=[(447, 1092, 1165, 1167, 1239), (500, 1092, 1151, 1182, 1239), (555, 1092, 1144, 1189, 1239), (620, 1090, 1139, 1194, 1239), (686, 1090, 1136, 1192, 1241)],
  bot=(1081, 1134, 1201, 1252),kol=((1098, 205), (1072, 312), (1068, 405)),siva=0.7,kolr=[(0,8.4),(.4,7.7),(0.69,7.3),(0.71,5.2),(1,5.),(1.3,4.6),(1.6,4.),(2,3.)],kumas=(1110, 270, 1150, 340),pan=(1097, 470, 1136, 640),sac=[0.07, 0.04, 0.022],
  yuz=dict(goz=((1154, 110), (1179, 110)),burun=126,agiz=137,cene=155,sac=86),bel=(352, 366),kolk=(1066,228,1084,266),kemer=0),
 '36':dict(ad='sef',taban='00',resim='02_temizlik_bakim.jpg',ort=1137,
  z=[(719,0),(672,11.5),(537,50.4),(426,82.5),(355,108.7),(240,135),(188,150),(158,157.5)],
  gov=[(162, 1106, 1178), (190, 1071, 1233), (240, 1078, 1209), (290, 1078, 1202), (350, 1078, 1216), (400, 1074, 1221), (426, 1074, 1223)],
  bac=[(426, 1074, 1137, 1139, 1223), (480, 1076, 1130, 1150, 1223), (537, 1077, 1126, 1161, 1223), (600, 1077, 1126, 1171, 1226), (672, 1077, 1126, 1179, 1226)],
  bot=(1060, 1126, 1185, 1228),kol=((1080, 203), (1054, 309), (1043, 385)),siva=2.05,kolr=[(0,9.),(.5,7.6),(1,7.),(1.5,6.2),(1.95,5.4),(2.1,3.4)],kumas=(1086, 270, 1118, 335),pan=(1081, 470, 1122, 640),sac=[0.16, 0.14, 0.125],
  yuz=dict(goz=((1129.5, 108), (1154, 107)),burun=124.6,agiz=136,cene=153,sac=77),bel=(350, 370),ayna=(238,388,1),botkaysol=-14),
 '37':dict(ad='yol_iscisi',taban='00',resim='03_yol_saha.jpg',ort=186,
  z=[(718,0),(672,11.5),(565,50.4),(466,82.5),(360,108.7),(249,135),(199,150),(163,157.5)],
  gov=[(165, 141, 223), (199, 101, 259), (249, 109, 248), (300, 106, 244), (356, 111, 242), (410, 106, 251), (466, 106, 259)],
  bac=[(466, 106, 182, 184, 259), (515, 109, 173, 204, 260), (565, 109, 162, 209, 261), (620, 109, 161, 209, 259), (672, 109, 162, 209, 261)],
  bot=(114, 160, 209, 262),kol=((103, 215), (87, 320), (89, 388)),siva=0.66,kolr=[(0,8.4),(.4,7.7),(0.65,7.3),(0.67,5.2),(1,5.),(1.3,4.6),(1.6,4.),(2,3.)],kumas=(135, 300, 170, 345),pan=(115, 480, 155, 560),sac=[0.03, 0.022, 0.016],
  yuz=dict(goz=((173, 120), (199, 120)),burun=136,agiz=147.5,cene=168,sac=115),bel=(356, 377),botkay=-12,eldiven=(.27,.43,.58),sapka=dict(x=181,h=[(60,3),(63,14),(70,24),(82,31),(96,35),(105,37),(108,41),(112,42)])),
 '38':dict(ad='hatci',taban='00',resim='03_yol_saha.jpg',ort=521,
  z=[(713,0),(675,11.5),(547,50.4),(441,82.5),(355,108.7),(252,135),(199,150),(166,157.5)],
  gov=[(166, 486, 561), (199, 439, 604), (252, 450, 593), (300, 450, 593), (349, 454, 589), (400, 454, 593), (441, 450, 593)],
  bac=[(441, 450, 519, 521, 593), (495, 446, 511, 536, 595), (547, 443, 500, 546, 598), (620, 446, 489, 554, 596), (675, 436, 486, 555, 604)],
  bot=(425, 486, 555, 612),kol=((444, 213), (425, 309), (414, 388)),siva=1.1,kolr=[(0,8.6),(.35,7.6),(.9,6.8),(1.08,6.8),(1.11,4.8),(1.6,4.2),(2,3.2)],kumas=(470, 290, 508, 338),pan=(456,505,490,556),sac=[0.03, 0.022, 0.016],
  yuz=dict(goz=((509, 112), (534, 112)),burun=129,agiz=139.6,cene=157,sac=107),bel=(349, 374),sapka=dict(x=520,h=[(53,3),(55,13),(62,24),(75,31),(93,35),(98,40),(103,45),(106,46)])),
 '39':dict(ad='korucu',taban='00',resim='03_yol_saha.jpg',ort=842,
  z=[(713,0),(670,11.5),(549,50.4),(449,82.5),(354,108.7),(252,135),(195,150),(163,157.5)],
  gov=[(163, 806, 874), (195, 763, 927), (252, 776, 909), (300, 776, 906), (349, 783, 902), (400, 773, 909), (449, 770, 913)],
  bac=[(449, 770, 841, 843, 913), (500, 770, 834, 852, 913), (549, 771, 827, 859, 913), (610, 774, 821, 863, 914), (670, 771, 816, 874, 915)],
  bot=(756, 811, 874, 926),kol=((772, 210), (750, 327), (741, 402)),siva=0.65,kolr=[(0,8.4),(.4,7.7),(0.64,7.3),(0.66,5.2),(1,5.),(1.3,4.6),(1.6,4.),(2,3.)],kumas=(785, 305, 812, 343),pan=(778, 470, 816, 640),sac=[0.05, 0.035, 0.022],
  yuz=dict(goz=((830, 114), (855, 114)),burun=131,agiz=142.6,cene=159,sac=103),bel=(349, 363),sapka=dict(x=842,h=[(57,8),(60,20),(66,28),(80,30),(91,31),(95,34),(99,48),(104,60),(107,61)])),
 '40':dict(ad='supurgeci',taban='00',resim='03_yol_saha.jpg',ort=1171,
  z=[(720,0),(677,11.5),(560,50.4),(463,82.5),(349,108.7),(252,135),(193,150),(180,157.5)],
  gov=[(180, 1144, 1205), (195, 1101, 1251), (252, 1109, 1237), (300, 1110, 1239), (349, 1109, 1241), (400, 1105, 1243), (463, 1103, 1246)],
  bac=[(463, 1103, 1170, 1172, 1246), (510, 1103, 1162, 1187, 1248), (560, 1104, 1160, 1193, 1249), (620, 1107, 1160, 1196, 1251), (677, 1110, 1159, 1201, 1251)],
  bot=(1095, 1160, 1206, 1251),kol=((1243, 215), (1262, 320), (1259, 388)),siva=0.62,kolr=[(0,8.4),(.4,7.7),(0.61,7.3),(0.63,5.2),(1,5.),(1.3,4.6),(1.6,4.),(2,3.)],kumas=(1130, 290, 1180, 390),pan=(1110, 500, 1155, 640),sac=[0.2, 0.18, 0.16],
  yuz=dict(goz=((1152, 130), (1176, 130)),burun=148,agiz=157,cene=174,sac=122),bel=(398, 404),kemer=0,kolsag=1,botkaysol=-14,sapka=dict(x=1166,h=[(81,6),(84,21),(90,30),(100,33),(112,34),(119,34)],siper=6)),
 '41':dict(ad='rehber',taban='03',resim='01_istasyon_muze.jpg',ort=838,z=[(725,0),(680,11.5),(550,50.4),(438,82.5),(347,108.7),(255,135),(203,150),(177,157.5)],
  gov=[(177,794,873),(203,765,913),(255,777,906),(300,779,901),(347,772,904),(400,764,913),(438,763,915)],bac=[(438,763,838,839,915),(500,775,830,846,902),(563,786,826,849,890),(600,787,825,851,889),(650,793,822,854,885),(680,797,820,856,880)],
  bot=(780,822,851,892),kol=((778,212),(750,330),(746,405)),siva=2.02,kolr=[(0,7.6),(.5,6.4),(1,5.8),(1.5,5.4),(1.95,5.),(2.1,2.9)],kumas=(785,420,828,540),kemer=0,sac=[.10,.06,.035],etek=[(392,766,911),(420,765,913),(450,761,917),(500,757,920),(555,753,924),(561,753,924)],
  yuz=dict(goz=((825,132),(851.7,132)),burun=148,agiz=157.5,cene=173,sac=121),bel=(340,352)),
 '42':dict(ad='temizlikci',taban='05',resim='02_temizlik_bakim.jpg',ort=516,z=[(715,0),(676,11.5),(544,50.4),(434,82.5),(345,108.7),(256,135),(205,150),(179,157.5)],
  gov=[(179,484,542),(205,449,568),(256,456,570),(300,455,563),(345,448,575),(400,441,584),(434,435,584)],bac=[(434,435,512,513,584),(500,447,500,512,560),(563,447,494,506,554),(600,449,489,508,549),(650,455,480,513,535),(676,456,479,513,533)],
  bot=(451,494,504,548),botkay=-12,kol=((443,212),(426,310),(435,405)),siva=.73,kolr=[(0,7.4),(.4,6.9),(.71,6.7),(.75,4.6),(1,4.4),(1.3,4.),(1.6,3.5),(2,2.7)],kumas=(428,505,500,548),kemer=0,sac=[.045,.027,.018],etek=[(322,456,560),(335,452,566),(350,446,577),(400,441,584),(450,432,584),(500,425,585),(550,420,588),(556,420,588)],
  yuz=dict(goz=((503,132.5),(526.7,132.5)),burun=148,agiz=158,cene=175,sac=107),bel=(322,334)),
}

def FON(I):                                                                 # resmin gri fonu (resim düzleminde), iki piksel taşar
    m=((I.min(2)>.62)&(I.max(2)-I.min(2)<.05)).astype('uint8');n,l,k,_=cv2.connectedComponentsWithStats(m);b=np.isin(l,[a for a in range(1,n) if k[a,4]>600]).astype('uint8');return cv2.dilate(b,np.ones((5,5),'uint8')).astype('f')
def oku(yol): return cv2.imread(yol).astype('f')/255.
def bolge(V,T,UV,S,Q):                                                     # üçgenleri doku düzlemine serer; Q: köşe başına nitelikler
    A=np.zeros((S,S,Q.shape[-1]+1),'f')
    for t in range(len(T)):
        uv=UV[t]*[S,-S]+[0,S];x0,y0=np.maximum(np.floor(uv.min(0)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(uv.max(0)).astype(int)+1,S-1)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(uv[1,1]-uv[2,1])*(uv[0,0]-uv[2,0])+(uv[2,0]-uv[1,0])*(uv[0,1]-uv[2,1])
        if abs(d)<1e-9: continue
        a=((uv[1,1]-uv[2,1])*(X-uv[2,0])+(uv[2,0]-uv[1,0])*(Y-uv[2,1]))/d;b=((uv[2,1]-uv[0,1])*(X-uv[2,0])+(uv[0,0]-uv[2,0])*(Y-uv[2,1]))/d;c=1-a-b;q=(a>-.03)&(b>-.03)&(c>-.03);q_=Q[T[t]]
        A[y0:y1+1,x0:x1+1][q]=np.c_[(a[...,None]*q_[0]+b[...,None]*q_[1]+c[...,None]*q_[2])[q],np.ones(q.sum())]
    return A
def karo(I,k,x,y,ol):                                                      # temiz kumaş parçası, aynalı döşeme; büyük lekeler tekrarlanmasın diye alçak frekansı yumuşar
    x0,y0,x1,y1=k;p=I[y0:y1,x0:x1];p=cv2.resize(p,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);dus=cv2.GaussianBlur(p,(0,0),50);p=p/np.maximum(dus,.03)*p.reshape(-1,3).mean(0)*(.55+.45*dus/dus.mean());or_=p.reshape(-1,3).mean(0);p=or_+(p-or_)*.42;h,w=p.shape[:2]
    u=np.abs((x/ol*4)%(2*w-2)-(w-1));v=np.abs((y/ol*4)%(2*h-2)-(h-1));a=cv2.remap(p.astype('f'),u.astype('f'),v.astype('f'),cv2.INTER_LINEAR);u2=np.abs((x*.83/ol*4+y*.21*4+371)%(2*w-2)-(w-1));v2=np.abs((y*.87/ol*4-x*.19*4+533)%(2*h-2)-(h-1));b=cv2.remap(p.astype('f'),u2.astype('f'),v2.astype('f'),cv2.INTER_LINEAR)
    g=np.clip(.5+1.1*(np.sin(x*.052+1.3*np.sin(y*.031))+np.sin(y*.043+1.7*np.sin(x*.027)))/2,0,1)[...,None];return a*g+b*(1-g)      # iki döşeme karışır: ayna deseni göze batmaz
def yap(no):
    C=KD[no];CM=157.5/(C['z'][0][0]-C['z'][-1][0]);I=oku(PK+C['resim']);tb=C['taban'];bpy.ops.wm.open_mainfile(filepath=KK+'Kalip/A9_%s.blend'%tb);ao=bpy.data.objects['root'];ob=[o for o in bpy.data.objects if o.type=='MESH'][0];me=ob.data
    J={b.name:np.array(b.head_local) for b in ao.data.bones};mn=[m.name.split('.')[0].replace('MH_','') for m in me.materials]
    import bmesh;bm=bmesh.new();bm.from_mesh(me);ya=mn.index('Yama');bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==ya],context='FACES');bm.to_mesh(me);bm.free()
    P=np.array([v.co for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);L=np.array([t.loops[:] for t in me.loop_triangles]);M=np.array([t.material_index for t in me.loop_triangles]);UV=np.array([d.uv[:] for d in me.uv_layers[0].data])[L]
    OL=J['neck_01'][2]/158.5;P=P/OL;J={k_:v_/OL for k_,v_ in J.items()}                    # ölçüler 00 bedenine göredir; sonunda geri büyür
    tu=np.zeros(len(P),bool);tu[np.unique(T[M==mn.index('Tulum')])]=1;G={g.index:g.name for g in ob.vertex_groups}
    kw=np.array([sum(g.weight for g in v.groups if any(a in G[g.group] for a in('upperarm','lowerarm','hand'))) for v in me.vertices]);yz=lambda z:np.interp(z,[b for a,b in C['z']],[a for a,b in C['z']]);
    # ---- kol: 0 omuz, 1 dirsek, 2 bilek; e: eksenden uzaklık, o: önden bakışta dışa doğru pay
    def kolda(P):
        s=np.where(P[:,0]>0,1,-1);Q=P*[1,1,1];Q=np.c_[np.abs(P[:,0]),P[:,1:]];a,b,c=[J[k+'_l'] for k in('upperarm','lowerarm','hand')];r=[]
        for p,q,t0 in((a,b,0),(b,c,1)):
            d=q-p;t=(Q-p)@d/(d@d);t=np.clip(t,-.6 if t0==0 else 0,1 if t0==0 else 1.25);e=Q-(p+t[:,None]*d);r.append((t+t0,e,np.linalg.norm(e,axis=1),d/np.linalg.norm(d)))
        k=r[1][2]<r[0][2];t=np.where(k,r[1][0],r[0][0]);e=np.where(k[:,None],r[1][1],r[0][1]);d=np.where(k[:,None],r[1][3],r[0][3]);o=np.stack([d[:,2],0*d[:,2],-d[:,0]],1);o/=np.linalg.norm(o,axis=1,keepdims=True);o*=np.sign(-o[:,2:3])*-1   # o: dışa ve yukarı
        return t,e,np.linalg.norm(e,axis=1),(e*o).sum(1),s
    t,e,r,o,s=kolda(P);ka=tu&(kw>.55);hz=np.interp(t,[a for a,b in C['kolr']],[b for a,b in C['kolr']]);B=np.linspace(-.3,2.1,40);ort=np.array([np.median(r[ka&(np.abs(t-b)<.08)]) if (ka&(np.abs(t-b)<.08)).any() else np.nan for b in B]);ort=np.interp(B,B[~np.isnan(ort)],ort[~np.isnan(ort)])
    N0=P.copy();or_=hz/np.interp(t,B,ort);pay=np.clip((kw-.55)/.35,0,1)*tu*np.clip((t-.05)/.25,0,1);or_=1+(np.clip(or_,.45,1.6)-1)*pay;e2=e*(or_-1)[:,None];P=P+np.c_[e2[:,0]*s,e2[:,1:]]
    # ---- gövde ve bacak: resimdeki kesim
    y=yz(N0[:,2]);gd=tu&(kw<.55);zk=C['bac'][0][0];tg=np.interp(y,[a for a,_,_ in C['gov']],[(c-b)/2*CM for _,b,c in C['gov']])
    dis=np.interp(82,[50.4,96.5],[J['calf_l'][0],J['thigh_l'][0]])+((C['bac'][1][2]-C['bac'][1][1])+(C['bac'][1][4]-C['bac'][1][3]))/4*CM;tg=np.where(y>C['bel'][1],np.minimum(tg,np.interp(y,[C['bel'][1],zk],[tg.max()*0+np.interp(C['bel'][1],[a for a,_,_ in C['gov']],[(c-b)/2*CM for _,b,c in C['gov']])+1.2,dis+.6])),tg)
    ust=gd&(y<=zk);Bz=np.linspace(78,158,40);mw=np.array([np.abs(N0[ust&(np.abs(N0[:,2]-b)<2.2)][:,0]).max() if (ust&(np.abs(N0[:,2]-b)<2.2)).any() else 17 for b in Bz]);mw=gaussian_filter1d(mw,1.5)
    q=np.clip(tg/np.interp(N0[:,2],Bz,mw),.9,1.45);q=1+(q-1)*np.clip((149-N0[:,2])/9,0,1)*np.clip((.5-kw)/.3,0,1);oy=-2.5
    P[ust,0]=N0[ust,0]*q[ust];P[ust,1]=oy+(N0[ust,1]-oy)*(1+(q[ust]-1)*.75)
    alt=gd&(y>zk);sg=np.where(N0[:,0]>0,1,-1);bx=np.interp(N0[:,2],[8.7,50.4,96.5],[J[k+'_l'][0] for k in('foot','calf','thigh')]);by=np.interp(N0[:,2],[8.7,50.4,96.5],[J[k+'_l'][1] for k in('foot','calf','thigh')])-1.
    hw=np.interp(y,[a[0] for a in C['bac']],[((a[2]-a[1])+(a[4]-a[3]))/4*CM for a in C['bac']]);rr=np.hypot(np.abs(N0[:,0])-bx,N0[:,1]-by);Bz=np.linspace(10,83,40);mr=np.array([np.percentile(rr[alt&(np.abs(N0[:,2]-b)<2.)],80) if (alt&(np.abs(N0[:,2]-b)<2.)).any() else 8 for b in Bz]);mr=gaussian_filter1d(mr,1.2)
    q=np.clip(hw/np.interp(N0[:,2],Bz,mr),.45 if 'etek' in C else .95,2.);bz=11.0;q=np.where(N0[:,2]<bz,.92 if 'etek' in C else 1.10,q);q=1+(q-1)*np.clip((86-N0[:,2])/14,0,1)
    q0=np.clip((tg/np.interp(N0[:,2],np.linspace(78,158,40),mw)),.9,1.45);gz=np.clip((85-N0[:,2])/13,0,1);gz=gz*gz*(3-2*gz);tam=sg*(bx+(np.abs(N0[:,0])-bx)*q);tamy=by+(N0[:,1]-by)*q;bas=N0[:,0]*np.interp(82.5,np.linspace(78,158,40),1/mw)*(dis+.6)
    P[alt,0]=(bas*(1-gz)+tam*gz)[alt];P[alt,1]=((oy+(N0[:,1]-oy)*1.12)*(1-gz)+tamy*gz)[alt]
    # paça botun üstüne düşer
    pc=alt&(N0[:,2]>=bz)&(N0[:,2]<15)&('etek' not in C);P[pc,2]-=(15-N0[pc,2])*.9
    E_=np.array([e.vertices[:] for e in me.edges]);E_=E_[tu[E_].all(1)];dg=np.bincount(E_.ravel(),minlength=len(P)).clip(1);yw=(tu&(kw<.3))*np.clip((N0[:,2]-62)/10,0,1)*np.clip((100-N0[:,2])/10,0,1)*.6
    for _ in range(26): Y_=np.zeros_like(P);np.add.at(Y_,E_[:,0],P[E_[:,1]]);np.add.at(Y_,E_[:,1],P[E_[:,0]]);P=P+(Y_/dg[:,None]-P)*yw[:,None]        # kalça ile bacağın birleştiği yer yumuşar
    me.vertices.foreach_set('co',(P*OL).ravel());me.update();N=np.array([v.normal[:] for v in me.vertices])
    # ---- kumaş dokusu
    S=1024;t,e,r,o,s=kolda(P);sel=M==mn.index('Tulum');A=bolge(P,T[sel],UV[sel],S,np.c_[N0,N,kw,P]);v=A[...,-1]>.5;F=A.reshape(-1,A.shape[-1]);p0=F[:,:3];n=F[:,3:6];k_=F[:,6];on=-n[:,1]
    y=yz(p0[:,2]);X=F[:,7]
    # önden bakışta, o yükseklikteki gerçek kenarlara göre yer
    def kenar(mask,z,x):
        B=np.linspace(0,160,81);a=np.array([x[mask&(np.abs(z-b)<1.6)].max() if (mask&(np.abs(z-b)<1.6)).any() else np.nan for b in B]);i=~np.isnan(a);return B[i],gaussian_filter1d(a[i],1.)
    vf=v.ravel();ug=vf&(k_<.4)&(y<=zk);B1,W1=kenar(ug,p0[:,2],np.abs(X));gx=np.clip(X/np.interp(p0[:,2],B1,W1),-1,1)
    sl=np.interp(y,[a[0] for a in C['gov']],[a[1] for a in C['gov']]);sr=np.interp(y,[a[0] for a in C['gov']],[a[2] for a in C['gov']]);ox=C['ort'];px=np.where(gx<0,ox+gx*(ox-sl)*.95,ox+gx*(sr-ox)*.95)
    lb=vf&(k_<.4)&(y>zk);bx_=np.interp(p0[:,2],[8.7,50.4,96.5],[J[k+'_l'][0] for k in('foot','calf','thigh')]);d=np.abs(X)-bx_;B2,W2=kenar(lb,p0[:,2],np.abs(d));dx=np.clip(d/np.interp(p0[:,2],B2,W2),-1,1);c_=[np.interp(y,[a[0] for a in C['bac']],[a[j] for a in C['bac']]) for j in(1,2,3,4)]
    pb=np.where(X<0,(c_[0]+c_[1])/2-dx*(c_[1]-c_[0])/2*.87,(c_[2]+c_[3])/2+dx*(c_[3]-c_[2])/2*.88);bt=y>C['z'][1][0];b0,b1,b2,b3=C['bot'];pb=np.where(bt,np.where(X<0,(b0+b1)/2-dx*(b1-b0)/2*.86,(b2+b3)/2+dx*(b3-b2)/2*.86),pb);px=np.where(y>zk,pb,px);py=np.where(bt,y+np.where(X>0,C.get('botkay',0),C.get('botkaysol',0)),y)
    if 'ayna' in C: q_=(X*C['ayna'][2]>0)&(y>C['ayna'][0])&(y<C['ayna'][1]);px=np.where(q_,2*ox-px,px);sk_=(np.abs(X)<4)&(y>C['ayna'][0])&(y<C['ayna'][1])&(y<zk);px=np.where(sk_&(C['ayna'][2]>0),np.minimum(px,ox-9),px)       # elindeki eşya pantolona geçmesin: öbür bacaktan alınır
    # kol
    tk,ek,rk,ok,sk=kolda(F[:,7:10]);O=np.array(C['kol'],float);jx=np.interp(tk,[0,1,2],O[:,0]);jy=np.interp(tk,[0,1,2],O[:,1]);hr=np.interp(tk,[a for a,b in C['kolr']],[b for a,b in C['kolr']])/CM
    dd=np.where(tk[:,None]<1,(O[1]-O[0])/np.linalg.norm(O[1]-O[0]),(O[2]-O[1])/np.linalg.norm(O[2]-O[1]));u=np.clip(ok/np.maximum(hr*CM,1),-1,1);ku=k_>.4;qx=jx-(-1 if C.get('kolsag') else 1)*u*hr*.86*np.abs(dd[:,1]);qy=jy+(-1 if C.get('kolsag') else 1)*u*hr*.86*dd[:,0]*np.sign(dd[:,1])
    px=np.where(ku,qx,px);py=np.where(ku,qy,py)
    sh=(S,S);mx,my=px.reshape(sh).astype('f'),py.reshape(sh).astype('f');BG=cv2.resize(I,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC);re=cv2.remap(BG,mx*3+1,my*3+1,cv2.INTER_AREA)
    gf=I[60:140,20:60].reshape(-1,3).mean(0);FM=FON(I);FM[C.get('beyaz',(0,0,0,0))[1]:C.get('beyaz',(0,0,0,0))[3],C.get('beyaz',(0,0,0,0))[0]:C.get('beyaz',(0,0,0,0))[2]]=0;fon=cv2.remap(FM,mx,my,cv2.INTER_LINEAR)>.3
    ka_=C['kumas'];pa_=C.get('pan',ka_);D3=F[:,7:10].reshape(S,S,3);kx=np.where(ku,np.arctan2(ek[:,1],ok)*7.,F[:,7]).reshape(sh);ky=np.where(ku,-tk*28,-p0[:,2]).reshape(sh)
    arka=karo(I,ka_,kx/CM+300,ky/CM+900,1.);arp=karo(I,pa_,kx/CM+300,ky/CM+900,1.);bl=((y>(C['bel'][0]+C['bel'][1])/2)&~ku).reshape(sh);arka=np.where(bl[...,None],arp,arka)
    if 'kolk' in C: arka=np.where(ku.reshape(sh)[...,None],karo(I,C['kolk'],kx/CM+300,ky/CM+900,1.),arka)
    sm_=(ku&(tk<min(C['siva']-.1,.9))&(tk>.05)&(on>.45)&v.ravel()).reshape(sh)&~fon                # sırtın rengi, kolun önündeki kumaşa uyar
    if sm_.sum()>200 and 'etek' not in C: arka=arka*np.clip(np.median(re[sm_],0)/np.maximum(np.median(arka[ku.reshape(sh)&v],0),.02),.7,1.6)*(1. if 'pan' not in C else np.where(bl[...,None],1/np.clip(np.median(re[sm_],0)/np.maximum(np.median(arka[ku.reshape(sh)&v],0),.02),.7,1.6),1.))
    ten=cv2.GaussianBlur(BG,(0,0),4)[int(O[1:,1].mean()*3)+30,int(O[1:,0].mean()*3)];ko=(ku&(tk>C['siva'])).reshape(sh);tn=np.ones((S,S,3),'f')*ten
    arka=np.where(ko[...,None],tn*(.94+.06*np.sin(tk*9).reshape(sh)[...,None]),arka);bo=(bt&~ku).reshape(sh);br=np.median(I[int(C['z'][0][0])-30:int(C['z'][0][0])-12,(b0+b1)//2-15:(b0+b1)//2+15].reshape(-1,3),0)
    if 'etek' in C: arka=np.where(((y>C['etek'][-1][0]-12)&~ku).reshape(sh)[...,None],np.median(BG[int((C['etek'][-1][0]+25)*3):int((C['etek'][-1][0]+60)*3),int((C['bac'][3][1]+8)*3):int((C['bac'][3][2]-8)*3)].reshape(-1,3),0),arka)
    arka=np.where(bo[...,None],br*(.85+.15*karo(I,ka_,kx*9,ky*9,1.).mean(2,keepdims=True)/max(I[ka_[1]:ka_[3],ka_[0]:ka_[2]].mean(),.05)),arka)
    if 'pan' in C and C.get('kemer',1):                                                         # kemer arkada da sürer
        km=((y>C['bel'][0]+3)&(y<C['bel'][1]-2)&~ku).reshape(sh);arka=np.where(km[...,None],np.float32((.045,.065,.10)),arka)
    w=np.clip((on+np.where(y<C['z'][-2][0]+10,.80,.05))/.35,0,1).reshape(sh);w=np.where(ku.reshape(sh),np.clip((on+.75)/.35,0,1).reshape(sh),w);w=(np.where(fon,0,w)*v).astype('f');w=cv2.GaussianBlur(w,(0,0),1.5)/np.maximum(cv2.GaussianBlur(v.astype('f'),(0,0),1.5),1e-3)
    son=arka*(1-w[...,None])+re*w[...,None];dk=(.5+.5*np.sin((kx+ky)*2*np.pi/.42));son=np.where((ko|bo)[...,None],son,son*(.965+.05*dk[...,None]))
    i=distance_transform_edt(~v,return_distances=False,return_indices=True);son=son[i[0],i[1]];f=KK+'Dokular/T_A9_%s_'%no;cv2.imwrite(f+'Tulum_BC.png',(np.clip(son,0,1)*255).astype('uint8'))
    l=cv2.cvtColor(np.clip(son,0,1).astype('f'),cv2.COLOR_BGR2GRAY);l=np.clip(l/np.maximum(cv2.GaussianBlur(l,(0,0),18),.02),.5,1.6);l=cv2.GaussianBlur(l,(0,0),.8);nx,ny=cv2.Sobel(l,cv2.CV_32F,1,0),cv2.Sobel(l,cv2.CV_32F,0,1);nn=np.dstack([-nx*1.1,ny*1.1,np.ones_like(l)]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);cv2.imwrite(f+'Tulum_N.png',((nn*.5+.5)[:,:,::-1]*255).astype('uint8'))
    # ---- yüz
    q=C['yuz'];E=oku(KK+'Dokular/T_A9_%s_Yuz_BC.png'%tb);S2=E.shape[0];sel=M==mn.index('Deri');A=bolge(P,T[sel],UV[sel],S2,np.c_[P,N]);v=A[...,-1]>.5;x,yy,z=A[...,0],A[...,1],A[...,2];on=-A[...,4];dv=np.unique(T[sel]);pv=P[dv];go=(J['Goz_L']+J['Goz_R'])/2;gen=J['Goz_L'][0]-J['Goz_R'][0];ag=(J['Dudak_L'][2]+J['Dudak_R'][2])/2
    or2=pv[np.abs(pv[:,0])<.8];bz_=or2[np.argmin(or2[:,1]),2];ce=or2[(or2[:,1]<J['Dudak_L'][1]+2.8)&(or2[:,2]<ag)][:,2].min();(gx0,gy0),(gx1,gy1)=q['goz'];sc=(gx1-gx0)/gen
    zy=np.interp(z,[ce-2,ce,ag,bz_-1.2,go[2],go[2]+9],[q['cene']+2*sc,q['cene'],q['agiz'],q['burun'],(gy0+gy1)/2,(gy0+gy1)/2-9*sc]);eg=(gy1-gy0)/(gx1-gx0);mx=(gx0+gx1)/2+(x-go[0])*sc;my=zy+(mx-(gx0+gx1)/2)*eg;re=cv2.remap(BG,(mx*3+1).astype('f'),(my*3+1).astype('f'),cv2.INTER_CUBIC)
    w=np.clip((6.6-np.abs(x-go[0]))/1.2,0,1)*(1-cv2.remap(cv2.GaussianBlur(cv2.dilate(FM,np.ones((3,3),'uint8')),(0,0),1.),mx.astype('f'),my.astype('f'),cv2.INTER_LINEAR))*np.clip((on-.30)/.35,0,1)*np.clip((my-q['sac'])/5,0,1)*np.clip((q['cene']+3-my)/5,0,1)*v;yk=w>.6;rn=np.median(re[yk&(np.abs(my-q['burun'])<12)],0)/np.median(E[yk&(np.abs(my-q['burun'])<12)],0);ren=E*rn;nb=v&(z<160)&(z>154);bo_=np.median(I[int(q['cene'])+4:int(q['cene'])+10,int(mx[yk].mean())-10:int(mx[yk].mean())+10].reshape(-1,3),0)*1.12/np.median(ren[nb],0);gb=np.clip((ce+1-z)/3.5,0,1)[...,None];ren=ren*(1-gb+gb*bo_);re=np.where(v[...,None],re,ren)
    yuk=E/np.maximum(cv2.GaussianBlur(E,(0,0),4),.02);re=re*np.clip(yuk,.75,1.25);w=(cv2.GaussianBlur(w.astype('f'),(0,0),5)/np.maximum(cv2.GaussianBlur(v.astype('f'),(0,0),5),1e-3))[...,None]*v[...,None];son=ren*(1-w)+re*w;i=distance_transform_edt(~v,return_distances=False,return_indices=True);son=np.where(v[...,None],son,ren);cv2.imwrite(f+'Yuz_BC.png',(np.clip(son,0,1)*255).astype('uint8'));q_=v&(z<161)&(z>154);print('boyun',np.median(E[q_],0),np.median(son[q_],0),'yüz',np.median(E[yk],0),np.median(son[yk],0));print('ten oranı',rn,'çene',ce,'ağız',ag,'burun',bz_,'göz',go[2],'px/cm',sc)
    el=oku(KK+'Dokular/T_A9_%s_El_BC.png'%tb);d_=el.reshape(-1,3);d_=d_[d_.sum(1)>.3];tk_=np.float32(C['eldiven']) if 'eldiven' in C else np.median(E[yk],0)*rn*.96;cv2.imwrite(f+'El_BC.png',(np.clip(el*tk_/np.median(d_,0),0,1)*255).astype('uint8'))
    for x_ in('Yuz_N','Yuz_SRMF','El_N','GozL','GozR','Dis_BC','Hair','Mustache'):
        if os.path.exists(KK+'Dokular/T_A9_%s_%s.png'%(tb,x_)): shutil.copy(KK+'Dokular/T_A9_%s_%s.png'%(tb,x_),f+x_+'.png')
    if 'sapka' in C:
        H=C['sapka'];hy=[a for a,_ in H['h']];hx=[b for _,b in H['h']];n=36;oy=(P[dv][P[dv][:,2]>go[2]+2][:,1].min()+P[dv][P[dv][:,2]>go[2]+2][:,1].max())/2;VV=[];UU=[];gy=(gy0+gy1)/2;x0,y0_,x1,y1_=H['x']-max(hx)-3,hy[0]-3,H['x']+max(hx)+3,hy[-1]+4;zv=lambda a:go[2]+(gy-a)/sc
        for j,(a,b) in enumerate(H['h']):
            for i_ in range(n):
                f_=2*np.pi*i_/n;c,s_=np.cos(f_),np.sin(f_);rx=b/sc;ry=rx*(1.16 if b<44 or 'siper' in H else 1.08)+(H.get('siper',0)*max(-s_,0)**2 if j==len(hy)-1 else 0);VV.append((go[0]*0+c*rx,oy+s_*ry,zv(a)-(1.2*max(-s_,0) if 'siper' in H and j==len(hy)-1 else 0)));UU.append(((H['x']+c*b*.93-x0)/(x1-x0),1-(min(a,hy[-1]-1)+.6-y0_)/(y1_-y0_)))
        kb=cv2.resize(I[int(y0_):int(y1_),int(x0):int(x1)],(512,256),interpolation=cv2.INTER_CUBIC);fk=cv2.resize(FM[int(y0_):int(y1_),int(x0):int(x1)],(512,256))>.2;i=distance_transform_edt(fk,return_distances=False,return_indices=True);cv2.imwrite(f+'Yama.png',(np.clip(kb[i[0],i[1]],0,1)*255).astype('uint8'))
        F_=[(j*n+i_,j*n+(i_+1)%n,(j+1)*n+(i_+1)%n,(j+1)*n+i_) for j in range(len(hy)-1) for i_ in range(n)];hm=bpy.data.meshes.new('sapka');VV=[tuple(c_*OL for c_ in v_) for v_ in VV];hm.from_pydata(VV+[(0,oy*OL,(zv(hy[0])+.15)*OL)],[],[q[::-1] for q in F_]+[(i_,(i_+1)%n,len(VV)) for i_ in range(n)]);UU.append((.5,1-3/(y1_-y0_)));hu=hm.uv_layers.new(name=me.uv_layers[0].name)
        for l_ in hm.loops: hu.data[l_.index].uv=UU[l_.vertex_index]
        hm.materials.append(bpy.data.materials.get('MH_Yama') or bpy.data.materials.new('MH_Yama'));hm.polygons.foreach_set('use_smooth',[True]*len(hm.polygons));ho=bpy.data.objects.new('sapka',hm);bpy.context.scene.collection.objects.link(ho);ho.vertex_groups.new(name='head').add(list(range(len(hm.vertices))),1.,'REPLACE')
        if 'Hair' in mn:                                                   # şapkanın altındaki saç çıkarılır
            bm=bmesh.new();bm.from_mesh(me);hi=mn.index('Hair');lim=(zv(hy[-1])+.2)*OL;bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.material_index==hi and max(v_.co.z for v_ in q.verts)>lim],context='FACES');bm.to_mesh(me);bm.free()
        bpy.ops.object.select_all(action='DESELECT');ho.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    if 'etek' in C:
        # etek: belden dize kapalı koni; ağırlık yukarıda leğen, aşağıda iki uyluk arasında paylaşılır. Doku: solda resimden ön, sağda düz kumaş arka
        E_=C['etek'];n=48;ys=np.concatenate([np.linspace(E_[0][0],E_[-2][0],13),[E_[-1][0]]]);el_=np.interp(ys,[a[0] for a in E_],[a[1] for a in E_]);er=np.interp(ys,[a[0] for a in E_],[a[2] for a in E_]);zy_=lambda a:np.interp(-a,[-b for b,_ in C['z']],[c for _,c in C['z']]);H_=256;x0,x1,y0_,y1_=min(el_)-1,max(er)+1,E_[0][0],E_[-1][0];VV=[];UU=[];WW=[]
        for a,l_,r_ in zip(ys,el_,er):
            R_=(r_-l_)/2*CM;cx=((r_+l_)/2-C['ort'])*CM*.5;z_=float(zy_(a));k=float(np.clip((92-z_)/42,0,1))*.72
            for i_ in range(n):
                f_=2*np.pi*i_/n;c_,s_=np.cos(f_),np.sin(f_);kiv=1+.018*np.sin(f_*9)*k*1.4;VV.append(((cx+c_*R_*kiv)*OL,(-2.2+s_*R_*.74*kiv-.8*k)*OL,z_*OL));sl_=.5+.5*np.sin(np.clip(c_*1.35,-1,1)*np.pi/2);WW.append((1-k,k*sl_,k*(1-sl_)));UU.append((np.clip((( (l_+r_)/2+c_*(r_-l_)/2*.965)-x0)/(x1-x0),0,1),(min(a,y1_-1.5)-y0_)/(y1_-y0_),s_))
        on_=cv2.resize(BG[int(y0_*3):int(y1_*3),int(x0*3):int(x1*3)],(512,512),interpolation=cv2.INTER_CUBIC);fk=cv2.resize(FM[int(y0_):int(y1_),int(x0):int(x1)],(512,512))>.2;i=distance_transform_edt(fk,return_distances=False,return_indices=True);on_=on_[i[0],i[1]];X_,Y_=np.meshgrid(np.linspace(0,x1-x0,512),np.linspace(0,y1_-y0_,512));ar_=karo(I,C['kumas'],X_+300,Y_+500,1.);cv2.imwrite(f+'Yama.png',(np.clip(np.hstack([on_,ar_]),0,1)*255).astype('uint8'))
        hm=bpy.data.meshes.new('etek');F_=[(j*n+i_,(j+1)*n+i_,(j+1)*n+(i_+1)%n,j*n+(i_+1)%n) for j in range(len(ys)-1) for i_ in range(n)];hm.from_pydata([tuple(float(q) for q in v_) for v_ in VV],[],F_);hu=hm.uv_layers.new(name=me.uv_layers[0].name)
        for p_ in hm.polygons:
            geri=np.mean([UU[v_][2] for v_ in p_.vertices])>0
            for l_ in p_.loop_indices: u_,v_,_=UU[hm.loops[l_].vertex_index];hu.data[l_].uv=((.5 if geri else 0)+.5*(.004+.992*u_),1-v_)
        hm.materials.append(bpy.data.materials.get('MH_Yama') or bpy.data.materials.new('MH_Yama'));hm.polygons.foreach_set('use_smooth',[True]*len(hm.polygons));ho=bpy.data.objects.new('etek',hm);bpy.context.scene.collection.objects.link(ho)
        for g_,k_ in(('pelvis',0),('thigh_l',1),('thigh_r',2)):
            vg=ho.vertex_groups.new(name=g_);[vg.add([i_],float(w_[k_]),'REPLACE') for i_,w_ in enumerate(WW) if w_[k_]>.001]
        bpy.ops.object.select_all(action='DESELECT');ho.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    R=json.load(open(KK+'renk.json'));R['A9_'+no]=C['sac'];json.dump(R,open(KK+'renk.json','w'))
    ob.name='SK_A9_'+no;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);ao.select_set(True)
    bpy.ops.export_scene.fbx(filepath=KK+'Modeller/SK_A9_%s.fbx'%no,use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_tspace=False,primary_bone_axis='Y',secondary_bone_axis='X',apply_unit_scale=True)
if __name__=='__main__':
    for no in sys.argv[1:] or KD: yap(no)
