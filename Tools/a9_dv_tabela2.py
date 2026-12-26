# DÖRT BÜYÜK TABELA (sahibin resimleri, 26 Aralık 12:16) -> Paket/Dis/T_DV_Tabela2.png + SM_DV_Tb{Motel,Auto,Hardware,General}.fbx.   python3 Tools/a9_dv_tabela2.py
# Eksen: yüz -Y'ye bakar, +X sağ. MOTEL'in sıfırı çatıdaki ayakların tabanı (harfler boşluklu ve derindir), ötekilerin sıfırı levhanın ortası, arkası y=0 duvar.
import bpy,math,numpy as np,cv2
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")]);K='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';G='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/tabela/asil/'
S_=2048;A=np.zeros((S_,S_,4),'uint8');A[:]=(74,82,92,190);Y={};y=0
for ad,f,p,h in(('Motel','04_motel',[(143,124),(1243,210),(1243,532),(140,558)],520),('General','07_general',[(163,183),(1193,221),(1193,551),(163,617)],520),('Auto','06_auto',[(209,251),(1185,306),(1185,563),(209,598)],480),('Hardware','05_hardware',[(120,210),(1266,188),(1258,486),(127,612)],470)):
    A[y:y+h,:1600,:3]=cv2.warpPerspective(cv2.imread(G+f+'.jpg'),cv2.getPerspectiveTransform(np.float32(p),np.float32([(0,0),(1600,0),(1600,h),(0,h)])),(1600,h),flags=cv2.INTER_CUBIC);A[y:y+h,:1600,3]=165;Y[ad]=(0,y,1600,h);y+=h+4
