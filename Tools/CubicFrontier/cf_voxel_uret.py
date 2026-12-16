# AETHER9 Cubic Frontier - mini moon base voxel generator (deterministic, seed 1969)
# Surface-only + greedy meshing. Output: npz per object (verts, quads, colors RGBA sRGB 0..1)
import numpy as np, json, math, os
OUT = "/mnt/user-data/outputs/cf_npz"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1969)

def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)
PAL = {
 1: hexc('6e6c68'), 2: hexc('7a7772'), 3: hexc('85817b'), 4: hexc('5f5d5a'),
 5: hexc('4a4846'), 6: hexc('57534f'),                     # regolith / crater / rock
 10: hexc('cfcac0'), 11: hexc('9a968e'), 12: hexc('2b2b2d'), 13: hexc('b0392b'),  # hab white, panel grey, dark trim, red
 14: hexc('b8892f'), 15: hexc('d2a54a'),                   # MLI gold
 16: hexc('ffb347', 0.0), 17: hexc('49d38a', 0.25),        # amber lamp (emissive), CRT green window
 18: hexc('1d2a44'), 19: hexc('8a8f99'), 20: hexc('e4e1da'),  # solar cell, frame, antenna white
 21: hexc('3a3a3c'), 22: hexc('76736d'),                   # pad plate dark, pad plate light
 30: hexc('1f4a86', 0.92), 31: hexc('dfe4e8', 0.92), 32: hexc('4f6a33', 0.92), 33: hexc('7d6b48', 0.92), 34: hexc('16345f',0.92), 23: hexc('15181d'), 24: hexc('a7a39b'),
}
stats = {}

def emit(quads, cols, name):
    q = np.asarray(quads, np.float32).reshape(-1,4,3)
    c = np.asarray(cols, np.float32).reshape(-1,4)
    np.savez_compressed(f"{OUT}/{name}.npz", v=q.reshape(-1,3), c=np.repeat(c,4,axis=0))
    stats[name] = {"quads": int(len(q)), "tris": int(len(q)*2)}

# ---------- generic 3D greedy mesher on dense grid (ids, 0 = empty) ----------
def greedy(grid, vs, org, name):
    X,Y,Z = grid.shape
    quads, cols = [], []
    pad = np.pad(grid, 1)
    for axis in range(3):
        for sgn in (1,-1):
            nb = np.roll(pad, -sgn, axis=axis)
            vis = (pad>0) & (nb==0)
            vis = vis[1:-1,1:-1,1:-1]
            ids = np.where(vis, grid, 0)
            u, w = [a for a in range(3) if a!=axis]
            for s in range(grid.shape[axis]):
                sl = np.take(ids, s, axis=axis).copy()  # dims (u,w)
                if not sl.any(): continue
                U,W = sl.shape
                for i in range(U):
                    j = 0
                    row = sl[i]
                    while j < W:
                        cid = row[j]
                        if cid == 0: j += 1; continue
                        wl = 1
                        while j+wl < W and sl[i, j+wl] == cid: wl += 1
                        hl = 1
                        while i+hl < U and np.all(sl[i+hl, j:j+wl] == cid): hl += 1
                        sl[i:i+hl, j:j+wl] = 0
                        d = s + (1 if sgn>0 else 0)
                        def P(a, b):
                            p = [0,0,0]; p[axis]=d; p[u]=a; p[w]=b
                            return [org[k]+p[k]*vs for k in range(3)]
                        c = [P(i,j), P(i+hl,j), P(i+hl,j+wl), P(i,j+wl)]
                        # winding: normal = sgn*axis; (u x w) sign
                        cr = np.cross(np.eye(3)[u], np.eye(3)[w])[axis]
                        if cr*sgn < 0: c = c[::-1]
                        quads.append(c); cols.append(PAL[int(cid)])
                        j += wl
    emit(quads, cols, name)

