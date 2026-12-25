# Kuyruklu yıldız "Nivis": 1 km yarıçaplı küçük cismin bir yüzü ve iniş aracı. python3 Tools/a9_ck_mesh.py
# Metre; Z dışarı, cismin merkezi (0,0,-1000). Güneş yönü (-.72,-.25,.65). Köşe rengi: R güneş x eğim (karekök), G açık gök payı, B buzlu yüz (tahmin).
import re
kod=open('Tools/a9_sl_mesh.py',encoding='utf-8').read()
import bpy,bmesh,math,os,numpy as np
from scipy.ndimage import zoom,gaussian_filter,map_coordinates
K='Kaynak_Varliklar/Kuyruk/';rg=np.random.default_rng(67);H=8.;RC=1000.
X=np.arange(-960,960+H,H);Y=X.copy();x,y=np.meshgrid(X,Y,indexing='ij');r=np.hypot(x,y)
S=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip(t,0,1))
def gur(b,s):
    q=np.random.default_rng(s).standard_normal((int((X[-1]-X[0])/b)+4,)*2);f=zoom(q,x.shape[0]/q.shape[0],order=3)[:x.shape[0],:x.shape[1]];return f/f.std()
yuv=np.where(r<900,np.sqrt(np.maximum(RC*RC-r*r,0))-RC,-RC+np.sqrt(RC*RC-900**2)-(r-900)*2.2)           # yuvarlak cisim: ufuk bir kilometreden yakındır
kay=S((x-120-60*np.sin(y/120.)-25*gur(90,5))/60.)*(95+18*gur(150,6))+S((x-330-40*np.sin(y/90.+2))/45.)*70      # iki basamaklı yar
cuk=np.zeros_like(x)
for cx,cy,a,d in((-330,260,120,42),(-420,-330,85,30),(60,-470,95,38)):                                      # dik duvarlı, düz tabanlı çukurlar (jetlerin çıktığı yer)
    q=np.hypot(x-cx,y-cy)+7*gur(40,int(a));cuk-=d*S((a-q)/22.)
duz=np.exp(-((x+120)/170.)**4-((y-20)/190.)**4)                                                          # tozlu düzlük
g1,g2,g3=gur(180,1),gur(55,2),gur(20,3);sert=1-.88*duz;h=yuv+kay+cuk+sert*(9*g1+4.5*g2+1.6*g3)+.35*g2*duz
teras=6.;t=(h-yuv)/teras;h=yuv+teras*(np.floor(t)+S((t%1)*1.9-.45))*(1-duz)*.6+(h-yuv)*(1-(1-duz)*.6)                 # katmanlar
gx,gy=np.gradient(h,H);n=np.stack([-gx,-gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
sd=np.array([-.72,-.25,.65]);sd/=np.linalg.norm(sd);hz=sd[:2]/np.hypot(*sd[:2]);tan=sd[2]/np.hypot(*sd[:2]);ac=np.full(h.shape,9.)
for k in range(1,190):
    d=k*H;v=map_coordinates(h,[(x+hz[0]*d-X[0])/H,(y+hz[1]*d-Y[0])/H],order=1,mode='constant',cval=-5000.);ac=np.minimum(ac,np.degrees(np.arctan(tan)-np.arctan((v-h)/d)))
gun=np.clip(ac/.8+.5,0,1);R_=gun*np.clip(n@sd,0,1)
G_=np.ones_like(h)
for a in np.arange(0,2*np.pi,np.pi/4):
    m=np.zeros_like(h)
    for k in(1,2,4,8,16,32): m=np.maximum(m,np.arctan((map_coordinates(h,[(x+math.cos(a)*k*H-X[0])/H,(y+math.sin(a)*k*H-Y[0])/H],order=1,mode='nearest')-h)/(k*H)))
    G_-=np.sin(m)**2/8
egim=np.degrees(np.arctan(np.hypot(gx,gy)));B_=np.clip((egim-34)/22.,0,1)*np.clip(.5+.5*g2,0,1)*(1-duz)
print('güneşli %.2f'%(gun>.5).mean(),'düzlük eğimi',np.percentile(egim[duz>.7],[50,95]).round(1),'yar',h.max().round(),h.min().round())
np.savez_compressed('/tmp/ck.npz',X=X,Y=Y,h=h,R=R_,G=G_,B=B_)
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(kod[kod.index('def yaz('):kod.index("nx,ny=x.shape")])
nx,ny=x.shape;I=np.arange(nx*ny).reshape(nx,ny);F=[]
for i in range(nx-1):
    for j in range(ny-1):
        if r[i,j]>955: continue
        a,b,c,e=I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1];F+=[(a,b,c),(a,c,e)] if abs(h[i,j]-h[i+1,j+1])<abs(h[i+1,j]-h[i,j+1]) else [(a,b,e),(b,c,e)]
O=[yaz('SM_CK_Arazi',np.stack([x,y,h],-1).reshape(-1,3).tolist(),[tuple(int(k) for k in f) for f in F],'M_CK_Zemin',np.stack([R_**.5,G_,B_],-1).reshape(-1,3))]
exec(kod[kod.index('def parca('):kod.index("# röle:")])
# iniş aracı: altıgen gövde, üç ayak, ayak altında buz vidası, kamera direği. Kendi tasarımımız.
def prizma(z0,z1,r0,m,n=6,a0=math.pi/6):
    v=[(r0*math.cos(a0+k*2*math.pi/n),r0*math.sin(a0+k*2*math.pi/n),z) for z in(z0,z1) for k in range(n)];return v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m
L=[prizma(.62,1.22,.50,EK),prizma(1.22,1.25,.53,BE),prizma(.58,.62,.53,FO),boru((0,0,.30),(0,0,.58),.09,AL,14)]
for k in range(3):
    a=k*2*math.pi/3;c,s=math.cos(a),math.sin(a);L+=[boru((c*.10,s*.10,.42),(c*1.15,s*1.15,.12),.022,AL),boru((c*1.15,s*1.15,.12),(c*1.15,s*1.15,.03),.13,FO,16,.15),boru((c*1.15,s*1.15,.03),(c*1.15,s*1.15,-.10),.018,AL,8,.004),boru((c*.55,s*.55,.31),(c*.30,s*.30,.62),.012,AL)]
L+=[boru((-.28,.20,1.25),(-.28,.20,1.52),.014,AL),kutu((-.28,.20,1.56),(.10,.09,.09),KO),kutu((.18,-.1,1.30),(.24,.18,.09),FO,.0,.3),boru((.1,.26,1.25),(.1,.26,1.44),.05,BE,14)]
parca('SM_CK_Arac',L)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1.);o=bpy.context.object;o.name=o.data.name='SM_CK_Gok';o.data.materials.append(bpy.data.materials.new('M_CK_Gok'))
b=bmesh.new();b.from_mesh(o.data);bmesh.ops.reverse_faces(b,faces=b.faces);b.to_mesh(o.data);b.free();O.append(o)
exec(kod[kod.rindex('for o in O:'):])
