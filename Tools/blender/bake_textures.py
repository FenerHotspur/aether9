# Aether9 - UE5 dis govde dokulari.
#  T_A9_MLI_N   : kirisik MLI folyo NORMAL haritasi - Blender'da yuksek poligonlu (512x512) dosenebilir
#                 kirisik geometriden Cycles "Selected to Active" ile duz yuzeye BAKE edilir.
#  T_A9_MLI_M   : maske (R yukseklik, G kirisik oyugu/kavite, B faset degiskenligi) - ayni yukseklik alanindan
#  T_A9_Alu_N   : alüminyum fircalama + cizik normal haritasi (dosenebilir)
#  T_A9_Alu_M   : maske (R puruzluluk degiskeni, G leke/el izi, B cizik)
# Kullanim: python bake_textures.py <cikis> [boyut]
import sys, os, math
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/a9tex"
RES = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1969)

def periodic_noise(n, freq_lo, freq_hi, power=1.0):
    """FFT ile bant sinirli periyodik (dosenebilir) gurultu, [-1,1]."""
    w = rng.standard_normal((n, n))
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(n)[:, None]*n; fx = np.fft.fftfreq(n)[None, :]*n
    r = np.sqrt(fx**2 + fy**2)
    mask = ((r >= freq_lo) & (r <= freq_hi)) / np.maximum(r, 1)**power
    h = np.real(np.fft.ifft2(F*mask))
    return h / (np.abs(h).max() + 1e-9)

def periodic_worley(n, cells):
    """Sarmali (wrap) Worley: F2-F1 (kirisik cizgileri) ve en yakin hucre kimligi."""
    pts = rng.random((cells, 2))
    ids = rng.random(cells)
    ys, xs = np.mgrid[0:n, 0:n] / n
    f1 = np.full((n, n), 9.0); f2 = np.full((n, n), 9.0); cid = np.zeros((n, n))
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xs - px); dx = np.minimum(dx, 1 - dx)
        dy = np.abs(ys - py); dy = np.minimum(dy, 1 - dy)
        d = np.sqrt(dx*dx + dy*dy)
        m1 = d < f1
        f2 = np.where(m1, f1, np.minimum(f2, d)); cid = np.where(m1, ids[i], cid); f1 = np.where(m1, d, f1)
    return f2 - f1, cid, pts, ids

def facet_height(n, cells, amp):
    """Fasetli kirisiklik: her hucre rastgele egimli duzlem; kenarlarda yumusak birlesim (surekli)."""
    edge, cid, pts, ids = periodic_worley(n, cells)
    ys, xs = np.mgrid[0:n, 0:n] / n
    gx = np.cos(cid*2*np.pi*7.3); gy = np.sin(cid*2*np.pi*7.3)
    h = np.zeros((n, n))
    # duzlem yuksekligi hucre merkezine gore: h = g . (p - c); merkez = kimlikten geri bul
    cx = np.zeros((n, n)); cy = np.zeros((n, n))
    for (px, py), idv in zip(pts, ids):
        m = cid == idv; cx[m] = px; cy[m] = py
    dx = xs - cx; dx -= np.round(dx); dy = ys - cy; dy -= np.round(dy)
    h = (gx*dx + gy*dy)*cells**0.5
    crease = np.clip(edge*cells**0.5*3.0, 0, 1)
    h = h*crease**0.5          # kenarda sifira yaklasir -> kesintisiz katlar
    return h*amp, 1 - crease, cid

def save_png(path, arr, mode):
    from PIL import Image
    if mode == "RGB":
        img = Image.fromarray(np.clip(arr*255 + 0.5, 0, 255).astype(np.uint8), "RGB")
    img.save(path)

def mli_height(n):
    h1, cav1, cid1 = facet_height(n, 70, 1.0)
    h2, cav2, cid2 = facet_height(n, 260, 0.45)
    ridge = 1 - np.abs(periodic_noise(n, 6, 22, 0.6))
    fine = periodic_noise(n, 40, 140, 0.3)
    h = h1 + h2 + 0.35*ridge**3 + 0.06*fine
    h = (h - h.min()) / (h.max() - h.min())
    cav = np.clip(0.6*cav1 + 0.4*cav2, 0, 1)
    return h, cav, (0.6*cid1 + 0.4*cid2)

