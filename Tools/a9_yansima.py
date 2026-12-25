# Kapalı odalarda yansıma: önceden pişmiş ışıklı malzemelere (ışıma = renk x ışık) lamba ve oda yansıması ekler. Kurulum betiği Mat sınıfı hazır olunca exec eder.
# Işık kaynağı, yansıma sondası ya da ekran yansıması yoktur; yüzey başına birkaç işlem. Oda parlaklığı yüzeyin kendi ışığından okunur, bu yüzden karanlıkta yansıma da söner.
YANSI_BOY=globals().get('YANSI_BOY',150.);YANSI_GUC=globals().get('YANSI_GUC',1.);YANSI_ADIM=globals().get('YANSI_ADIM',(300.,240.))
YANSI_HARIC=('Isik','Lamba','Sicak','Ekran','Cam','Bitki','Yaprak','Kumas','Foto')
YANSI_KOD='''float3 N=normalize(pn),V=normalize(cv);if(dot(N,V)<0.)N=-N;float nv=saturate(dot(N,V));float3 R=reflect(-V,N);float P=clamp(pu,.08,1.);float al=P*P;float3 F0=lerp(.04,c,me);float3 F=F0+(max(1.-P,F0)-F0)*pow(1.-nv,5.);
float L=min(dot(e,.333)/max(dot(c,.333),.05),LMAX);float3 o=e*(1.-.55*me);float3 oda=L*lerp(float3(.42,.40,.37),float3(1.,1.,.98),smoothstep(-.5,.8,R.z));float s=0.;
if(R.z>.06){float t=BOY/R.z;float w=max(t*al*1.7,3.);float2 h=lp.xy+R.xy*t;float2 d=abs(frac(h/float2(AX,AY))-.5)*float2(AX,AY);float2 hb=float2(58.,7.);float2 k=saturate((hb-d)/w+.5)*min(1.,2.*hb/w);s=k.x*k.y*saturate(1.6-t/900.);}
return o+F*(oda*(1.-.5*al)+s*L*7.)*GUC;'''
if not hasattr(Mat,'_a9y'):
    Mat._a9y=(Mat.cik,Mat.bit)
    def _cik(s,e,p,o=''):
        s.__dict__.setdefault('ky',{})[p]=(e,o)
        return Mat._a9y[0](s,e,p,o)
    def _bit(s):
        k=getattr(s,'ky',{});ad=s.m.get_name()
        if all(q in k for q in('MP_EMISSIVE_COLOR','MP_BASE_COLOR','MP_ROUGHNESS')) and not any(q in ad for q in YANSI_HARIC) and s.m.get_editor_property('blend_mode')==unreal.BlendMode.BLEND_OPAQUE:
            me=k.get('MP_METALLIC') or(s.n('Constant',r=0.),'')
            x=s.h(YANSI_KOD.replace('LMAX','1e3').replace('BOY','%.1f'%YANSI_BOY).replace('AX','%.1f'%YANSI_ADIM[0]).replace('AY','%.1f'%YANSI_ADIM[1]).replace('GUC','%.2f'%YANSI_GUC),M3,e=k['MP_EMISSIVE_COLOR'],c=k['MP_BASE_COLOR'],pu=k['MP_ROUGHNESS'],me=me,pn=s.n('PixelNormalWS'),cv=s.n('CameraVectorWS'),lp=s.n('LocalPosition'))
            Mat._a9y[0](s,x,'MP_EMISSIVE_COLOR');R.setdefault('yansima',[]).append(ad)
        return Mat._a9y[1](s)
    Mat.cik=_cik;Mat.bit=_bit
