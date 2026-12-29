# Eddie 3: MetaHuman dışa aktarımından oyun modeli. a9_mh_yap.py'nin kalıbı kullanılır; fark: kısa kollu gri tamirci tulumu, kollar kendi derisi, kaş kartları, büyük yüz dokusu, deri kemer, kahverengi bot.
# python3 Tools/insan/ed_3_model.py <klasör .../A9_NN> <çıktı kökü> <yazı>
import sys, os
_R = '/home/claude/aether9/Tools/'; s = open(_R+'a9_mh_yap.py', encoding='utf-8').read()
def d(a, b, n=1):
    global s
    assert s.count(a) >= n, (s.count(a), a[:90]); s = s.replace(a, b)
# ---- kısa kol: kesim üst kolda; "kol" pazıdan parmağa kırık çizgiye uzaklıktır, gövde karışmaz
d("KESIM = [(J['hand_'+k_]-", """def yak(p, mr, yr):
    p = np.atleast_2d(np.asarray(p, float)); K_ = [J[a+'_'+mr] for a in ('upperarm', 'lowerarm', 'hand', 'middle_03')]; e = np.full(len(p), 1e9)
    for a, b in zip(K_[:-1], K_[1:]): v = b-a; t = np.clip(((p-a)@v)/(v@v), 0, 1); e = np.minimum(e, np.linalg.norm(p-(a+t[:, None]*v), axis=1))
    r = e < yr; return bool(r[0]) if len(r) == 1 else r
KOL = {k_: (J['upperarm_'+k_]+(J['lowerarm_'+k_]-J['upperarm_'+k_])*.74, (J['lowerarm_'+k_]-J['upperarm_'+k_])/np.linalg.norm(J['lowerarm_'+k_]-J['upperarm_'+k_])) for k_ in 'lr'}
KESIM = [(KOL[k_][0], KOL[k_][1], k_, 15.) for k_ in 'lr']+[(np.array([0, J['neck_01'][1], YAKA]), np.array([0, -.62, 1])/np.hypot(1, .62), None, 0)]
_eski = [(J['hand_'+k_]-""")
d("(np.linalg.norm(np.array(f.calc_center_median())-mr) < yr)", "yak(np.array(f.calc_center_median()), mr, yr)")
d("np.linalg.norm(np.array(f.calc_center_median())-mr) < yr", "yak(np.array(f.calc_center_median()), mr, yr)")
d("np.linalg.norm(np.array(e.verts[0].co)-mr) < yr", "yak(np.array(e.verts[0].co), mr, yr)")
i = s.index("b_ = bol(p); bl = "); j = s.index('\n', i); s = s[:i]+"b_ = bol(p); bl = np.max([np.where(yak(p, k_, 15.), (p-KOL[k_][0])@KOL[k_][1], -99) for k_ in 'lr'], axis=0)"+s[j:]
i = s.index("bb = bol(bed['P']); el = "); j = s.index("S = el[bed['T']].any(1)", i); s = s[:i]+"el = np.any([yak(bed['P'], k_, 15.) & (((bed['P']-KOL[k_][0])@KOL[k_][1]) > -7.) for k_ in 'lr'], axis=0); "+s[j:]
d("YAKA = J['neck_01'][2]+2.6", "YAKA = J['neck_01'][2]+4.4")      # ed4: yaka ağzı boynun dibine çıkar, omuzda açılmaz
# ---- renkler: gri iş tulumu, koyu dikiş, deri kemer, kahverengi bot
d("np.array([.150, .178, .235])", "np.array([.262, .270, .268])")
for a, b in (("(.075, .09, .12)", "(.120, .122, .120)"), ("(.42, .40, .36)", "(.215, .220, .217)"), ("(.21, .24, .30)", "(.300, .308, .305)"), ("(.09, .105, .14)", "(.215, .220, .217)"), ("(.24, .27, .33)", "(.345, .350, .345)"), ("(.45, .44, .42)", "(.10, .10, .098)")): d(a, b)
d("boya(((z > BEL) & (z < BEL+3.2) & govde)*.25, (.10, .12, .16))", "KM = np.clip(1.6-np.abs(z-BEL-1.6)*.75, 0, 1)*(np.abs(x) < 26)*(bl < -40); KM = np.clip(KM*4, 0, 1); boya(KM*.96, (.070, .034, .016)); h += KM*.30; boya(cz(np.abs(z-BEL-1.6)-1.75, .16)*KM*.7, (.16, .10, .055)); TK = on*np.clip((2.6-np.maximum(np.abs(x), np.abs(z-BEL-1.6)))*3, 0, 1); TK -= on*np.clip((1.8-np.maximum(np.abs(x), np.abs(z-BEL-1.6)))*3, 0, 1); boya(np.clip(TK, 0, 1), (.36, .33, .25)); h += np.clip(TK, 0, 1)*.25")
d("(.075, .068, .060)", "(.085, .040, .019)"); d("(.30, .27, .22)", "(.030, .026, .023)")
# fermuar değil düğme: 9 cm'de bir
d("fz = on & (z > J['pelvis'][2]-6) & govde; h += cz(x, .5)*.12*fz; boya(cz(x, .42)*fz, (.215, .220, .217)); h += cz(x, .5)*.05*np.sin(z*14)*fz;", "fz = on & (z > J['pelvis'][2]-6) & govde; DG = cz(np.hypot(x, ((z-BEL+4.5) % 9.)-4.5), .62)*fz*(np.abs(z-BEL-1.6) > 3.2); boya(DG*.9, (.09, .085, .075)); h += DG*.16;")
# yağ ve toz: önde, uylukta ve dizde; sebebi elini oraya silmesi
d("for b in ('calf_l', 'calf_r', 'lowerarm_l', 'lowerarm_r'):", "GR_ = sum(gurultu(p, f_, t_)*g_ for f_, t_, g_ in ((.35, 21, .5), (.8, 22, .32), (1.9, 23, .2), (4.3, 24, .13))); LK = np.clip(GR_*2.2+.28, 0, 1)**1.4; YR = (cz(np.linalg.norm(p-(J['thigh_l']*.55+J['calf_l']*.45+[3, -9, 0]), axis=1), 13)+cz(np.linalg.norm(p-(J['thigh_r']*.55+J['calf_r']*.45+[-3, -9, 0]), axis=1), 13)+.55*cz(np.linalg.norm(p-(J['spine_02']+[0, -14, 0]), axis=1), 11)+.7*cz(np.linalg.norm(p-J['calf_r'], axis=1), 9))*(~corap); boya(np.clip(LK*YR*.9, 0, .62), (.060, .052, .044)); boya(np.clip(cz(z-J['foot_l'][2]-6, 11)*(.35+.4*gurultu(p, .8, 23)), 0, .5)*(~corap), (.26, .21, .15))\nfor b in ('calf_l', 'calf_r'):")
d("YM = [yama(GX, GZ+7.8, 4.5, 1.12, 6/512, 2/256, 506/512, 126/256, 9, 3), yama(-GX, GZ+8.7, 2.5, 2.5, 0, 129/256, 126/512, 255/256, 6, 6)]", "YM = [yama(GX, GZ+7.8, 3.6, 1.0, 6/512, 2/256, 506/512, 126/256, 9, 3)]")
# paça botun üstüne düşer: ağzı bileğin altındadır (ed4: bilekte büzülüp şalvar gibi duruyordu)
d("AY = J['foot_l'][2]+3.5", "AY = J['foot_l'][2]-1.6"); d("[0, taban+4, J['foot_l'][2]+5, J['foot_l'][2]+9,", "[0, J['foot_l'][2]-3.2, J['foot_l'][2]-1.0, J['foot_l'][2]+6,")
# ---- iş pantolonu bol iner; cepler kalçada; dokuma deseni renge değil kabartmaya
d("[.9, .8, .7, 1.3, 1.7, 1.5, 1.4, 1.0, 1.1, 1.8, 1.1, .45]", "[.9, .8, 4.3, 4.5, 3.0, 2.5, 2.1, 1.9, 1.8, 1.7, .95, .45]")
d("kutu(s*(J['thigh_l'][0]+2.2), (J['thigh_l'][2]+J['calf_l'][2])/2+2, 5.0, 7.5, on*1.)", "kutu(s*(J['thigh_l'][0]+3.4), J['thigh_l'][2]-3, 4.6, 6.6, on*1., False)")
d("kutu(-J['calf_l'][0]*1.02, (J['calf_l'][2]+J['foot_l'][2])/2+4, 3.6, 5.5, on*1.)", "[kutu(s_*8.2, J['pelvis'][2]-6, 5.4, 6.2, arka*1., False) for s_ in (1, -1)]")
d("renk *= (1+.07*doku+.10*gurultu(p, .5, 8)+.10*kv)", "renk *= (1+.05*gurultu(p, 3.1, 9)+.10*gurultu(p, .5, 8)+.16*kv)")
d("*(.38 if tam else .55)", "*(.95 if tam else .55)")
# ---- yüz: tam doku ve kaş kartları
d("(('BC', 1024), ('N', 1024), ('SRMF', 512)): kucult(('T_Head_LOD5to7' if e == 'BC' and os.path.exists(K+'T_Head_LOD5to7_BC.png') else KF)+'_'+e", "(('BC', 2048), ('N', 2048), ('SRMF', 1024)): kucult(KF+'_'+e")
d("(('BC', 512), ('N', 512)): kucult('T_Body_'", "(('BC', 2048), ('N', 1024), ('SRMF', 512)): kucult('T_Body_'")
d("HED = 11000 if k.startswith('Hair') else 1500", "HED = 22000 if k.startswith('Hair') else 6000")
d("('T_Head', 'T_Head_LOD3', 'T_Head_LOD5to7')", "('T_Head', 'T_Head_LOD1', 'T_Head_LOD3', 'T_Head_LOD5to7')")
d("if n_ == 'Kirpik': continue", "if n_ == 'Kirpik': pass")
# ---- kulak: resme oturtulurken yana ve aşağı uzamıştı. Şakağın dışında kalan bölüm içeri yatırılır ve boyu kısalır; saç kartları kulağa değmez, onlar oynamaz
d("BOY = max(yuz['P'][:, 2]); J = {b: KEM[b][0] for b in KEM}", '''BOY = max(yuz['P'][:, 2]); J = {b: KEM[b][0] for b in KEM}
def kulak(P):
    P = P.copy(); gz = J['Goz_L'] if 'Goz_L' in J else None; ax = np.abs(P[:, 0]); GZ0 = gz[2]; X0 = 7.15; bol_ = (ax > X0-.6) & (P[:, 2] > GZ0-8.5) & (P[:, 2] < GZ0+3.5) & (P[:, 1] > gz[1]+4.); k_ = np.clip((ax-(X0-.6))/1.4, 0, 1)*bol_; k_ = k_*k_*(3-2*k_)
    if not bol_.any(): return P
    P[:, 0] = np.sign(P[:, 0])*(ax-k_*np.maximum(ax-X0, 0)*.46); mz = GZ0-1.4; P[:, 2] = P[:, 2]-k_*(P[:, 2]-mz)*np.where(P[:, 2] < mz, .24, .06); rapor['kulak'] = [int(bol_.sum()), float(ax[bol_].max()), float(np.abs(P[bol_, 0]).max())]; return P
yuz['P'] = kulak(yuz['P'])''')

