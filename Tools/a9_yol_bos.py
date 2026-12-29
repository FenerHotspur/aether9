"""YOL BOŞ MU: asfaltın kenarına PAY metreden yakın duran sert, dikey cisimleri bulur (sahip, 29 Aralık 11:01: 'yolun ortasında elektrik direği var').
Ölçü çizimden değil, oyuna giren modellerden alınır: yol yüzeyinin üçgenleri ve avlu/direk modellerinin köşeleri. Çarpınca devrilen cisimler (A9Mailbox) bu modellerde yoktur.
python3 Tools/a9_yol_bos.py   -> çıkış 0 temiz, 1 cisim var. Avlu ya da yol modeli değişince koşulur; sonucu Kaynak_Varliklar/Florida/yol_bos.json, kapı (a9_standart.py) bunu okur."""
import bpy,glob,json,math,sys,os,hashlib,numpy as np
from collections import defaultdict
R=os.path.dirname(os.path.abspath(__file__))+'/../';F=R+'Kaynak_Varliklar/Florida/';PAY=2.5
def ac(f): bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);return [o for o in bpy.data.objects if o.type=='MESH']
def yurut():
    U=[]
    for k,y in(('Yol3','yol3_yer.json'),('Yol','yol_yer.json')):
        for ad,v in json.load(open(F+y)).items():
            p=F+k+'/'+ad+'.fbx'
            if not os.path.exists(p): continue
            for o in ac(p):
                P=np.array([(o.matrix_world@q.co)[:] for q in o.data.vertices]);nm=[m.name.split('.')[0] for m in o.data.materials];o.data.calc_loop_triangles()
                for t in o.data.loop_triangles:
                    if nm[t.material_index]=='Asfalt': c=P[list(t.vertices)];U.append(np.c_[c[:,0]+v[0],v[1]-c[:,1]])
    U=np.array(U);mn,mx=U.min(1),U.max(1);bul=[];dosya=[]
    def uzak(p):
        m=((mn<=p+PAY+.5)&(mx>=p-PAY-.5)).all(1);e=9.
        for T in U[m]:
            s=[(T[(i+1)%3][0]-T[i][0])*(p[1]-T[i][1])-(T[(i+1)%3][1]-T[i][1])*(p[0]-T[i][0]) for i in range(3)]
            if min(s)>=0 or max(s)<=0: return 0.
            for i in range(3): a,d=T[i],T[(i+1)%3]-T[i];t=np.clip(((p-a)@d)/max(d@d,1e-9),0,1);e=min(e,float(np.hypot(*(p-a-t*d))))
        return e
    for yj in sorted(glob.glob(F+'*/yer.json')):
        D=json.load(open(yj));kl=yj.rsplit('/',1)[0]
        for ad,o in D.items():
            if not isinstance(o,dict) or 'dis' not in o or 'x' not in o: continue
            for m in o['dis']:
                f=glob.glob(kl+'/SM_*%s.fbx'%m)
                if not f: continue
                dosya.append(f[0]);H=defaultdict(lambda:[9e9,-9e9,[]]);a=math.radians(o['yaw'])
                for q in ac(f[0]):
                    # ince uzun parça: birbirine bağlı ağ adası; boyu 0,9 m'den çok, tabanı yere yakın
                    me=q.data;P=np.array([(q.matrix_world@v.co)[:] for v in me.vertices]);b=np.arange(len(P))
                    def kk(i):
                        while b[i]!=i: b[i]=b[b[i]];i=b[i]
                        return i
                    ha={};
                    for i,v in enumerate(np.round(P,3)): j=ha.setdefault(tuple(v),i);b[kk(i)]=kk(j)
                    for e in me.edges: x,y=kk(e.vertices[0]),kk(e.vertices[1]);b[x]=y
                    G=defaultdict(list);[G[kk(i)].append(i) for i in range(len(P))]
                    for L in G.values():
                        c=P[L];w=c.max(0)-c.min(0)
                        if w[2]<.9 or c[:,2].min()>1.6+np.median(P[:,2].min()): continue
                        if min(w[0],w[1])>3 and w[2]<1.3: continue      # yere serili beton: üstünden geçilir
                        if max(w[0],w[1])>1.2*w[2] and max(w[0],w[1])>3: k_=c      # uzun çit, duvar: her köşesine bak
                        else: k_=c[c[:,2]<c[:,2].min()+.3*w[2]+.05]
                        for x,y in {(round(p[0],1),round(-p[1],1)) for p in k_}:
                            X=np.array((o['x']+x*math.cos(a)-y*math.sin(a),o['y']+x*math.sin(a)+y*math.cos(a)));e=uzak(X)
                            if e<PAY: bul.append((m,round(float(X[0]),1),round(float(X[1]),1),round(e,2),round(float(w[2]),1)));break
    return bul,dosya
if __name__=='__main__':
    B,D=yurut();oz={os.path.relpath(f,F):hashlib.sha256(open(f,'rb').read()).hexdigest()[:16] for f in D};json.dump(dict(pay=PAY,cisim=B,ozet=oz),open(F+'yol_bos.json','w'),indent=0)
    for b in sorted(B,key=lambda q:q[3]): print('YOLA YAKIN',*b)
    print('yol bos kontrolu: %d model, %d cisim'%(len(D),len(B)));sys.exit(1 if B else 0)
