"""Archive schematics: NASA 3D Resources models (public domain) or own representative models -> hidden-line grey PNG.
usage: a9_arsiv_gorsel.py <glb dir> <r.so> <out dir> [key]"""
import sys,os,json,re,ctypes,numpy as np,cv2,trimesh
from trimesh.creation import cylinder,icosphere,box,cone,annulus,revolve
from trimesh.transformations import rotation_matrix as RM
GLB,SO,OUT=sys.argv[1:4];ONLY=sys.argv[4:]
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L=ctypes.CDLL(SO);F=np.ctypeslib.ndpointer(np.float32,flags="C");L.rast.argtypes=[F,ctypes.c_int,ctypes.c_int,ctypes.c_int,F,F]
W,H,S=1024,640,2
AX={'x':RM(np.pi/2,[0,1,0]),'y':RM(-np.pi/2,[1,0,0]),'z':np.eye(4)}
def at(m,p):m.apply_translation(p);return m
def C(r,h,p=(0,0,0),a='y',r2=None,n=40):
    r2=r if r2 is None else r2
    m=revolve([[0,-h/2],[r,-h/2],[r2,h/2],[0,h/2]],sections=n);m.apply_transform(AX[a]);return at(m,p)
def B(x,y,z,p=(0,0,0)):return at(box([x,y,z]),p)
def Q(r,p=(0,0,0),s=(1,1,1)):m=icosphere(3,r);m.apply_scale(s);return at(m,p)
def R(m,d,a,o=(0,0,0)):
    for x in(m if isinstance(m,list)else[m]):x.apply_transform(RM(np.radians(d),{'x':[1,0,0],'y':[0,1,0],'z':[0,0,1]}[a],o))
    return m
def rod(a,b,r=.02):return cylinder(r,segment=[a,b],sections=8)
def dish(r,p=(0,0,0),a='y',d=.35):
    q=[[r*t,d*r*t*t]for t in np.linspace(0,1,12)]+[[r*t,d*r*t*t+.03*r]for t in np.linspace(1,0,12)]
    m=revolve(q,sections=48);m.apply_transform(AX[a]);return [at(m,p),*[rod(np.array(p)+0,np.array(p)+0,.01)for _ in()]]
def bell(r,h,p,a='y'):return C(r,h,p,a,r*.35)
def panel(w,h,p,nx=4,ny=2,flat='z'):
    o=[]
    for i in range(nx):
        for j in range(ny):
            c=((i+.5)/nx-.5)*w,((j+.5)/ny-.5)*h
            e=(w/nx*.94,h/ny*.94)
            if flat=='z':o.append(B(e[0],e[1],.03,(p[0]+c[0],p[1]+c[1],p[2])))
            else:o.append(B(e[0],.03,e[1],(p[0]+c[0],p[1],p[2]+c[1])))
    return o
def legs(n,r0,r1,y0,y1,rad=.04,off=0,pad=.18):
    o=[]
    for i in range(n):
        t=2*np.pi*i/n+off;c,s=np.cos(t),np.sin(t)
        o+=[rod([r0*c,y0,r0*s],[r1*c,y1,r1*s],rad),rod([r0*c,y0-.45*(y0-y1),r0*s],[r1*c,y1+.05,r1*s],rad*.7),C(pad,.06,(r1*c,y1,r1*s))]
    return o
def rover(l,w,h,wr,n,y=0):
    return [C(wr,w*.16,(l*(i/(n-1)-.5),y,s*w*.6),'z')for i in range(n)for s in(-1,1)]
