# MEYDAN FISKİYESİ (sahibin çeşme paketi, resim 01, 26 Aralık 12:19) -> Paket/Dis/SM_DV_Cesme.fbx (beton, bronz), SM_DV_CesmeSu.fbx (akan su) + T_DV_Cesme.png.   python3 Tools/a9_dv_cesme.py
# Sıfır yerin üstü, havuzun ortası; metre. Su köşe rengi değil UV ile anlatılır: u örtünün eni (0..1), v akış yönünde metre; ikinci kanal x: 0 dökülen örtü, 1 fışkıran, 2 durgun yüz, 3 köpük.
import bpy,math,numpy as np,cv2
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")]);K='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';P0=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/cesme/asil/01_plaza.jpg')
S_=1024;A=np.zeros((S_,S_,4),'uint8');A[:]=(120,128,130,200);Y={};rg=np.random.default_rng(4)
def al(ad,p,x,y,w,h,ay=False):
    t=cv2.warpPerspective(P0,cv2.getPerspectiveTransform(np.float32(p),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC);t=np.hstack([t[:,::2],t[:,::-1][:,::2]]) if ay else t;A[y:y+h,x:x+w,:3]=t[:h,:w];A[y:y+h,x:x+w,3]=205;Y[ad]=(x,y,w,h)
al('kenar',[(676,612),(935,590),(935,668),(676,694)],0,0,1000,240,True)     # büyük havuzun dış yüzü
al('tekne',[(676,420),(792,398),(792,470),(676,498)],0,244,500,250,True)    # teknelerin dış yüzü
al('ust',[(420,603),(660,612),(660,620),(420,612)],504,244,496,120,True)     # kenarın üstü
al('govde',[(480,500),(660,535),(660,570),(480,530)],504,368,496,126,True)   # suyun altındaki ıslak beton
al('bronz',[(495,398),(533,398),(533,440),(495,440)],0,498,250,250,False)
def duzr(ad,c,x,y,w,h):
    t=np.float32(c[::-1])*(1+.22*cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),9)[...,None]*3);A[y:y+h,x:x+w,:3]=t.clip(0,255);A[y:y+h,x:x+w,3]=120;Y[ad]=(x,y,w,h)
duzr('dip',(58,74,72),254,498,250,250);duzr('islak',(92,92,84),508,498,250,250);duzr('kaplama',(158,154,144),762,498,250,250);cv2.imwrite(K+'T_DV_Cesme.png',A)
MT=['DV_Cesme'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])").replace("2048","1024");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")])
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/S_,(y+k+min(max(b,0),1)*(h-2*k))/S_)
D4=((0,1),(1,1),(1,0),(0,0));R=2.95;ic=2.62;N=40;c=lambda r,i,z:(r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N),z)
for i in range(N):                                                           # yuvarlak havuz
    uv=lambda ad,n=4:[bol(ad,(i%n+a)/n,b) for a,b in D4];q([c(R-.05,i,.0),c(R-.05,i+1,.0),c(R,i+1,.10),c(R,i,.10)],[bol('islak',.5,.5)]*4);q([c(R,i,.10),c(R,i+1,.10),c(R,i+1,.52),c(R,i,.52)],uv('kenar'));q([c(R,i,.52),c(R,i+1,.52),c(ic,i+1,.52),c(ic,i,.52)],uv('ust'));q([c(ic,i+1,.10),c(ic,i,.10),c(ic,i,.52),c(ic,i+1,.52)],uv('govde'))
    q([c(ic,i,.10),c(ic,i+1,.10),(0,0,.10)],[bol('dip',.5+.45*math.cos(2*math.pi*i/N),.5+.45*math.sin(2*math.pi*i/N)),bol('dip',.5+.45*math.cos(2*math.pi*(i+1)/N),.5+.45*math.sin(2*math.pi*(i+1)/N)),bol('dip',.5,.5)]);q([c(R+1.6,i,.02),c(R+1.6,i+1,.02),c(R-.05,i+1,.02),c(R-.05,i,.02)],uv('kaplama',2))
SU=[]                                                                       # su yüzleri: (köşeler, uv, tür)
def sac_(p,d,g,z0,z1,at=.16,n=6):                                             # dökülen örtü: p ağzın ortası, d dışa yön, g en; serbest düşüş eğrisi
    p=np.array(p,float);d=np.array(d,float);y_=np.cross((0,0,1),d);H=z0-z1;S=[(p+d*(-.10),z0+.015)]+[(p+d*(at*math.sqrt(k/n)+.02),z0-H*k/n) for k in range(n+1)]
    for k in range(len(S)-1):
        a,za=S[k];b,zb=S[k+1];v0=(z0-za);v1=(z0-zb)
        for s in range(5): u0,u1=s/5,(s+1)/5;SU.append(([tuple((b+y_*g*(u0-.5))[:2])+(zb,),tuple((b+y_*g*(u1-.5))[:2])+(zb,),tuple((a+y_*g*(u1-.5))[:2])+(za,),tuple((a+y_*g*(u0-.5))[:2])+(za,)],[(u0*g,v1),(u1*g,v1),(u1*g,v0),(u0*g,v0)],0))
    kopuk(p+d*(at+.10),g*.62,z1)
