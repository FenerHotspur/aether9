# Aether-9: kokpit iç ortam örtülmesini (AO) pişirir.
# Tüm kokpit parçaları gerçek yerleşimleriyle (UE'den yerlesim.json) araç uzayında kurulur;
# her köşe noktasından kosinüs ağırlıklı ışınlar atılır. Kabinden kaçan ışın oranı = gökyüzü
# görünürlüğü. Sonuç köşe rengine yazılır ve materyalde AO olarak kullanılır: gökyüzü ışığı
# kabine sızmaz, pencereye bakan yüzeyler doğal biçimde aydınlanır. Çalışma anı maliyeti sıfır.
import json, math
import numpy as np, trimesh

RAYS = 64
BIAS = 0.08          # cm, kendine çarpmayı önler
SUBDIV_CM = 22.0     # büyük yüzeyler bu boydan küçük üçgenlere bölünür (AO çözünürlüğü)
GAIN = 2.4          # pencereden görülen gökyüzü
BOUNCE = 0.11        # kabin içi sekme ışığı tabanı (yakın çevre örtülmesiyle ölçeklenir)
NEAR_CM = 30.0       # yakın örtülme yarıçapı
BIG = {"SM_A9_Zemin", "SM_A9_Tavan", "SM_A9_ArkaDuvar", "SM_A9_SolDuvar", "SM_A9_SagDuvar", "SM_A9_OnAlt",
       "SM_A9_OnUst", "SM_A9_OnSol", "SM_A9_OnSag", "SM_A9_AnaPanel", "SM_A9_YanKonsol", "SM_A9_TavanPaneli",
       "SM_A9_SalterRafi", "SM_A9_KoltukOturak", "SM_A9_KoltukSirt", "SM_A9_PencereCerceve"}

def rot_matrix(p, y, r):
    """UE FRotationMatrix: sütunlar X, Y, Z eksenleri."""
    P, Y, R = map(math.radians, (p, y, r))
    SP, CP, SY, CY, SR, CR = math.sin(P), math.cos(P), math.sin(Y), math.cos(Y), math.sin(R), math.cos(R)
    X = [CP * CY, CP * SY, SP]
    Yx = [SR * SP * CY - CR * SY, SR * SP * SY + CR * CY, -SR * CP]
    Z = [-(CR * SP * CY + SR * SY), CY * SR - CR * SP * SY, CR * CP]
    return np.array([X, Yx, Z], float).T

def subdivide_part(p, max_edge):
    v, f = p.v, p.f
    attrs = {"n": p.n, "uv": p.uv}
    for _ in range(6):
        tri = v[f]
        e = np.max(np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2), axis=1)
        idx = np.nonzero(e > max_edge)[0]
        if len(idx) == 0:
            break
        v, f, attrs = trimesh.remesh.subdivide(v, f, face_index=idx, vertex_attributes=attrs)
    n = attrs["n"]; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    p.v, p.f, p.n, p.uv = v, f, n, attrs["uv"]
    return p

def hemisphere(n, k, rng):
    """n (N,3) normalleri etrafında kosinüs ağırlıklı k yön -> (N,k,3)."""
    u1, u2 = rng.random((len(n), k)), rng.random((len(n), k))
    r, th = np.sqrt(u1), 2 * np.pi * u2
    local = np.stack([r * np.cos(th), r * np.sin(th), np.sqrt(1 - u1)], axis=2)
    a = np.where(np.abs(n[:, :1]) < 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    t = np.cross(n, a); t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(n, t)
    return local[..., :1] * t[:, None] + local[..., 1:2] * b[:, None] + local[..., 2:3] * n[:, None]

def bake(PARTS, layout_path, dsky_keys, key_local):
    layout = [e for e in json.load(open(layout_path)) if e["mesh"] != "SM_A9_DSKY_Tus"]
    # DSKY tuşlarını gövde dönüşümünden türet
    for e in [e for e in layout if e["mesh"] == "SM_A9_DSKY_Govde"]:
        R = rot_matrix(*e["rot_pyr"])
        for lab, row, col in dsky_keys:
            loc = np.array(e["loc"]) + R @ np.array(key_local(row, col))
            layout.append({"mesh": "SM_A9_DSKY_TekTus", "loc": loc.tolist(), "rot_pyr": e["rot_pyr"], "scale": [1, 1, 1]})
    for name in BIG:
        if name in PARTS:
            subdivide_part(PARTS[name], SUBDIV_CM)
    inst = {}
    for e in layout:
        if e["mesh"] in PARTS:
            inst.setdefault(e["mesh"], []).append((np.array(e["loc"]), rot_matrix(*e["rot_pyr"]) * np.array(e["scale"])))
    # sahne
    V, F, off = [], [], 0
    for name, lst in inst.items():
        p = PARTS[name]
        for loc, R in lst:
            V.append(p.v @ R.T + loc); F.append(p.f + off); off += len(p.v)
    scene = trimesh.Trimesh(np.vstack(V), np.vstack(F), process=False)
    rt = trimesh.ray.ray_pyembree.RayMeshIntersector(scene)
    rng = np.random.default_rng(9)
    AO = {}
    for name, lst in inst.items():
        p = PARTS[name]
        acc = np.zeros(len(p.v))
        for loc, R in lst:
            pw = p.v @ R.T + loc
            nw = p.n @ R.T; nw /= np.maximum(np.linalg.norm(nw, axis=1, keepdims=True), 1e-9)
            d = hemisphere(nw, RAYS, rng).reshape(-1, 3)
            o = np.repeat(pw + nw * BIAS, RAYS, axis=0)
            locs, ridx, _ = rt.intersects_location(o, d, multiple_hits=False)
            dist = np.full(len(o), np.inf)
            dist[ridx] = np.linalg.norm(locs - o[ridx], axis=1)
            dist = dist.reshape(len(p.v), RAYS)
            sky = np.isinf(dist).mean(axis=1)                       # kabinden kaçan
            near = 1.0 - (dist < NEAR_CM).mean(axis=1)               # yakın engelsizlik
            acc += np.clip(BOUNCE * near + sky * GAIN, 0.0, 1.0)
        AO[name] = acc / len(lst)
        print("  AO %-24s %5d köşe x %d örnek  ort %.3f  min %.3f  max %.3f" % (name, len(p.v), len(lst), AO[name].mean(), AO[name].min(), AO[name].max()))
    return AO