def sputnik():return [Q(.58)]+[rod([.1*s,0,.1*t],[-2.6,-1.*s-.1,1.*t],.02)for s in(-1,1)for t in(-1,1)]+[C(.6,.05,a='x')]
def sputnik2():return [C(1,2.2,r2=.42),C(.3,.9,(0,1.5,0),r2=.05),Q(.45,(0,.55,0)),C(1.05,.15,(0,-1.1,0))]+[rod([.6,-1,0],[2,-1.6,0]),rod([-.6,-1,0],[-2,-1.6,0])]
def vanguard():return [Q(.5)]+[rod([0,0,0],[1.5*np.cos(t),1.5*np.sin(t)*c,1.5*np.sin(t)*s],.02)for t,c,s in((0,1,0),(np.pi,1,0),(np.pi/2,1,0),(-np.pi/2,1,0),(np.pi/2,0,1),(-np.pi/2,0,1))]+[B(.2,.2,.03,(x,y,.47))for x,y in((0,.2),(0,-.2))]
def sputnik3():return [C(1.0,3.0,r2=.12),C(1.03,.25,(0,-1.5,0))]+[rod([.9*np.cos(t),-1.2,.9*np.sin(t)],[2.2*np.cos(t),-2,2.2*np.sin(t)])for t in np.arange(4)*np.pi/2+.5]+[C(.18,.4,(.45,0,.35),'x'),C(.14,.3,(-.4,.3,.35),'x')]
def pioneer1():return [C(.75,.35),C(.75,.45,(0,.4,0),r2=.3),C(.75,.45,(0,-.4,0),r2=None),bell(.25,.5,(0,-.85,0)),C(.2,.35,(0,.8,0))]+[rod([.7,0,0],[1.6,0,0]),rod([-.7,0,0],[-1.6,0,0])]
def pioneer5():
    o=[C(.8,1.1),C(.6,.25,(0,.65,0))]+dish(.6,(0,.95,0))+[rod([0,.9,0],[0,1.5,0],.03),rod([.8,0,0],[2.8,.2,0],.03),B(.15,.2,.15,(2.8,.2,0)),bell(.25,.4,(0,-.75,0))]
    return o+[B(.18,.95,.03,(.0,0,.8)).apply_transform(RM(2*np.pi*i/16,[0,1,0]))for i in range(16)]
def tiros():return [C(1,.9,n=18),C(.95,.06,(0,.48,0),n=18),C(.15,.25,(.4,-.55,.3)),C(.15,.25,(-.4,-.55,-.2))]+[rod([.8*np.cos(t),-.45,.8*np.sin(t)],[1.6*np.cos(t),-1.2,1.6*np.sin(t)])for t in np.arange(4)*np.pi/2+.4]+[rod([0,.45,0],[0,1.1,0])]
def vostok(two=False):
    o=[Q(1.15,(0,1.1,0)),C(1.2,.9,(0,-.55,0),r2=.9),C(.75,.8,(0,-1.4,0),r2=1.2),bell(.35,.4,(0,-1.95,0))]
    o+=[Q(.17,(1.12*np.cos(t),.02,1.12*np.sin(t)))for t in np.arange(14)*2*np.pi/14]+[C(.42,.1,(.1,1.25,1.13),'z'),C(.2,.1,(.75,1.5,.75),'z')]
    if two:o+=[C(.6,.6,(0,2.35,0),r2=.35),C(.42,1.3,(1.6,1.2,.2),'x'),C(.5,.15,(2.2,1.2,.2),'x')]
    return R(o,-90,'z')
def voskhod():return vostok(True)
def luna1():return [Q(.6),C(.63,.06),rod([0,.5,0],[0,1.8,0],.03)]+[rod([.4*np.cos(t),.3,.4*np.sin(t)],[1.3*np.cos(t),1.4,1.3*np.sin(t)],.018)for t in np.arange(4)*np.pi/2+.4]+[C(.1,.12,(.35,-.45,.2)),C(.1,.12,(-.35,-.4,.25))]
def luna3():return [C(.6,1.0),C(.75,.12,(0,.5,0)),C(.75,.12,(0,-.5,0)),Q(.6,(0,.5,0),(1,.6,1)),Q(.6,(0,-.5,0),(1,.5,1)),C(.18,.2,(0,.9,0))]+[B(.22,.75,.04,(0,0,.62)).apply_transform(RM(2*np.pi*i/10,[0,1,0]))for i in range(10)]+[rod([.4,.6,0],[1.2,1.5,0]),rod([-.4,.6,0],[-1.2,1.5,0]),rod([.4,-.6,0],[1.2,-1.5,0]),rod([-.4,-.6,0],[-1.2,-1.5,0])]
def luna9():
    o=[Q(.29,s=(1,.95,1)),C(.07,.35,(0,.35,0)),C(.1,.1,(0,.55,0))]
    for i in range(4):
        t=i*np.pi/2+.5;p=Q(.3,(0,0,0),(.75,.08,.5));p.apply_transform(RM(.5,[0,0,1]));p.apply_translation([.52,-.12,0]);p.apply_transform(RM(t,[0,1,0]));o.append(p);o.append(rod([.2*np.cos(t+.78),.2,.2*np.sin(t+.78)],[.5*np.cos(t+.78),1.0,.5*np.sin(t+.78)],.008))
    return o
