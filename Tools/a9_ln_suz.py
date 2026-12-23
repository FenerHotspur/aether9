# Işık haritası süzgeci: Cycles taneleri gider, gölge kenarları kalır. a9_ln_mesh.py çağırır.
def suz(A, UST, yol):
    import numpy as np, cv2
    dolu = (A.sum(2) > 1e-5).astype(np.float32); G = np.sqrt(np.clip(A, 0, UST)/UST).astype(np.float32)
    # ateş böcekleri: 3x3 ortancadan çok sapan tek noktalar
    M = cv2.medianBlur(G, 5); s = np.abs(G-M).max(2) > .10; G[s] = M[s]
    B = G
    for d, sc, ss in ((11, .10, 4), (15, .06, 6), (19, .035, 8)): B = cv2.bilateralFilter(B, d, sc, ss, borderType=cv2.BORDER_REPLICATE)
    B[dolu < .5] = 0
    for _ in range(6): b = cv2.dilate(B, np.ones((3, 3), np.uint8)); B[dolu < .5] = b[dolu < .5]
    # 8 bitte basamak görünmesin: çok hafif titretme
    N = np.random.default_rng(1).random(B.shape[:2], dtype=np.float32)[..., None]; K = np.clip(B*255+N, 0, 255).astype(np.uint8); cv2.imwrite(yol, K[::-1, :, ::-1])
