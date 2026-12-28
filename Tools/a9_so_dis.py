# SİREN ODASI'NIN DIŞI: 4,2 x 3,6 m briket kulübe, düz çatı, çelik kapı, pencere, duvar lambası, sirene giden boru, önünde beton -> Florida/SirenOda/{SM_FL_SoEv,SM_FL_SoYol,SM_FL_SoKapi,SM_FL_SoCam}.fbx + T_FL_So.png, lamba.json
#   python3 Tools/a9_so_dis.py;  sonra python3 Tools/a9_fl_isik.py SirenOda SoEv 1024  (SoYol, SoKapi 512).  Eksen a9_so_oda.py ile aynıdır.
s_=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();i=s_.index('# ---- duvar: 40 x 20');exec(s_[:i].replace('N=4096;','N=2048;'))
import json
def bl(h,w,renk,kir):
    yy,xx=np.mgrid[0:h,0:w].astype('f');px=w/1.6;kat=np.floor(yy/px/.2);ka=(xx/px+.2*(kat%2))%.4;ke=np.minimum(np.minimum(ka,.4-ka),np.minimum((yy/px)%.2,.2-(yy/px)%.2))*1000;ton=np.zeros((h,w),'f')
    for j in range(15):
        for k in range(5): ton[(kat==j)&(np.floor((xx/px+.2*(j%2))/.4)==k)]=rg.normal()
    zz=1-yy/h;c=duz(renk,h,w)*(1+.03*ton+.03*gr(h,w,2.)+.03*gr(h,w,60))[...,None];c*=(1-.34*sm(6.,0.,ke))[...,None];ak=np.clip(gr(1,w,9)[0]*.5+gr(1,w,26)[0]*.5,0,2)[None,:]*sm(.45,1.,zz);c*=(1-.16*ak-.22*kir*sm(.22,0.,zz)*(1+.4*gr(h,w,12)))[...,None]
    dk=gr(h,w,22)+.4*gr(h,w,5)+1.2*sm(.16,0,zz)>2.7;c[dk]=(duz((150,146,136),h,w)*(1+.06*gr(h,w,3))[...,None])[dk];return c