def luna10():return [C(.55,1.0,(0,.2,0),r2=.38),Q(.38,(0,.7,0),(1,.5,1)),Q(.55,(0,-.75,0)),C(.75,.12,(0,-.3,0)),bell(.3,.4,(0,-1.4,0)),B(.3,.8,.35,(.7,-.5,0)),B(.3,.8,.35,(-.7,-.5,0)),rod([0,.8,0],[0,1.6,0])]
def luna16():
    o=[Q(.45,(x,0,z))for x in(-.6,.6)for z in(-.6,.6)]+[C(.3,1.2,(x,0,0),'z')for x in(-.6,.6)]+[B(1.6,.15,1.6,(0,.45,0)),bell(.3,.4,(0,-.55,0)),C(.55,.5,(0,.8,0)),Q(.25,(.35,1.15,0)),Q(.25,(-.35,1.15,0)),Q(.25,(0,1.15,.35)),Q(.25,(0,1.15,-.35)),C(.28,.4,(0,1.45,0)),Q(.25,(0,1.8,0))]
    return o+legs(4,.8,1.7,.4,-1.0,.05,np.pi/4,.25)+[rod([.9,.4,.5],[1.5,1.5,.7],.05),C(.1,.4,(1.5,1.5,.7),'x')]
def ranger():return [C(.7,.35,n=6),C(.5,1.1,(0,.75,0),r2=.3),C(.3,.4,(0,1.5,0),r2=.12)]+panel(1.5,.7,(1.6,-.05,0),4,3,'y')+panel(1.5,.7,(-1.6,-.05,0),4,3,'y')+dish(.6,(0,-.75,.4),'z',.25)+[rod([0,-.1,0],[0,-.75,.4],.03),B(.3,.15,.05,(0,.8,.44))]
def surveyor():
    o=legs(3,.5,1.6,.3,-.9,.045,.5,.25)+[C(.45,.3,(0,-.2,0)),Q(.42,(0,-.35,0)),rod([0,0,0],[0,2.2,0],.05),B(.4,.4,.35,(.55,.15,.2)),B(.4,.4,.35,(-.5,.15,.2)),C(.09,.7,(.3,.7,.5)),C(.13,.15,(.3,1.1,.5))]
    return o+R(panel(1.0,.9,(-.55,2.3,0),4,3,'y'),25,'z',(0,2.2,0))+R(panel(.9,.9,(.6,2.3,0),1,1,'y'),25,'z',(0,2.2,0))+[rod([.7*np.cos(t),0,.7*np.sin(t)],[.7*np.cos(t+2.094),0,.7*np.sin(t+2.094)],.03)for t in(.5,2.594,4.688)]
def lunarorbiter():
    o=[C(.7,.12,(0,-.5,0)),C(.55,.12,(0,.5,0)),Q(.3,(.25,.15,.1)),Q(.3,(-.25,.15,.1)),Q(.35,(0,-.2,.3),(1,.8,.8)),bell(.2,.4,(0,.8,0)),rod([.6,-.5,0],[1.9,-.5,0],.03)]
    for i in range(4):o+=R(panel(1.0,.8,(1.3,-.5,0),4,3,'y'),45+90*i,'y')
    return o+dish(.45,(2.0,-.5,0),'x',.25)
def lunokhod():return rover(1.9,1.7,0,.26,4,-.5)+[C(.85,.55,(0,.15,0),r2=1.05),C(1.05,.06,(0,.45,0))]+R([C(1.05,.08,(-1.0,.5,0))],-55,'z',(-1.0,.5,0))+[C(.09,.2,(.95,.15,.2),'x'),C(.09,.2,(.95,.15,-.2),'x'),rod([.6,.4,.3],[.7,1.2,.3],.03),C(.13,.4,(.7,1.3,.3),r2=.03),rod([.6,.4,-.4],[.6,1.0,-.4],.02)]
def soyuz(L=1.0):
    o=[Q(1.1,(2.3,0,0),(1.05,1,1)),C(.6,.4,(3.4,0,0),'x'),C(1.08,2.0,(.45,0,0),'x',.65),Q(1.08,(-.5,0,0),(.25,1,1)),C(1.1,2.0,(-1.75,0,0),'x'),C(1.35,.7,(-2.9,0,0),'x',1.1),bell(.4,.4,(-3.4,0,0),'x'),rod([3.5,0,0],[4.1,0,0],.06)]
    for s in(-1,1):o+=panel(1.2,3.3,(-1.9,s*3.0,0),3,4)+[rod([-1.9,s*1.0,0],[-1.9,s*1.5,0],.05)]
    return o
