# Kokpitteki iki aile fotoğrafı ve bantlar: kıvrılmış, kat yerinden kabarmış kâğıt. x sağ, z yukarı, -y kâğıdın yüzü. cm -> m
#   python3 Tools/a9_foto_mesh.py Kaynak_Varliklar/Immersion/Foto
import sys, math, os
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], OUT + '/', '-']
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
def yaprak(ad, kx, ky, w, h, cx, cz, a, taban, kalkan, katx, katz, nx=34, nz=24):
    """kx, ky: atlasta sol üst köşe (piksel 1500x1010); kalkan: (u, v, miktar) bantsız köşeler"""
    V, F, U = [], [], []; c, s = math.cos(a), math.sin(a)
    for j in range(nz+1):
        for i in range(nx+1):
            u, v = i/nx, j/nz; x, z = (u-.5)*w, (.5-v)*h; y = taban+.05*math.sin(u*5+1)*math.sin(v*4)
            for k in katx: y += .20*math.exp(-abs(u-k)*w/.5)
            for k in katz: y += .16*math.exp(-abs(v-k)*h/.5)
            for (ku, kv, m) in kalkan: d = max(0, 1-math.hypot((u-ku)*w, (v-kv)*h)/4.6); y += m*d**1.8
            V.append(((cx+x*c-z*s)/100, -y/100, (cz+x*s+z*c)/100))
    g = lambda i, j: ((kx+1500*i/nx)/2048, 1-(ky+1010*j/nz)/2048)
    for j in range(nz):
        for i in range(nx): q = j*(nx+1)+i; F.append((q+nx+1, q+nx+2, q+1, q)); U.append([g(i, j+1), g(i+1, j+1), g(i+1, j), g(i, j)])
    mesh(ad, V, F, U, 0, ['IM_Foto'])
def bant(ad, kx, ky, pw, ph, w, cx, cz, a, taban):
    h = w*ph/pw; V, F, U = [], [], []; c, s = math.cos(a), math.sin(a); n = 10
    for j in range(2):
        for i in range(n+1): u = i/n; x, z = (u-.5)*w, (.5-j)*h; y = taban[0]*(1-u)+taban[1]*u+.03*math.sin(u*14+cx); V.append(((cx+x*c-z*s)/100, -y/100, (cz+x*s+z*c)/100))
    for i in range(n): F.append((n+1+i, n+2+i, i+1, i)); U.append([((kx+pw*p)/2048, 1-(ky+ph*q)/2048) for p, q in ((i/n, 1), ((i+1)/n, 1), ((i+1)/n, 0), (i/n, 0))])
    mesh(ad, V, F, U, 0, ['IM_Foto'])
# A: gülen kare, başın sol üstünde. B: Nora'nın pastel boya roketi (Tools/a9_nora_resim.py), sol duvarda; tek bantla asılı.
yeni(); yaprak('on', 0, 0, 10.6, 7.14, 0, 0, math.radians(3.5), .10, [(1, 1, 1.25), (1, 0, .30)], [.41], [.476])
bant('b1', 1530, 40, 470, 170, 3.9, -4.6, 3.1, math.radians(47), (.05, .24)); bant('b3', 1530, 480, 380, 160, 3.1, -3.0, -3.6, math.radians(-38), (.05, .22)); bant('b2', 1530, 260, 420, 170, 3.0, 4.4, 3.4, math.radians(-52), (.40, .05)); yaz('SM_IM_Foto_A')
yeni(); yaprak('arka', 0, 1024, 12.2, 8.2, 0, 0, math.radians(-4), .10, [(1, 0, .5), (0, 1, 1.0), (1, 1, 1.2)], [], [.47]); bant('b4', 1530, 40, 470, 170, 4.6, -.3, 4.3, math.radians(3), (.24, .26)); yaz('SM_IM_Foto_B')