rg=np.random.default_rng(5)
for i,(ad,c) in enumerate((('pas',(92,58,42)),('ahsap',(118,92,72)),('mercan',(184,92,66)),('camgobek',(98,146,140)),('celik',(116,120,122)),('yesil',(62,98,70)),('beyaz',(206,204,190)),('ampul',(255,232,190)))): t=np.float32(c[::-1])*(1+.10*cv2.resize(rg.normal(0,1,(12,24)).astype('f'),(400,220),interpolation=cv2.INTER_CUBIC)[...,None]);A[4+i*240:224+i*240,1624:2024,:3]=t.clip(0,255);A[4+i*240:224+i*240,1624:2024,3]=200;Y[ad]=(1624,4+i*240,400,220)
cv2.imwrite(K+'T_DV_Tabela2.png',A)
MT=['DV_Tabela2'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")])
def kir(a,b,w,h,ad='celik'):                                                 # iki nokta arası kutu kesitli kiriş
    a,b=np.array(a,float),np.array(b,float);d=b-a;d/=np.linalg.norm(d);u=np.array((1.,0,0)) if abs(d[0])<.7 else np.array((0,1.,0));u=u-d*u.dot(d);u/=np.linalg.norm(u);v=np.cross(d,u);k=[(u*i*w/2+v*j*h/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): q([tuple(a+k[i]),tuple(a+k[(i+1)%4]),tuple(b+k[(i+1)%4]),tuple(b+k[i])],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
    q([tuple(a+k[i]) for i in(3,2,1,0)],[bol(ad,.5,.5)]*4);q([tuple(b+k[i]) for i in range(4)],[bol(ad,.5,.5)]*4)
def tor(a,yon,P,ad,k=24,uc=True):                                          # dönel gövde: P=(uzaklık, yarıçap[, renk])
    a=np.array(a,float);t=np.array(yon,float);t/=np.linalg.norm(t);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w);c=lambda d,r,j:a+t*d+r*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v);L=P[-1][0]-P[0][0] or 1
    for p0,p1 in zip(P,P[1:]):
        n=p1[2] if len(p1)>2 else ad
        for j in range(k): q([c(p0[0],p0[1],j),c(p0[0],p0[1],j+1),c(p1[0],p1[1],j+1),c(p1[0],p1[1],j)],[bol(n,j/k,(p0[0]-P[0][0])/L),bol(n,(j+1)/k,(p0[0]-P[0][0])/L),bol(n,(j+1)/k,(p1[0]-P[0][0])/L),bol(n,j/k,(p1[0]-P[0][0])/L)])
    if uc:
        for p,s in((P[-1],1),(P[0],-1)):
            if p[1]>1e-4: n=p[2] if len(p)>2 else ad;R=[c(p[0],p[1],j) for j in range(k)];q(R if s>0 else R[::-1],[bol(n,.5+.4*math.cos(2*math.pi*j/k),.5+.4*math.sin(2*math.pi*j/k)) for j in range(k)])
# ---- MOTEL: 5,60 x 1,82 m; harf ve çerçeve ayrı ayrı kesilmiş parça
W,H=5.6,1.82;Z0=.85;nx=lambda a:(a/960-.5)*W;nz=lambda b:Z0+(1-b/312)*H
def parca(ds,yo,ya,ren,ad='Motel'):                                          # ds: dış ve delik halkaları (resim noktası); ön yüz yo'da, arka ya'da
    P=[p for d in ds for p in d]
    for t in tessellate_polygon([[Vector((a,-b,0)) for a,b in d] for d in ds]):
        T=[P[i] for i in t];ar=(T[1][0]-T[0][0])*-(T[2][1]-T[0][1])+(T[2][0]-T[0][0])*(T[1][1]-T[0][1]);T=T if ar>0 else T[::-1]
        q([(nx(a),yo,nz(b)) for a,b in T],[bol(ad,a/960,b/312) for a,b in T]);q([(nx(a),ya,nz(b)) for a,b in T[::-1]],[bol('celik',a/960,b/312) for a,b in T[::-1]])
    for k,d in enumerate(ds):
        al=sum(d[i][0]*-d[(i+1)%len(d)][1]+d[(i+1)%len(d)][0]*d[i][1] for i in range(len(d)));d=d if (al>0)==(k==0) else d[::-1]      # dış halka saat yönünün tersi, delik saat yönünde
        for i in range(len(d)): (a,b),(c,e)=d[i],d[(i+1)%len(d)];q([(nx(a),yo,nz(b)),(nx(a),ya,nz(b)),(nx(c),ya,nz(e)),(nx(c),yo,nz(e))],[bol(ren,*u) for u in((0,1),(0,0),(1,0),(1,1))])
el=lambda cx,cy,rx,ry,n:[(cx+rx*math.cos(t),cy+ry*math.sin(t)) for t in np.linspace(0,2*math.pi,n,False)]
parca([[(0,0),(960,0),(960,312),(0,312)],[(30,38),(918,38),(918,277),(30,277)]],-.10,.12,'camgobek')
for d in([[(33,30),(91,30),(133,166),(184,30),(229,30),(229,281),(176,281),(176,190),(147,281),(118,281),(84,186),(84,281),(33,281)]],[el(341,153,90,128,28),el(340,156,29,76,22)],[[(432,30),(598,30),(598,79),(547,79),(547,281),(484,281),(484,79),(432,79)]],[[(612,30),(759,30),(759,79),(677,79),(677,130),(751,130),(751,181),(677,181),(677,232),(759,232),(759,281),(612,281)]],[[(779,30),(845,30),(845,232),(937,232),(937,281),(779,281)]]): parca(d,-.24,.04,'mercan')
for x in(-2.0,0,2.0): [kir((x,y0,.03),(x,y1,z1),.07,.07,'celik') for y0,y1,z1 in((.10,.10,Z0+H-.1),(1.05,.14,Z0+H*.62))];kir((x,-.12,.03),(x,1.15,.03),.12,.06,'celik');kir((x,.10,.55),(x,.62,.45),.05,.05,'celik')
[kir((-W/2+.1,.10,z),(W/2-.1,.10,z),.06,.06,'celik') for z in(Z0+.12,Z0+H-.12)];yaz_('SM_DV_TbMotel')
def levha(ad,w,h,d,ren): ku((0,-d/2,0),(w,d,h),ren);y_=-d-.004;q([(-w/2,y_,-h/2),(w/2,y_,-h/2),(w/2,y_,h/2),(-w/2,y_,h/2)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
levha('Auto',3.6,1.08,.20,'celik')
for i,x in enumerate((-1.05,.15,1.25)):                                         # kaz boynu lambalar: kapak, kol, ampul
    r='beyaz' if i==1 else 'yesil';boru([(x,-.10,.54),(x,-.10,.80),(x,-.20,.95),(x,-.42,1.00),(x,-.58,.92),(x,-.60,.80)],.020,'pas',7);tor((x,-.60,.80),(0,0,-1),[(0,.05),(.08,.07),(.12,.10),(.19,.25),(.21,.26)],r,18);tor((x,-.60,.62),(0,0,-1),[(0,.05),(.05,.045),(.07,.01)],'ampul',10);ku((x-.45,-.08,.68),(.05,.16,.30),'celik')
yaz_('SM_DV_TbAuto')
levha('Hardware',3.2,.94,.12,'pas');[ku((s*1.35,-.05,t*.52),(.09,.10,.14),'pas') for s in(1,-1) for t in(1,-1)];yaz_('SM_DV_TbHardware')
levha('General',3.4,1.10,.10,'ahsap');[ku((s*1.15,-.05,.60),(.10,.03,.16),'pas') for s in(1,-1)];yaz_('SM_DV_TbGeneral')
