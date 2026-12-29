"""Sıradan videodan beden hareketi (sahip, 29 Aralık 2026 04:42). MediaPipe 0.10.18 (Apache 2.0), işlemciyle çalışır; laptop gerekmez.
Girdi: hakkı temiz video (sahibin kendi çekimi ya da hakkı tek tek doğrulanmış arşiv filmi). Başkasının YouTube videosu KULLANILMAZ.
/tmp/mpv/bin/python Tools/a9_video_hareket.py video.mp4 cikti.npz [bak.jpg] [bas sn] [son sn]
cikti: P (kare, 33, 3) metre, kalça ortası sıfır, x sağ, y aşağı, z kameradan uzağa; G (kare, 33) görünürlük; sa/so (kare, 21, 3) eller; fps"""
import sys,cv2,numpy as np,mediapipe as mp
v,out=sys.argv[1:3];bak=sys.argv[3] if len(sys.argv)>3 else None;t0=float(sys.argv[4]) if len(sys.argv)>4 else 0;t1=float(sys.argv[5]) if len(sys.argv)>5 else 1e9
c=cv2.VideoCapture(v);fps=c.get(5) or 24;H=mp.solutions.holistic.Holistic(static_image_mode=False,model_complexity=1,smooth_landmarks=True,min_detection_confidence=.5,min_tracking_confidence=.5);P=[];G=[];A=[];B=[];K=[];i=-1
nan=lambda n:np.full((n,3),np.nan)
while True:
    ok,f=c.read();i+=1
    if not ok or i/fps>t1: break
    if i/fps<t0: continue
    r=H.process(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));w=r.pose_world_landmarks
    P.append([[q.x,q.y,q.z] for q in w.landmark] if w else nan(33));G.append([q.visibility for q in w.landmark] if w else [0]*33)
    for L,h in((A,r.right_hand_landmarks),(B,r.left_hand_landmarks)): L.append([[q.x,q.y,q.z] for q in h.landmark] if h else nan(21))
    if bak and (i%max(1,int(fps/2))==0) and len(K)<12:
        g=f.copy();mp.solutions.drawing_utils.draw_landmarks(g,r.pose_landmarks,mp.solutions.holistic.POSE_CONNECTIONS) if r.pose_landmarks else None;K.append(cv2.resize(g,(480,270)))
P=np.array(P,float);G=np.array(G);var=~np.isnan(P[:,0,0]);print('kare',len(P),'fps %.1f'%fps,'insan bulunan %%%.0f'%(100*var.mean() if len(var) else 0),'görünürlük %.2f'%(G[var].mean() if var.any() else 0))
if var.sum()>8:
    x=np.arange(len(P));b,s=x[var][0],x[var][-1]+1;P=P[b:s];G=G[b:s];var=var[b:s];x=np.arange(len(P));P=np.stack([np.interp(x,x[var],P[var,j,k]) for j in range(33) for k in range(3)],1).reshape(-1,33,3)
    # Savitzky-Golay, 0,25 sn: titreşim gider, adımın sertliği kalır
    n=max(5,int(fps*.25)|1);m=n//2;q=np.vander(np.arange(-m,m+1),3);w=np.linalg.pinv(q)[2];P=np.stack([np.convolve(np.pad(P[:,j,k],m,'edge'),w[::-1],'valid') for j in range(33) for k in range(3)],1).reshape(-1,33,3)
    kemik=[(11,13),(13,15),(12,14),(14,16),(23,25),(25,27),(24,26),(26,28)];L=np.array([np.linalg.norm(P[:,a]-P[:,b],axis=1) for a,b in kemik]);print('kemik boyu cm',(L.mean(1)*100).round(1),'oynama %',(100*L.std(1)/L.mean(1)).round(1))
np.savez_compressed(out,P=P.astype('f'),G=G.astype('f'),sa=np.array(A,'f'),so=np.array(B,'f'),fps=fps)
if bak and K: cv2.imwrite(bak,np.vstack([np.hstack((K[j:j+4]+[np.zeros_like(K[0])]*4)[:4]) for j in range(0,len(K),4)]))