def kopuk(p,r,z,n=12): SU.extend([([(p[0]+r*math.cos(a),p[1]+r*math.sin(a),z+.012),(p[0]+r*math.cos(b),p[1]+r*math.sin(b),z+.012),(p[0],p[1],z+.03)],[(0,1),(1,1),(.5,0)],3) for a,b in((2*math.pi*i/n,2*math.pi*(i+1)/n) for i in range(n))])
def fiski(p,h,r=.05,n=8,k=6):                                                 # dik fışkıran su: gövde yukarı incelip saçılır
    for j in range(n):
        z=lambda t:p[2]+h*t;f=lambda t:r*(.7+1.9*t*t);t0,t1=j/n,(j+1)/n
        for i in range(k): a,b=2*math.pi*i/k,2*math.pi*(i+1)/k;SU.append(([(p[0]+f(t0)*math.cos(a),p[1]+f(t0)*math.sin(a),z(t0)),(p[0]+f(t0)*math.cos(b),p[1]+f(t0)*math.sin(b),z(t0)),(p[0]+f(t1)*math.cos(b),p[1]+f(t1)*math.sin(b),z(t1)),(p[0]+f(t1)*math.cos(a),p[1]+f(t1)*math.sin(a),z(t1))],[(i/k,-h*t0),((i+1)/k,-h*t0),((i+1)/k,-h*t1),(i/k,-h*t1)],1))
    kopuk(p,r*5,p[2])
def yay(p,yon,v,aci,z1,r=.028,n=10,k=5):                                      # eğik fıskiye: gerçek atış eğrisi (g = 9,81)
    yon=np.array(yon,float);yon/=np.linalg.norm(yon);vx,vz=v*math.cos(aci),v*math.sin(aci);T=(vz+math.sqrt(max(vz*vz+2*9.81*(p[2]-z1),0)))/9.81;Q=[np.array(p,float)+yon*vx*T*j/n+np.array((0,0,vz*T*j/n-4.905*(T*j/n)**2)) for j in range(n+1)]
    for j in range(n):
        a,b=Q[j],Q[j+1];t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(0,0,1.));w/=np.linalg.norm(w)+1e-9;u=np.cross(w,t);rr=lambda m:r*(1+1.6*m/n)
        for i in range(k): e=lambda m,o:Q[m]+rr(m)*(math.cos(2*math.pi*o/k)*w+math.sin(2*math.pi*o/k)*u);SU.append(([tuple(e(j,i)),tuple(e(j,i+1)),tuple(e(j+1,i+1)),tuple(e(j+1,i))],[(i/k,-.1*j),((i+1)/k,-.1*j),((i+1)/k,-.1*(j+1)),(i/k,-.1*(j+1))],1))
    kopuk(Q[-1],.16,z1)
