# UE koordinatlarında (cm, X ileri, Y sağ, Z yukarı) üretilen üçgen meshleri GLB'ye yazar.
import os
import numpy as np, trimesh

# UE -> glTF eksen eşlemesi (kalibrasyonla doğrulanır). Satır i: glTF ekseni i = M[i] · UE
# Kalibrasyonla ölçüldü (2026-12-04): UE5.8 Interchange glTF -> glTF (x, y, z) = UE (X, Z, Y)
M = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=float)

def set_mapping(m):
    global M
    M = np.array(m, dtype=float)

def write_glb(path, verts_cm, faces, normals, uvs, colors=None):
    v = (np.asarray(verts_cm, float) @ M.T) / 100.0
    n = np.asarray(normals, float) @ M.T
    f = np.asarray(faces, int)
    if np.linalg.det(M) < 0:      # el değişimi: sarım yönünü koru
        f = f[:, ::-1]
    mat = trimesh.visual.material.PBRMaterial(baseColorFactor=[180, 180, 180, 255], metallicFactor=0.0, roughnessFactor=0.6)
    vis = trimesh.visual.TextureVisuals(uv=np.asarray(uvs, float), material=mat)
    m = trimesh.Trimesh(vertices=v, faces=f, vertex_normals=n, visual=vis, process=False)
    if colors is not None:
        m.visual.vertex_attributes["color"] = np.asarray(colors, float)
    data = trimesh.exchange.gltf.export_glb(trimesh.Scene(m), include_normals=True)
    with open(path, "wb") as fh:
        fh.write(data)


def write_glb_vc(path, verts_cm, faces, normals, uvs, colors=None, base_color=(0.7, 0.7, 0.7, 1.0)):
    """trimesh'siz GLB yazıcı: POSITION, NORMAL, TEXCOORD_0 ve isteğe bağlı COLOR_0 (RGBA float).
    UV, trimesh kuralındadır (v=1 üst); glTF'ye 1-v olarak yazılır."""
    import json, struct
    v = ((np.asarray(verts_cm, float) @ M.T) / 100.0).astype(np.float32)
    n = (np.asarray(normals, float) @ M.T)
    n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype(np.float32)
    uv = np.asarray(uvs, float).copy(); uv[:, 1] = 1.0 - uv[:, 1]; uv = uv.astype(np.float32)
    f = np.asarray(faces, np.uint32)
    if np.linalg.det(M) < 0:
        f = f[:, ::-1].copy()
    chunks, views, accs = [], [], []
    def add(arr, comp, typ, target=None, minmax=False):
        data = np.ascontiguousarray(arr).tobytes()
        off = sum(len(c) for c in chunks)
        chunks.append(data + b"\0" * ((4 - len(data) % 4) % 4))
        view = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target: view["target"] = target
        views.append(view)
        acc = {"bufferView": len(views) - 1, "componentType": comp, "count": int(arr.shape[0]), "type": typ}
        if minmax:
            acc["min"] = arr.min(axis=0).tolist(); acc["max"] = arr.max(axis=0).tolist()
        accs.append(acc)
        return len(accs) - 1
    attrs = {"POSITION": add(v, 5126, "VEC3", 34962, True), "NORMAL": add(n, 5126, "VEC3", 34962),
             "TEXCOORD_0": add(uv, 5126, "VEC2", 34962)}
    if colors is not None:
        attrs["COLOR_0"] = add(np.asarray(colors, np.float32), 5126, "VEC4", 34962)
    idx = add(f.reshape(-1), 5125, "SCALAR", 34963)
    blob = b"".join(chunks)
    gltf = {"asset": {"version": "2.0", "generator": "Aether9 meshgen"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": os.path.splitext(os.path.basename(path))[0]}],
            "meshes": [{"name": os.path.splitext(os.path.basename(path))[0],
                        "primitives": [{"attributes": attrs, "indices": idx, "material": 0, "mode": 4}]}],
            "materials": [{"name": "M_Gen", "pbrMetallicRoughness": {"baseColorFactor": list(base_color), "metallicFactor": 0.0, "roughnessFactor": 0.6}}],
            "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs}
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A)); fh.write(js)
        fh.write(struct.pack("<II", len(blob), 0x004E4942)); fh.write(blob)
