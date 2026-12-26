# Gazeteler: Content/Data/Media/gazete.txt -> resimler (Content/Data/Media/gz_*.img), masada duran kâğıt SM_MD_Gazete_<0-4>.fbx ve T_MD_Gazete.png.  python3 Tools/a9_md_gazete.py
# Resimler bizimdir ya da çizimdir; gerçek arşiv fotoğrafı değildir ve hiçbirinde gerçek bir kişinin yüzü yoktur.
import bpy,cv2,math,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Medya/';D=R+'Content/Data/Media/';rg=np.random.default_rng(69);W,H=720,460
G=lambda z:ImageFont.truetype(R+'Content/Slate/Fonts/EBGaramond-Regular.ttf',z);S=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf',z)
def baski(a):                                                                # gazete baskısı: gri, kaba nokta, solgun siyah
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype('f');a=(a-a.min())/(a.max()-a.min()+1e-6);y,x=np.mgrid[:H,:W];n=(np.sin((x+y)*2*np.pi/5.2)*np.sin((x-y)*2*np.pi/5.2))*.10;a=np.clip(a*.94+n+rg.normal(0,.02,a.shape),0,1);t=np.float32((188,214,226))*a[...,None]+np.float32((38,40,42))*(1-a[...,None]);return t.clip(0,255).astype('uint8')
def kes(f,x0,y0,x1,y1): a=cv2.imread(f,0);h,w=a.shape;a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)];h,w=a.shape;s=min(w/W,h/H);return a[int(h/2-H*s/2):int(h/2+H*s/2),int(w/2-W*s/2):int(w/2+W*s/2)]
def ciz(f): i=Image.new('L',(W*2,H*2),20);f(ImageDraw.Draw(i));return np.asarray(i)
def uydu(d):
    for _ in range(150): x,y=rg.integers(0,W*2),rg.integers(0,H*2);d.ellipse([x,y,x+2,y+2],fill=int(rg.integers(80,220)))
    for a,b in(((700,360),(150,120)),((700,400),(90,330)),((720,480),(250,820)),((740,470),(420,890))): d.line([a,b],fill=205,width=6)
    for r in range(170,0,-2): t=r/170;d.ellipse([760-r-int(30*(1-t)),420-r-int(40*(1-t)),760+r-int(30*(1-t)),420+r-int(40*(1-t))],fill=int(70+175*(1-t)**.8))
def yorunge(d):
    d.rectangle([0,0,W*2,H*2],fill=225);d.ellipse([420,160,1020,760],outline=60,width=5)
    for k in(-2,-1,0,1,2): h=300*math.cos(k*.5);y=460+300*math.sin(k*.5);d.line([720-h,y,720+h,y],fill=150,width=2)
    for k in(.3,.62,.88): d.ellipse([720-300*k,160,720+300*k,760],outline=150,width=2)
    P=[(720+430*math.cos(t)*math.cos(-.42)-150*math.sin(t)*math.sin(-.42),460+430*math.cos(t)*math.sin(-.42)+150*math.sin(t)*math.cos(-.42)) for t in np.linspace(0,6.283,90)];[d.line([P[i],P[i+1]],fill=30,width=6) for i in range(89) if i%3]
    d.text((250,90),'VOSTOK 1',font=S(46),fill=30,anchor='mm');d.text((250,140),'108 MINUTES',font=S(34),fill=60,anchor='mm')
