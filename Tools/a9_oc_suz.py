# Küçük ve loş odanın ışık haritası süzgeci: az örnekli Cycles taneleri (ateş böcekleri) göreli eşikle ayıklanır, gölge kenarı kalır.
#   python3 Tools/a9_oc_suz.py ham.npy cikti.png
def suz2(A, UST, yol):
    import numpy as np, cv2
    dolu = (A.sum(2) > 1e-5).astype(np.uint8); G = np.sqrt(np.clip(A, 0, UST)/UST).astype(np.float32)
    def doldur(B, n):   # boş yerleri komşusuyla: ada kenarı süzgece karışmasın
        B = B.copy(); d = dolu.copy()
        for _ in range(n): b = cv2.dilate(B, np.ones((3, 3), np.uint8)); e = cv2.dilate(d, np.ones((3, 3), np.uint8)); m = (d == 0) & (e == 1); B[m] = b[m]; d = e
        return B
    G[dolu == 0] = 0; G = doldur(G, 5)
    for esik in (.16, .10, .07):
        M = np.dstack([cv2.medianBlur(G[..., c], 5) for c in range(3)]); L = M.max(2); s = np.abs(G-M).max(2) > np.maximum(.012, esik*L); G[s] = M[s]
    B = G
    for d, sc, ss in ((9, .05, 3), (15, .04, 6), (21, .028, 9)): B = cv2.bilateralFilter(B, d, sc, ss, borderType=cv2.BORDER_REPLICATE)
    N = np.random.default_rng(1).random(B.shape[:2], dtype=np.float32)[..., None]; cv2.imwrite(yol, np.clip(B*255+N, 0, 255).astype(np.uint8)[::-1, :, ::-1])
if __name__ == '__main__' and 'bpy' not in globals():
    import sys, numpy as np; suz2(np.load(sys.argv[1]), 4., sys.argv[2])
