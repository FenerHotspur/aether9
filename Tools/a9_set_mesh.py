# Ay üssünün toprak setleri ve kayaları. Buldozerin ittiği regolit: üç yığın, dört kaya. Radyasyon ve küçük göktaşına karşı kalkan (NASA'nın incelediği yöntem).
#   python3 Tools/a9_set_mesh.py Kaynak_Varliklar/Moonbase      metre, +Z yukarı; yığının +X yüzü binaya bakar
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']
import bpy, bmesh
from mathutils import Vector, noise as N
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
def puruz(x, y, s, o=4): return sum(N.noise(Vector((x*f+s*7.3, y*f-s*3.1, s*1.7)))/f**.85 for f in [1.1*2**i for i in range(o)])
for q in range(3):
    yeni(); nx, ny = 34, 40; V, F, U = [], [], []; L, W, H = 2.7+.3*q, 3.6, 1.15+.14*q
    for i in range(nx+1):
        for j in range(ny+1):
            u, v = i/nx*2-1, j/ny*2-1; x, y = u*L/2, v*W/2
            s = max(0, 1-abs(v)**2.6)*(max(0, 1-((u-.25)/1.25 if u < .25 else (u-.25)/.75)**2))**.9     # içeri (+X) dik, dışarı yayvan
            h = H*s**.85*(1+.20*puruz(x, y, q)) + .10*puruz(x*2.3, y*2.3, q+9)*min(1, s*3); V.append((x+.05*puruz(y, x, q+4), y, h-.22*(1-min(1, s*4))-.02))
    for i in range(nx):
        for j in range(ny): a = i*(ny+1)+j; F.append((a, a+ny+1, a+ny+2, a+1)); U.append([(V[k][0], V[k][1]) for k in F[-1]])
    mesh('set', V, F, U, 0, ['MB_Set']); yaz('SM_MB_Set_%d' % (q+1))
for q in range(4):
    yeni(); random.seed(50+q); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=.5); o = bpy.context.object; P = [(Vector([random.gauss(0, 1) for _ in range(3)]).normalized(), random.uniform(.27, .43)) for _ in range(13)]; S = (1.25, .95, .72+.1*q)
    for v in o.data.vertices:
        p = v.co.copy()
        for n, d in P:
            e = p.dot(n)-d
            if e > 0: p -= n*e*.93
        g = p.normalized(); p += g*(.035*N.noise(p*5+Vector((q*9, 0, 0)))+.016*N.noise(p*14)+.007*N.noise(p*36)); v.co = Vector((p.x*S[0], p.y*S[1], p.z*S[2]))
    o.data.materials.append(bpy.data.materials.new('MB_Kaya')); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; o.data.uv_layers[0].name = 'UV0'; yaz('SM_MB_Kaya_%d' % (q+1))