ay=cv2.imread(K+'T_MD_Kare.png',0)[384+36:384+336,20:490]
for ad,a in(('gz_rampa',kes(R+'website/assets/media/launch-pad-l.webp',0,0,1,1)),('gz_leonov',kes(R+'Kaynak_Varliklar/Paketler_2612/medya/gazete/asil/1965_03_20_gunluk_haber_aleksey_leonov.jpg',.262,.445,.735,.768)),('gz_uydu',ciz(uydu)),('gz_yorunge',ciz(yorunge)),('gz_ay',ay)): open(D+ad+'.img','wb').write(cv2.imencode('.jpg',baski(a),[1,88])[1].tobytes())
L=[]
for l in open(D+'gazete.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    p=l.split('|')
    if l[0]=='@': assert len(p)==5,l;L.append(dict(k=p[0][1:],g=p[1],ad=p[2],yer=p[3],r=p[4],s=[]))
    else: assert len(p)==4 and all(p),l;L[-1]['s'].append((p[0],p[1]))
Pw,Ph=680,980
def sar(d,t,f,w):
    o=[];s=''
    for k in t.split():
        if d.textlength((s+' '+k).strip(),font=f)>w: o.append(s);s=k
        else: s=(s+' '+k).strip()
    return o+[s]
def on(z):
    i=Image.new('RGB',(Pw,Ph),(226,214,188));d=ImageDraw.Draw(i);c=(38,36,34);z_=54
    while d.textlength(z['ad'],font=S(z_))>Pw-70: z_-=1
    d.text((Pw/2,52),z['ad'],font=S(z_),fill=c,anchor='mm');d.line([26,92,Pw-26,92],fill=c,width=3);d.text((30,108),z['g'],font=G(20),fill=c,anchor='lm');d.text((Pw-30,108),z['yer'],font=G(20),fill=c,anchor='rm');d.line([26,124,Pw-26,124],fill=c,width=1);y=134
    for k,t in z['s']:
        if k=='H':
            q=92
            while d.textlength(t,font=S(q))>Pw-60: q-=2
            d.text((Pw/2,y+q*.55),t,font=S(q),fill=c,anchor='mm');y+=q*1.15
        if k=='D': [d.text((Pw/2,y+16+30*n),s,font=G(29),fill=c,anchor='mm') for n,s in enumerate(sar(d,t,G(29),Pw-80))];y+=30*len(sar(d,t,G(29),Pw-80))+12;im=cv2.imdecode(np.fromfile(D+z['r']+'.img','uint8'),1);h=int((Pw-60)*H/W);i.paste(Image.fromarray(cv2.resize(im,(Pw-60,h),interpolation=cv2.INTER_AREA)[:,:,::-1]),(30,int(y)));y+=h+6
        if k=='C': d.text((32,y+10),t,font=G(18),fill=c,anchor='lm');y+=30
        if k=='N': break
    M=[s for k,t in z['s'][:next((n for n,(k,_) in enumerate(z['s']) if k=='N'),99)] if k=='P' for s in sar(d,t,G(20),195)+['']];w=(Pw-60)/3;y0=y+6;n=int((Ph-30-y0)/22);[d.text((30+w*(j//n),y0+22*(j%n)+8),s,font=G(20),fill=c,anchor='lm') for j,s in enumerate(M[:3*n])];[d.line([30+w*q-8,y0,30+w*q-8,Ph-34],fill=(120,114,100)) for q in(1,2)];d.text((Pw/2,Ph-14),'RECONSTRUCTION',font=G(15),fill=(90,84,76),anchor='mm')
    a=np.asarray(i).astype('f');y_,x_=np.mgrid[:Ph,:Pw];a*=(1+.03*np.sin(y_/Ph*np.pi*2)-.10*np.exp(-((y_-Ph/2)/5.)**2)-.12*np.exp(-np.minimum(np.minimum(x_,Pw-x_),np.minimum(y_,Ph-y_))/14.))[...,None];a*=1+rg.normal(0,.018,a.shape);return a.clip(0,255)[:,:,::-1]
A=np.zeros((2048,2048,4),'uint8');A[:]=(180,200,212,235)
for n,z in enumerate(L): x,y=4+(n%3)*682,4+(n//3)*1000;A[y:y+Ph,x:x+Pw,:3]=on(z)
cv2.imwrite(K+'T_MD_Gazete.png',A);cv2.imwrite('/tmp/x/gz.jpg',cv2.resize(A[:,:,:3],None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA))
for n,z in enumerate(L):
    x,y=4+(n%3)*682,4+(n//3)*1000;V=[];Q=[];T=[];w,h=.29,.205;uv=lambda a,b:((x+a*Pw)/2048,1-(y+b*Ph*.5)/2048);kk=((x+10)/2048,1-(y+Ph-40)/2048)     # ikiye katlı: üst yarısı görünür
    def f(p,t): b=len(V);V.extend([tuple(100*c for c in q) for q in p]);Q.append(tuple(range(b,b+4)));T.extend(t)
    m=8;zt=lambda a,b:.012+.0035*math.sin(a*2.6+.5)*(1-b)+.003*(b>.98)
    for i in range(m):
        for j in range(4): c=[(i/m,(j+1)/4),((i+1)/m,(j+1)/4),((i+1)/m,j/4),(i/m,j/4)];f([(h*(.5-b),w*(.5-a),zt(a,b)) for a,b in c][::1],[uv(a,b) for a,b in c])
    for i in range(m):
        a0,a1=i/m,(i+1)/m
        for s,b in((1,0),(-1,1)): P=[(h*(.5-b),w*(.5-a0),0),(h*(.5-b),w*(.5-a1),0),(h*(.5-b),w*(.5-a1),zt(a1,b)),(h*(.5-b),w*(.5-a0),zt(a0,b))];f(P if s<0 else P[::-1],[kk]*4)
    for j in range(4):
        for s,a in((1,0),(-1,1)): b0,b1=j/4,(j+1)/4;P=[(h*(.5-b0),w*(.5-a),0),(h*(.5-b1),w*(.5-a),0),(h*(.5-b1),w*(.5-a),zt(a,b1)),(h*(.5-b0),w*(.5-a),zt(a,b0))];f(P if s<0 else P[::-1],[kk]*4)
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('g');me.from_pydata(V,[],Q);l=me.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(T)];me.materials.append(bpy.data.materials.new('MD_Gazete'));o=bpy.data.objects.new('SM_MD_Gazete_%d'%n,me);bpy.context.collection.objects.link(o);o.select_set(True)
    if n==0: print('üst normal',round(me.polygons[0].normal.z,2),'yan',[tuple(round(c,1) for c in me.polygons[k].normal) for k in(32,33,48,49)])
    bpy.ops.export_scene.fbx(filepath=K+'SM_MD_Gazete_%d.fbx'%n,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
