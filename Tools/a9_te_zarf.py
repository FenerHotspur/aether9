# Nora'nın cevap zarfı: SM_TE_Zarf.fbx + T_TE_Zarf.png. Kurgusal pul (küçük deniz feneri), daktiloyla yazılmış adres.   python3 Tools/a9_te_zarf.py
import bpy,numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Daktilo/';r=np.random.default_rng(18);W,H=1024,512
def kagit(c): n=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f'),(0,0),60);n/=abs(n).max();return np.float32(c)*(1+.05*n+.012*r.normal(0,1,(H,W)))[...,None]
def ciz(a,on):
    I=Image.fromarray(a.clip(0,255).astype('uint8'));d=ImageDraw.Draw(I);F=lambda b:ImageFont.truetype('/tmp/font/CourierPrime-Bold.ttf',b)
    if on:
        for i,s in enumerate(('CDR. T. MARLOW','CREW QUARTERS 14-B, ROOM 6','CAPE HALCYON, FLORIDA')): [d.text((330+k*19.6+r.uniform(-.7,.7),250+44*i+r.uniform(-1.3,1.3)),c,font=F(33),fill=(48,44,58),anchor='ls') for k,c in enumerate(s)]
        for i,s in enumerate(('N. MARLOW','MARLOW FARM')): [d.text((44+k*13+r.uniform(-.5,.5),58+30*i+r.uniform(-.8,.8)),c,font=F(22),fill=(48,44,58),anchor='ls') for k,c in enumerate(s)]
        d.rectangle([850,36,978,196],fill=(236,232,220));d.rectangle([860,46,968,186],fill=(58,96,118))
        for x in range(850,980,13): [d.ellipse([x-4,y-4,x+4,y+4],fill=(214,204,180)) for y in(36,196)]
        for y in range(36,200,13): [d.ellipse([x-4,y-4,x+4,y+4],fill=(214,204,180)) for x in(850,978)]
        d.polygon([(902,170),(926,170),(921,92),(907,92)],fill=(232,226,206));d.rectangle([905,80,923,92],fill=(240,190,90));d.polygon([(903,80),(925,80),(914,68)],fill=(150,50,40));[d.rectangle([904-0,y,924,y+9],fill=(168,60,48)) for y in(112,140)];d.text((868,182),'6c',font=F(24),fill=(236,232,220),anchor='ls')
        for q in range(3): d.arc([720+q*2,50,850+q*2,180],0,360,fill=(70,64,72),width=2)
        d.arc([738,68,834,162],0,360,fill=(70,64,72),width=2);d.text((786,122),'PORT\nHALCYON',font=F(17),fill=(70,64,72),anchor='mm',align='center')
        for q in range(5): d.line([(846+x,84+q*18+5*math.sin(x/11.)) for x in range(0,120,6)],fill=(66,60,68),width=2)
    else:
        for a_,b_ in(((0,0),(512,300)),((1024,0),(512,300))): d.line([a_,b_],fill=(150,140,116),width=4);d.line([(a_[0],a_[1]+6),(b_[0],b_[1]+6)],fill=(226,216,192),width=3)
        for a_,b_ in(((0,512),(440,258)),((1024,512),(584,258))): d.line([a_,b_],fill=(168,158,134),width=3)
    return np.asarray(I).astype('f')
a=np.vstack([ciz(kagit((214,204,180)),True),ciz(kagit((210,200,176)),False)]);cv2.imwrite(K+'T_TE_Zarf.png',a[:,:,::-1].clip(0,255).astype('uint8'))
L,B,T=22.,10.4,.35;V=[];F=[];U=[]
def q(P,u): i=len(V);V.extend(P);F.append(tuple(range(i,i+4)));U.extend(u)
n=8
z=lambda x:T+.35*math.sin(math.pi*(x+L/2)/L)                                          # içinde kâğıt var: ortası hafif kabarık
for i in range(n):
    x0,x1=-L/2+L*i/n,-L/2+L*(i+1)/n;u0,u1=i/n,(i+1)/n
    q([(x0,-B/2,z(x0)),(x1,-B/2,z(x1)),(x1,B/2,z(x1)),(x0,B/2,z(x0))],[(u0,.5),(u1,.5),(u1,1),(u0,1)]);q([(x1,-B/2,0),(x0,-B/2,0),(x0,B/2,0),(x1,B/2,0)],[(u1,0),(u0,0),(u0,.5),(u1,.5)])
    for s in(-1,1): P=[(x0,s*B/2,0),(x1,s*B/2,0),(x1,s*B/2,z(x1)),(x0,s*B/2,z(x0))];q(P if s<0 else P[::-1],[(u0,.03),(u1,.03),(u1,.04),(u0,.04)])
bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new('SM_TE_Zarf');m.from_pydata(V,[],F);l=m.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32(U).ravel());m.materials.append(bpy.data.materials.new('M_TE_Zarf'));o=bpy.data.objects.new('SM_TE_Zarf',m);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_TE_Zarf.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('zarf',len(F))
