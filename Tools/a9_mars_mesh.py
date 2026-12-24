# Mars arazisi (merkezden seyrelen kutupsal ağ, 9 km) ve kayalar. python3 Tools/a9_mars_mesh.py ; m ile kurulur, cm yazılır. Kurgusal bir yer: ölçülmüş DTM değildir.
import bpy,bmesh,os,math,numpy as np
from mathutils import Vector
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Mars/';rg=np.random.default_rng(1969);PR=rg.permutation(512);PR=np.r_[PR,PR];GR=rg.normal(0,1,(512,2));GR/=np.linalg.norm(GR,axis=1,keepdims=True)
def pn(x,y):
    i,j=np.floor(x).astype(int),np.floor(y).astype(int);f,g=x-i,y-j;u,v=f*f*f*(f*(f*6-15)+10),g*g*g*(g*(g*6-15)+10)
    def d(a,b): q=GR[PR[PR[(i+a)&511]+((j+b)&511)]];return q[...,0]*(f-a)+q[...,1]*(g-b)
    return (d(0,0)*(1-u)+d(1,0)*u)*(1-v)+(d(0,1)*(1-u)+d(1,1)*u)*v
def fb(x,y,o=5,k=.5): return sum(pn(x*2.03**i+i*17.3,y*2.03**i+i*9.1)*k**i for i in range(o))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def basamak(h,s,k): q=h/s;f=np.floor(q);return (f+ss(.5-k,.5+k,q-f))*s            # katmanlı kaya: sert katman dik, yumuşak katman yatık
def yukseklik(x,y):
    r=np.hypot(x,y);z=3.4*fb(x/210,y/210,4)+.55*fb(x/24+5,y/24,3);dalga=.035*np.sin((x*.9+y*.45)*2*np.pi/1.9+3*pn(x/9,y/9))*ss(-.05,.25,pn(x/45+3,y/45));z=(z+dalga)*(.18+.82*ss(16,70,r))
    for cx,cy,R in((-62,38,11),(140,-95,26),(-210,-160,48),(55,-48,5),(-30,-75,7),(330,210,70)):
        d=np.hypot(x-cx,y-cy)/R;z+=R*(-.17*np.clip(1-d*d,0,None)+.045*np.exp(-((d-1)/.22)**2))                        # eski, dolmuş kraterler
    c=ss(.02,.20,fb(x/95+2.7,y/95-1.3,3)+.55*np.exp(-(((x-95)/55)**2+((y-52)/40)**2))-.18);ka=c*(5.5+3*pn(x/30,y/30));kb=basamak(ka+.35*pn(x/4,y/4),1.15,.16)*c;z+=kb*ss(34,62,r)                       # yakın mostra
    u=fb(x/2300+.4,y/2300+7.7,4,.52)+.30*np.exp(-((x-3600)/2500)**2-((y-900)/2100)**2)+.24*np.exp(-((x+2500)/1500)**2-((y-3900)/2100)**2);m=ss(.10,.30,u)*ss(700,1700,r);masa=basamak(m*(230+90*pn(x/900,y/900)),46,.14)*ss(0,.12,m)+m*26*fb(x/160,y/160,4);z+=masa
    z+=ss(4500,9000,r)*160*np.clip(fb(x/2600+9,y/2600,3)+.35,0,None);return z,np.clip(c*ss(34,62,r)*1.2,0,1),m
Nt,Nr=320,176;R=np.r_[0,.7*(9000/.7)**(np.arange(Nr)/(Nr-1))];t=np.arange(Nt)*2*np.pi/Nt;X=np.r_[0,(R[1:,None]*np.cos(t)).ravel()];Y=np.r_[0,(R[1:,None]*np.sin(t)).ravel()];Z,KU,MA=yukseklik(X,Y)
# komşu halkalar 1 m'den seyrekken ince dalga örneklenemez: uzakta yumuşat (yalnız ağın kendisi)
rr=np.hypot(X,Y);e=1.;zx=(yukseklik(X+e,Y)[0]-yukseklik(X-e,Y)[0])/2;zy=(yukseklik(X,Y+e)[0]-yukseklik(X,Y-e)[0])/2;eg=np.hypot(zx,zy)
BA=np.clip(ss(.10,.34,fb(X/60+8,Y/60,4))*(1-KU)*.9*ss(20,45,rr)+0,0,1);KU=np.clip(np.maximum(KU*ss(.10,.42,eg),MA*ss(.10,.40,eg)),0,1)
F=[(0,1+i,1+(i+1)%Nt) for i in range(Nt)]
for k in range(Nr-1):
    a,b=1+k*Nt,1+(k+1)*Nt;F+=[q for i in range(Nt) for q in((a+i,b+i,b+(i+1)%Nt),(a+i,b+(i+1)%Nt,a+(i+1)%Nt))]
