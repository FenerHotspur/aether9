# Oyuncunun evinin parseli (4. aşama): sokağın kotuna göre ev zemini, bahçe tesviyesi -> Kaynak_Varliklar/Florida/arazi_ev.r16, ev_yer.json
# Ev, 1976 haritasındaki "Kasaba_guney" sokağına cephelidir. Ön duvar sokak ekseninden 13,4 m içeride: 1961 bahçe evinin kaldırımı, çim şeridi ve ön bahçesi.
import numpy as np,json
K='/home/claude/aether9/Kaynak_Varliklar/Florida/';R=(np.fromfile(K+'arazi_yollu.r16','<u2').reshape(2017,2017).astype('f8')-32768)/128*.15
X0,YS=700.,116.;y0=YS-13.4;yk=float(np.median(R[1500+116-1:1500+116+2,1400-10:1400+11]));z=round(yk+.205-.02,3);bahce=z-.165
y,x=np.mgrid[0:2017,0:2017].astype('f8');x-=700;y-=1500;dx=np.maximum(np.maximum((X0-12.5)-x,x-(X0+12.5)),0);dy=np.maximum(np.maximum((y0-16.)-y,y-(YS-3.9)),0);d=np.hypot(dx,dy);w=np.clip(1-d/6.,0,1);w=w*w*(3-2*w);w[y>YS-3.2]=0
R2=R*(1-w)+bahce*w;np.clip(np.round(R2/.15*128+32768),0,65535).astype('<u2').tofile(K+'arazi_ev.r16');json.dump(dict(x=X0,y=round(y0,3),z=z,yaw=0.,sokak=round(yk,3)),open(K+'ev_yer.json','w'));print('sokak kotu',yk,'ev zemini',z,'en çok dolgu',float((R2-R).max()),'en çok kazı',float((R-R2).max()))
