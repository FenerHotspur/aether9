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
KOD=[]
class MatF:
    def __init__(s,*a,**k): s.m=Bos()
    def n(s,t,**k): return Dug({'WorldPosition':3,'CameraPositionWS':3,'PixelNormalWS':3,'LocalPosition':3,'Time':1,'Constant':1,'PerInstanceRandom':1,'ScalarParameter':1,'TextureCoordinate':2,'TextureSample':3,'VertexColor':3}.get(t,3))
    def h(self_,kod,tur=3,**g): KOD.append((kod,tur if isinstance(tur,int) else 3,{k:(4 if v[1]=='RGBA' else 3 if v[1]=='RGB' else 1 if v[1] else v[0].b) if isinstance(v,tuple) else v.b for k,v in g.items()}));return Dug(tur if isinstance(tur,int) else 3)
    def cik(s,*a): pass
    def bit(s): pass
b=dict(KRM='',RM={},unreal=U(),MatF=MatF,mel=Bos(),eal=Bos(),iceri=lambda *a:Bos(),R=dict(hata=[]),KE='',KF='',G='',P='',math=math,adim=lambda a:(lambda f:f),zemin_dokusu=lambda *a:Bos(),print=print);exec([l for l in mars.split('\n') if l.startswith('GUR=')][0],b)
exec(gok[gok.index('TABAN='):gok.index("m.cik(m.h(YUZEY%(yan,carp)")].rsplit('\ndef isikla',1)[0],b) if 'TABAN=' in gok else None
def isikla(*a,**k): pass      # ortak ışık kodu Florida'da zaten derleniyor
b['isikla']=isikla;b.update(YOLLU=True,KG='',JG={'_':{'mal':[]}},SR_=(-606.,-1306.),ST_=(745.,-806.),KU='',GM={},AF1=1);import ast
for d in ast.parse(kay).body:
    t=ast.get_source_segment(kay,d) or ''
    if isinstance(d,ast.Assign) and t.startswith(('ES=','RENK=','DURUS=')): exec(t,b)
    if isinstance(d,ast.FunctionDef) and d.name in('es_doku','cizgi_kal'): exec(t,b)
    if isinstance(d,ast.FunctionDef) and any(ad in (ast.get_source_segment(kay,q) or '') for q in d.decorator_list): exec(t+'\n_()',b)
YASAKLI='gy ay iy ir gr ga za kat bl bl2 yz ev'.split()      # MatF bu adları gökten bağlar: yerel değişken olamaz (28 Aralık: 'bl' zemini derletmedi)
for k_,(kod_,_,g_) in enumerate(KOD):
    for q_ in re.findall(r'\bfloat[234]?\s+([^;(]*?)[;=]',kod_):
        for w_ in re.findall(r'[a-z0-9_]+',q_):
            if w_ in YASAKLI and re.search(r'\b%s\b'%w_ if w_=='bl' else r'\b%s\.[xyzw]'%w_,kod_): print(k_,'YASAK AD',w_)
import slangpy as sp
f=lambda n:'float' if n==1 else 'float%d'%n;D=sp.Device(type=sp.DeviceType.cpu) if hasattr(sp.DeviceType,'cpu') else sp.Device();kot=0
for k,(kod,tur,g) in enumerate(KOD):
    if 'MaterialCollection' in kod or 'View.' in kod or 'Parameters' in kod: print(k,'motor işlevi var, atlandı');continue
    s='SamplerState S0;struct W_{SamplerState MaterialTextureBilinearWrapedSampler;};cbuffer c_{float4 ga_,ir_,ev_;}\n%s fn(%s){%s}\n[shader("compute")][numthreads(1,1,1)]void main(uint3 i:SV_DispatchThreadID,uniform RWStructuredBuffer<float> o){o[0]=dot(float4(fn(%s)%s),1.);}'%(f(tur),','.join('%s %s'%(f(v),a) for a,v in g.items()),kod+'\n',','.join('%s(i.x)'%f(v) for v in g.values()),{1:',0,0,0',2:',0,0',3:',0',4:''}[tur])
    try: D.load_module_from_source('m%d'%k,s);print(k,'derlendi',f(tur),len(kod))
    except Exception as e: kot+=1;print(k,'HATA',str(e)[:900])
print('hata',kot)