def shenzhou():
    o=[C(1.1,2.2,(2.6,0,0),'x'),C(.6,.5,(3.9,0,0),'x'),C(1.2,2.0,(.5,0,0),'x',.75),C(1.25,2.4,(-1.8,0,0),'x'),C(1.4,.5,(-3.1,0,0),'x',1.25),bell(.4,.4,(-3.5,0,0),'x')]
    for s in(-1,1):o+=panel(1.8,4.2,(-1.9,s*3.6,0),3,5)+[rod([-1.9,s*1.2,0],[-1.9,s*1.6,0],.05)]
    return o
def n1():return [C(8.5,30,(0,-37,0),r2=5.2),C(5,20,(0,-11,0),r2=3.8),C(3.7,12,(0,6,0),r2=3),C(3,14,(0,20,0)),C(3,6,(0,30,0),r2=1.3),C(1.2,4,(0,35,0),r2=.4),rod([0,36,0],[0,43,0],.35)]+[bell(.9,2,(6.6*np.cos(t),-53,6.6*np.sin(t)))for t in np.arange(24)*2*np.pi/24]+[C(5.4,.6,(0,-21,0)),C(3.9,.5,(0,-1,0)),C(8.6,.6,(0,-51,0))]
def salyut():
    o=[C(1.0,2.2,(4.6,0,0),'x'),C(1.45,.7,(3.2,0,0),'x',1.0),C(1.45,3.0,(1.4,0,0),'x'),C(2.05,1.0,(-.6,0,0),'x',1.45),C(2.05,3.6,(-2.9,0,0),'x'),C(1.1,1.6,(-5.5,0,0),'x'),C(.5,.5,(5.9,0,0),'x')]
    for s in(-1,1):o+=panel(1.6,4.2,(1.6,s*3.7,0),3,5)
    return o+panel(1.6,4.2,(1.6,0,3.7),3,5,'y')
def tiangong1():return [C(1.7,4.5,(1.2,0,0),'x'),C(1.25,.7,(-1.4,0,0),'x',1.7),C(1.25,3.0,(-3.2,0,0),'x'),C(.7,.7,(3.8,0,0),'x'),bell(.4,.5,(-4.9,0,0),'x')]+panel(2.0,6,(-3.2,4.4,0),3,6)+panel(2.0,6,(-3.2,-4.4,0),3,6)
def tiangong():
    o=[C(2.1,7,(-3,0,0),'x'),C(1.4,5,(3,0,0),'x'),Q(1.4,(6.6,0,0)),C(.7,1.2,(8.2,0,0),'x')]
    for s in(-1,1):o+=[C(2.1,8,(6.6,0,s*6.5),'z'),C(1.4,5,(6.6,0,s*12.5),'z')]+panel(4,14,(6.6,8.5,s*15),3,9)+panel(4,14,(6.6,-8.5,s*15),3,9)
    return o+panel(3,8,(2.6,5.8,0),3,6)+panel(3,8,(2.6,-5.8,0),3,6)
def marsflyby():return [C(.55,1.6),Q(.55,(0,.8,0),(1,.5,1)),C(.55,.9,(0,-1.2,0))]+panel(.9,1.6,(1.1,0,0),3,4)+panel(.9,1.6,(-1.1,0,0),3,4)+dish(.85,(0,.2,-.6),'z',.3)+[rod([0,1,0],[0,2.0,0]),Q(.2,(1.7,0,0)),Q(.2,(-1.7,0,0))]
def mariner():
    o=[C(.7,.45,n=8),bell(.2,.3,(0,.4,.2)),B(.35,.4,.35,(0,-.5,0)),C(.1,.3,(.08,-.75,.1)),rod([.25,.2,0],[.25,1.6,0],.05)]+dish(.6,(-.2,.45,.1),'y',.25)
    for i in range(4):o+=R(panel(1.9,.85,(1.85,.2,0),6,3,'y'),90*i,'y')
    return o
