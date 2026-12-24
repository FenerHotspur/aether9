# Ay üssünün çevresine saçılan iş malzemesi: on küçük model. Hepsi üste kurulan işlerin artığıdır. metre, +Z yukarı
#   python3 Tools/a9_malzeme_mesh.py Kaynak_Varliklar/Expedition
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], OUT]
exec(open(os.path.join(BURA, 'a9_arac_mesh.py'), encoding='utf-8').read().split('# ================')[0].split('\nyeni()')[0])
from mathutils import noise as NZ
BE = 'EX_ArBeton'
def bit(ad):
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        for m in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
        l = o.data.uv_layers.get('UV0') or (o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new(name='UV0')); l.name = 'UV0'
    yaz(ad)
def torba(c, a, s=(.62, .38, .20), m=KU):
    n, k_ = 14, 9; V, F, U = [], [], []; t = random.random()*50
    for j in range(k_+1):
        for i in range(n):
            q, f = 2*pi*i/n, pi*(j/k_-.5); e = lambda v, p: math.copysign(abs(v)**p, v); p = Vector((e(C(f), .45)*e(C(q), .5)*s[0]/2, e(C(f), .45)*e(S(q), .5)*s[1]/2, e(S(f), .75)*s[2]/2)); p *= 1+.10*NZ.noise(p*5+Vector((t, 0, 0)))+.04*NZ.noise(p*17+Vector((t, 0, 0))); p.z -= .04*(1-abs(p.x)/s[0]*2)*(p.z > 0)
            V.append(tuple(Vector((p.x*C(a)-p.y*S(a), p.x*S(a)+p.y*C(a), p.z))+Vector(c)))
    for j in range(k_):
        for i in range(n): F.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)); U.append([(0, 0)]*4)
    return mesh(ad_('t'), V, F, U, 0, [m])
def sil(c, r, h, m, eks='z', n=20, prof=None):
    pr = prof or [(.0001, 0, 0), (r*.94, 0, 0), (r, h*.03, 0), (r, h*.97, 1), (r*.94, h, 1), (.0001, h, 1)]; o = lathe(ad_('s'), pr, n, [m]); o.rotation_euler = {'z': (0, 0, 0), 'x': (0, pi/2, 0), 'y': (-pi/2, 0, 0)}[eks]; o.location = c; bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.transform_apply(); return o
yeni(); random.seed(1)
for q, (x, y, z, a) in enumerate(((-.36, -.2, .09, .1), (.30, -.22, .09, -.1), (-.33, .22, .09, .05), (.33, .20, .09, .2), (-.05, -.03, .26, 1.5), (.42, -.02, .26, .2), (-.45, .06, .25, -.3), (.95, .45, .08, 1.1))): torba((x, y, z), a)
bit('SM_EX_Ds_Torba')
yeni()
for y in (-.42, 0, .42): k((0, y, .05), (1.1, .10, .10), AL)
for x in (-.45, -.15, .15, .45): k((x, 0, .115), (.16, 1.0, .03), AL)
for i in range(4): sil((-1.15, -.30+i*.2, .225), .085, 2.3, KR if i % 2 else AL, 'x', 14)
for i in range(3): sil((-1.10, -.20+i*.2, .375), .085, 2.3, AL, 'x', 14)
for x in (-.4, .4): hat([(x, -.42, .14), (x, -.36, .40), (x, 0, .48), (x, .36, .40), (x, .42, .14)], .014, TU, 6)
sil((.55, .85, .085), .085, 1.7, AL, 'x', 14); bit('SM_EX_Ds_Boru')
yeni()
for x in (-.32, .32): sil((x-.02, 0, .55), .55, .045, TU, 'x', 32); sil((x-.035, 0, .55), .13, .07, AL, 'x', 18)
sil((-.30, 0, .55), .19, .60, KO, 'x', 24)
P = [];
for i in range(420): a = i*.42; r = .235+.055*int(i/140); P.append((-.27+.54*abs(((i/60) % 2)-1), r*C(a), .55+r*S(a)))
hat(P, .021, KO, 6, yum=0); hat([(.1, .33, .5), (.12, .50, .18), (.15, .75, .02), (.45, 1.0, .02), (.9, .85, .02), (1.0, 1.2, .02)], .021, KO, 6); bit('SM_EX_Ds_Makara')
yeni()
pr = [(.0001, 0, 0), (.10, 0, 0), (.115, .03, 0), (.115, .92, 1), (.09, 1.02, 1), (.035, 1.08, 1), (.035, 1.16, 1), (.0001, 1.16, 1)]
for i, m in enumerate((KR, TU, KR, AL)): sil((-.42+i*.28, 0, .06), 0, 0, m, 'z', 18, pr); sil((-.42+i*.28, 0, 1.20), .045, .05, KO, 'z', 10)
for y in (-.16, .16):
    for x in (-.60, .60): k((x, y, .55), (.04, .04, 1.1), AL)
    for z in (.05, .55, 1.0): k((0, y, z), (1.24, .035, .04), AL)
