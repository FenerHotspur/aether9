# Kâğıtlar ve etiketler (SM_A9_WR_Kagit, maskeli) ile kir izleri (SM_A9_WR_Kir, çarpan). a9_wr_mesh.py içinden. Işık köşe başına pişer: UV1 = (R,G), UV2 = (B,kıvrım).
KG=json.load(open(K+'kagit.json'));_Z=(0,0,1)
class Ince:
    def __init__(s): s.v=[];s.f=[];s.u=[]
    def koy(s,ad,c,yon,w,egri=0,ust=_Z,kiv=0.,yuk=.5,n=5):   # w: genişlik cm; kiv: alt köşenin duvardan ayrılması cm
        x,y,a,b=KG[ad];h=w*b/a;d=V(yon).normalized();s.__dict__.setdefault('d0',d);t=M.Rotation(math.radians(egri),3,d)@V(ust);t=(t-d*t.dot(d)).normalized();r=t.cross(d);i0=len(s.v)
        for j in range(n+1):
            for i in range(n+1): p,q=i/n,j/n;s.v.append(V(c)+r*((p-.5)*w)+t*((.5-q)*h)+d*(yuk+kiv*(q**3)*(.4+.6*p)));s.u.append(((x+p*a)/2048,1-(y+q*b)/2048))
        for j in range(n):
            for i in range(n): k=i0+j*(n+1)+i;s.f.append((k,k+n+1,k+n+2,k+1))
    def ag(s,ad,mat):
        me=bpy.data.meshes.new(ad);me.from_pydata([(q.x,-q.y,q.z) for q in s.v],[],s.f);l=me.uv_layers.new(name='UV0');[setattr(l.data[li],'uv',s.u[me.loops[li].vertex_index]) for li in range(len(me.loops))];me.materials.append(Mt(mat));me.update();me.flip_normals() if me.polygons[0].normal.x*s.d0.x-me.polygons[0].normal.y*s.d0.y+me.polygons[0].normal.z*s.d0.z<0 else None;o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);return o
kgt,kir=Ince(),Ince();D0,D1=353.8,1086.2;X_=(-1,0,0)
# oturma köşesi: yatağın başında ev; afiş kapıya bakar
kgt.koy('AFIS',(D0,-206,160),X_,62,.6,kiv=1.4);kgt.koy('ROKET',(D0,-155,166),X_,21,-3,kiv=2.2);kgt.koy('AILE',(D0,-154,138),X_,12,4,kiv=.9)
kgt.koy('LISTE2',(-165,-222,90),_Z,24,14,(0,1,0));kgt.koy('LISTE2',(1073.8,-150,152),X_,26,.8,kiv=1.6);kgt.koy('VALF',(-34,W,132),(0,-1,0),43,-1.4,kiv=2.);kgt.koy('AFIS',(D1,150,158),(1,0,0),56,-.7,kiv=1.6)
kgt.koy('DEFTER',(D0,-118,133),X_,15,-4,kiv=1.6);kgt.koy('FORM',(-191,-219,90),_Z,20,-12,(0,1,0));kgt.koy('KARELI',(D1,-152,157),(1,0,0),22,-1.6,kiv=1.8);kgt.koy('SARI',(4,W,160),(0,-1,0),12,2.5,kiv=1.2);kgt.koy('SARI',(8,0,262),X_,13,3,(0,.1,1),yuk=.2);kgt.koy('DEFTER',(20,-218,88),_Z,21,9,(0,1,0))
# etiketler: yalnız anlamlı yerlerine. VINC, BASMA, TOPRAK, YANICI, BOYAMA araçların dışına kalır
for x,s in((-34,1),(-70,-1),(560,1),(1010,-1),(1116,1),(1590,1)): kgt.koy('YUKSEK',(x,s*(W-12),197),(0,-s,0),20,yuk=.3,n=2)
kgt.koy('KRIYO',(692,W,216),(0,-1,0),32,yuk=.3,n=3);kgt.koy('BASINC',(664,-W,203),(0,1,0),28,yuk=.3,n=3);kgt.koy('BASINC',(1470,W,203),(0,-1,0),28,yuk=.3,n=3);kgt.koy('UZAK',(D0,140,116),X_,34,yuk=.3,n=3)
# kir: neden orada olduğu belli. Yağ makinenin altında, el izi kapının yanında, pas boru ekinin altında, is lehimin üstünde
def yer(ad,x,y,w,e): kir.koy(ad,(x,y,0),_Z,w,e,(0,1,0),yuk=.25,n=1)
yer('YAG2',-212,142,58,20);yer('YANIK',-140,160,44,70);yer('BOT',292,-112,46,15);yer('BOT',300,118,44,140);yer('BOT',428,-118,42,80);yer('BOT',1010,-110,46,-20);yer('BOT',1150,112,44,30);yer('SU',742,-140,64,0);yer('SU',1330,-138,58,120);yer('YAG2',962,186,46,200);yer('TOZ',-322,-232,80,10);yer('TOZ',330,240,70,90);yer('TOZ',1760,150,80,50);yer('TOZ',420,-250,66,0);yer('GRES',120,-128,34,60);yer('YAG',40,130,40,190)
kir.koy('EL',(D0,-103,129),X_,17,8,yuk=.3,n=1);kir.koy('EL',(D1,104,126),(1,0,0),17,-12,yuk=.3,n=1);kir.koy('EL',(366.2,103,133),(1,0,0),17,5,yuk=.3,n=1);kir.koy('PAS',(868,-W,214),(0,1,0),62,yuk=.3,n=1);kir.koy('PAS',(1240,W,216),(0,-1,0),54,yuk=.3,n=1);kir.koy('PAS',(D1,-210,250),(1,0,0),60,yuk=.3,n=1);kir.koy('YAG',(985,W,74),(0,-1,0),40,yuk=.3,n=1);kir.koy('IS',(20,-W,215),(0,1,0),70,20,yuk=.3,n=1)
kir.koy('KAHVE',(-141,-219,90),_Z,11,30,(0,1,0),yuk=.12,n=1);kir.koy('KAHVE',(337,-150,44),_Z,11,100,(0,1,0),yuk=.12,n=1);kir.koy('GRES',(-108,-214,90),_Z,20,40,(0,1,0),yuk=.12,n=1);kir.koy('IS',(30,-222,88),_Z,26,0,(0,1,0),yuk=.12,n=1)
o_kagit=kgt.ag('SM_A9_WR_Kagit','M_A9_WR_Kagit');o_kir=kir.ag('SM_A9_WR_Kir','M_A9_WR_Kir')
