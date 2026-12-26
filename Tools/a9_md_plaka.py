# Koridorun pirinç plakaları: beş gerçek uçuş, altıncısı boş (bugünün) -> Paket/Medya/SM_MD_Plaka.fbx + T_MD_Plaka.png.   python3 Tools/a9_md_plaka.py [bak]
# Yer: yeraltı koridorunun sağ duvarı, tünel ekseni (Tools/a9_kr_mesh.py: y = -0,5; saat x = -44,6, kapı x = -38,6). Metin C++ içinde çevirisiyle durur: A9ExpeditionIndoor.cpp, Plaques.
import bpy,cv2,math,os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/Paket/Medya/';W,H=640,420;r=np.random.default_rng(1957)
F=lambda z,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf'%('-Bold' if b else ''),z)
P=[('4 OCTOBER 1957','SPUTNIK 1',('THE FIRST ARTIFICIAL SATELLITE','83.6 KILOGRAMS. ONE ORBIT IN 96 MINUTES.')),
('12 APRIL 1961','VOSTOK 1',('YURI GAGARIN','THE FIRST HUMAN IN SPACE. 108 MINUTES.')),
('16 JUNE 1963','VOSTOK 6',('VALENTINA TERESHKOVA','THE FIRST WOMAN IN SPACE. 48 ORBITS.')),
('18 MARCH 1965','VOSKHOD 2',('ALEXEI LEONOV','THE FIRST WALK IN SPACE. 12 MINUTES.')),
('24 DECEMBER 1968','APOLLO 8',('BORMAN, LOVELL, ANDERS','THE FIRST PEOPLE TO ORBIT THE MOON.')),None]
X=(-42.55,-41.87,-41.19,-40.51,-39.83,-37.35);A=np.zeros((1024,2048,4),'uint8');A[:]=(90,90,90,200)
gur=lambda s,sx=None:(lambda a:(a-a.mean())/a.std())(cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f'),(0,0),sigmaX=sx or s,sigmaY=s))
for i,p in enumerate(P):
    I=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(I);d.rectangle([36,36,W*2-37,H*2-37],outline=255,width=4)
    if p:
        d.text((W,130),p[0],font=F(56,0),fill=255,anchor='mm');d.text((W,290),p[1],font=F(132),fill=255,anchor='mm');d.line([W-190,394,W+190,394],fill=255,width=4);b_=58
        while d.textlength(p[2][0],font=F(b_))>W*2-170: b_-=1
        d.text((W,500),p[2][0],font=F(b_),fill=255,anchor='mm');z=46
        while d.textlength(p[2][1],font=F(z,0))>W*2-130: z-=1
        d.text((W,610),p[2][1],font=F(z,0),fill=255,anchor='mm');d.text((W,730),'CAPE HALCYON SPACE CENTER',font=F(30,0),fill=255,anchor='mm')
    m=np.asarray(I.resize((W,H),Image.LANCZOS)).astype('f')/255;t=np.float32((92,154,184))[None,None]*(1+.050*gur(.7,60)+.05*gur(50)+.02*gur(1.))[...,None];q=88+10*gur(20)        # fırçalı pirinç
    yy,xx=np.mgrid[:H,:W];kd=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy));kar=np.clip(np.exp(-kd/26.)*.62+.20*np.clip(gur(14),0,2)*np.exp(-(kd/62.)**2),0,.7)                                  # kenarda kararma
    if p:                                                                    # parmakların değdiği yer parlak kalır
        el=np.exp(-(((xx-W*.5)/150.)**2+((yy-H*.35)/60.)**2));t*=(1+.12*el)[...,None];q-=26*el
    t*=(1-kar)[...,None];q+=70*kar;isik=np.roll(m,1,0)-m;t=t*(1-.86*m[...,None])+np.float32((20,24,28))*.86*m[...,None];t*=(1+.55*np.clip(isik,-1,1))[...,None];q+=60*m
    for sx in(20,W-20):
        for sy in(20,H-20): cv2.circle(t,(sx,sy),9,(70,118,142),-1,cv2.LINE_AA);cv2.circle(t,(sx,sy),9,(28,44,54),1,cv2.LINE_AA);a=r.uniform(0,3.14);cv2.line(t,(int(sx-7*math.cos(a)),int(sy-7*math.sin(a))),(int(sx+7*math.cos(a)),int(sy+7*math.sin(a))),(22,30,36),2,cv2.LINE_AA)
    if not p:                                                                # boş plaka: üstünde yalnız kurşun kalemle bir soru
        J=Image.new('L',(W,H),0);ImageDraw.Draw(J).text((W/2,H*.47),'16 JULY 1969 ?',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf',34),fill=255,anchor='mm');j=np.asarray(J.rotate(1.6)).astype('f')/255*np.clip(.55+.3*gur(1.2),0,1);t=t*(1-.6*j[...,None])+np.float32((60,62,66))*.6*j[...,None]
    x0,y0=(i%3)*682,(i//3)*512;A[y0:y0+H,x0:x0+W,:3]=t.clip(0,255);A[y0:y0+H,x0:x0+W,3]=q.clip(62,240)
cv2.imwrite(K+'T_MD_Plaka.png',A)
if 'bak' in sys.argv: cv2.imwrite('/tmp/plaka.jpg',A[:940,:,:3])
V=[];FC=[];U=[];w,h,D=.46,.302,.012
for i,x in enumerate(X):
    x0,y0=(i%3)*682,(i//3)*512;uv=lambda a,b:((x0+2+a*(W-4))/2048,1-(y0+2+b*(H-4))/1024);y=-.5;z=1.52;e=(.01 if i!=3 else .018)*(1 if i%2 else -1)*.6;c=lambda a,b:(x-(a-.5)*w*1+(b-.5)*h*e,z-(b-.5)*h-(a-.5)*w*e)      # duvara bakan için sağ = -x
    n=len(V);C=[c(0,1),c(1,1),c(1,0),c(0,0)];V+=[(a,y+D,b) for a,b in C]+[(a,y,b) for a,b in C];FC.append((n,n+1,n+2,n+3));U.append([uv(0,1),uv(1,1),uv(1,0),uv(0,0)])
    for k in range(4): j=(k+1)%4;FC.append((n+4+k,n+4+j,n+j,n+k));U.append([uv(.02,.02)]*4)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_MD_Plaka');me.from_pydata([tuple(100*c for c in v) for v in V],[],FC);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([u for f in U for u in f]).ravel());me.materials.append(bpy.data.materials.new('M_MD_Plaka'))
print('ilk yüz normali',tuple(round(v,2) for v in me.polygons[0].normal));o=bpy.data.objects.new('SM_MD_Plaka',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_MD_Plaka.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
