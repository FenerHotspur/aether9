# Bisiklette ellerin duruşu, oyundaki hesabın aynısı (A9TwoWheel.cpp Hands): önce ve sonra iki resim.  python3 Tools/a9_el_onizle.py
import sys;sys.path.insert(0,'/home/claude/aether9/Tools')
import bpy,math,numpy as np
from mathutils import Matrix,Vector
from a9_el_tutus import *
temiz();E=[(el(s)) for s in(False,True)]
bpy.ops.import_scene.fbx(filepath=R+'Kaynak_Varliklar/Paket/Dis/SM_BK_Catal.fbx');fo=[o for o in bpy.context.selected_objects if o.type=='MESH'][0];M0=fo.matrix_world.copy()
def malz(ad,c): m=bpy.data.materials.new(ad);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;return m
MF,MH,MS=malz('f',(.45,.45,.45)),malz('h',(.62,.36,.26)),malz('s',(.05,.08,.2));fo.data.materials.clear();fo.data.materials.append(MF)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=10;sc.render.resolution_x,sc.render.resolution_y=960,540;sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.9,1)
l=bpy.data.lights.new('g','SUN');l.energy=3;lo=bpy.data.objects.new('g',l);lo.rotation_euler=(.7,.5,0);sc.collection.objects.link(lo)
n=lambda v:np.asarray(v,float)/np.linalg.norm(v)
FIST=np.array([45,62,35,54,66,39,46,63,40,33,52,38,10,44,34],float)
def kur(grip,drop,obl,CH=1.,hold=(9.,0,-3.4)):     # Unreal cm, sağ +Y; pivot (-19.6,0,70)
    piv=np.array((-19.6,0,70.));eye=np.array((-74.,0,(1.56-.24*CH)*100))
    out=[]
    for s in(0,1):
        S=-1. if s else 1.;Bar=n((-.726,.684*S,-.067));G=np.array((grip[0],grip[1]*S,grip[2]))*100;Sh=eye+np.array((-3,19.*S,-27.));F=n(G-Sh-np.array((10,14.*S,-26.)))
        for _ in range(6):
            X=n(F-Bar*(F@Bar));X=n(X+obl*(F-X));Y=(-Bar if s else Bar);Y=n(Y-X*(X@Y));Z=np.cross(X,Y);Q=np.stack([X,Y,Z],1);C=G-Q@np.array(hold);W=C-Sh;f=np.clip(np.linalg.norm(W),8,57.6);U=n(W);a=(31**2-27**2+f*f)/(2*f);o=math.sqrt(max(31**2-a*a,0));D=np.array((drop[0],drop[1]*S,drop[2]));El=Sh+U*a+n(D-U*(D@U))*o;F=n(C-El)
        print('kol',s,'bilek acisi',round(math.degrees(math.acos(np.clip(F@X,-1,1)))),'dirsek',El.round());out.append((Q,C,El,Sh))
    return out,eye
def ciz(ad,*a,**k):
    o_,eye=kur(*a,**k);L=[];yk=lambda p:(p[0]/100,-p[1]/100,p[2]/100)
    fo.matrix_world=Matrix.Translation((-.196,0,.70))@M0
    for s in(0,1):
        V,W,F,H,g=E[s];Q,C,El,Sh=o_[s];O=coz(FIST,27.,s==1);
        k_=100 if np.abs(V).max()<3 else 1;P=V*k_*[1,-1,1];p=sum(W[:,i:i+1]*(P@O[i][0].T+O[i][1]) for i in range(16));p=p@Q.T+C;me=bpy.data.meshes.new('e');me.from_pydata([yk(x) for x in p],[],F);ob=bpy.data.objects.new('e',me);me.materials.append(MH);sc.collection.objects.link(ob);L.append(ob)
        for A,B,r in((El,C,4.),(Sh,El,5.)):
            c=(A+B)/2;bpy.ops.mesh.primitive_cylinder_add(radius=r/100,depth=np.linalg.norm(B-A)/100,location=yk(c));z=bpy.context.object;z.rotation_mode='QUATERNION';z.rotation_quaternion=(Vector(yk(B))-Vector(yk(A))).to_track_quat('Z','Y');z.data.materials.append(MS);L.append(z)
    c=bpy.data.cameras.new('c');c.angle=math.radians(88);q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);q.location=yk(eye);q.rotation_euler=(math.radians(90-13),0,math.radians(-90));sc.camera=q;sc.render.filepath=ad;bpy.ops.render.render(write_still=True);[bpy.data.objects.remove(x) for x in L+[q]]
if __name__=='__main__':
    ciz('/tmp/elp0.png',(-.235,.300,1.125),(-.2,.42,-1.),0.)
    ciz('/tmp/elp1.png',(-.257,.315,1.122),(-.35,-.30,-1.),.25)
