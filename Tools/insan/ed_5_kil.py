# Eddie'nin kaşı ve üç günlük sakalı: tek tek kıl olarak yüz dokusuna (MetaHuman'ın kaş kartlarının atlası dışa çıkmıyor).  python3 Tools/insan/ed_5_kil.py <Yuz_BC.png> <LOD5to7_BC.png> <LOD3_BC.png>
import sys, cv2, numpy as np
Y, L5, L3 = sys.argv[1:4]; B = cv2.imread(Y).astype(np.float32); B[..., 2] *= .965; B[..., 1] *= 1.02; N = B.shape[0]; k = 4096//N; r = np.random.default_rng(64)
a = cv2.resize(cv2.imread(L5), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32).mean(2); b = cv2.resize(cv2.imread(L3), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)
m = np.clip((b-a-5)/16, 0, 1); m[:270] = 0; m[375:] = 0; m[:, :300] = 0; m[:, 740:] = 0; print('kas alani', int((m > .3).sum()))
K = np.zeros((4096, 4096), np.uint8); say = 0      # kıllar dört katı büyüklükte çizilir
def kil(p, yon, boy, eg, ka, w):
    q = [p]; d = yon
    for i in range(6): d += eg/6; q.append(q[-1]+np.array([np.cos(d), np.sin(d)])*boy/6)
    q = np.array(q)
    for i in range(6): cv2.line(K_, tuple((q[i]*16).astype(int)), tuple((q[i+1]*16).astype(int)), int(ka*(1-.55*i/6)), w if i < 4 else 1, cv2.LINE_AA, 4)
K_ = K
for s in (0, 1):      # iki yan: her yanın kaşı kendi orta çizgisinden kurulur
    q = m.copy(); q[:, 512:] *= s; q[:, :512] *= 1-s; ys, xs = np.nonzero(q > .3)
    if len(xs) < 30: continue
    x0, x1 = np.percentile(xs, [1, 99]); P = np.polyfit(xs, ys, 3, w=q[ys, xs]); ic = x1 if s == 0 else x0; dis = x0 if s == 0 else x1; U = abs(dis-ic); print('kas', s, x0.round(), x1.round(), np.polyval(P, [x0, (x0+x1)/2, x1]).round())
    for _ in range(980):
        t = r.beta(1.15, 1.35); x = ic+(dis-ic)*t; kal = (11. if t > .12 else 11.*(.55+t*3.7))*(1-.72*np.clip((t-.45)/.55, 0, 1)); y = np.polyval(P, x)+2.6+r.normal(0, .42)*kal; yan = 1 if dis > ic else -1
        c = 1.25-1.15*min(t/.42, 1); a_ = -c+.10*(y-np.polyval(P, x))/3+r.normal(0, .13); an = a_ if yan > 0 else np.pi-a_
        kil(np.array([x, y])*4, an, r.uniform(20, 36)*(1-.3*t), .35*yan, r.uniform(120, 235), 2 if r.random() < .55 else 1); say += 1
kas = cv2.resize(K, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255; g = cv2.GaussianBlur(kas, (0, 0), N/420)
# sakal: çene, yanak altı, bıyık yeri. Yer, dokunun kendi düzeninden (ağız ve kulak yerleri LOD3'te sabittir)
K_ = np.zeros((4096, 4096), np.uint8); yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32); ax = np.abs(xx-512)
kenar = 505+np.clip((ax-120)/190, 0, 1)*-95; sk = np.clip((yy-kenar)/42, 0, 1)*np.clip((790-yy)/90, 0, 1)*np.clip((345-ax)/60, 0, 1)      # yanakta yukarı, kulağa doğru çıkar
dud = np.clip(1.35-np.hypot((ax)/100, (yy-597)/46), 0, 1); sk *= 1-np.clip(dud*4, 0, 1); bur = (yy < 545)*(ax < 105); sk = np.where(bur, np.clip((yy-526)/10, 0, 1)*(ax < 125), sk); sk *= .55+.45*np.clip((yy-520)/90, 0, 1)
for _ in range(60000):
    x, y = r.uniform(120, 904), r.uniform(400, 800)
    if r.random() > sk[int(y), int(x)]: continue
    kil(np.array([x, y])*4, np.pi/2+(x-512)/512*.9+r.normal(0, .35), r.uniform(3.5, 9.), r.normal(0, .3), r.uniform(60, 190), 1)
sak = cv2.resize(K_, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255; go = cv2.resize(sk, (N, N))
R = np.array([22, 34, 52], np.float32); B *= 1-.34*np.clip(g*1.6, 0, 1)[..., None]; B = B*(1-np.clip(kas*1.25, 0, .94)[..., None])+R*np.clip(kas*1.25, 0, .94)[..., None]
B = B*(1-go[..., None]*np.array([.055, .075, .135]))      # derinin altındaki kökler mavimsi gri gösterir
S_ = np.clip(sak*1.05, 0, .72)[..., None]; B = B*(1-S_)+np.array([28, 40, 58])*S_; cv2.imwrite(Y, np.clip(B, 0, 255).astype(np.uint8)); print('kil', say)
# kol ve el derisi yüzle aynı tonda olsun: boyun ortalamasına çekilir
import os
E_ = Y.replace('Yuz_BC', 'El_BC')
if os.path.exists(E_):
    e = cv2.imread(E_).astype(np.float32); b1 = B[int(N*.74):int(N*.84), int(N*.35):int(N*.65)].reshape(-1, 3).mean(0); b2 = np.median(e.reshape(-1, 3), 0); k_ = np.clip(b1/b2, .8, 1.25); cv2.imwrite(E_, np.clip(e*k_, 0, 255).astype(np.uint8)); print('el tonu', b2.round(), '->', b1.round())
