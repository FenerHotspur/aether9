# Kirpik kartlarının dokusu: her kartın üstüne kökten uca incelen, kıvrık kıllar.  python3 Tools/insan/ed_6_kirpik.py A9_64 <çıktı.png>
import bpy, sys, cv2, numpy as np
AD, C = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath='/tmp/%s.blend' % AD); o = bpy.data.objects['SK_'+AD]; m = o.data; m.calc_loop_triangles(); r = np.random.default_rng(6); N = 2048
i = [k for k, s in enumerate(o.material_slots) if 'Kirpik' in s.name][0]; T = [t for t in m.loop_triangles if t.material_index == i]; L = np.array([t.loops[:] for t in T]); V = np.array([t.vertices[:] for t in T]); uv = np.array([d.uv[:] for d in m.uv_layers[0].data])[L]; P = np.array([v.co[:] for v in m.vertices])[V]
G = {}
for u, p in zip(uv, P): G.setdefault(None if 0 else (round(float(u[:, 0].min()), 3), round(float(u[:, 0].max()), 3)), []).append((u, p))
A = np.zeros((N, N), np.uint8); B = np.full((N, N), 128, np.uint8); say = 0; GZ = float(np.median(P[..., 2]))
for (u0, u1), D in G.items():
    U = np.concatenate([d[0] for d in D]); Q = np.concatenate([d[1] for d in D]); v = np.unique(U[:, 1].round(3)); kes = [0]+[j+1 for j in range(len(v)-1) if v[j+1]-v[j] > .125]+[len(v)]      # aynı sütundaki ayrı kartlar
    for a, b in zip(kes[:-1], kes[1:]):
        s = (U[:, 1] >= v[a]-.002) & (U[:, 1] <= v[b-1]+.002); lo, hi = v[a], v[b-1]
        if hi-lo < .01: continue
        yl, yh = Q[s & (np.abs(U[:, 1]-lo) < .003), 1].mean(), Q[s & (np.abs(U[:, 1]-hi) < .003), 1].mean(); kok, uc = (lo, hi) if yl > yh else (hi, lo); n = max(3, int((u1-u0)*230)); zl, zh = [Q[s & (np.abs(U[:, 1]-e9) < .003), 2].mean() for e9 in (kok, uc)]; alt = zh < zl-.02 or zl < GZ-.12; print('kart', round(float(u0), 2), round(float(zl-GZ), 2), round(float(zh-GZ), 2), 'alt' if alt else 'ust'); n = 0 if alt else n      # alt kirpik seyrek, kısa, ince; ed2'de ikisi aynıydı ve kömür çizgisi gibi duruyordu
             # kök göz tarafındadır (y büyük)
        for _ in range(n):
            x = r.uniform(u0+.06*(u1-u0), u1-.06*(u1-u0)); e = (u1-u0)*r.normal(0, .16); boy = r.uniform(.34, .58) if alt else r.uniform(.70, 1.); t = np.linspace(0, 1, 9); X = np.clip(x+e*t**1.7, u0, u1)*N; Y = (1-(kok+(uc-kok)*boy*t))*N
            for j in range(8): cv2.line(A, (int(X[j]*16), int(Y[j]*16)), (int(X[j+1]*16), int(Y[j+1]*16)), int((165 if alt else 255)*(1-.45*j/8)), 1 if alt else (3 if j < 2 else 2 if j < 6 else 1), cv2.LINE_AA, 4)
            say += 1
cv2.imwrite(C, np.dstack([B, B, B, A])); print('kirpik', say, 'kart', sum(1 for _ in G), 'dolu', (A > 90).mean().round(4))