def mars3():return [C(.9,2.0),C(1.1,.3,(0,-1.1,0)),bell(.4,.5,(0,-1.5,0)),C(1.55,1.0,(0,1.75,0),r2=.35),C(.4,.4,(0,1.1,0))]+panel(1.1,2.2,(1.6,-.1,0),4,6)+panel(1.1,2.2,(-1.6,-.1,0),4,6)+dish(1.1,(0,-.1,.95),'z',.3)
def marsorbiter():return [B(1.5,1.7,1.5),bell(.25,.35,(0,-1.0,0)),B(.4,.35,.3,(.35,.98,.3)),C(.16,.4,(-.35,1.0,.3)),C(.1,.25,(-.35,1.0,-.2))]+panel(2.6,1.5,(2.6,0,0),6,4)+panel(2.6,1.5,(-2.6,0,0),6,4)+[rod([-1.3,0,0],[1.3,0,0],.06)]+dish(.85,(0,.1,.85),'z',.3)+[rod([0,.1,.85],[0,.1,1.5],.03),C(.1,.08,(0,.1,1.5),'z')]
def sojourner():return rover(1.3,1.0,0,.2,3,-.35)+[B(1.1,.3,.7,(0,0,0)),*panel(1.3,.95,(0,.25,0),6,4,'y'),rod([-.45,.25,-.3],[-.45,1.1,-.3],.02)]+[rod([-.65,-.35,s*.5],[0,-.05,s*.5],.03)for s in(-1,1)]+[rod([.65,-.35,s*.5],[0,-.05,s*.5],.03)for s in(-1,1)]
def venera():return [C(.55,1.7),Q(.6,(0,-1.2,0)),C(.55,.4,(0,1.0,0),r2=.3),bell(.2,.3,(0,1.35,0))]+panel(1.0,1.7,(1.15,.1,0),4,6)+panel(1.0,1.7,(-1.15,.1,0),4,6)+dish(1.0,(0,.1,.6),'z',.3)
def venera9():return [Q(.5,(0,.4,0)),C(1.05,.1,(0,1.0,0)),C(.4,.9,(0,1.4,0)),C(.75,.12,(0,-.75,0)),C(.62,.1,(0,-.62,0)),C(.12,.3,(.45,.5,.2),'x'),C(.12,.3,(-.45,.5,.2),'x')]+[rod([.4*np.cos(t),.2,.4*np.sin(t)],[.65*np.cos(t),-.7,.65*np.sin(t)],.035)for t in np.arange(8)*np.pi/4]+[C(.09,1.0,(.28*np.cos(t),1.9,.28*np.sin(t)))for t in(0,)]+[revolve([[.7,-.05],[.8,-.05],[.8,.05],[.7,.05],[.7,-.05]],sections=40)][:0]
def hayabusa():return [B(1.1,.9,1.3)]+panel(1.9,1.5,(1.75,.35,0),4,3,'y')+panel(1.9,1.5,(-1.75,.35,0),4,3,'y')+dish(.6,(0,.5,.1),'y',.25)+[C(.12,.9,(.2,-.85,.3)),C(.22,.15,(.2,-1.3,.3),r2=.12),C(.12,.15,(-.3,0,.7),'z'),C(.12,.15,(.3,0,.7),'z'),C(.2,.15,(0,.2,.7),'z')]
def newhorizons():return [C(1.1,.7,n=3),*dish(1.05,(0,.4,0),'y',.28),rod([0,.4,0],[0,1.2,0],.05),C(.16,.12,(0,1.2,0)),C(.22,1.1,(1.5,0,0),'x'),B(.35,.3,.4,(-.6,0,.55)),C(.13,.4,(-.2,-.05,.75),'z')]
def dfh():return [Q(.5),C(.51,.1,n=18)]+[rod([0,0,0],[1.7*np.cos(t),-.25,1.7*np.sin(t)],.015)for t in np.arange(4)*np.pi/2+.5]+[C(.1,.25,(0,.55,0))]
def vikram():return [B(1.6,.8,1.6),*panel(1.2,.6,(0,0,.83),5,3),C(.35,.3,(.3,.55,.1)),rod([-.5,.4,0],[-.5,1.0,0]),*[bell(.18,.3,(x,-.55,z))for x in(-.4,.4)for z in(-.4,.4)]]+legs(4,1.0,1.7,.1,-1.1,.05,np.pi/4,.22)+R([B(.9,.04,.7,(1.2,-.6,0))],-38,'z',(1.0,-.5,0))+[B(.45,.2,.35,(2.35,-.9,.1))]+[C(.09,.08,(2.35+x,-1.03,.1+z),'z')for x in(-.17,.17)for z in(-.22,.22)]
def change():return [B(1.7,.7,1.7),Q(.38,(.45,-.4,.45)),Q(.38,(-.45,-.4,.45)),bell(.35,.4,(0,-.65,0))]+legs(4,1.05,1.9,.2,-1.1,.06,np.pi/4,.28)+panel(1.4,1.1,(1.7,.5,0),4,3,'y')+panel(1.4,1.1,(-1.7,.5,0),4,3,'y')+[C(.5,.5,(0,.65,0)),Q(.4,(0,1.0,0),(1,.7,1)),rod([.5,.4,.5],[.5,1.3,.5])]
def spaceshipone():
    w=trimesh.convex.convex_hull(np.array([[-1.6,0,0],[1,0,0],[-1.6,0,2.4],[-.3,0,2.4],[-1.6,.18,0],[1,.18,0],[-1.6,.08,2.4],[-.3,.08,2.4]]));v=w.copy();v.apply_transform(np.diag([1,1,-1,1]))
    return [C(.75,2.6,(0,.2,0),'x'),C(.75,1.5,(2.05,.2,0),'x',.12),C(.75,.9,(-1.75,.2,0),'x').apply_scale(1),bell(.4,.5,(-2.4,.2,0),'x'),w,v]+[B(3.0,.16,.16,(-2.2,.15,s*2.4))for s in(-1,1)]+[B(.7,1.2,.08,(-3.2,.5,s*2.4))for s in(-1,1)]+[B(.8,.05,1.1,(-3.3,.2,s*2.95))for s in(-1,1)]+[C(.13,.06,(1.9+.2*i,.62-.1*i,.42),'z')for i in range(3)]