# ---------- terrain heightfield (0.2 m voxels, 40 x 40 m, 2x2 chunks) ----------
VT = 0.2; N = 200; HALF = N*VT/2
xs = (np.arange(N)+0.5)*VT - HALF
XX, YY = np.meshgrid(xs, xs, indexing='ij')
def vnoise(scale, amp):
    g = rng.standard_normal((int(40/scale)+3,)*2)
    gx = (XX+HALF)/scale; gy = (YY+HALF)/scale
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int)
    fx = gx-x0; fy = gy-y0; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
    a = g[x0,y0]*(1-fx)+g[x0+1,y0]*fx; b = g[x0,y0+1]*(1-fx)+g[x0+1,y0+1]*fx
    return (a*(1-fy)+b*fy)*amp
H = vnoise(6,0.26)+vnoise(2.5,0.05)
H += np.clip((YY-8)/12,0,1)**1.6*4.5 * (0.7+0.3*np.cos(XX/5))          # ridge to the north
crat = []
for cx,cy,r,dep in [(-11,-10,4.2,1.4),(12,9,2.6,0.8),(-15,6,1.6,0.5),(3,-15,2.0,0.6)]:
    d = np.hypot(XX-cx, YY-cy)/r
    H += np.where(d<1, -dep*(1-d**2), 0) + np.exp(-((d-1.05)/0.18)**2)*dep*0.35
    crat.append((cx,cy,r))
# flat base pad (circle r=11 m) blended
dpad = np.hypot(XX-0.0, YY+1.0)
k = np.clip((dpad-9)/3,0,1)
H = H*k
Hi = np.round(H/VT).astype(int)
# colours: low-frequency patches -> few shades (keeps greedy merging effective)
patch = vnoise(5,1.0)
C = np.where(patch>0.6,3,np.where(patch>0,2,np.where(patch>-0.6,1,4)))
for cx,cy,r in crat:
    C = np.where(np.hypot(XX-cx,YY-cy)<r*0.75,5,C)
C = np.where((Hi*VT>1.6),6,C)
BOT = Hi.min()-3
def terrain_chunk(i0,j0,n,name):
    quads, cols = [], []
    # tops: greedy over (h,c)
    key = Hi[i0:i0+n,j0:j0+n]*100 + C[i0:i0+n,j0:j0+n]
    done = np.zeros((n,n),bool)
    for i in range(n):
        j=0
        while j<n:
            if done[i,j]: j+=1; continue
            kk = key[i,j]; wl=1
            while j+wl<n and not done[i,j+wl] and key[i,j+wl]==kk: wl+=1
            hl=1
            while i+hl<n and np.all(key[i+hl,j:j+wl]==kk) and not done[i+hl,j:j+wl].any(): hl+=1
            done[i:i+hl,j:j+wl]=True
            z=(Hi[i0+i,j0+j]+1)*VT
            x0=(i0+i)*VT-HALF; y0=(j0+j)*VT-HALF; x1=x0+hl*VT; y1=y0+wl*VT
            quads.append([[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]][::-1] if False else [[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]])
            cols.append(PAL[int(kk%100)]); j+=wl
    # sides: per column edge, one quad covering the drop (vertically merged)
    for i in range(i0,i0+n):
        for j in range(j0,j0+n):
            h=Hi[i,j]; c=PAL[6 if C[i,j]!=5 else 5] if False else PAL[4 if C[i,j] in (1,2,3) else int(C[i,j])]
            x0=i*VT-HALF; y0=j*VT-HALF; x1=x0+VT; y1=y0+VT; zt=(h+1)*VT
            for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
                ni,nj=i+di,j+dj
                nh = Hi[ni,nj] if 0<=ni<N and 0<=nj<N else BOT
                if nh>=h: continue
                zb=(nh+1)*VT
                if di==1:  q=[[x1,y0,zb],[x1,y1,zb],[x1,y1,zt],[x1,y0,zt]]
                if di==-1: q=[[x0,y1,zb],[x0,y0,zb],[x0,y0,zt],[x0,y1,zt]]
                if dj==1:  q=[[x1,y1,zb],[x0,y1,zb],[x0,y1,zt],[x1,y1,zt]]
                if dj==-1: q=[[x0,y0,zb],[x1,y0,zb],[x1,y0,zt],[x0,y0,zt]]
                quads.append(q); cols.append(c)
    emit(quads, cols, name)
