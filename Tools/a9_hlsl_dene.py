# Malzeme düğümlerinin HLSL'ini laptopa göndermeden derler (slangpy).  python3 Tools/a9_hlsl_dene.py Tools/a9_es_kur.py "Eski şehrin zemini"
# Gerçek Unreal çağrıları taklittir: yalnız m.h(...) metinleri ve giriş boyutları alınır.
import sys,re,math
kay=open(sys.argv[1],encoding='utf-8').read();ad=sys.argv[2];mars=open('Tools/a9_mars_kur.py',encoding='utf-8').read();gok=open('Tools/a9_fl_gok.py',encoding='utf-8').read()
class Bos:
    def __getattr__(s,k): return s
    def __call__(s,*a,**k): return s
    def __eq__(s,o): return False
    def __ne__(s,o): return True
    def __hash__(s): return 1
class U(Bos):
    class CustomMaterialOutputType: CMOT_FLOAT1,CMOT_FLOAT2,CMOT_FLOAT3,CMOT_FLOAT4=1,2,3,4
class Dug:
    def __init__(s,b): s.b=b
YASAKLI='gy ay iy ir gr ga za kat bl bl2 yz ev'.split()      # MatF bu adları gökten bağlar: yerel değişken olamaz (28 Aralık: 'bl' zemini derletmedi)
KOD=[]
class MatF:
    def __init__(s,*a,**k): s.m=Bos()
    def n(s,t,**k): return Dug({'WorldPosition':3,'CameraPositionWS':3,'PixelNormalWS':3,'LocalPosition':3,'Time':1,'Constant':1,'PerInstanceRandom':1,'ScalarParameter':1,'TextureCoordinate':2,'TextureSample':3,'VertexColor':3}.get(t,3))
    def h(self_,kod,tur=3,**g): KOD.append((kod,tur if isinstance(tur,int) else 3,{**{q_:1 for q_ in g.pop('mp',())},**{k:(4 if v[1]=='RGBA' else 3 if v[1]=='RGB' else 1 if v[1] else v[0].b) if isinstance(v,tuple) else v.b for k,v in g.items()}}));return Dug(tur if isinstance(tur,int) else 3)
    def cik(s,*a): pass
    def bit(s): pass
b=dict(KRM='',RM={},unreal=U(),MatF=MatF,mel=Bos(),eal=Bos(),iceri=lambda *a:Bos(),R=dict(hata=[]),KE='',KF='',G='',P='',math=math,adim=lambda a:(lambda f:f),zemin_dokusu=lambda *a:Bos(),print=print);exec([l for l in mars.split('\n') if l.startswith('GUR=')][0],b)
exec(gok[gok.index('TABAN='):gok.index("m.cik(m.h((YUZEY%(yan,carp)")].rsplit('\ndef isikla',1)[0],b) if 'TABAN=' in gok else None
sys.path.insert(0,'Tools');import a9_fl_gokhlsl as GH
def isikla(m,c,wp,cam,nw,yan="",carp="",gol="1.",**ek):      # malzemenin eklediği satırlar ortak ışığın içinde derlenir; gök dokusu ve hava sayıları taklittir
    if not yan and not carp and gol=="1.": return
    k='struct LT_{float3 SampleLevel(int s,float2 u,float l){return u.xyy;}};LT_ lt,nt;int sm=0;'+''.join('float4 %s=wp.xyzx;'%q for q in YASAKLI)+GH.YUZ.replace("GOLP",gol)+'float3 yan_=float3(0.,0.,0.);'+yan+'return (c*am*T%s+(yan_+ys_)*T+pus*(1.-T))*17000.;'%carp
    KOD.append((k,3,dict(c=3,wp=3,cam=3,nw=3,**{q:v.b for q,v in ek.items()})))
b['GH']=GH;b['isikla']=isikla;b.update(ZEMIN=dict.fromkeys(('Yaprak','KuruOt','Cim','Kum')),EVLI=False,YOLLU=True,KG='',JG={'_':{'mal':[]}},SR_=(-606.,-1306.),ST_=(745.,-806.),KU='',GM={},AF1=1,S=Bos(),SM=Bos(),FI='',INCE_=Bos(),ALIN=Bos(),F1=1,M1=1,Mat=MatF,MA=__import__('collections').defaultdict(Bos));import ast
for d in ast.parse(kay).body:
    t=ast.get_source_segment(kay,d) or ''
    if isinstance(d,ast.Assign) and t.startswith(('ES=','RENK=','DURUS=','KISI=','KB_=','TEN=','YAN=')): exec(t,b);b['MA']=b['MA'] or __import__('collections').defaultdict(Bos)
    if isinstance(d,ast.FunctionDef) and d.name in('es_doku','cizgi_kal','tex','dk','ortak','son'): exec(t,b)
    if isinstance(d,ast.FunctionDef) and any(ad in (ast.get_source_segment(kay,q) or '') for q in d.decorator_list): exec(t+'\n_()',b)
for k_,(kod_,_,g_) in enumerate(KOD):
    if kod_.startswith('struct LT_'): continue
    for q_ in re.findall(r'\bfloat[234]?\s+([^;(]*?)[;=]',kod_):
        for w_ in re.findall(r'[a-z0-9_]+',q_):
            if w_ in YASAKLI and re.search(r'\b%s\b'%w_ if w_=='bl' else r'\b%s\.[xyzw]'%w_,kod_): print(k_,'YASAK AD',w_)
import slangpy as sp
f=lambda n:'float' if n==1 else 'float%d'%n;D=sp.Device(type=sp.DeviceType.cpu) if hasattr(sp.DeviceType,'cpu') else sp.Device();kot=0
for k,(kod,tur,g) in enumerate(KOD):
    kod=kod.replace('View.GameTime','.7');dt_=[a for a in g if a+'.Sample(' in kod];g={a:v for a,v in g.items() if a not in dt_}      # doku nesnesi: taklit
    if dt_: kod='struct T2_{float4 Sample(int s,float2 u){return u.xyxy;}};'+''.join('T2_ %s;int %sSampler=0;'%(a,a) for a in dt_)+kod
    if 'lt.SampleLevel' in kod and 'struct LT_' not in kod: kod='struct LT_{float3 SampleLevel(int s,float2 u,float l){return u.xyy;}};LT_ lt,nt;int sm=0;'+''.join('float4 %s=wp.xyzx;'%q for q in YASAKLI if q not in g)+kod      # deniz: ortak ışığı kendi içinde kullanır (29 Aralık: sınanmadığı için kapkara kalmıştı)
    if 'MaterialCollection' in kod or 'View.' in kod or 'Parameters' in kod: print(k,'motor işlevi var, atlandı');continue
    s='SamplerState S0;struct W_{SamplerState MaterialTextureBilinearWrapedSampler;};cbuffer c_{float4 ga_,ir_,ev_;}\n%s fn(%s){%s}\n[shader("compute")][numthreads(1,1,1)]void main(uint3 i:SV_DispatchThreadID,uniform RWStructuredBuffer<float> o){o[0]=dot(float4(fn(%s)%s),1.);}'%(f(tur),','.join('%s %s'%(f(v),a) for a,v in g.items()),kod+'\n',','.join('%s(i.x)'%f(v) for v in g.values()),{1:',0,0,0',2:',0,0',3:',0',4:''}[tur])
    try: D.load_module_from_source('m%d'%k,s);print(k,'derlendi',f(tur),len(kod))
    except Exception as e: kot+=1;print(k,'HATA',str(e)[:900])
print('hata',kot)
