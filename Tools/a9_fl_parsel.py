# KASABA PARSELLERİ: binanın altını düzler -> Kaynak_Varliklar/Florida/arazi_kasaba.r16 (ölçülmüş arazi.r16 ve arazi_ev.r16'ya dokunulmaz).  python3 Tools/a9_fl_parsel.py
# bina_yer.json: x,y (m), z (döşeme), yaw, parsel [x0,x1,y0,y1,z] binanın kendi ekseninde (Blender: ön -Y), pay: çevreye yumuşama mesafesi (m)
import json,math,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Florida/';a=np.fromfile(K+'arazi_ev.r16','<u2').reshape(2017,2017).astype('f8');h=(a-32768)/128*.15;h0=h.copy();Y,X=np.mgrid[0:2017,0:2017];X=X-700.;Y=Y-1500.
B=json.load(open(K+'bina_yer.json'))
for ad,b in B.items():
    t=math.radians(b['yaw']);dx,dy=X-b['x'],Y-b['y'];u=dx*math.cos(t)+dy*math.sin(t);v=-(-dx*math.sin(t)+dy*math.cos(t))      # u,v: binanın Blender ekseni
    for x0,x1,y0,y1,z in b['parsel']:
        d=np.hypot(np.maximum(np.maximum(x0-u,u-x1),0),np.maximum(np.maximum(y0-v,v-y1),0));k=np.clip(1-d/b['pay'],0,1);k=k*k*(3-2*k)
        if 'yol' in b: k=np.where(X<b['yol'],0.,k)      # yolun kendisi değişmez
        h=h*(1-k)+(b['z']+z)*k
    m=np.abs(h-h0)>.005;print(ad,'değişen %d m2, en çok %.2f m'%(m.sum(),np.abs(h-h0).max()))
np.round(h/.15*128+32768).clip(0,65535).astype('<u2').tofile(K+'arazi_kasaba.r16')