def falcon():return [C(1.83,42,(0,-14,0)),C(1.83,13,(0,14,0)),C(2.6,8,(0,24.5,0)),C(2.6,5,(0,31,0),r2=.5),C(1.95,.5,(0,7,0))]+[bell(.5,1.4,(1.3*np.cos(t),-35.6,1.3*np.sin(t)))for t in np.arange(8)*np.pi/4]+[B(1.4,.2,1.6,(2.5*np.cos(t),4.5,2.5*np.sin(t)))for t in np.arange(4)*np.pi/2+.78]+[C(.35,9,(1.9*np.cos(t),-30,1.9*np.sin(t)))for t in np.arange(4)*np.pi/2+.4]
def dragon():return R([C(1.98,2.9,(0,.6,0),r2=1.15),Q(1.15,(0,2.05,0),(1,.55,1)),C(1.98,.4,(0,-1.0,0)),C(1.85,3.5,(0,-3.0,0))]+[B(.08,3.0,.9,(2.2*np.cos(t),-3.2,2.2*np.sin(t)))for t in(0,np.pi)]+[C(.24,.1,(x,.9,1.65),'z')for x in(-.45,.45)]+[Q(.35,(1.5*np.cos(t),-.1,1.5*np.sin(t)),(1,2,1))for t in np.arange(4)*np.pi/2+.78],-90,'z')
def newshepard():return [C(1.85,13,(0,-5,0)),C(1.95,1.6,(0,2.2,0)),C(1.85,2.6,(0,4.4,0),r2=1.3),Q(1.3,(0,5.7,0),(1,.5,1)),bell(.6,1.2,(0,-12,0))]+[B(1.8,2.6,.12,(2.5,-9.5,0)),B(1.8,2.6,.12,(-2.5,-9.5,0))]+[C(.45,.1,(x,4.5,1.55),'z')for x in(-.7,.0,.7)]
def starship():return [C(4.5,69,(0,-28,0)),C(4.5,34,(0,25,0)),C(4.5,14,(0,49,0),r2=1.5),Q(1.5,(0,56,0)),C(4.6,1.8,(0,7,0))]+[B(4,12,.5,(6,15,0)),B(4,12,.5,(-6,15,0)),B(2.8,8,.5,(4.8,46,0)),B(2.8,8,.5,(-4.8,46,0))]+[B(3,.6,3,(5.8*np.cos(t),4,5.8*np.sin(t)))for t in np.arange(4)*np.pi/2+.78]+[bell(.7,2,(3.7*np.cos(t),-63.5,3.7*np.sin(t)))for t in np.arange(20)*np.pi/10]
def orion():
    o=[C(2.5,2.4,(0,1.7,0),r2=.95),C(.95,.4,(0,3.1,0)),C(2.5,.35,(0,.3,0)),C(2.05,2.7,(0,-1.4,0)),C(2.55,.4,(0,-.1,0)),bell(1.2,1.4,(0,-3.4,0))]
    for i in range(4):o+=R(panel(6.2,2.0,(6.0,-1.9,0),3,2),45+90*i,'y')
    return o+[B(.5,.4,.1,(x,1.9,1.72))for x in(-.6,.6)]