# ---- ikinci tur (29 Aralık 03:00, oyundaki ilk kareden sonra): "pijama gibi düz"
d("R = 1024\n", "R = 2048\n"); d("olcek = np.clip(gaussian_filter(olcek, 2), .05, .6)", "olcek = np.clip(gaussian_filter(olcek, 3), .03, .6)")
d("boya(mans*.45, (.215, .220, .217)); ", ""); d("h += mans*.12*np.sin(bl*7)", "h += mans*.16"); d("boya(yk*.45, (.215, .220, .217)); h += yk*.10*np.sin(z*7)", "pass")
# ---- GERÇEK KUMAŞ (sahip, 29 Aralık 10:17: "omuzları ve tulum ne kadar şekilsiz"). Kalıp bol kesilir, kollar aşağıdayken bedenin üstüne düşürülür (kumas.py), sonra duruş pozuna geri alınır.
# Eskisi bedenin şişirilmiş haliydi: 3,6 cm'lik kapama boyunla omuzun arasını ve koltuk altını dolduruyordu, omuz bu yüzden düşük ve yuvarlaktı.
d("ust = kapali(np.maximum(f, zc-2-ZZ), 3.6)", "ust = kapali(np.maximum(f, zc-2-ZZ), 1.3)"); d("F_ = gaussian_filter(F_, 1.5)", "F_ = gaussian_filter(F_, 1.1)")
d("[.9, .8, 4.3, 4.5, 3.0, 2.5, 2.1, 1.9, 1.8, 1.7, .95, .45]", "[.9, .8, 4.3, 4.6, 3.6, 3.2, 2.9, 2.6, 2.6, 3.0, 1.5, .8]")
d("P = P if tam else P+n*", """def esit(g, boy=1.45):      # eşit gözlü ağ: kumaş her yerde aynı incelikte kırışır
    m = bpy.data.meshes.new('e'); m.from_pydata(np.asarray(g.vertices).tolist(), [], np.asarray(g.triangles).tolist()); o = bpy.data.objects.new('e', m); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = boy; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V = np.array([v.co[:] for v in e.vertices]); F_ = np.array([t.vertices[:] for t in e.loop_triangles]); bpy.data.objects.remove(o); r = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(V), o3d.utility.Vector3iVector(F_)); return r.filter_smooth_taubin(6)
P = P if tam else P+n*""")
d("g = g.simplify_quadric_decimation(9800 if tam else 7600); g.compute_vertex_normals()", "g = esit(g); g.compute_vertex_normals()")
d("P, T, n = np.asarray(g.vertices), np.asarray(g.triangles), np.asarray(g.vertex_normals)", """import importlib.util as _iu; _s = _iu.spec_from_file_location('kumas', '/home/claude/aether9/Tools/insan/kumas.py'); KM_ = _iu.module_from_spec(_s); _s.loader.exec_module(KM_)
P, T = np.asarray(g.vertices), np.asarray(g.triangles); _Q, P, _G, _E, KAGIR = KM_.dus(P, T, tara(P), (tam['P'], tam['T'], tam['W']), J, {b: (KEM[b][0], KEM[b][1]) for b in KEM if b in ANA}, J['spine_01'][2]+1, 110); KYER = P.copy(); g = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(P), o3d.utility.Vector3iVector(T)); g.compute_vertex_normals(); n = np.asarray(g.vertex_normals)
def kumas_agir(X):      # ağırlık kumaşın kendi ağırlığıdır: geri alma ile oyundaki eğilme aynı sayılarla yapılır
    d_, i_ = cKDTree(KYER).query(X, k=3); w_ = 1/(d_+.02)**2; M_ = (KAGIR[1][i_]*w_[..., None]).sum(1)/w_.sum(1)[:, None]; return [{KAGIR[0][k]: float(v) for k, v in enumerate(m) if v > .004} for m in M_]""")
