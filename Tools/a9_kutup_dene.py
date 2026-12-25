import numpy as np,cv2
R=6371.;h=410.;W,H=1280,720
def hs(x,y,z):
    fr=lambda a:a-np.floor(a);x,y,z=[fr(v*.3183099+.1)*17. for v in(x,y,z)];return fr(x*y*z*(x+y+z))
def vn(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z);i=[np.floor(v) for v in(x,y,z)];q=[v-w for v,w in zip((x,y,z),i)];q=[v*v*(3-2*v) for v in q];r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+hs(i[0]+a,i[1]+b,i[2]+c)*(q[0] if a else 1-q[0])*(q[1] if b else 1-q[1])*(q[2] if c else 1-q[2])
    return r
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def aur(d,T,K):
    dx,dy,dz=d;O=R+h;col=np.zeros(dx.shape+(3,));b=dz*O;c=h*(2*R+h);disc=b*b-c;hit=(dz<0)&(disc>0);tg=np.where(hit,-b-np.sqrt(np.maximum(disc,0)),1e9)
    for k in range(3):
        Y0=(-820.,-1130.,-1500.)[k];t=np.where(dy<-.002,Y0/np.minimum(dy,-.002),-1)
        for _ in range(3):
            ax=np.arctan2(dx*t,O+dz*t)*R
            f=(vn(ax/520.+T*.004,k*7.,T*.01)-.5)*420.+(vn(ax/140.-T*.012,k*3.+11,T*.02)-.5)*120.+(vn(ax/38.+T*.03,k*5.+23,0.)-.5)*26.
            t=np.where(dy<-.002,(Y0+f)/np.minimum(dy,-.002),-1)
        ax=np.arctan2(dx*t,O+dz*t)*R;a=np.sqrt((dx*t)**2+(dy*t)**2+(O+dz*t)**2)-R
        ok=(t>0)&(t<tg)&(a>85)&(a<420)
        ince=vn(ax/17.+T*.03,k*3.,T*.10)*.68+vn(ax/5.5-T*.05,k*9.,5.)*.32;gen=ss(.30,.72,vn(ax/330.-T*.006,k*13.+2.,T*.012))
        isn=ss(.25,.85,ince);ust=112+55*isn
        g=ss(94,108,a)*np.exp(-np.maximum(a-108,0)/(14+30*isn))*(.35+.9*isn);r=ss(120,210,a)*np.exp(-np.maximum(a-230,0)/60.)*(.55+.45*isn);v=ss(150,240,a)*np.exp(-np.maximum(a-250,0)/70.)*isn**2
        sol=1-ss(290,415,a+70*(vn(ax/60.,k*4.,8.)-.5));p=sol*np.minimum(1/np.maximum(np.abs(dy),.12),5.)*.30*gen*K*(1.,.7,.45)[k]
        L=(g[...,None]*np.array((.16,1.,.36))*1.0+r[...,None]*np.array((.95,.07,.14))*.34*K+v[...,None]*np.array((.42,.10,.85))*.22*K)
        col+=np.where(ok[...,None],L*p[...,None],0)
    return col,hit
if __name__=='__main__':
    X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);f=1/np.tan(np.radians(40));vx,vz,vy=X,Y*H/W,np.full_like(X,f);n=np.sqrt(vx**2+vy**2+vz**2);vx,vy,vz=vx/n,vy/n,vz/n
    out=[]
    for P in(12.,28.):
        p=np.radians(P);y2=vy*np.cos(p)+vz*np.sin(p);z2=-vy*np.sin(p)+vz*np.cos(p);col,hit=aur((vx,-y2,z2),40.,1.)
        col+=np.where(hit[...,None],np.array((.004,.007,.014)),0);o=np.clip(1-np.exp(-col*1.6),0,1)**(1/2.2);out.append(o)
    cv2.imwrite('/tmp/kutup.jpg',(np.concatenate(out,1)[...,::-1]*255).astype(np.uint8))