def commlander():return [C(.95,.5,n=8),C(.95,.9,(0,.7,0),n=8,r2=.85),Q(.35,(.5,-.3,.5)),Q(.35,(-.5,-.3,.5)),bell(.3,.45,(0,-.55,0)),*panel(.55,.7,(0,.7,.92),4,4),rod([.3,1.1,0],[.3,1.8,0],.03),C(.15,.05,(.3,1.8,0)),C(.35,.3,(-.25,1.25,0))]+legs(4,.9,1.8,.2,-1.1,.05,np.pi/4,.24)
def cubesat():return [B(.6,1.2,.6)]+panel(1.2,1.1,(1.0,0,0),3,4)+panel(1.2,1.1,(-1.0,0,0),3,4)+[C(.1,.1,(0,.62,.1)),rod([.2,.6,.2],[.2,1.1,.2],.01)]
PICK={"InSight Cruise Lander":"panels deployed","Mars Global Surveyor":"mapping"}
def load(key):
    if key.startswith("nasa:"):
        d=os.path.join(GLB,key[5:]);fs=sorted(os.listdir(d));w=PICK.get(key[5:]);fs=[f for f in fs if(w in f if w else True)];f=min(fs,key=len)
        s=trimesh.load(os.path.join(d,f),force="scene");T=[]
        for n in s.graph.nodes_geometry:
            M,g=s.graph[n];g=s.geometry[g]
            if hasattr(g,"faces")and len(g.faces):v=trimesh.transform_points(g.vertices,M);T.append(v[g.faces])
        return np.concatenate(T)
    ms=globals()[key]();return np.concatenate([m.vertices[m.faces]for m in ms if m is not None])