k((0, 0, .03), (1.24, .36, .04), AL); bit('SM_EX_Ds_Tup')
yeni()
vr = [(.0001, 0, 0), (.27, 0, 0), (.29, .015, 0), (.285, .27, 0), (.298, .285, 0), (.285, .30, 0), (.285, .57, 1), (.298, .585, 1), (.285, .60, 1), (.29, .87, 1), (.27, .88, 1), (.265, .86, 1), (.0001, .86, 1)]
sil((0, 0, 0), 0, 0, TU, 'z', 26, vr); sil((.42, .60, .285), 0, 0, KR, 'x', 26, vr); sil((-.10, .10, .86), .035, .04, AL, 'z', 10); bit('SM_EX_Ds_Varil')
yeni(); random.seed(7)
for a0, a1, r, x, y, z, eg in ((.2, 1.3, .95, -.9, -.4, .0, .05), (2.0, 2.7, .95, .5, -.2, .02, .4), (4.1, 4.5, .95, .1, .9, .0, .15)):
    n = 14; V, F, U = [], [], []; kt = 3 if eg < .1 else 1
    for kk in range(kt):
        b = len(V); a1k = a1-kk*.22-random.random()*.1
        for i in range(n+1):
            a = a0+(a1k-a0)*i/n
            for o, dz in ((-.16, .03), (-.16, .16), (-.12, .195), (.12, .195), (.16, .16), (.16, .03), (.12, 0), (-.12, 0)): rr = r+o*(1+.12*NZ.noise(Vector((a*4, kk, o)))); V.append((x+rr*C(a), y+rr*S(a), z+kk*.195+dz+eg*(rr*C(a)*.35)+.012*NZ.noise(Vector((a*9, o*9, kk)))))
        for i in range(n):
            for m in range(8): F.append((b+i*8+m, b+(i+1)*8+m, b+(i+1)*8+(m+1) % 8, b+i*8+(m+1) % 8)); U.append([(0, 0)]*4)
        F += [tuple(b+m for m in range(8)), tuple(b+n*8+m for m in reversed(range(8)))]; U += [[(0, 0)]*8]*2
    mesh(ad_('kr'), V, F, U, 0, [BE])
for _ in range(26): s = random.uniform(.03, .13); k((random.uniform(-1, 1.1), random.uniform(-.7, 1.1), s*.4), (s*1.5, s, s*.9), BE, (random.random()*3, random.random()*3, random.random()*3), s*.2, 1)
bit('SM_EX_Ds_Kirik')
yeni()
k((0, 0, .02), (.80, .42, .04), TU)
for y in (-.2, .2): k((0, y, .16), (.80, .025, .28), TU)
for x in (-.39, .39): k((x, 0, .16), (.025, .42, .28), TU)
k((0, .36, .40), (.80, .025, .40), TU, (.55, 0, 0)); k((.0, -.215, .24), (.10, .02, .05), AL)
hat([(-.3, -.05, .30), (.22, .06, .31)], .016, AL, 8); k((-.33, -.055, .30), (.10, .07, .03), AL, (0, 0, .2)); hat([(-.2, .10, .29), (.30, -.08, .33)], .02, KO, 8); k((.32, -.09, .33), (.05, .16, .05), AL); sil((-.05, -.1, .27), .035, .3, KR, 'x', 12); hat([(.75, -.3, .015), (1.15, -.1, .015)], .015, AL, 8); bit('SM_EX_Ds_Sandik')
yeni(); n = 40; V, F, U = [], [], []
for j in range(n+1):
    for i in range(n+1):
        x, y = (i/n-.5)*2.7, (j/n-.5)*2.2; dx, dy = max(0, abs(x)-.62), max(0, abs(y)-.42); d = math.hypot(dx, dy); z = .82*max(0, 1-(d/.42)**.8) if d < .42 else 0; p = Vector((x*2.1, y*2.1, 0)); z += (.05*NZ.noise(p)+.03*abs(NZ.noise(p*2.6)))*(1 if z > .02 else .55)+.02+.10*max(0, NZ.noise(Vector((math.atan2(y, x)*3, 0, 4))))*math.exp(-((d-.35)/.16)**2); V.append((x*(1-.10*z), y*(1-.10*z), z))
for j in range(n):
    for i in range(n): q = j*(n+1)+i; F.append((q, q+1, q+n+2, q+n+1)); U.append([(0, 0)]*4)
mesh('ortu', V, F, U, 0, [FO]); hat([(-.95, -.7, .06), (-.55, -.45, .84), (.55, .45, .86), (.98, .72, .05)], .014, KO, 6); hat([(-.95, .7, .06), (-.55, .45, .84), (.55, -.45, .86), (.98, -.72, .05)], .014, KO, 6)
for x, y in ((-1, -.75), (1, .75), (-1, .75), (1, -.75)): torba((x, y, .07), random.random()*3, (.36, .24, .15))
bit('SM_EX_Ds_Ortu')
yeni()
hat([(0, 0, -.1), (.06, 0, .45), (.14, .02, 1.15)], .017, KR, 8); k((.15, .02, 1.19), (.03, .16, .035), TU); k((-.02, 0, .02), (.02, .22, .30), AL, (0, .12, 0)); hat([(.5, .3, .02), (1.35, .62, .05)], .018, KR, 8); hat([(1.20, .92, .03), (1.36, .62, .08), (1.44, .32, .03)], .022, AL, 6); torba((.35, -.45, .08), .4, (.5, .32, .16)); bit('SM_EX_Ds_Kurek')
yeni(); random.seed(3)
for i in range(6): k((random.uniform(-.05, .05), random.uniform(-.05, .05), .10+i*.045), (1.35, .85, .025), (AL, KR, AL, AL, KR, AL)[i], (0, 0, random.uniform(-.07, .07)))
for y in (-.28, .28): k((0, y, .045), (1.3, .09, .09), KO)
k((.98, .1, .36), (1.35, .85, .025), KR, (0, 1.02, .2)); bit('SM_EX_Ds_Levha')