def mesh(ad,V,F,uv0,uv1,mat,yum=True):                    # Unreal ekseni -> Blender (y ters)
    me=bpy.data.meshes.new(ad);V=np.asarray(V,float)*[1,-1,1];F=np.asarray(F)[:,::-1];me.from_pydata(V.tolist(),[],F.tolist());vi=F.ravel()
    for n,u in(('UV0',uv0),('UV1',uv1)):
        if u is not None: me.uv_layers.new(name=n).data.foreach_set('uv',np.asarray(u,np.float32)[vi].ravel())
    me.polygons.foreach_set('use_smooth',[yum]*len(F));me.update();me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=P+'Modeller/%s.fbx'%ad,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);print(ad,len(F),'üçgen');return o
V=np.stack([X,Y,Z],1)*100
mesh('SM_MR_Arazi',V,F,np.stack([X/3,1-Y/3],1),np.stack([BA,KU],1),'M_MR_Zemin')
np.savez_compressed('/tmp/mars_arazi.npz',V=V,F=np.array(F),BA=BA,KU=KU)
# --- kayalar: siluet resimden, derinlik gürültüden
d=np.load(P+'kaya.npz');A=d['a'];H,W=A.shape
def kaya(k,alt,ad):
    x,y,w,h,cx,cy=d['k'][k];b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=alt,radius=1);b.verts.ensure_lookup_table();D=np.array([v.co for v in b.verts]);F=[[v.index for v in f.verts] for f in b.faces];b.free()
    th=np.linspace(-np.pi,np.pi,181);r=np.array([max(q for q in range(4,int(max(w,h))) if 0<=int(cy-q*math.sin(a))<H and 0<=int(cx+q*math.cos(a))<W and A[int(cy-q*math.sin(a)),int(cx+q*math.cos(a))]>128) for a in th],float)*.97;r=np.convolve(np.r_[r[-3:],r,r[:3]],np.ones(5)/5,'same')[3:-3]
    a=np.arctan2(D[:,2],D[:,1]);rr=np.interp(a,th,r);q=np.sqrt(D[:,1]**2+D[:,2]**2);S=200./max(w,h);n=1+.16*fb(D[:,1]*1.3+k*3,D[:,2]*1.3+D[:,0]*2,4)*(alt>1);c,s=np.cos(a),np.sin(a)
    yy,zz=rr*q*c*S,rr*q*s*S;xx=D[:,0]*rr.mean()*.86*S*n*np.where(D[:,0]>0,.92,1.);V_=np.stack([xx,yy,zz],1)/2;V_[:,2]=np.where(V_[:,2]<-22,-22+(V_[:,2]+22)*.3,V_[:,2])
    u=(cx+rr*.95*q*c)/W;v=1-(cy-rr*.95*q*s)/H;mesh(ad,V_,F,np.stack([u,v],1),np.stack([abs(D[:,0]),D[:,2]*.5+.5],1),'M_MR_Kaya')
for k in range(8): kaya(k,4,'SM_MR_Kaya_%d'%(k+1))
for k in range(4): kaya((0,1,3,6)[k],3,'SM_MR_Tas_%d'%(k+1))
# --- toz hortumu: açılan boru; UV0.y yükseklik
n,m_=28,30;q=np.linspace(0,1,m_);RH=.30+.42*q**1.3+.9*np.exp(-q*22);Q=[(RH[j]*math.cos(i*2*math.pi/n)+1.15*math.sin(q[j]*5.4)*q[j]**.6,RH[j]*math.sin(i*2*math.pi/n)+.7*(math.sin(q[j]*3.6+.8)-math.sin(.8)),q[j]*14) for j in range(m_) for i in range(n+1)]
F_=[f for j in range(m_-1) for i in range(n) for f in((j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1),(j*(n+1)+i,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i))];mesh('SM_MR_Hortum',np.array(Q)*100,F_,[(i/n,q[j]) for j in range(m_) for i in range(n+1)],None,'M_MR_Hortum')