for a in range(2):
    for b in range(2):
        terrain_chunk(a*100,b*100,100,f"SM_CF_Arazi_{a}{b}")

# ---------- structures (0.1 m reference cube) ----------
VS = 0.1
def build(name, size, boxes, org):
    g = np.zeros(size, np.int16)
    for (x0,y0,z0,x1,y1,z1,cid) in boxes:
        g[x0:x1,y0:y1,z0:z1] = cid
    greedy(g, VS, org, name)

# Habitat module 6.0 x 3.6 x 2.8 m + airlock, at (-6.5, 3.0)
B=[]
B.append((0,0,0,60,36,4,12))            # dark plinth
B.append((1,1,4,59,35,26,10))           # hull white
B.append((0,0,26,60,36,28,11))          # roof edge grey
B.append((4,4,28,56,32,30,11))
for x in range(6,56,10):                # panel seams (grey ribs)
    B.append((x,0,4,x+1,36,26,11))
B.append((0,0,8,60,1,9,13)); B.append((0,35,8,60,36,9,13))  # red stripe
for x in (12,26,40):                    # CRT-green windows on south face
    B.append((x,0,14,x+6,1,19,17))
B.append((60,10,0,74,26,4,12)); B.append((60,11,4,74,25,22,10)); B.append((74,13,4,75,23,19,12))  # airlock + door
B.append((66,10,23,68,26,25,16))        # amber airlock lamp
B.append((20,8,30,26,14,34,12)); B.append((22,10,34,24,12,42,20))  # roof vent mast
build("SM_CF_Habitat", (76,36,43), B, (-9.0,1.2,0.2))

# Solar array: 2 tilted-step panels on mast, at (6, 5)
B=[]
B.append((14,9,0,18,13,22,11))
for k,(x0,x1) in enumerate(((0,15),(17,32))):
    for s in range(6):
        y0=s*4; B.append((x0,y0,22+s,x1,y0+4,23+s,18))
    B.append((x0,0,22,x0+1,24,28,19)); B.append((x1-1,0,22,x1,24,28,19))
build("SM_CF_Gunes_Paneli", (32,24,30), B, (4.4,4.2,0.2))

# Comms antenna: lattice mast + stepped dish, at (-9,-4)
B=[]
B.append((0,0,0,10,10,3,12))
B.append((4,4,3,6,6,48,20))
for z in range(6,48,6): B.append((2,2,z,8,8,z+1,11))
for r,(z,h) in enumerate(((48,2),(50,2),(52,2))):
    w=8-r*2; B.append((5-w,5-w-2,z,5+w,5+w-2,z+h,20))
B.append((4,3,54,6,5,62,11)); B.append((4,3,62,6,5,63,16))
build("SM_CF_Anten", (14,14,64), B, (-10.0,-5.5,0.2))

# Propellant tanks (stepped cylinders), at (-1, 6.5)
B=[]
for t,cx in enumerate((8,22)):
    for z in range(0,24):
        r = 6 if 2<z<22 else 4
        for x in range(cx-r,cx+r):
            for y in range(8-r,8+r):
                if (x-cx+0.5)**2+(y-8+0.5)**2 <= r*r: B.append((x,y,z,x+1,y+1,z+1,10 if z%8 else 11))
    B.append((cx-1,6,24,cx+1,10,26,13))
build("SM_CF_Tanklar", (30,16,26), B, (-2.5,5.7,0.2))