def name(key):return re.sub(r"[^a-z0-9]+","_",key.replace("nasa:","n ").lower()).strip("_")[:40]
VIEW={"nasa:Space Shuttle (A)":(35,25),"starship":(25,8),"falcon":(25,8),"n1":(25,8),"nasa:Saturn V":(25,8)}
FULL={"Dawn","Juno","MErcury Surface, Space ENvironment, GEochemistry, and Ranging","Cassini-Huygens","Mars Reconnaissance Orbiter","Lunar Reconnaissance Orbiter","Parker Solar Probe"}
def render(key):
    T=load(key).astype(np.float64);P=T.reshape(-1,3);P=P[np.isfinite(P).all(1)];lo,hi=np.percentile(P,.02,0),np.percentile(P,99.98,0);T=T-(lo+hi)/2
    e=hi-lo;yaw,pit=VIEW.get(key,(32,20))
    tall=e[1]>1.8*max(e[0],e[2])
    if tall:T=T@RM(np.radians(yaw),[0,1,0])[:3,:3].T@RM(np.radians(90),[0,0,1])[:3,:3].T@RM(np.radians(28),[0,1,0])[:3,:3].T@RM(np.radians(14),[1,0,0])[:3,:3].T
    else:T=T@RM(np.radians(yaw),[0,1,0])[:3,:3].T@RM(np.radians(pit),[1,0,0])[:3,:3].T
    P=T.reshape(-1,3);q=0 if key.split(':')[-1].split(' (')[0]in FULL else .05;lo,hi=np.percentile(P,q,0),np.percentile(P,100-q,0);w,h=W*S,H*S
    k=min(w*.84/(hi[0]-lo[0]),h*.80/(hi[1]-lo[1]));c=(lo+hi)/2;V=(T-c)*k;V[...,1]*=-1;V[...,0]+=w/2;V[...,1]+=h/2
    V=np.ascontiguousarray(V.reshape(-1,9),np.float32);D=np.zeros((h,w),np.float32);N=np.zeros((h,w,3),np.float32);L.rast(V,len(V),w,h,D,N)
    hit=D>-1e8;Z=np.where(hit,D,-4000.).astype(np.float32);E=np.zeros((h,w),np.float32)
    for ax in(0,1):
        a,b=np.roll(Z,1,ax),np.roll(Z,-1,ax);lap=np.abs(a+b-2*Z);E=np.maximum(E,np.clip((lap-5)/8,0,1))
        dn=1-(N*np.roll(N,1,ax)).sum(2);E=np.maximum(E,np.clip((dn-.12)/.25,0,.75)*(hit&np.roll(hit,1,ax)))
    sh=np.clip(N[...,2]*.35-N[...,1]*.4+N[...,0]*.35,0,1)
    img=np.where(hit,.075+.17*sh,0)+E*.85;img=cv2.resize(np.clip(img,0,1).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    glow=cv2.GaussianBlur(img,(0,0),7)*.35;img=np.clip(img*1.15+glow,0,1)
    a=(img*255).astype(np.uint8);open(f"{OUT}/{name(key)}.img","wb").write(cv2.imencode(".png",cv2.merge([np.full_like(a,255)]*3+[a]))[1].tobytes());return len(T)
def photos(src,out):
    """NASA pictures (public domain): photographs are cropped, surface maps are put on a lit globe."""
    def save(n,i):open(f"{out}/{n}.img","wb").write(cv2.imencode(".jpg",cv2.resize(i,(768,432),interpolation=cv2.INTER_AREA),[1,90])[1].tobytes())
    def crop(i,cx=.5,cy=.5,w=1.):
        h,W0=i.shape[:2];cw=int(min(W0*w,h*16/9));ch=cw*9//16;x=int(np.clip(W0*cx-cw/2,0,W0-cw));y=int(np.clip(h*cy-ch/2,0,h-ch));return i[y:y+ch,x:x+cw]
    rd=lambda n:cv2.imread(f"{src}/{n}.jpg")
    save("f_moon",crop(rd("Moon"),.5,.42));save("f_terrain",crop(rd("Moon - Lunar Terrain"),.5,.4));save("f_farside",crop(rd("Moon - Lunar Far Side"),.5,.4));save("f_bootprint",crop(rd("Moon - Apollo Astronaut Bootprint"),.55,.6));save("f_flightdeck",crop(rd("Discovery Flight Deck Panels s103e0163"),.5,.5))
    e=rd("Earth (B)");save("f_earth",crop(e,.525,.575,.62))
    yy,xx=np.mgrid[0:864,0:1536].astype(np.float32);X=(xx-768)/390;Y=(432-yy)/390;r=X*X+Y*Y;Z=np.sqrt(np.clip(1-r,0,1))
    for n,f,lon in(("mars","Mars",.33),("venus","Venus",.2),("jupiter","Jupiter",.3),("pluto","Pluto",.5),("europa","Jupiter - Europa",.5)):
        m=rd(f);h,w=m.shape[:2];u=((np.arctan2(X,Z)/(2*np.pi)+lon)%1*w).astype(np.float32);v=((.5-np.arcsin(np.clip(Y,-1,1))/np.pi)*(h-1)).astype(np.float32)
        g=cv2.remap(m,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP).astype(np.float32);li=np.clip(-X*.55+Y*.25+Z*.8,0,1)**.8*(r<1)
        save("f_"+n,np.clip(g*li[...,None],0,255).astype(np.uint8))
if __name__=="__main__":
    if ONLY[:1]==["photos"]:photos(ONLY[1],OUT);sys.exit()
    ms=[dict(art=s.strip().split("|")[13])for f in(1,2)for s in open(f"{K}/Tools/arsiv/gorevler_{f}.txt",encoding="utf-8")if s.strip()and s[0]!="#"]
    for k in ONLY or sorted({m["art"]for m in ms}):
        try:print(name(k),render(k),flush=True)
        except Exception as ex:print("HATA",k,repr(ex)[:200],flush=True)
