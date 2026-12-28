import bpy,sys,json,re,numpy as np,math
from mathutils import Matrix,Vector
R='/home/claude/aether9/';src=open(R+'Source/Aether9/Private/Player/A9HandSubsystem.cpp').read()
blk=re.search(r'Rig\[[^\]]*\]\[6\]\s*=\s*\{(.*?)\}\s*\};',src,re.S).group(1);RIG=np.array([[float(x) for x in re.findall(r'-?\d*\.?\d+',l)] for l in re.findall(r'\{([^{}]*)\}',blk+'}')])
AD=['El']+[a+str(i) for a in('Isaret','Orta','Yuzuk','Serce','Basparmak') for i in(1,2,3)]
def rot(ax,a):
    ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def ue_rot(p,y,r):      # FRotator -> matris (sütun vektörü), UE sol elli
    p,y,r=map(math.radians,(p,y,r));sp,cp,sy,cy,sr,cr=math.sin(p),math.cos(p),math.sin(y),math.cos(y),math.sin(r),math.cos(r)
    return np.array([[cp*cy,cp*sy,sp],[sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp],[-(cr*sp*cy+sr*sy),cy*sr-cr*sp*sy,cr*cp]]).T
def coz(bend,opp,sol,spread=None):
    s=-1. if sol else 1.;J=RIG[:,:3]*[1,s,1];T=RIG[:,3:]*[1,s,1];O=[(np.eye(3),np.zeros(3))]
    for i in range(1,16):
        th=i>=13;root=(i-1)%3==0;d=T[i]-J[i];d/=np.linalg.norm(d);pal=np.array([-.2,.55*s,-.8]) if th else np.array([0,0,-1.]);pal/=np.linalg.norm(pal)
        q=rot(np.cross(d,pal),math.radians(bend[i-1]))
        if spread is not None and root: q=rot(np.array([0,0,1.]),math.radians(spread[(i-1)//3]*s))@q
        if th and root: q=rot(np.array([1.,0,0]),math.radians(opp*s))@q
        t=J[i]-q@J[i];pr=O[0 if root else i-1];O.append((pr[0]@q,pr[0]@t+pr[1]))
    return O
def temiz(): bpy.ops.wm.read_factory_settings(use_empty=True)
def el(sol):
    bpy.ops.import_scene.fbx(filepath=R+'Kaynak_Varliklar/Eller/SK_HD_Ic_%s.fbx'%('Sol' if sol else 'Sag'));o=[x for x in bpy.context.selected_objects if x.type=='MESH'][0];a=[x for x in bpy.context.selected_objects if x.type=='ARMATURE']
    me=o.data;V=np.array([o.matrix_world@v.co for v in me.vertices]);gn={g.index:g.name for g in o.vertex_groups};W=np.zeros((len(V),16));
    for v in me.vertices:
        for g in v.groups:
            if gn[g.group] in AD: W[v.index,AD.index(gn[g.group])]+=g.weight
    H=np.array([a[0].matrix_world@a[0].pose.bones[n].head for n in AD if n in a[0].pose.bones]) if a else None
    F=[tuple(p.vertices) for p in me.polygons]
    for x in list(bpy.context.selected_objects): bpy.data.objects.remove(x)
    return V,W/np.maximum(W.sum(1,keepdims=True),1e-6),F,H,sorted(set(gn.values()))
if __name__=='__main__' and 0:
    temiz();V,W,F,H,g=el(False);print(RIG[:4]);print('bbox',V.min(0),V.max(0));print(H[:5] if H is not None else None,g)
    bpy.ops.import_scene.fbx(filepath=R+'Kaynak_Varliklar/Paket/Dis/SM_MT_Catal.fbx')
    for x in bpy.context.selected_objects:
        if x.type=='MESH': Q=np.array([x.matrix_world@v.co for v in x.data.vertices]);print(x.name,Q.min(0),Q.max(0));m=abs(Q[:,1])>abs(Q[:,1]).max()-.13*(1 if Q.max()<5 else 100);print('sap',Q[m].min(0),Q[m].max(0))

# Tutuş hesabı ve önizleme: Documentation/ELLER.md
from scipy.optimize import minimize
n=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def cerceve(d,f,sol):      # d: gidonun dışa bakan ekseni, f: dirsekten ele
    d=n(d);X=n(np.asarray(f)-np.dot(f,d)*d);Y=-d if sol else d;Z=np.cross(X,Y);return np.stack([X,Y,Z],1)
def segdist(a,b,c):      # hand uzayında gidon ekseni Y doğrultusunda, c merkezinden geçer: xz uzaklığı, parça boyunca
    t=np.linspace(0,1,7)[:,None];p=a+(b-a)*t;return np.hypot(p[:,0]-c[0],p[:,2]-c[2])
def tut(r,c,rf=(.95,.98,.92,.80),rt=1.05):
    J,T=RIG[:,:3],RIG[:,3:];bend=np.zeros(15)
    for k in range(4):
        def e(x):
            b=np.zeros(15);b[k*3:k*3+3]=x;O=coz(b,0,False);s=0.
            for j in range(3):
                i=1+k*3+j;q,t=O[i];h=segdist(q@J[i]+t,q@T[i]+t,c)-(r+rf[k]);s+=(np.minimum(h,0)**2).sum()*12+(h[2:] if j==0 else h).clip(0).__pow__(2).sum()
            return s+.0004*((x-np.array([62,80,45]))**2).sum()
        bend[k*3:k*3+3]=minimize(e,[60,80,45],bounds=[(20,95),(30,105),(15,75)],method='L-BFGS-B').x
    def et(x):
        b=bend.copy();b[12:]=x[:3];O=coz(b,x[3],False);s=0.
        for j in range(3):
            i=13+j;q,t=O[i];p0,p1=q@J[i]+t,q@T[i]+t;h=segdist(p0,p1,c)-(r+rt);s+=(np.minimum(h,0)**2).sum()*12+(h.clip(0)**2).sum()*(0 if j==0 else 1)
        s+=max(0,p1[2]-(c[2]-r*.4))**2*1.5+(p1[1]+3.6)**2*.15      # başparmak ucu gidonun altında, işaret parmağının yanında
        return s+.0006*((x-np.array([15,30,30,45]))**2).sum()
    q=min((minimize(et,x0,bounds=[(-10,60),(0,70),(0,70),(0,110)],method='L-BFGS-B') for x0 in([15,30,30,45],[5,20,20,80],[30,40,40,60])),key=lambda z:z.fun);bend[12:]=q.x[:3];return bend,q.x[3],q.fun
