# a9_dv_mahalle.py yazar: gerçek ölçüde döşeme (MY, MOL, MAY = T_DV_Mahalle.json). Elle değiştirme.

def kapla(P,ad,m='DV_Mahalle',eu=None,o=None):
    """düzlem çokgeni (dışarıdan bakınca saat tersine) gerçek ölçüde döşe: her karo ayrı kesilir"""
    P=np.array(P,float);N=np.cross(P[1]-P[0],P[2]-P[0]);N/=np.linalg.norm(N)
    if eu is None: eu=np.cross((0,0,1.),N) if abs(N[2])<.95 else np.array((1.,0,0))
    eu=np.array(eu,float);eu/=np.linalg.norm(eu);ev=np.cross(N,eu);o=np.zeros(3) if o is None else np.array(o,float);T=np.stack([(P-o)@eu,(P-o)@ev],1);d0=(P[0]-o)@N;tw,th=MOL[ad];x,y,w,h=MY[ad];ax,ay=MAY.get(ad,(0,0))
    def kirp(Q,a,c,s):
        R=[]
        for i in range(len(Q)):
            p,r=Q[i-1],Q[i];fp,fr=s*(p[a]-c),s*(r[a]-c)
            if fp*fr<0: t=fp/(fp-fr);R.append(p+(r-p)*t)
            if fr>=0: R.append(r)
        return R
    for i in range(int(np.floor(T[:,0].min()/tw+1e-6)),int(np.ceil(T[:,0].max()/tw-1e-6))):
        for j in range(int(np.floor(T[:,1].min()/th+1e-6)),int(np.ceil(T[:,1].max()/th-1e-6))):
            Q=list(T)
            for a,c,s in((0,i*tw,1),(0,(i+1)*tw,-1),(1,j*th,1),(1,(j+1)*th,-1)):
                Q=kirp(Q,a,c,s)
                if len(Q)<3: break
            if len(Q)<3: continue
            Q=np.array(Q);k=np.r_[True,np.linalg.norm(np.diff(Q,axis=0),axis=1)>1e-4];Q=Q[k]
            if len(Q)<3 or abs(sum(Q[z-1][0]*Q[z][1]-Q[z][0]*Q[z-1][1] for z in range(len(Q))))<2e-3: continue
            u=Q[:,0]/tw-i;v=1-(Q[:,1]/th-j)
            if ax and i%2: u=1-u
            if ay and j%2: v=1-v
            q([o+eu*a+ev*c+N*d0 for a,c in Q],[((x+1.5+min(max(a,0),1)*(w-3))/2048,(y+1.5+min(max(c,0),1)*(h-3))/2048) for a,c in zip(u,v)],m)
def kaplakutu(c,s,ad,m='DV_Mahalle',yok=()):
    c=np.array(c,float);s=np.array(s,float)/2
    for no,(ax,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        if no in yok: continue
        n=np.zeros(3);n[ax]=sg;up=np.array((0,0,1.)) if ax<2 else np.array((0,1.,0));r=np.cross(up,n);kapla([c+(n+i*r+j*up)*s for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],ad,m)