def su_yuz(x0,x1,y0,y1,z,n=2): SU.extend([([(x0+(x1-x0)*i/n,y0+(y1-y0)*j/n,z),(x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*j/n,z),(x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*(j+1)/n,z),(x0+(x1-x0)*i/n,y0+(y1-y0)*(j+1)/n,z)],[(0,0),(1,0),(1,1),(0,1)],2) for i in range(n) for j in range(n)])
def tekne(cx,cy,b,z,h,ag,alt=None,et=.14,koni=False):                          # kare tekne: b yarım kenar, z üst kot, h duvar boyu, ag: ağızlar (yön, kayma, en, suyun düşeceği kot)
    al_=b*.55 if koni else b
    for yo in range(4):
        d=np.array((math.cos(yo*math.pi/2),math.sin(yo*math.pi/2)));y_=np.array((-d[1],d[0]));ok=[(s,g,z1) for w,s,g,z1 in ag if w==yo];ke=[-b]+[k for s,g,_ in sorted(ok) for k in(s-g/2,s+g/2)]+[b]
        pt=lambda o,r,zz:tuple(np.array((cx,cy))+d*r+y_*o)+(zz,)
        for k in range(len(ke)-1):
            o0,o1=ke[k],ke[k+1];zt=z if k%2==0 else z-.10;uv=[bol('tekne',(o+b)/(2*b),v) for o,v in((o0,1),(o1,1),(o1,(z-zt)/h),(o0,(z-zt)/h))];zb=z-h
            q([pt(o0*(al_/b),al_,zb-(.16 if koni else 0)),pt(o1*(al_/b),al_,zb-(.16 if koni else 0)),pt(o1,b,zb+(.10 if koni else 0)),pt(o0,b,zb+(.10 if koni else 0))],[bol('govde',(o+b)/(2*b),v) for o,v in((o0,1),(o1,1),(o1,0),(o0,0))])
            q([pt(o0,b,zb+(.10 if koni else 0)),pt(o1,b,zb+(.10 if koni else 0)),pt(o1,b,zt),pt(o0,b,zt)],uv);q([pt(o0,b,zt),pt(o1,b,zt),pt(o1*(1-et/b),b-et,zt),pt(o0*(1-et/b),b-et,zt)],[bol('ust',(o+b)/(2*b),v) for o,v in((o0,1),(o1,1),(o1,0),(o0,0))]);q([pt(o1*(1-et/b),b-et,z-.24),pt(o0*(1-et/b),b-et,z-.24),pt(o0*(1-et/b),b-et,zt),pt(o1*(1-et/b),b-et,zt)],[bol('islak',*u) for u in D4])
        for s,g,z1 in ok:                                                     # bronz ağız yanakları ve dökülen su
            for e in(-1,1): m=np.array((cx,cy))+d*(b-.03)+y_*(s+e*(g/2+.05));ku((m[0],m[1],z-.06),((.26,.09)[yo%2],(.09,.26)[yo%2],.24),'bronz')
            sac_(np.array((*(np.array((cx,cy))+d*b+y_*s),0.)),(*d,0.),g,z-.085,z1)
    q([(cx-b+et,cy-b+et,z-.24),(cx+b-et,cy-b+et,z-.24),(cx+b-et,cy+b-et,z-.24),(cx-b+et,cy+b-et,z-.24)],[bol('dip',*u) for u in D4]);su_yuz(cx-b+et,cx+b-et,cy-b+et,cy+b-et,z-.085)
W=.40                                                                       # büyük havuzun su kotu
tekne(0,0,1.45,1.18,.46,[(0,-.45,.75,W),(1,.35,.75,W),(2,.4,.75,W),(3,-.35,.75,W)]);ku((0,0,.44),(2.2,2.2,.72),'govde')
tekne(-.55,-.35,.72,1.62,.30,[(3,.12,.50,1.095),(0,-.2,.46,1.095),(2,.1,.46,1.095)]);ku((-.55,-.35,1.2),(1.1,1.1,.26),'govde')
tekne(-.35,.45,.74,2.45,.34,[(3,-.35,.36,1.535),(0,.2,.44,1.095),(1,0,.44,1.095),(2,-.2,.4,1.095)],koni=True);ku((-.35,.45,1.55),(.46,.46,1.2),'tekne')
tekne(.85,.60,.56,1.92,.30,[(0,-.15,.40,1.095),(3,.1,.40,1.095),(1,.05,.36,1.095)],koni=True);ku((.85,.60,1.30),(.40,.40,.70),'tekne')
fiski((-.35,.45,2.37),.42,.075);fiski((.85,.60,1.84),.72,.05);fiski((-.55,-.30,1.54),.50,.045)
for p,y_,v,a,z1 in(((-.02,.20,2.42),(1,-.35),2.0,.95,1.84),((-.72,.78,2.42),(-1,.5),1.9,1.0,1.10),((-.30,-.62,1.58),(.4,-1),1.6,1.05,1.10),((-.85,-.62,1.58),(-1,-.6),1.9,1.0,W)): bo((p[0]-.06*y_[0],p[1]-.06*y_[1],p[2]-.10),p,.020,'bronz',6);yay(p,(*y_,0),v,a,z1)
for i in range(N): SU.append(([c(ic,i,W),c(ic,i+1,W),(0,0,W)],[(0,0),(1,0),(.5,1)],2))
print('beton üçgen',sum(len(f)-2 for f in F));yaz_('SM_DV_Cesme')
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_DV_CesmeSu');VV=[];FF=[];UU=[];U2=[]
for p,u,t in SU: FF.append(list(range(len(VV),len(VV)+len(p))));VV+=[tuple(100*k for k in x) for x in p];UU+=u;U2+=[(t,0)]*len(p)
me.from_pydata(VV,[],FF);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(a,1-b) for a,b in UU]).ravel());l=me.uv_layers.new(name='UV1');l.data.foreach_set('uv',np.float32([(a,1-b) for a,b in U2]).ravel());me.materials.append(bpy.data.materials.new('DV_CesmeSu'));[setattr(p,'use_smooth',True) for p in me.polygons];o=bpy.data.objects.new('SM_DV_CesmeSu',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_CesmeSu.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('su üçgen',sum(len(f)-2 for f in FF))