def normal_from_height(h, strength):
    gy, gx = np.gradient(np.pad(h, 1, mode="wrap"))
    gx = gx[1:-1, 1:-1]; gy = gy[1:-1, 1:-1]
    n = np.dstack([-gx*strength, gy*strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n*0.5 + 0.5

def blender_bake_normal(h, size_m, out_png, res):
    """Yuksek poligon (yukseklik alanindan) -> dusuk poligon duz duzlem, Cycles normal bake (tangent uzayi)."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    n = h.shape[0]; step = max(1, n // 512); hs = h[::step, ::step]; m = hs.shape[0]
    amp = 0.018   # kirisik genligi (m) - 1 m dosemede
    xs = np.linspace(0, size_m, m); ys = np.linspace(0, size_m, m)
    X, Y = np.meshgrid(xs, ys)
    verts = np.dstack([X, Y, hs*amp]).reshape(-1, 3)
    faces = [(j*m + i, j*m + i + 1, (j+1)*m + i + 1, (j+1)*m + i) for j in range(m-1) for i in range(m-1)]
    me = bpy.data.meshes.new("hp"); me.from_pydata(verts.tolist(), [], faces); me.update()
    hp = bpy.data.objects.new("MLI_Yuksek", me); bpy.context.scene.collection.objects.link(hp)
    for p in me.polygons: p.use_smooth = True
    lpme = bpy.data.meshes.new("lp")
    lpme.from_pydata([(0,0,0.009),(size_m,0,0.009),(size_m,size_m,0.009),(0,size_m,0.009)], [], [(0,1,2,3)])
    uv = lpme.uv_layers.new(name="UV")
    for li, (u, v) in zip(range(4), [(0,0),(1,0),(1,1),(0,1)]): uv.data[li].uv = (u, v)
    lp = bpy.data.objects.new("MLI_Dusuk", lpme); bpy.context.scene.collection.objects.link(lp)
    img = bpy.data.images.new("T_A9_MLI_N", res, res, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new("bake")
    try: mat.use_nodes = True
    except Exception: pass
    tn = mat.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = img; mat.node_tree.nodes.active = tn
    lp.data.materials.append(mat)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
    sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = 0.03; sc.render.bake.max_ray_distance = 0.06
    sc.render.bake.normal_space = 'TANGENT'
    for o in sc.objects: o.select_set(False)
    hp.select_set(True); lp.select_set(True); bpy.context.view_layer.objects.active = lp
    bpy.ops.object.bake(type='NORMAL', margin=4)
    img.filepath_raw = out_png; img.file_format = 'PNG'; img.save()
    return out_png

if __name__ == "__main__":
    n = 1024
    h, cav, facet = mli_height(n)
    # maske (R yukseklik, G kavite, B faset)
    save_png(os.path.join(OUT, "T_A9_MLI_M.png"), np.dstack([h, 1 - 0.85*cav, (facet - facet.min())/(np.ptp(facet)+1e-9)]), "RGB")
    # gercek Blender bake (yuksek -> dusuk); bpy yoksa numpy yedegi
    try:
        hb = np.kron(h, np.ones((2, 2))) if RES > n else h
        blender_bake_normal(hb, 1.0, os.path.join(OUT, "T_A9_MLI_N.png"), RES)
        print("BAKE_OK Blender Cycles normal bake", RES, flush=True)
    except Exception as e:
        print("BAKE_YEDEK", e, flush=True)
        save_png(os.path.join(OUT, "T_A9_MLI_N.png"), normal_from_height(h, 18.0), "RGB")
    # aluminyum: fircalama (tek yonlu) + cizikler + leke
    m = 1024
    brush = np.repeat(periodic_noise(m, 80, 400, 0.2)[:, :1], m, axis=1)*0.6 + periodic_noise(m, 200, 500, 0.0)*0.15
    sc = np.zeros((m, m))
    for _ in range(180):
        y0, x0 = rng.integers(0, m, 2); L = rng.integers(20, 160); a = rng.uniform(0, np.pi)
        t = np.arange(L); yy = (y0 + t*np.sin(a)).astype(int) % m; xx = (x0 + t*np.cos(a)).astype(int) % m
        sc[yy, xx] = 1.0
    smudge = (periodic_noise(m, 2, 10, 1.0) + 1)/2
    ha = brush*0.5 - sc*0.6
    save_png(os.path.join(OUT, "T_A9_Alu_N.png"), normal_from_height(ha, 3.0), "RGB")
    save_png(os.path.join(OUT, "T_A9_Alu_M.png"), np.dstack([(brush - brush.min())/np.ptp(brush), smudge, sc]), "RGB")
    print("DOKULAR_TAMAM", OUT, flush=True)
