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
KESIM = [(KOL[k_][0], KOL[k_][1], k_, 15.) for k_ in 'lr']+[(np.array([0, J['neck_01'][1], YAKA]), np.array([0, -.22, 1])/np.hypot(1, .22), None, 0)]
_eski = [(J['hand_'+k_]-""")
d("(np.linalg.norm(np.array(f.calc_center_median())-mr) < yr)", "yak(np.array(f.calc_center_median()), mr, yr)")
d("np.linalg.norm(np.array(f.calc_center_median())-mr) < yr", "yak(np.array(f.calc_center_median()), mr, yr)")
d("np.linalg.norm(np.array(e.verts[0].co)-mr) < yr", "yak(np.array(e.verts[0].co), mr, yr)")
i = s.index("b_ = bol(p); bl = "); j = s.index('\n', i); s = s[:i]+"b_ = bol(p); bl = np.max([np.where(yak(p, k_, 15.), (p-KOL[k_][0])@KOL[k_][1], -99) for k_ in 'lr'], axis=0)"+s[j:]
i = s.index("bb = bol(bed['P']); el = "); j = s.index("S = el[bed['T']].any(1)", i); s = s[:i]+"el = np.any([yak(bed['P'], k_, 15.) & (((bed['P']-KOL[k_][0])@KOL[k_][1]) > -7.) for k_ in 'lr'], axis=0); "+s[j:]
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
# ---- iş pantolonu bol iner; cepler kalçada; dokuma deseni renge değil kabartmaya
d("[.9, .8, .7, 1.3, 1.7, 1.5, 1.4, 1.0, 1.1, 1.8, 1.1, .45]", "[.9, .8, 3.1, 3.5, 3.0, 2.7, 2.3, 1.9, 1.9, 2.6, 1.6, .45]")
d("kutu(s*(J['thigh_l'][0]+2.2), (J['thigh_l'][2]+J['calf_l'][2])/2+2, 5.0, 7.5, on*1.)", "kutu(s*(J['thigh_l'][0]+3.4), J['thigh_l'][2]-3, 4.6, 6.6, on*1., False)")
d("kutu(-J['calf_l'][0]*1.02, (J['calf_l'][2]+J['foot_l'][2])/2+4, 3.6, 5.5, on*1.)", "[kutu(s_*8.2, J['pelvis'][2]-6, 5.4, 6.2, arka*1., False) for s_ in (1, -1)]")
d("renk *= (1+.07*doku+.10*gurultu(p, .5, 8)+.10*kv)", "renk *= (1+.05*gurultu(p, 3.1, 9)+.10*gurultu(p, .5, 8)+.16*kv)")
d("*(.38 if tam else .55)", "*(.95 if tam else .55)")
# ---- yüz: tam doku ve kaş kartları
d("(('BC', 1024), ('N', 1024), ('SRMF', 512)): kucult(('T_Head_LOD5to7' if e == 'BC' and os.path.exists(K+'T_Head_LOD5to7_BC.png') else KF)+'_'+e", "(('BC', 2048), ('N', 2048), ('SRMF', 1024)): kucult(KF+'_'+e")
d("(('BC', 512), ('N', 512)): kucult('T_Body_'", "(('BC', 2048), ('N', 1024), ('SRMF', 512)): kucult('T_Body_'")
d("if k.startswith('Eyebrow'): continue", "if 0: continue")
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
d('ir*2.1+8', 'ir*1.55+6')
sys.argv[0] = 'ed_3'; exec(compile(s, 'ed_3_model', 'exec'), globals())
