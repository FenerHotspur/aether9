# Evin mavi-krem kamyoneti (sahibin dört yönlü çizimi: Paketler_2612/yuzey2/asil/01_kamyonet.jpg) -> Paket/Ev/SM_EV_Kamyonet.fbx + Paket/Dis/T_DV_EvKamyonet.png.   python3 Tools/a9_ev_kamyonet.py [bak]
# Motor havuzu kamyonetinin (a9_dv_kamyonet.py) kabini, burnu ve içi kullanılır; yükseklikler çizimden yeniden bağlanır, kasa çizimdeki gibi dar kutu ve ayrı çamurluktur. Yan ve üst boya doğrudan çizimden. Armalar silinir.
import re,sys
s=open('/home/claude/aether9/Tools/a9_dv_kamyonet.py',encoding='utf-8').read()
def d(a,b,n=1): global s;assert s.count(a)>=1,a[:70];s=s.replace(a,b) if n==0 else s.replace(a,b,n)
KY="cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/yuzey2/asil/01_kamyonet.jpg')"
i=s.index("t,a=yan(True);koy('yanL'");j=s.index("YU=2*H+8+404;i=0")
s=s[:i]+"""RF="""+KY+""".astype('f');S_=.0098;K_=288/2.92
def uzat(t,k): return t+(t-cv2.GaussianBlur(t,(0,0),k))*.55
def cek(x0,y0,x1,y1,w,h): t=cv2.warpAffine(RF,np.float32([[w/(x1-x0),0,-x0*w/(x1-x0)],[0,h/(y1-y0),-y0*h/(y1-y0)]]),(w,h),flags=cv2.INTER_CUBIC);return uzat(t,2.4)*(1+.025*g(h,w,1.2))[...,None]
def zemin_sil(I):                                                              # çizimin gri zemini en yakın boyayla örtülür: burunda beyaz sızmaz
    u=I.astype('uint8');bg=((u.min(2)>196)&((u.max(2).astype(int)-u.min(2))<9)).astype('uint8');k,lb,st,_=cv2.connectedComponentsWithStats(bg);bg=np.isin(lb,[j for j in range(1,k) if st[j,4]>400]).astype('uint8');bg=cv2.dilate(bg,np.ones((3,3),'uint8'),iterations=2)
    _,lb=cv2.distanceTransformWithLabels(bg,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(bg==0);m=np.zeros(lb.max()+1,int);m[lb[yy,xx]]=np.arange(len(yy));i_=m[lb];return I[yy[i_],xx[i_]]
# yan: x -> çizim pikseli 385-x*K_, z -> 507-z/S_.  Lastik ve gölge yerine boya; kaput armasının yeri düz boya
R0=RF.copy();RF=zemin_sil(RF);RF[404:470,300:330]=RF[404:470,330:331];RF[366:404,300:318]=RF[366:404,318:319]
for cx in(385,673): cv2.circle(RF,(cx,470),43,(120,104,78),-1)
RF[300:366,303:790]=(150,132,98);RF[469:510,303:790]=(60,60,60)
t=cek(385-X0*K_,366,385-X1*K_,470,W,H);a=np.full((H,W),92.)+8*g(H,W,20);pa=np.clip((t[...,2]-t[...,0]+12)/50,0,1);a+=110*pa;koy('yanL',t,0,0,a);koy('yanR',t,0,H+4,a)
RF=zemin_sil(R0);RF[136:173,1080:1295]=RF[173:174,1080:1295]*np.linspace(1.03,1.,37)[:,None,None];RF=np.rot90(RF[136:650,1070:1310]).copy()          # üst görünüş: burun solda
x_y=lambda x:146+(385-x*K_-303)*1.02-136;yc=1310-1187;M=np.float32([[1980/(x_y(X1)-x_y(X0)),0,0],[0,400/(2/.0096),0]]);M[0,2]=-x_y(X0)*M[0,0];M[1,2]=200-yc*M[1,1]
t=uzat(cv2.warpAffine(RF,M,(1980,400),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),2.4);koy('ust',t,0,2*H+8,np.full((400,1980),96.));RF=R0
"""+s[j:]
d("('kromk',(84,88,88),66))","('kromk',(84,88,88),66),('krem',(196,210,216),110),('mavi',(158,140,102),100),('kasam',(104,94,74),190))")
d("print('doku satır sonu',YU+380)","t=cek(842,372,1022,450,860,340);koy('arka',t,0,YU+384,np.full((340,860),110.));print('doku satır sonu',YU+724)");d("assert YU+380<=2048","assert YU+724<=2048")
d("'CAPE HALCYON'","'FLORIDA'");d("'MP 08'","'5B-1130'")
# kasa
i=s.index("ks=kesit([");j=s.index("def yol(P,r_,ad");s=s[:i]+s[j:]
d("(1.788,.24,.17)],'boya')","(1.788,.24,.17)],'krem')")
i=s.index("    kutu((-4.075,s*.905,.80)");j=s.index("    kutu((-.470,s*(HW+.002)");s=s[:i]+s[j:]
s=re.sub(r"    kutu\(\(-\.470,s\*\(HW\+\.002\).*\n","    0\n",s,1)
d("[kutu((.80,s*.42,.49)","[kutu((.80,s*.42,.49)");i=s.index("kutu((-4.066,0,.80)");j=s.index("# teker, davlumbaz");s=s[:i]+"\n"+s[j:]
d("kutu((-DB,s*.715,.79),(1.06,.05,.36),'boya',.02);kutu((-DB,s*.80,1.005),(1.02,.19,.012),'boya',.005);","")
i=s.index("kutu((-2.15,-.50,.72)");j=s.index("# ------------------------------------------------ birleştir, UV");s=s[:i]+s[j:]
for z in("(.800,.044)","(.632,.040)"): assert z in s
d("(.050,1.20,h),'krom',.013)","(.050,1.20,h),'krem',.013)");d("(.075,.250,.232),'kromk',.040)","(.075,.250,.232),'krem',.040)")
s=re.sub(r"\(\(GX-\.010,0,\.715\),\(\.012,1\.72,\.25\),'siyah',0\)","((GX-.010,0,.715),(.012,1.72,.25),'siyah',0);kutu((GX+.004,0,.835),(.040,1.74,.022),'krem',.008);kutu((GX+.004,0,.596),(.040,1.74,.022),'krem',.008)",s,1)
d("bpy.ops.object.select_all(action='DESELECT');D=[]\n","""# ---- çizimdeki yüksekliklere bağla: gövde parça parça uzar; küçük parçalar yalnız taşınır; teker yerinde kalır
fz=lambda z:float(np.interp(z,(0,.44,.88,1.092,1.788,2.6),(0,.39,1.0,1.35,1.95,2.76)))
taban();gogus();pedal();korukler();koltuk();kapi();DR=direksiyon();VT=vites()
for o in DR: o.data.transform(__import__('mathutils').Matrix.Translation((-1.035,.42,.955))@__import__('mathutils').Matrix.Rotation(math.radians(24),4,'Y'))
for o in VT: o.data.transform(__import__('mathutils').Matrix.Translation((-1.10,0,.47)))
for o in PAR:
    if o['renk'] in('lastik','jant','pasli'): continue
    v_=o.data.vertices;z_=[q.co.z for q in v_];c_=(min(z_)+max(z_))/2;xm=sum(q.co.x for q in v_)/len(v_)
    if max(z_)<.60 and max(z_)-min(z_)<.26: continue
    if max(z_)-min(z_)<.26 or o in DR:
        for q in v_: q.co.z+=fz(c_)-c_
    else:
        for q in v_: q.co.z=fz(q.co.z)
bx=lambda p:(385-p)/K_;bz=lambda p:(507-p)*S_
for x_ in(0,-DB):
    for s in(1,-1): don((x_,s*.80,RT),'y',[(.128,.030*s),(.128,.066*s),(.118,.078*s),(.080,.084*s),(.074,.094*s),(.050,.108*s),(.012,.114*s)],'kapak',36)
# dar kasa: yanlar, ön duvar, taban, kenar rayları
xa,xb=bx(571),bx(775);zt,za=bz(380),.66
for s in(1,-1):
    kutu(((xa+xb)/2,s*.765,(zt+za)/2),(xa-xb,.030,zt-za),'boya',0);kutu(((xa+xb)/2,s*.765,zt-.012),(xa-xb,.066,.034),'mavi',.012)
    for p in(577,771): kutu((bx(p),s*.782,(zt+za)/2),(.045,.030,zt-za-.02),'mavi',.008)
    kutu((bx(590),s*.862,bz(463)),(bx(570)-bx(612),.19,.050),'mavi',.014)
    # yuvarlak arka çamurluk
    ST=[(607,404,456,.900),(609,398,457,.945),(614,393,458,.972),(624,390.5,458,.990),(645,389.5,458,1.),(690,389.5,458,1.),(728,390.5,458,1.),(745,394,458,.992),(752,400,459,.980),(758,412,460,.968),(764,436,460,.955),(766,450,460,.935)]
    V=[];F=[];m=9
    for p,a_,b_,w in ST:
        x,zu,zb=bx(p),bz(a_),bz(b_);h=zu-zb;V+=[(x,s*y,z) for y,z in((.775,zb),(.775,zu),(w-.10,zu),(w-.045,zu-min(.018,h*.1)),(w-.014,zu-min(.055,h*.25)),(w-.004,zu-min(.13,h*.4)),(w,zu-min(.17,h*.5)),(w-.002,zb+min(.08,h*.2)),(w-.022,zb))]
    n=len(ST);[F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j)) for i in range(n-1) for j in range(m)];F+=[tuple(range(m)),tuple(range((n-1)*m,n*m))]
    cam_=nes('c',V,F,'boya');oy(cam_,don((-DB,s*.92,RT+.055),'y',[(.455,-.3),(.455,.3)],'siyah',44));yol([(-DB+.458*math.cos(t),s*.992,RT+.055+.458*math.sin(t)) for t in np.linspace(math.radians(10),math.radians(170),25)],.012,'mavi',False)
    don((bx(765),s*.725,bz(439)),'x',[(.052,.04),(.052,-.012),(.044,-.030),(.020,-.040)],'kirmizi',24);don((bx(765),s*.725,bz(439)),'x',[(.060,.04),(.060,-.006),(.053,-.010)],'krom',24)
    yol([(bx(776),s*.80,bz(382)),(bx(778),s*.812,bz(395)),(bx(776),s*.80,bz(416))],.010,'siyah',False)
kutu((xa+.0,0,(zt+za)/2),(.030,1.53,zt-za),'mavi',.004);kutu(((xa+xb)/2,0,za),(xa-xb,1.53,.03),'taban',0);[kutu(((xa+xb)/2,y,za+.022),(xa-xb-.06,.035,.014),'kasam',.004) for y in np.linspace(-.62,.62,9)]
for s in(1,-1): kutu((-DB,s*.67,za+.13),(.92,.17,.26),'kasam',.06)
kutu((bx(777),0,(zt+za)/2-.01),(.034,1.50,zt-za),'arka',.006);kutu((bx(778)-.012,0,zt-.02),(.03,1.52,.045),'mavi',.014);kutu((-4.05,0,.50),(.16,1.2,.10),'siyah',0)
kutu((-4.17,0,bz(447)),(.012,.32,.125),'plaka',0)
bpy.ops.object.select_all(action='DESELECT');D=[]
""");d("taban();gogus();pedal();korukler();koltuk();kapi()\nDR=direksiyon();VT=vites()\n","")
d("if abs(n.y)>.5 and c.z<1.30 and f.center.z<1.30: w=bol('yanL' if n.y>0 else 'yanR',u,(Z1-c.z)/(Z1-Z0))","if abs(n.y)>.42: w=bol('yanL' if n.y>0 else 'yanR',u,(507-c.z/S_-366)/104.)")
d("            if r_=='boya':","            if r_=='boya' and abs(n.y)<.5 and min(math.hypot(f.center.x-q_,(f.center.z-RT-.05)) for q_ in(0,-DB))<.53 and f.center.z<.98: w=bol('siyah',.5,.5)\n            elif r_=='boya':")
d("elif abs(n.z)>.5: w=bol('ust',u,.5-c.y/2.0)","elif n.z>.5: w=bol('ust',u,.5-c.y/2.0)");d("else: w=bol('ust',.35+c.y*.18,.5+(c.z-1.)*.5)","else: w=bol('mavi',.5+c.y*.4,.5+(c.z-1.)*.5)")
d("            elif r_=='tampon':","            elif r_=='kapak': w=bol('krom',.5+(c.x-round(c.x/DB)*DB)/.30,.5+(c.z-RT)/.30)\n            elif r_=='taban': w=bol('ust',u_(c),.5-c.y/2.0)\n            elif r_=='arka': w=bol('arka',.5+(-c.y)/1.76,(507-c.z/S_-372)/78.) if n.x<-.5 else bol('mavi',.5,.5)\n            elif r_=='tampon':")
d("for o in PAR:\n    me=o.data;l=me.uv_layers.new","u_=lambda c:(X0-c.x)/(X0-X1)\nfor o in PAR:\n    me=o.data;l=me.uv_layers.new")
d("if h else ibol(r_","if h else ibol(r_")
d("'far',.5-(c.y-math.copysign(.715,c.y))/.185,.5-(c.z-.716)/.185","'far',.5-(c.y-math.copysign(.715,c.y))/.185,.5-(c.z-fz(.716+.0))/.185")
i=s.index("birlik(DR,'SM_DV_Direksiyon4')");j=s.index("K4.hide_render=True;");s=s[:i]+s[j+len("K4.hide_render=True;"):]
s=s.replace("SM_DV_Kamyonet","SM_EV_Kamyonet").replace("K+'T_DV_Kamyonet.png'","K+'T_DV_EvKamyonet.png'").replace("filepath=K+'SM_EV","filepath=KE+'SM_EV").replace("'/tmp/x/kamyonet.jpg'","'/tmp/x/evkam.jpg'").replace("new('DV_Kamyonet')","new('DV_EvKamyonet')")
i=s.index("K4.hide_render=False;");s=s[:i];d("rg=np.random","KE=R+'Kaynak_Varliklar/Paket/Ev/';rg=np.random")
s=s.replace("exec(open(R+'Tools/a9_dv_kamyonet_ic.py',encoding='utf-8').read())","exec(open(R+'Tools/a9_dv_kamyonet_ic.py',encoding='utf-8').read().replace(\"K+'T_DV_KamyonetIc.png'\",\"'/tmp/x/_ic.png'\"))")
exec(compile(s,'ev_kamyonet','exec'))