# Landing pad 8x8 m checker plates + 4 lamp posts, centre (6,-6)
B=[]
for i in range(8):
    for j in range(8):
        B.append((i*10,j*10,0,i*10+10,j*10+10,1,21 if (i+j)%2 else 22))
for (x,y) in ((0,0),(78,0),(0,78),(78,78)):
    B.append((x,y,1,x+2,y+2,14,12)); B.append((x,y,14,x+2,y+2,16,16))
build("SM_CF_Inis_Pisti", (80,80,16), B, (2.0,-10.0,0.2))

# Cubic lander (fictional A-9 'Kup' LM), standing on pad
B=[]
c=21
B.append((c-14,c-14,8,c+14,c+14,24,14)); B.append((c-10,c-16,8,c+10,c+16,24,15)); B.append((c-16,c-10,8,c+16,c+10,24,15))  # gold descent stage
B.append((c-4,c-4,3,c+4,c+4,8,12))                                         # engine bell
for sx,sy in ((-1,-1),(1,-1),(-1,1),(1,1)):                                # legs + pads
    for s in range(10):
        x=c+sx*(14+s)-(1 if sx<0 else 0); y=c+sy*(14+s)-(1 if sy<0 else 0)
        B.append((min(x,x+sx),min(y,y+sy),20-2*s,min(x,x+sx)+2,min(y,y+sy)+2,22-2*s,19))
    px=c+sx*24; py=c+sy*24
    B.append((px-2,py-2,0,px+2,py+2,1,11))
B.append((c-11,c-7,24,c+11,c+10,42,10)); B.append((c-8,c-10,24,c+8,c-7,40,24))   # ascent stage + faceted cabin front
B.append((c-11,c-7,24,c+11,c+10,25,11))                                            # interstage ring
B.append((c-6,c-11,33,c-2,c-10,37,23)); B.append((c+2,c-11,33,c+6,c-10,37,23))     # dark triangular-ish windows
B.append((c-5,c-11,32,c-3,c-10,33,23)); B.append((c+3,c-11,32,c+5,c-10,33,23))
B.append((c-1,c-11,26,c+1,c-10,31,12))                                             # forward hatch
B.append((c-3,c-3,42,c+3,c+3,46,11)); B.append((c-1,c-1,46,c+1,c+1,52,20))         # docking tunnel + antenna
B.append((c-12,c-2,36,c-11,c+2,38,12)); B.append((c+11,c-2,36,c+12,c+2,38,12))     # RCS quads
build("SM_CF_Iniscik", (44,44,53), B, (3.9,-8.1,0.3))

# Earth: voxel sphere, 1 m voxels, r=16, centred at origin (placed far by UE script)
R=16; n=2*R
g=np.zeros((n,n,n),np.int16)
ii=np.arange(n)-R+0.5
X3,Y3,Z3=np.meshgrid(ii,ii,ii,indexing='ij')
inside = X3**2+Y3**2+Z3**2 <= R*R
lat = np.arcsin(np.clip(Z3/R,-1,1)); lon=np.arctan2(Y3,X3)
land = (np.sin(lon*2+0.5)*np.cos(lat*3)+0.6*np.sin(lon*5)*np.sin(lat*4)) > 0.55
cloud = (np.sin(lon*7+lat*5)+np.cos(lon*3-lat*9)) > 1.25
ice = np.abs(Z3) > R*0.86
g[inside]=30
g[inside & land]=32
g[inside & land & (np.sin(lon*11)>0.3)]=33
g[inside & ~land & (np.cos(lon*4+lat*6)>0.4)]=34
g[inside & cloud]=31; g[inside & ice]=31
greedy(g, 1.0, (-R,-R,-R), "SM_CF_Dunya")

json.dump(stats, open(f"{OUT}/stats.json","w"), indent=1)
print(json.dumps(stats, indent=1)); print("total tris", sum(s["tris"] for s in stats.values()))