koy('blok0',2,2,bl(1100,640,(204,198,178),1.),200);koy('blok1',646,2,bl(1100,640,(204,198,178),1.),200)
def k_(ad,i,c,p,n1=.03,t=None): w_=252;x,y=1290+256*(i%2),2+256*(i//2);koy(ad,x,y,(duz(c,w_,w_) if t is None else t)*(1+n1*gr(w_,w_,30)+.02*gr(w_,w_,1.4))[...,None],p)
pas=duz((116,132,118),252,252);m=gr(252,252,10)+.5*gr(252,252,2.4)>2.0;pas[m]=np.float32((48,70,104))
for i,(ad,c,p,t) in enumerate((('beton',(162,158,146),220,None),('cati',(176,172,160),225,None),('kapi_dis',(116,132,118),130,pas),('celik',(168,170,168),110,None),('koyu',(36,36,36),160,None),('ampul',(255,232,180),12,None),('kirmizi',(170,40,32),130,None),('cerceve',(196,192,176),130,None))): k_(ad,i,c,p,.05,t)
def tab(d):
    d.rectangle([8,8,503,183],outline=(40,40,42),width=5);d.text((256,56),'WARNING SIREN',font=fo(64),fill=(40,40,42),anchor='mm');d.text((256,112),'TESTED MONDAYS AT NOON',font=fo(38),fill=(150,34,28),anchor='mm');d.text((256,154),'IF IT IS NOT MONDAY, LOOK UP',font=fo(30),fill=(40,40,42),anchor='mm')
koy('tabela',2,1110,ciz(512,192,(230,206,96),tab)*(1+.03*gr(192,512,40))[...,None],150)
t=duz((166,162,150),508,508)*(1+.04*gr(508,508,60)+.03*gr(508,508,2)+.03*gr(508,508,12))[...,None];t[:4]*=.6;t[:,:4]*=.6;t[250:253]*=.66;t[:,250:253]*=.66;koy('yol',520,1110,t,225)
cv2.imwrite(K+'T_FL_So.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4])
j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k])
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_FL_'+ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('FL_'+ad));o=bpy.data.objects.new('SM_FL_'+ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+'SM_FL_%s.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in F));V.clear();F.clear();U.clear()
X0,X1,Y0,Y1,H=-2.10,2.10,-1.80,1.80,2.75
def dis(o,u,L,D_=()):      # dışarıdan bakınca u sağa
    o=np.array((*o,0.));u=np.array((*u,0.));n=np.array((-u[1],u[0],0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(1.6,L,1.6)});ZK=sorted({0.,H,*[v for d in D_ for v in d[2:]]})
    for a,b in zip(XK,XK[1:]):
        for z0,z1 in zip(ZK,ZK[1:]):
            if any(d[0]<(a+b)/2<d[1] and d[2]<(z0+z1)/2<d[3] for d in D_): continue
            k=int((a+b)/2/1.6);f=lambda x,z:bol('blok%d'%(k%2),(x-k*1.6)/1.6,(H-z)/H);q([o+u*x+np.array((0,0,z)) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))],[f(x,z) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
dis((X0,Y0),(1,0),X1-X0,((.70-X0,1.60-X0,0.,2.08),));dis((X1,Y0),(0,1),Y1-Y0);dis((X1,Y1),(-1,0),X1-X0);dis((X0,Y1),(0,-1),Y1-Y0,((Y1-.55,Y1+.45,.95,2.10),))
ku((0,0,-.115),(X1-X0+.10,Y1-Y0+.10,.17),'beton');ku((0,0,-.60),(X1-X0+.04,Y1-Y0+.04,.84),'beton');ku((0,0,H+.07),(4.75,4.15,.15),'cati',pah=.012);[ku((0,s*2.07,H+.075),(4.78,.03,.17),'celik') for s in(-1,1)];[ku((s*2.375,0,H+.075),(.03,4.16,.17),'celik') for s in(-1,1)]
ku((X0-.03,.05,.93),(.12,1.16,.05),'beton');[ku((X0+.02,y,1.525),(.05,.06,1.19),'cerceve') for y in(-.44,.54)];ku((1.15,Y0+.06,2.14),(1.02,.18,.10),'kapi_dis');[ku((x,Y0+.06,1.04),(.06,.18,2.12),'kapi_dis') for x in(.67,1.63)]
ku((-.55,Y0-.012,1.72),(.86,.018,.32),'celik',yuz={'-y':'tabela'})
boru([(1.15,Y0,2.36),(1.15,Y0-.14,2.42),(1.15,Y0-.22,2.36)],.012,'koyu',7);tor((1.15,Y0-.22,2.38),(0,0,-1),[(0,.02),(.02,.05),(.07,.13),(.075,.13),(.06,.09,'ampul'),(.075,.05,'ampul'),(.09,0,'ampul')],'kapi_dis',18)
boru([(X1+.03,-.9,-.3),(X1+.03,-.9,2.62),(X1+.03,-.9,2.95)],.024,'celik',8);[ku((X1+.02,-.9,z),(.04,.09,.03),'celik') for z in(.6,1.8)];boru([(1.6,1.2,H+.14),(1.6,1.2,H+1.1)],.03,'celik',8);tor((1.6,1.2,H+1.08),(0,0,1),[(0,.03),(.02,.08),(.05,.08),(.12,0)],'celik',12)
ku((X1+.09,.6,1.45),(.16,.34,.48),'kapi_dis');tor((X1+.17,.6,1.52),(1,0,0),[(0,.075),(.05,.075),(.07,.05),(.075,0)],'celik',16);boru([(X1+.06,.6,1.7),(X1+.06,.6,H-.02)],.018,'celik',7);boru([(X1+.06,.6,1.2),(X1+.06,.6,-.4)],.018,'celik',7)      # saat ve kablosu
yaz('SoEv')
# önündeki beton: kapıdan duvarın köşesine, bir basamak; kenarında boş kahve kutusu saksı
for a,b in((-.2,1.0),(1.0,2.2)):
    for y0,y1 in((-3.0,-1.85),(-4.15,-3.0)): ku(((a+b)/2,(y0+y1)/2,-.13),(b-a-.012,y1-y0-.012,.16),'yol',yuz={'+z':'yol'})
ku((1.15,-2.02,-.02),(1.10,.34,.07),'beton');[ku((x,y,-.45),(.30,.30,.62),'beton') for x,y in((-.1,-4.0),(2.1,-4.0))]
tor((.42,-2.05,-.05),(0,0,1),[(0,0),(.001,.075),(.17,.075),(.171,.069),(.14,.068),(.1401,0,'koyu')],'kirmizi',16);[boru([(.42,-2.05,.08),(.42+.05*math.cos(a),-2.05+.05*math.sin(a),.24+.03*i)],.004,'kapi_dis',5) for i,a in enumerate((.2,1.7,3.,4.4))]
yaz('SoYol')
# kapı kanadı: içi menteşe (x .70, y -1,72); iki yüzlü çelik levha, kol, havalandırma, içeride hatırlatma yok
ku((.445,0,1.04),(.885,.045,2.05),'kapi_dis',pah=.004)
for s in(-1,1): tor((.82,s*.022,1.02),(0,s,0),[(0,.032),(.006,.032),(.008,.012),(.04,.012),(.045,.026),(.065,.028),(.075,.018),(.078,0)],'celik',16);[ku((.445,s*.026,.30+.05*i),(.42,.012,.022),'kapi_dis') for i in range(5)]
[tor((.0,.026,z),(0,0,1),[(0,0),(.001,.010),(.10,.010),(.101,0)],'celik',8) for z in(.25,1.0,1.75)];yaz('SoKapi')
B4=[(0,1),(1,1),(1,0),(0,0)];Y['celik']=Y['celik'];q([(X0+.02,.55,.95),(X0+.02,-.45,.95),(X0+.02,-.45,2.10),(X0+.02,.55,2.10)],[bol('celik',*t) for t in B4]);yaz('SoCam')
json.dump([[1.15,Y0-.22,2.29,16.,'nokta']],open(K+'lamba.json','w'));json.dump(dict(SoEv=['SoYol'],SoYol=['SoEv']),open(K+'komsu.json','w'))