d("TW = tara(TP);", "TW = kumas_agir(TP);"); d("for _ in range(6): Q_ = np.zeros_like(W_)", "for _ in range(0): Q_ = np.zeros_like(W_)")
d("P += n*(KS*kivrim(P)*(.95 if tam", """def kat(P, ince=1.):      # kumaşın gerildiği çizgiler: kat, iki dikişin arasında, gerilmenin yönünde uzanır
    y = np.zeros(len(P)); g1 = gurultu(P, .16, 31); g2 = gurultu(P, .42, 32); sirt = lambda f: (.5+.5*np.cos(f*6.2832))**1.7-.36
    def hat(a, b, gen, adim, guc, tur):
        nonlocal y
        a, b = np.asarray(a, float), np.asarray(b, float); u = b-a; L_ = np.linalg.norm(u); u /= L_; q = P-a; t = q@u; dik = q-t[:, None]*u; c = np.cross(u, [0, 1, 0]); c /= max(np.linalg.norm(c), 1e-6); e = np.exp(-(np.linalg.norm(dik, axis=1)/gen)**2)*np.clip(t/(L_*.25)+.35, 0, 1)*np.clip((L_-t)/(L_*.45)+.1, 0, 1)
        y += guc*e*sirt((q@c)/adim*ince+g1*.9+g2*.25+tur+t/L_*.35)
    Z = lambda b: J[b][2]; BL = Z('spine_01')+1
    for s_ in (1, -1):
        ka = 'l' if s_ > 0 else 'r'; kx = J['upperarm_'+ka]
        for on_ in (-1, 1):
            hat([kx[0]*.80, kx[1]+on_*7, kx[2]-8], [s_*3.5, on_*11, BL+10], 7., 3.4, .62, .2*s_)                    # koltuk altından bele
            hat([kx[0]*.86, kx[1]+on_*5, kx[2]-5], [kx[0]*1.45, kx[1]+on_*3, kx[2]-15], 6., 3.0, .50, .4)                # kolun dibi
            hat([s_*1.0, on_*9, Z('pelvis')-10], [s_*17, on_*7, Z('pelvis')+3], 5.5, 3.1, .55, .1)                       # kasıktan kalçaya
            hat([s_*3.0, on_*8, Z('pelvis')-13], [J['calf_'+ka][0]*1.25, on_*8, Z('calf_'+ka)+13], 5., 3.6, .45, .6)
        bz = P[:, 2]; bc = (np.sign(P[:, 0]) == s_); q = P-J['calf_'+ka]; ac = np.arctan2(q[:, 0], -q[:, 1])
        y += bc*.34*np.exp(-((q[:, 2]+3)/7.)**2)*sirt((q[:, 2]+2.2*np.cos(ac)*np.sign(q[:, 1]))/3.7*ince+g1*1.2+g2*.3)*(np.abs(bz-Z('calf_'+ka)) < 22)      # diz: arkada toplanır
        f = P-J['foot_'+ka]; y += bc*.40*np.clip((f[:, 2]+1.5)/3., 0, 1)*np.clip((15-f[:, 2])/9., 0, 1)*sirt((f[:, 2]+1.6*np.sin(np.arctan2(f[:, 0], -f[:, 1])+g1*2))/4.1*ince+g1*1.3)      # paça botun üstünde yığılır
    a_ = np.arctan2(P[:, 0], -P[:, 1]); gv = np.abs(P[:, 0]) < 24; dz = P[:, 2]-BL-3.2
    y += gv*(.42*np.exp(-((dz-3.2)/4.2)**2)+.34*np.exp(-((dz+7)/3.6)**2))*sirt(a_*2.35*ince+g1*.7+g2*.35)*(np.linalg.norm(P-J['hand_l'], axis=1) > 14)*(np.linalg.norm(P-J['hand_r'], axis=1) > 14)      # kemerin üstünde ve altında büzgü
    return y
_bl = J['spine_01'][2]+1; _gv = (np.abs(P[:, 0]) < 24)*(np.linalg.norm(P-J['hand_l'], axis=1) > 14)*(np.linalg.norm(P-J['hand_r'], axis=1) > 14); _dz = P[:, 2]-_bl
P += 0*n*(_gv*(1.0*np.exp(-((_dz-7.5)/4.0)**2)-.55*np.exp(-((_dz-1.6)/2.2)**2)+.35*np.exp(-((_dz+5)/3.5)**2)))[:, None]      # kemer beli sıkar, tulum üstünden taşar
P += 0*n*(np.clip(.25+KS, 0, 1)*kat(P)*(P[:, 2] > J['foot_l'][2]-1.4))[:, None]
P += 0*n*(KS*kivrim(P)*(.55 if tam""")
d("h += np.where(corap, 0, kv*.42);", "h += np.where(corap, 0, kv*.13+kat(p, 1.9)*.10+kat(p+[.7, .3, .5], 3.1)*.06);")
# yaka: gömlek yakası gibi devrik iki kanat, önde açık; tulumun yüzeyinde yürünerek kurulur, boyu ve ucu ölçülüdür
d("astar() if tam else", """def devrik():
    import bmesh
    sc_ = o3d.t.geometry.RaycastingScene(); sc_.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(P), o3d.utility.Vector3iVector(T))))
    def otur(q):
        c_ = sc_.compute_closest_points(o3d.core.Tensor(np.asarray(q, np.float32)[None])); return c_['points'].numpy()[0].astype(float), c_['primitive_normals'].numpy()[0].astype(float)
    b = bmesh.from_edit_mesh(o.data); NA, NB = 46, 8; S_ = []; ny_ = J['neck_01'][1]
    for i in range(NA):
        th = np.radians(9+342*i/(NA-1)); d_ = np.array([np.sin(th), -np.cos(th), 0.]); r_ = BR+.2
        for _ in range(40):      # yaka ağzının yarıçapı kesik çizgiden bulunur
            q = np.array([BM[0]+d_[0]*r_, BM[1]+d_[1]*r_, 0.]); q[2] = YAKA+.62*(q[1]-ny_)-.5; c_, _n = otur(q)
            if np.linalg.norm(c_-q) < .25: break
            r_ += .15
        # yaka iki parçadır: boynu saran dik bant ve üst kenarından geri katlanıp omuza inen kanat (ed2: katlanma omuzdaydı, pelerin gibi yayılıyordu)
        on_ = np.exp(-(min(th, 2*np.pi-th)/.40)**2); uc_ = max(0., 1-(min(th, 2*np.pi-th)-np.radians(9))/.85); yan = np.sign(np.sin(th))*on_*.62; g_ = d_+np.array([yan, 0, -.35-.7*on_]); g_ /= np.linalg.norm(g_); rc_ = np.linalg.norm(c_[:2]-BM); rn_ = .15*rc_+.85*(BR+.30-.40*(1-on_)); boy_ = 1.55-1.25*on_
        tp_ = np.array([BM[0]+d_[0]*rn_, BM[1]+d_[1]*rn_, c_[2]+boy_]); q = c_.copy(); L_ = 1.5+2.9*uc_
        for k in range(6): _c, m_ = otur(q); m_ = m_ if m_@d_ > -.2 else -m_; t_ = g_-m_*(g_@m_); t_ /= max(np.linalg.norm(t_), 1e-6); q, m_ = otur(_c+t_*L_/6)
        m_ = m_ if m_@d_ > -.2 else -m_; dis_ = tp_+d_*.30; son_ = q+m_*.36; sat = [tp_-d_*.10-[0, 0, .6], tp_+d_*.16+[0, 0, .16]]
        for k in range(1, NB):
            f_ = (k-1)/(NB-2); p_ = dis_*(1-f_)+son_*f_+(d_*.16+np.array([0, 0, .10]))*np.sin(np.pi*f_)*(1-.6*f_); c2, m2 = otur(p_); m2 = m2 if m2@d_ > -.2 else -m2; u_ = (p_-c2)@m2
            sat.append(p_ if u_ > .33 or f_ < .15 else p_+m2*(.33-u_))
        sat.append(son_-m_*.20); S_.append(sat)
    S_ = np.array(S_)
    for _ in range(2): S_[1:-1] = .5*S_[1:-1]+.25*(S_[:-2]+S_[2:])      # kanat kırışmadan döner
    uc = [S_[0].copy(), S_[-1].copy()]
    for e_, kk in ((0, 0), (1, -1)):
        for k in range(2, S_.shape[1]): c_, m_ = otur(S_[kk][k]); uc[e_][k] = c_+(S_[kk][k]-c_)*.1
    G_ = np.concatenate([uc[0][None], S_, uc[1][None]]); V_ = [[b.verts.new(Vector(q)) for q in r_] for r_ in G_]
    for i in range(len(V_)-1):
        for k in range(len(V_[0])-1): b.faces.new((V_[i][k], V_[i+1][k], V_[i+1][k+1], V_[i][k+1]))
    bmesh.update_edit_mesh(o.data); sik = lambda A, ax, m: np.concatenate([np.take(A, range(A.shape[ax]-1), ax)*(1-w)+np.take(A, range(1, A.shape[ax]), ax)*w for w in np.arange(m)/m]+[np.take(A, [A.shape[ax]-1], ax)], ax); globals()['YUZEY9'] = sik(sik(S_, 0, 10), 1, 5).reshape(-1, 3); globals()['DEVRIK'] = sik(sik(S_[:, 2:-1], 0, 8), 1, 4).reshape(-1, 3); globals()['DUCU'] = np.concatenate([sik(S_[:, -2], 0, 10), sik(S_[0, 2:-1], 0, 8), sik(S_[-1, 2:-1], 0, 8)]); globals()['GOVSC'] = sc_
_a = astar
def astar(): _a(); devrik()
astar() if tam else""")
d("uzat(E_, lambda q: ic_(q, .1 if mr is None else .75)-no*(5. if mr is None else 2.6))", "uzat(E_, lambda q: ic_(q, .1 if mr is None else (.75 if no[2] > .5 else .95))-no*(5. if mr is None else 2.6 if no[2] > .5 else 1.7))")      # kol ağzının iç yüzü kısa ve içeride: uzunu kumaşı deliyor, gölgede kaldığı için koyu yırtık gibi görünüyordu (ed7)
# yakanın kendisi biraz açık, kenarı dikişli; altındaki kumaşa gölgesi düşer
d("sakla = lambda A: A.reshape(R, R, -1)", """_u, _i = cKDTree(DEVRIK).query(p, distance_upper_bound=4.); _m = _u < 2.6; _g = np.zeros(len(p)); _g[_m] = GOVSC.compute_distance(o3d.core.Tensor(p[_m].astype(np.float32))).numpy(); YK_ = cKDTree(YUZEY9).query(p, distance_upper_bound=.5)[0] < .17; _k, _ = cKDTree(np.concatenate([DUCU]+[DUCU+(np.roll(DUCU, -1, 0)-DUCU)*w_ for w_ in ()])).query(p, distance_upper_bound=6.); _k = np.minimum(_k, 9)
h[YK_] = 0; boya(YK_*.35, (.30, .308, .304)); boya(cz(_k-1.0, .5)*YK_*.30, (.13, .135, .132)); _vz = p[:, 2]-(YAKA-13.2); FN_ = np.clip((np.clip(_vz, 0, 99)*.80+.9-np.abs(p[:, 0]-BM[0]))*2.5, 0, 1)*(_vz > 0)*(p[:, 1] < J['neck_01'][1]-1)*(~YK_)*(p[:, 2] < YAKA+3); h[:] = h*(1-FN_)+FN_*.05*np.sin(p[:, 0]*9); boya(FN_, (.52, .51, .47)); boya(FN_*np.clip(1-_vz*.10, 0, .5), (.20, .19, .17))
boya(np.clip(1.25-_u/1.9, 0, 1)*(_m & ~YK_)*.62, (.075, .078, .078))
for s_ in 'lr':      # koltuk altının dibi loştur
    _a = J['upperarm_'+s_]; _q = p-(_a+np.array([-np.sign(_a[0])*1.5, 0, -9.])); boya(.42*np.exp(-(np.linalg.norm(_q*[1., .55, .8], axis=1)/4.2)**2), (.075, .078, .080))
sakla = lambda A: A.reshape(R, R, -1)""")
# ---- saç: kartların gerçek tel deseni CardsAtlas'ın ilk kanalıdır (tel kapsaması); RootUVSeedCoverage uzaktaki kabuk modelinindir. Eski mürettebatın saçı bu yüzden takke gibiydi
d("HED = 22000 if k.startswith('Hair') else 6000", "HED = 34000 if k.startswith('Hair') else 6000")
d("f = glob.glob(K+k+'*RootUVSeedCoverage.png')", "f = []; _q = glob.glob(K+k+'*CardsAtlas_Attribute.png'); sac_tel(_q[0], DD+'T_%s_%s.png' % (AD, k.split('_')[0])) if _q else None")
d("for k in SAC:\n", """def sac_tel(kay, yol):
    A_ = np.asarray(Image.open(kay).convert('RGB'), float)/255; t_ = A_[..., 0]; kal = np.maximum(t_, np.roll(t_, 1, 1)*.92); a_ = np.clip(np.maximum(kal, gaussian_filter(t_, (3, 1.1))*1.9), 0, 1); r_ = np.random.default_rng(5); to = gaussian_filter(r_.random(t_.shape[1]), 1.2); to = (to-to.min())/(to.max()-to.min()); B_ = np.clip(.25+.55*to[None, :]+.35*(A_[..., 2]-.5)*(t_ > .2), 0, 1)
    Image.fromarray((np.dstack([A_[..., 1], A_[..., 2], B_, a_])*255).astype(np.uint8)).save(yol)
for k in SAC:
""")
d('ir*2.1+8', 'ir*1.55+6')
sys.argv[0] = 'ed_3'; exec(compile(s, 'ed_3_model', 'exec'), globals())
