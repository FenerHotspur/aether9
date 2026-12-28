# Boş yol denetimi (sahip, 29 Aralık 00:06: "harita ve gameplay'de tüm eksiklerimizi bul"): her yolun kaç metresi, 120 m içinde hiçbir yerleşim olmadan geçiyor.   python3 Tools/a9_bosluk.py [resim.png]
import csv,json,sys,os,numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def f(x):
    try: return float(x.replace(',','.').split()[0])
    except Exception: return None
S=[(f(q[2]),f(q[3]),q[1]) for q in list(csv.reader(open(K+'Documentation/YERLESIM_DEFTERI.csv',encoding='utf-8')))[1:] if len(q)>3];S=[p for p in S if p[0] is not None and p[1] is not None];X=np.array([p[:2] for p in S]);T=[]
for d in('yollar','yollar_3km'):
    for a,k,n in json.load(open(K+'Kaynak_Varliklar/Florida/%s.json'%d))['yollar']:
        n=np.array(n,float)-(700,1500);s=np.r_[0,np.cumsum(np.hypot(*np.diff(n,axis=0).T))];t=np.arange(0,s[-1]+1,10);q=np.c_[np.interp(t,s,n[:,0]),np.interp(t,s,n[:,1])];m=np.hypot(q[:,None,0]-X[None,:,0],q[:,None,1]-X[None,:,1]).min(1)
        r=b=0
        for z in m>120: r=r+10 if z else 0;b=max(b,r)
        T.append((a,k,s[-1],(m>120).mean(),b,q,m))
top=sum(t[2] for t in T);bos=sum(t[2]*t[3] for t in T);print('yol %.1f km, bos %.1f km (%%%.0f)'%(top/1000,bos/1000,100*bos/top))
for t in sorted(T,key=lambda t:-t[4]): print('%-18s %-7s %5.0f m  bos %3.0f%%  en uzun bos %4.0f m   %s -> %s'%(t[0],t[1],t[2],100*t[3],t[4],t[5][0].round().astype(int),t[5][-1].round().astype(int)))
if len(sys.argv)>1:
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    g,a=plt.subplots(figsize=(8,8));
    for t in T: a.scatter(t[5][:,0],t[5][:,1],c=np.where(t[6]>120,'#c0392b','#2e8b57'),s=5)
    a.scatter(X[:,0],X[:,1],c='#1f4e79',s=16,zorder=3);a.set_aspect('equal');a.invert_yaxis();a.set_xlim(-1200,2000);a.set_ylim(1400,-1750);g.savefig(sys.argv[1],dpi=110,bbox_inches='tight')
