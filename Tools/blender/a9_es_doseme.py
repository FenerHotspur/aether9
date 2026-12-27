# ESKİ ŞEHİR: betonun, kaldırımın, yolun ve bina tabanının ÜSTÜNDE ot ve çalı bitmesin. Yere yakın yatay yüzler modellerin kendisinden okunur (elle kutu yok) ve T_ES_Bitki.png'den silinir.
#   python3 Tools/a9_es_hazir.py ...  sonra  python3 Tools/blender/a9_es_doseme.py      (tekrar çalıştırmak zararsızdır)
import bpy,json,glob,re,sys,numpy as np,cv2
from mathutils import Quaternion,Vector
R='/home/claude/aether9/Kaynak_Varliklar/';C=R+'Florida/EskiSehir/';L=json.load(open(C+'yerlesim.json'))
ATLA=re.compile(r'^SM_(US_(Direk|Kule|Kollar|Cit)|KS_|AV_|BK_|EV_Tel|HV_MkDmHat|ED_|DV_Bayrak|KB_Yol|DV_Gol|DV_Kir|TN_Tunel)')      # yol: es_yol zaten ayrı; hat: otu isteriz
N=4096;f=lambda x,y:((x*100-30800+100800)/201600*N,(y*100+30800+100800)/201600*N);M=np.zeros((N,N),np.uint8);dosya={}
for p in glob.glob(R+'**/SM_*.fbx',recursive=True): dosya.setdefault(p.split('/')[-1][:-4],p)
G={}
for g in L:
    if not ATLA.match(g['n']) and max(g['kutu'][3]-g['kutu'][0],g['kutu'][4]-g['kutu'][1])>250: G.setdefault(g['n'],[]).append(g)
al={}
for n,gs in sorted(G.items()):
    if n not in dosya: print('kaynak yok',n);continue
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=dosya[n]);F=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        W=o.matrix_world
        for p in o.data.polygons:
            v=[W@o.data.vertices[i].co for i in p.vertices];nn=(v[1]-v[0]).cross(v[2]-v[1])
            if nn.length<1e-6 or abs(nn.normalized().z)<.93: continue
            z=sum(q.z for q in v)/len(v)
            if -.35<z<.75: F.append([(q.x,-q.y,q.z) for q in v])      # Unreal'ın y'si ters
    say=0
    for g in gs:
        q=g['q'];r=Quaternion((q[6],q[3],q[4],q[5]))
        if q[2]<-150 or q[2]>400: continue
        for v in F:
            P=[r@Vector((a*q[7],b*q[8],0.))+Vector((q[0]*.01,q[1]*.01,0.)) for a,b,c in v];cv2.fillPoly(M,[np.int32([[c*16 for c in f(p.x,p.y)] for p in P])],255,cv2.LINE_8,4);say+=1
    al[n]=say
print({k:v for k,v in al.items() if v});M=cv2.dilate(M,np.ones((3,3),np.uint8))
b=cv2.imread(C+'T_ES_Bitki.png',-1);z1=cv2.imread(C+'T_ES_Zemin1.png',-1)
sok=json.load(open(C+'yol_plan.json'));S=np.zeros((N,N),np.uint8)
for q in sok['EV_Yol']: cv2.fillPoly(S,[np.int32([[c*16 for c in f(47.25-y,-354.5-x)] for x,y in q])],255,cv2.LINE_8,4)
S=cv2.dilate(S,np.ones((5,5),np.uint8));once=(b>0).mean((0,1)).round(4);b[M>0]=0;b[S>0]=0;cv2.imwrite(C+'T_ES_Bitki.png',b);print('bitki haritası dolu payı (çalı, kısa, uzun, ağaç)',once,'->',(b>0).mean((0,1)).round(4))
cv2.imwrite('/tmp/dos.png',np.dstack([M,S,b[:,:,1]])[700:2600,900:2700])
