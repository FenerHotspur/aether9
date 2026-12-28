# Mavi Tuna valsi (Johann Strauss, 1867; serbest eser), C64 ses çipinin kurallarıyla: yalnız üç ses, darbe / testere / üçgen / gürültü dalgası, saniyede 50 kez değişen akor. Düzenleme bize aittir; hiçbir kayıttan ya da oyundan alınmadı.
# python3 Tools/a9_c64_tuna.py <çıktı.wav>
import numpy as np, sys
from scipy.io import wavfile
SR = 44100; AD = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def hz(n): return 440*2**((AD[n[0]]+('#' in n)-('b' in n)+12*(int(n[-1])+1)-69)/12)
# ezgi: ölçü başına (nota, vuruş); '-' sus
M = '''D4:1 F#4:1 A4:1|A4:2 A5:1|A5:1 -:1 F#5:1|F#5:1 -:1 D4:1|D4:1 F#4:1 A4:1|A4:2 A5:1|A5:1 -:1 G5:1|G5:1 -:1 C#4:1|C#4:1 E4:1 B4:1|B4:2 B5:1|B5:1 -:1 G5:1|G5:1 -:1 C#4:1|C#4:1 E4:1 B4:1|B4:2 B5:1|B5:1 -:1 F#5:1|F#5:1 -:1 D4:1|D4:1 F#4:1 A4:1|D5:2 D6:1|D6:1 -:1 A5:1|A5:1 -:1 D4:1|D4:1 F#4:1 A4:1|D5:2 D6:1|D6:1 -:1 B5:1|B5:1 -:1 E4:1|E4:1 G4:1 B4:1|B4:3|B4:1 G#4:1 A4:1|F#5:3|F#5:1 D5:1 F#4:1|F#4:2 E4:1|B4:2 A4:1|D4:2 D4:1'''.split('|')
AK = 'D D D D D D A A A A A A A A D D D D D D D D G G e e x d d A A D'.split()
UC = dict(D=('D', 'F#', 'A'), A=('A', 'C#', 'E'), G=('G', 'B', 'D'), e=('E', 'G', 'B'), x=('E', 'G#', 'D'), d=('A', 'D', 'F#')); BAS = dict(D='D', A='A', G='G', e='E', x='E', d='A')
# iki tur: birincisi yavaş açılır, ikincisi tam hız; sonda bitiş
olc = [('D4:1', None)]+[(M[i], AK[i]) for i in range(32)]+[(M[i], AK[i]) for i in range(31)]+[('D5:1 -:1 D4:1', 'D'), ('D4:3', 'D')]
def tempo(b): return 118+62*np.clip((b-1)/10, 0, 1)-(26 if b in (28, 29) else 0)-(24*np.clip((b-60)/4, 0, 1))
sure = [60/tempo(b) for b in range(len(olc))]; top = 60/118+sum(3*s for s in sure[1:])+1.6; N = int(top*SR); T = np.arange(N)/SR
F = np.zeros((3, N)); E = np.zeros((3, N)); ar = np.zeros(N); t0 = 0
def zarf(i0, i1, a, d, s, r):      # çipin zarfı: atak, düşüş, tutuş, bırakış
    n = i1-i0; k = np.arange(n)/SR; e = np.where(k < a, k/a, s+(1-s)*np.exp(-(k-a)/d)); m = int(r*4*SR); u = e[-1]*np.exp(-np.arange(m)/SR/r); return np.r_[e, u]
def koy(v, t, L, f, z):
    i0, i1 = int(t*SR), int((t+L)*SR); e = zarf(i0, i1, *z); j = min(N, i0+len(e)); F[v, i0:j] = f; E[v, i0:j] = e[:j-i0]
VUR = []
for b, (m, a) in enumerate(olc):
    q = sure[b]; t = t0
    for x in m.split():
        n, L = x.split(':'); L = float(L)*q
        if n != '-': yuk = int(n[-1]) >= 5; koy(0, t, L*(.55 if yuk and L < 1.5*q else .94), hz(n), (.004, .16, .30, .05) if yuk and L < 1.5*q else (.012, .5, .62, .07))
        t += L
    if a:
        koy(1, t0, q*.8, hz(BAS[a]+('2' if a in 'DdeGx' and BAS[a] != 'A' else '1').replace('1', '2')), (.003, .22, .35, .05))
        for v in (1, 2): VUR.append((t0+v*q, a, q))
    t0 += q*(3 if a else 1)
for t, a, q in VUR:      # üçüncü ses iki vuruşu çalar: tek sesle akor, saniyede 50 nota
    i0 = int(t*SR); koy(2, t, q*.42, 1., (.003, .12, .40, .035)); n = min(N-i0, int(q*.9*SR)); k = (np.arange(n)*50//SR) % 3; F[2, i0:i0+n] = np.array([hz(u+('4' if u[0] in 'CDEFG' else '3')) for u in UC[a]])[k]
def dalga(f, pw=None, tur='p'):
    p = np.cumsum(f)/SR; d = f/SR; x = p % 1
    def blep(x, d): d = np.maximum(d, 1e-9); y = np.zeros_like(x); m = x < d; u = x[m]/d[m]; y[m] = 2*u-u*u-1; m = x > 1-d; u = (x[m]-1)/d[m]; y[m] = u*u+2*u+1; return y
    if tur == 't': return 4*np.abs(x-.5)-1
    s = 2*x-1-blep(x, d)
    if tur == 's': return s
    y = (p+pw) % 1; return s-(2*y-1-blep(y, d))-(1-2*pw)*0
vib = 1+.0065*np.sin(2*np.pi*5.6*T)*np.clip(E[0]*1.4-.3, 0, 1); s0 = dalga(np.maximum(F[0], 1)*vib, .5-.30*np.abs(((T*.42) % 2)-1)*.9)*E[0]; s1 = (.75*dalga(np.maximum(F[1], 1), None, 's')+.4*dalga(np.maximum(F[1], 1), None, 't'))*E[1]; s2 = dalga(np.maximum(F[2], 1), np.full(N, .28))*E[2]
def suz(x, fc, q):      # çipin tek süzgeci: alçak geçiren, hafif çınlar
    y = np.zeros(N); lp = bp = 0.; g = 2*np.sin(np.pi*np.minimum(fc, 9000)/SR/2)
    for _ in range(0, 1): pass
    for i in range(N):
        for _ in (0, 1): lp += g[i]*bp; bp += g[i]*(x[i]-lp-q*bp)
        y[i] = lp
    return y
b_ = suz(s1, 260+1500*E[1]**2, .55); y = .50*s0+.95*b_+.30*s2; y = y-np.convolve(y, np.ones(1800)/1800, 'same'); y = np.tanh(y*1.1)
from scipy.signal import butter, sosfilt
y = sosfilt(butter(2, 11500, 'low', fs=SR, output='sos'), y); y[-int(.5*SR):] *= np.linspace(1, 0, int(.5*SR)); y *= .82/np.abs(y).max(); wavfile.write(sys.argv[1], SR, (y*32767).astype(np.int16)); print('sure %.1f sn, etkin %.3f' % (N/SR, np.sqrt((y**2).mean())))
