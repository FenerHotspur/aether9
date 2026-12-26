# Earth Return varlik hatti: ice aktar -> ayarla -> dogrula -> malzeme -> mesh -> Blueprint. Tekrar calistirilabilir.
# UnrealEditor-Cmd ... -run=pythonscript -script=Tools/a9_er_kur.py      Rapor: Saved/A9_ER_Kur.json + Content/Aether9/EarthReturn/Data/TEXTURE_VALIDATION.md
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());K=P+'Kaynak_Varliklar/EarthReturn/';G='/Game/Aether9/EarthReturn/'
eal=unreal.EditorAssetLibrary;mel=unreal.MaterialEditingLibrary;at=unreal.AssetToolsHelpers.get_asset_tools();T=unreal.A9EditorPropertyTools
R={'adim':[],'hata':[],'doku':[],'mesh':[]}
def kaydet(): json.dump(R,open(P+'Saved/A9_ER_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
# ---- değişmeyeni yeniden kurma: her dosyanın ve her malzemenin izi Saved/A9_Kur_Izler.json içinde durur. Aynı iz -> içe aktarma, derleme ve kayıt yapılmaz; ekran kartı programları yeniden derlenmez.
import hashlib
IZF=P+'Saved/A9_Kur_Izler.json'
try: IZ=json.load(open(IZF,encoding='utf-8'))
except Exception: IZ={'dosya':{},'malzeme':{}}
TOHUM=__import__('time').time()<1798300000                              # 26 Aralık 18:46'ya kadar: izi olmayan ama projede duran varlık son koşudakiyle aynı sayılır (son koşudan beri değişenler ZORLA'da)
ZORLA={'M_DV_Sedan','M_EV_Cim','M_KB_ParkCim'}
AYNI=set();SAYI={'mal_ayni':0,'mal_yeni':0,'dosya_ayni':0,'dosya_yeni':0}
def izyaz():
    json.dump(IZ,open(IZF+'.yeni','w',encoding='utf-8'));os.replace(IZF+'.yeni',IZF);R['iz']=dict(SAYI)
def adim(ad):
    def d(f):
        try: r=f();R['adim'].append(ad+': OK');izyaz();kaydet();return r
        except Exception: R['hata'].append(ad+'\n'+traceback.format_exc());kaydet()
    return d
def iceri(dosya,hedef,ad):
    y=G+hedef+'/'+ad
    try: iz=hashlib.md5(open(dosya,'rb').read()).hexdigest()
    except OSError: iz=None
    if iz and (IZ['dosya'].get(y)==iz or (TOHUM and y not in IZ['dosya'])) and eal.does_asset_exist(y):
        x=eal.load_asset(y)
        if x: IZ['dosya'][y]=iz;AYNI.add(y);SAYI['dosya_ayni']+=1;return x
    AYNI.discard(y);SAYI['dosya_yeni']+=1;IZ['dosya'][y]=iz
    t=unreal.AssetImportTask()
    for k,v in dict(filename=dosya,destination_path=G+hedef,destination_name=ad,automated=True,replace_existing=True,replace_existing_settings=False,save=False).items(): t.set_editor_property(k,v)
    at.import_asset_tasks([t]);return eal.load_asset(G+hedef+'/'+ad)
# ------------------------------------------------ dokular
def klasor(n):
    for a,b in (('HeatShield','HeatShield'),('Atmosphere','Atmosphere'),('StormClouds','Atmosphere'),('StormDeck','Atmosphere'),('Atmosfer','Atmosphere'),('Parachute','Parachutes'),('Plasma','Plasma'),('RCSPlume','Plasma'),('Ocean','Ocean'),('RECOVERY','Recovery')):
        if a in n: return b
    return 'Spacecraft'
KAHRAMAN=('Atmosphere_01','StormDeck','Atmosfer_Dikissiz')
@adim('Dokular')
def _():
    TC=unreal.TextureCompressionSettings;W=unreal.TextureAddress
    for f in sorted(os.listdir(K+'Dokular')):
        ad=os.path.splitext(f)[0];x=iceri(K+'Dokular/'+f,'Textures/'+klasor(ad),ad)
        if not x: R['hata'].append('doku ithal edilemedi '+f);continue
        nrm='_Normal' in ad;msk='_Roughness' in ad or '_Height' in ad;alfa='_Alpha_' in ad or f.endswith('.png') and 'Capsule_01' in ad;doseme=any(k in ad for k in('OceanSurface','Dikissiz','ParachuteFabric','HeatShield'))
        s={'flip_green_channel':nrm,'srgb':not(nrm or msk),'compression_settings':TC.TC_NORMALMAP if nrm else TC.TC_MASKS if msk else TC.TC_BC7 if alfa else TC.TC_DEFAULT,
           'max_texture_size':2048 if any(k in ad for k in KAHRAMAN) else 1024,'never_stream':False,'mip_gen_settings':unreal.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP,
           'lod_group':unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if nrm else unreal.TextureGroup.TEXTUREGROUP_WORLD}
        adr=W.TA_WRAP if doseme or 'Dikissiz' in ad or 'PlasmaPlume' in ad else W.TA_MIRROR if 'StormDeck' in ad or 'Atmosphere_01' in ad else W.TA_CLAMP
        s['address_x']=adr;s['address_y']=W.TA_CLAMP if 'Atmosphere_01' in ad or 'Atmosfer_' in ad else adr
        if alfa: s['compression_no_alpha']=False
        for k,v in s.items():
            try: x.set_editor_property(k,v)
            except Exception as e: R['hata'].append('%s.%s: %s'%(ad,k,e))
        try:
            E=unreal.TexturePowerOfTwoSetting;hedef=[v for v in dir(E) if 'STRETCH_TO_POWER_OF_TWO'==v] or [v for v in dir(E) if 'STRETCH' in v]
            w,h=x.blueprint_get_size_x(),x.blueprint_get_size_y()
            if (w&(w-1) or h&(h-1)) and hedef: x.set_editor_property('power_of_two_mode',getattr(E,hedef[0]))
        except Exception as e: R['hata'].append('pot '+ad+str(e))
        for k in('srgb','compression_settings'): x.set_editor_property(k,s[k])
        eal.save_loaded_asset(x)
        g=x.get_editor_property;sapma=[k for k,v in s.items() if g(k)!=v]
        R['doku'].append({'ad':ad,'yol':G+'Textures/'+klasor(ad),'kaynak':os.path.getsize(K+'Dokular/'+f),'son_boyut':[x.blueprint_get_size_x(),x.blueprint_get_size_y()],'azami':g('max_texture_size'),
          'srgb':g('srgb'),'yesil_cevir':g('flip_green_channel'),'sikistirma':str(g('compression_settings')).split('.')[-1].split(':')[0],'adres':str(g('address_x')).split('.')[-1].split(':')[0],'akis':not g('never_stream'),'pot':str(g('power_of_two_mode')),'sonuc':'OK' if not sapma else 'SAPMA '+','.join(sapma)})
def tx(n): return eal.load_asset(G+'Textures/'+klasor(n)+'/'+n)
# ------------------------------------------------ parametre koleksiyonu
SK={'AltKm':100,'RangeKm':0,'Clock':0,'Nit':17000,'Plasma':0,'Cockpit':0,'SplashTime':-1,'Downwash':0,'Dark':0,'Kara':0,'Safak':0,'AlevGuc':0,'Buzlu':0,'Yagis':0,'Karli':0,'DunyaHava':0,'Kutup':0}
VK={'BasisX':(1,0,0),'BasisY':(0,1,0),'BasisZ':(0,0,1),'SunDir':(-.8,-.56,.2),'WakeDir':(0,0,1),'Saha':(0,0,0),'Alev':(0,0,0)}
@adim('Parametre koleksiyonu')
def _():
    y=G+'Data/MPC_EarthReturn'
    m=eal.load_asset(y) if eal.does_asset_exist(y) else at.create_asset('MPC_EarthReturn',G+'Data',unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew())
    if len(m.get_editor_property('scalar_parameters'))!=len(SK):
        a=list(m.get_editor_property('scalar_parameters'));b=list(m.get_editor_property('vector_parameters'));var={str(q.get_editor_property('parameter_name')) for q in a+b}   # eskiler kimlikleriyle kalir
        for k,v in SK.items():
            if k in var: continue
            q=unreal.CollectionScalarParameter();q.set_editor_property('parameter_name',k);q.set_editor_property('default_value',float(v));a.append(q)
        for k,v in VK.items():
            if k in var: continue
            q=unreal.CollectionVectorParameter();q.set_editor_property('parameter_name',k);q.set_editor_property('default_value',unreal.LinearColor(*v,1));b.append(q)
        m.set_editor_property('scalar_parameters',a);m.set_editor_property('vector_parameters',b)
    eal.save_loaded_asset(m)
MPC=eal.load_asset(G+'Data/MPC_EarthReturn')
# ------------------------------------------------ malzeme yardimcilari
E=unreal;M3=unreal.CustomMaterialOutputType.CMOT_FLOAT3;M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
MSIRA={};MDEGISTI=set()
class Mat:
    def de(s,v): return __import__('re').sub(r"0x[0-9A-Fa-f]+|id='\d+'",'',v.get_path_name() if isinstance(v,unreal.Object) else str(v))      # bellek adresi ize girmez
    def ku(s,e): return s.no.setdefault(e.get_path_name(),len(s.no))
    def __init__(s,ad,kl,**pr):
        y=G+kl+'/'+ad;s.vardi=eal.does_asset_exist(y);s.m=eal.load_asset(y) if s.vardi else at.create_asset(ad,G+kl,unreal.Material,unreal.MaterialFactoryNew())
        mel.delete_all_material_expressions(s.m);s.y=0;s.c={};s.ad=y;s.iz=['%s'%sorted((k,s.de(v)) for k,v in pr.items())];s.no={}
        for k,v in pr.items(): s.m.set_editor_property(k,v)
    def n(s,cls,**pr):
        s.y+=140;e=mel.create_material_expression(s.m,getattr(unreal,'MaterialExpression'+cls),-900,s.y)
        for k,v in pr.items(): e.set_editor_property(k,v)
        s.iz.append('n%d %s %s'%(s.ku(e),cls,sorted((k,s.de(v)) for k,v in pr.items())));return e
    def mpc(s,k):
        if k not in s.c: e=s.n('CollectionParameter',collection=MPC);e.set_editor_property('parameter_name',k);s.c[k]=e
        return s.c[k]
    def sp(s,k,v): return s.n('ScalarParameter',parameter_name=k,default_value=float(v),group='EarthReturn')
    def vp(s,k,v): return s.n('VectorParameter',parameter_name=k,default_value=unreal.LinearColor(*v,1),group='EarthReturn')
    def tp(s,k,t,nrm=False,msk=False):
        S=unreal.MaterialSamplerType;return s.n('TextureObjectParameter',parameter_name=k,texture=t,sampler_type=S.SAMPLERTYPE_NORMAL if nrm else S.SAMPLERTYPE_MASKS if msk else S.SAMPLERTYPE_COLOR)
    def h(oz_,code,out=M3,mp=(),**inp):
        for k in mp: inp[k]=oz_.mpc(k)
        oz_.y+=60;c=mel.create_material_expression(oz_.m,unreal.MaterialExpressionCustom,-350,oz_.y);c.set_editor_property('output_type',out);L=[]
        for k in inp: q=unreal.CustomInput();q.set_editor_property('input_name',k);L.append(q)
        c.set_editor_property('inputs',L);c.set_editor_property('code',code)
        for k,v in inp.items():
            e,o=v if isinstance(v,tuple) else (v,'')
            if not mel.connect_material_expressions(e,o,c,k): R['hata'].append('baglanti %s.%s'%(oz_.m.get_name(),k))
        oz_.iz.append('h%d %s %s %s'%(oz_.ku(c),oz_.de(out),[(k,oz_.ku(v[0]),v[1]) if isinstance(v,tuple) else (k,oz_.ku(v)) for k,v in inp.items()],code));return c
    def cik(s,e,p,o=''):
        s.iz.append('c%d %s %s'%(s.ku(e),p,o))
        if not mel.connect_material_property(e,o,getattr(unreal.MaterialProperty,p)): R['hata'].append('cikis %s %s'%(s.m.get_name(),p))
    def bit(s):
        # çağıran işlevin kendisi de ize girer: doğrudan yapılan bağlantılar kaçmasın. Aynı malzeme bir koşuda iki kez kurulursa sırası korunur.
        k=__import__('sys')._getframe(1).f_code;iz=hashlib.md5(('\n'.join(s.iz)+k.co_code.hex()+str(k.co_names)+str([c for c in k.co_consts if not hasattr(c,'co_code')])).encode('utf-8')).hexdigest()
        n=MSIRA.get(s.ad,0);MSIRA[s.ad]=n+1;L=IZ['malzeme'].setdefault(s.ad,[])
        if TOHUM and s.vardi and n>=len(L) and s.ad.split('/')[-1] not in ZORLA: L.append(iz)
        if n<len(L) and L[n]==iz and s.ad not in MDEGISTI: SAYI['mal_ayni']+=1;return s.m
        MDEGISTI.add(s.ad);SAYI['mal_yeni']+=1;L[n:n+1]=[iz]
        mel.recompile_material(s.m);eal.save_loaded_asset(s.m);return s.m
def mi(ad,kl,ebeveyn,sc={},ve={},te={}):
    y=G+kl+'/'+ad;m=eal.load_asset(y) if eal.does_asset_exist(y) else at.create_asset(ad,G+kl,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m,ebeveyn)
    for k,v in sc.items(): mel.set_material_instance_scalar_parameter_value(m,k,float(v))
    for k,v in ve.items(): mel.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*v,1))
    for k,v in te.items(): mel.set_material_instance_texture_parameter_value(m,k,v)
    mel.update_material_instance(m);eal.save_loaded_asset(m);return m
BL=unreal.BlendMode;SM=unreal.MaterialShadingModel
SKY='float3(.50,.61,.74)'
# ------------------------------------------------ gokyuzu kubbesi
def dogrusal(e): e.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);return e
def _bulut():                                                            # sahibin Dünya paketinden bulut haritası (dikişi onarıldı)
    t=unreal.AssetImportTask()
    for k,v in dict(filename=P+'Kaynak_Varliklar/Dunya/Paket/T_A9_DunyaBulut.png',destination_path='/Game/Aether9/Expedition/Vista',destination_name='T_A9_DunyaBulut',automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
    at.import_asset_tasks([t]);x=eal.load_asset('/Game/Aether9/Expedition/Vista/T_A9_DunyaBulut')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_GRAYSCALE,max_texture_size=2048,address_x=unreal.TextureAddress.TA_WRAP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x);return x
@adim('M_ER_AtmosphereDome')
def _():
    m=Mat('M_ER_AtmosphereDome','Materials/Master',shading_model=SM.MSM_UNLIT,two_sided=True)
    c=m.h(r'''
#define KAR(p,l) lerp(Storm.SampleLevel(StormSampler,p,l),Storm.SampleLevel(StormSampler,float2(dot(p,float2(.616,-.788)),dot(p,float2(.788,.616)))*.871+float2(.37,.61),l),smoothstep(.36,.64,f.vn(float3((p)*1.7,5.))))
struct FF{
 float hash(float3 p){p=frac(p*.3183099+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float vn(float3 p){float3 i=floor(p),q=frac(p);q=q*q*(3.-2.*q);return lerp(lerp(lerp(hash(i),hash(i+float3(1,0,0)),q.x),lerp(hash(i+float3(0,1,0)),hash(i+float3(1,1,0)),q.x),q.y),lerp(lerp(hash(i+float3(0,0,1)),hash(i+float3(1,0,1)),q.x),lerp(hash(i+float3(0,1,1)),hash(i+1.),q.x),q.y),q.z);}
 float3 ground(float3 d,float h){float R=6371.;float b=d.z*(R+h);float c=h*(2.*R+h);float t=c/(-b+sqrt(max(b*b-c,0.)));float3 n=(d*t+float3(0,0,R+h))/R;float a=length(n.xy);float arc=asin(saturate(a))*R;return float3(a>1e-7?n.xy/a*arc:float2(0,0),t);}
};
FF f; if(Dark.x>.5) return float3(.004,.005,.007)*Nit.x;
float3 e=normalize(-V);float3 d=normalize(e.x*BasisX.xyz+e.y*BasisY.xyz+e.z*BasisZ.xyz);
const float R=6371.;float h=max(AltKm.x,.001);float b=d.z*(R+h);float c=h*(2.*R+h);float disc=b*b-c;bool hit=d.z<0.&&disc>0.;
float3 sun=normalize(SunDir.xyz);float inside=Cockpit.x;
float3 g=d*150.;float3 cel=floor(g);float rn=f.hash(cel);float st=rn>.987?saturate(1.-length(frac(g)-.5)*3.2)*frac(rn*917.):0.;
float dipS=sqrt(max(c,0.))/(R+h);float up=max(d.z+dipS,0.);float dens=exp(-h/7.5);float skyT=1.-exp(-dens*min(1./(up+.07),14.3)*.42);
float3 haze=float3(.50,.61,.74);float sd=saturate(dot(d,sun));
float3 sky=lerp(float3(.085,.21,.50),haze,pow(1.-up,5.))+float3(.42,.27,.12)*pow(sd,7.)*(1.-inside)*(1.-Safak.x);
// Kalkış sabahı: Safak=1 güneş ufkun altında, 0 gündüz. Safak=0 iken aşağıdaki hiçbir terim renge dokunmaz (onaylı Dünya görünümü aynıdır).
float sz=dot(normalize(d.xy+1e-5),normalize(sun.xy+1e-5));float sn=pow(saturate(sz*.5+.5),4.);float el=max(d.z,0.);
float3 sfu=lerp(float3(.105,.100,.165),float3(1.02,.43,.145),sn),sfo=lerp(float3(.125,.105,.185),float3(.46,.25,.24),sn);float3 sfk=lerp(lerp(float3(.018,.034,.092),sfo,exp(-el*4.6)),sfu,exp(-el*15.));
float3 bl=lerp(float3(1.,1.,1.),lerp(float3(.13,.12,.19),float3(1.02,.44,.27),pow(saturate(sz*.5+.5),3.)*exp(-el*1.3)),Safak.x);float bk0=1.-.45*Safak.x;sky=lerp(sky,sfk,Safak.x);
// Yağışlı sabah: 2,2 km altında kapalı gök; ufukta bulutun altından sızan ince ışık şeridi kalır. Bulutun üstü açıktır.
float kp=Yagis.x*Safak.x*smoothstep(2.35,1.9,h);float kn=f.vn(float3(d.xy/max(d.z,.05)*1.1,1.))*.6+f.vn(float3(d.xy/max(d.z,.05)*3.1,5.))*.4;
float3 ko=lerp(float3(.030,.036,.052),float3(.062,.066,.082),kn)*(1.+.5*sn);ko=lerp(ko,sfu*.55,exp(-el*26.)*(.25+.75*sn));sky=lerp(sky,ko,kp*.94);st*=1.-kp;bk0*=1.-kp;
float3 col=st*st*.8*(1.-skyT*(1.-.55*Safak.x))+sky*skyT;
if(!hit){
 // Yatay bakışın üstünde ışın yalnız yukarıdaki havayı görür: parıltı kesilmez, yarıdan sıfıra iner. 190 km ve üstünde (onaylı yörünge) çarpan 1'dir.
 if(d.z<.6){float p=d.z<0.?max(-disc/(2.*R),0.):h;float w=smoothstep(12.,70.,h);float qz=exp(-abs(d.z)/.085)*.5;w*=d.z<0.?lerp(1.-qz,1.,smoothstep(110.,190.,h)):qz;
  float3 tn=normalize(float3(0,0,R+h)-d*b);float ts=dot(tn,sun);float gu=lerp(1.,smoothstep(-.12,.10,ts),smoothstep(110.,190.,h));float3 al=lerp(float3(1.,1.,1.),lerp(float3(1.5,.52,.16),float3(1.,1.,1.),smoothstep(-.05,.22,ts)),smoothstep(110.,190.,h));
  col+=w*gu*(exp(-p/15.)*float3(.16,.38,.95)*.9+exp(-p/4.)*float3(.6,.72,.8)*.55*al+exp(-p/38.)*float3(.03,.13,.62)*lerp(.35,.55,smoothstep(110.,190.,h)));
  col+=smoothstep(110.,190.,h)*(1.-gu)*(exp(-pow((p-97.)/5.,2.))*float3(.30,1.,.42)*.030+exp(-pow((p-87.)/7.,2.))*float3(1.,.74,.20)*.026+exp(-p/30.)*float3(.10,.30,.80)*.010);}   // gece: oksijenin yeşili 97 km'de, sodyum ve OH'nin altın rengi 87 km dolayında (sahibin A9-E-NGT-001 resmi)
 if(inside<.5) col+=(smoothstep(.99990,.99997,sd)*14.+pow(sd,1500.)*2.+pow(sd,90.)*.18)*float3(1.,.93,.82)*(1.-Safak.x);
 if(h<8.8&&d.z>0.){float t=(9.-h)/max(d.z,.04);float2 ks=lerp(float2(1.,1.),float2(.42,1.7),step(.001,Safak.x));float4 q=KAR((d.xy*t+float2(RangeKm.x,3.))*ks/70.,clamp(log2(t/20.),0.,6.));col=lerp(col,float3(.86,.88,.90)*bl,smoothstep(.45,.95,q.g)*.42*exp(-t/70.)*bk0);}
 if(h<2.2&&d.z>0.){float t=(2.2-h)/max(d.z,.02);float2 q=(d.xy*t+float2(RangeKm.x,0.));float n=KAR(q/9.,clamp(log2(t/5.),0.,6.)).g*.6+KAR(q/31.,2.).g*.45+(KAR(q/2.1,clamp(log2(t/1.2),0.,7.)).g-.5)*.22+.06;float k=smoothstep(.56,.86,n);col=lerp(col,lerp(float3(.62,.66,.71),float3(.95,.93,.90),smoothstep(.7,1.,n))*bl+float3(.25,.15,.05)*pow(sd,5.),k*exp(-t/26.)*.9*bk0);}
}else{
 float3 G=f.ground(d,h);float2 org=float2(RangeKm.x,0.);
 float3 n=normalize(d*G.z+float3(0,0,R+h));float gz=saturate(dot(-d,n));
 float2 oq=(G.xy+float2(fmod(RangeKm.x,50.),0.))*1.4;float mipO=clamp(log2(max(G.z,.02)*1.6),0.,9.);
 float3 ot=Ocean.SampleLevel(OceanSampler,oq,mipO).rgb;float nr=1.-smoothstep(.02,.5,h);if(nr>0.){float mf=clamp(log2(max(G.z,.0005)*46./max(gz,.05)),0.,9.);ot=lerp(ot,Ocean.SampleLevel(OceanSampler,oq*31.,mf).rgb*.65+Ocean.SampleLevel(OceanSampler,oq.yx*9.,max(mf-1.8,0.)).rgb*.35,nr);}
 float3 oc=lerp(float3(.010,.052,.088),ot,.65);
 oc=lerp(oc*.8,lerp(haze,float3(.085,.21,.50),.35),(.02+.50*pow(1.-gz,4.))*exp(-h/9.));oc+=pow(saturate(dot(reflect(d,n),sun)),70.)*float3(1.,.82,.6)*.5*(1.-inside);
 // Kalkis kiyisi (28.6 K, 80.65 B): gercek Dunya haritasi; rampanin 25 km cevresinde ince kiyi cizgisi. +X dogu, +Y guney.
 float La=0.;
 if(Kara.x>.5){
  float2 Kx=G.xy+org;float lat=28.6-Kx.y/111.2;float lon=-80.65+Kx.x/(111.3*cos(radians(clamp(lat,-70.,70.))));float2 ku=float2(frac(lon/360.+.5),.5-lat/180.);
  float mk2=clamp(log2(max(G.z,.01)/max(gz,.05)/900.),0.,6.);float3 Kr=Earth.SampleLevel(EarthSampler,ku,mk2).rgb;float dz=EarthM.SampleLevel(EarthMSampler,ku,mk2).b;
  float d0=length(Kx);float yk=max(.015,G.z*.0025);float kd=Kx.x-(3.3+.35*sin(Kx.y*.55)+.12*sin(Kx.y*1.9));float uz=smoothstep(25.,70.,d0);
  La=lerp(1.-smoothstep(-yk,yk,kd),1.-smoothstep(.35,.65,dz),uz);
  float n1=f.vn(float3(Kx*.9,3.))*.6+f.vn(float3(Kx*4.1,9.))*.4;float lg=smoothstep(.60,.66,f.vn(float3(Kx*.55,21.)))*(1.-uz)*smoothstep(.7,1.6,d0);
  float3 kc=lerp(float3(.085,.100,.040),float3(.190,.180,.095),n1);kc=lerp(kc,float3(.46,.42,.33),smoothstep(-.10,-.05,kd)*(1.-uz));kc=lerp(kc,float3(.030,.062,.080),lg*.85);kc=lerp(kc,Kr*1.7+.012,uz);
  kc=lerp(kc,haze,(.03+.30*pow(1.-gz,4.))*exp(-h/9.));oc=lerp(lerp(oc,Kr*1.25+.01,uz*.45*(1.-La)),kc*1.35,La);
 }
 float3 s=oc;
 if(h>2.2){
  float3 C=h<80.?f.ground(d,max(h-2.2,.01)):G;float2 q=C.xy+org;
  float l=log2(max(h,1.4))*.5;float s0=exp2(2.*floor(l))*7.;float fr=frac(l);float mp=clamp(log2(max(C.z,.1)/max(gz,.06)/s0*1.1),0.,8.);
  float3 a=KAR(q/s0,mp).rgb;float3 bb=KAR(q/(s0*4.),max(mp-2.,0.)).rgb;float3 big=KAR(q/(s0*16.)+.31,max(mp-4.,0.)).rgb;
  float3 cl=lerp(a,bb,fr);float cov=lerp(bb.g,big.g,fr);float mk=smoothstep(.30,.80,cl.g*.65+cov*.55);
  s=lerp(oc,lerp(cl,cl*cov*1.8,.35)*1.12+.04,mk);
  float w=smoothstep(40.,95.,h)*(1.-smoothstep(420.,800.,h));
  if(w>0.){float hz=asin(saturate(sqrt(c)/(R+h)));float de=degrees(asin(-d.z)-hz);float az=atan2(d.y,d.x)/3.14159;float2 uv=float2(az*2.+RangeKm.x/5200.,.345+de/36.);w*=(1.-smoothstep(13.,23.,de))*(Kara.x>.5?1.-smoothstep(2600.,1500.,length(G.xy+org))*.92:1.);s=lerp(s,Atmos.SampleLevel(AtmosSampler,uv,0).rgb*1.15,w*.9);}
  float far=smoothstep(550.,2200.,h);
  if(far>0.){float2 uv=float2(atan2(n.y,n.z)/6.28318+.12+Clock.x*.0007,.5-asin(clamp(n.x,-1.,1.))/3.14159*.92);float3 er=Earth.SampleLevel(EarthSampler,uv,0).rgb*1.5;float bk=smoothstep(.10,.78,EarthM.SampleLevel(EarthMSampler,uv,0).g);er=lerp(er,float3(.80,.82,.86),bk*.92);s=lerp(s,er,far);}
 }
 float lo=1.-exp(-G.z/42.);float hi=.05+.72*exp(-gz*6.5);float k=smoothstep(4.,34.,h);float3 hk=lerp(haze,float3(.30,.52,.92),smoothstep(12.,70.,h));
 // Yörüngeden bakış: gerçek uydu şeridi (Tools/a9_vista_uret.py), Kennedy'den doğuya giden büyük çember. Q0, Q1: yüklü çeyrekler; -9 = yok.
 float vi=smoothstep(110.,190.,h)*(1.-smoothstep(2500.,6000.,h));
 if(vi>0.){float ax=atan2(n.x,n.z)*R+org.x,cr=asin(clamp(n.y,-1.,1.))*R;float X=frac(ax/40030.)*4.;float qi=floor(X);
  if(abs(qi-Q0)<.5||abs(qi-Q1)<.5){
   bool iki=abs(qi-Q0)>=.5;float2 vu=float2(X-qi,cr/4913.+.5);float fp=G.z*.00085/sqrt(max(gz,.05));float ml=clamp(log2(fp/1.22),0.,7.);
   // Dünya'nın havası: 0 = onaylı görünüm (hiç dokunmaz). 1'e doğru sahibin bulut haritası bölge bölge kapanır, fırtına olur.
   float mo=DunyaHava.x>.001?DunyaHava.x*smoothstep(.22,.62,f.vn(float3(ax/3100.,cr/2600.,Clock.x*.002+3.))):0.;
#define VH(q) (Bulut.SampleLevel(BulutSampler,float2(frac((qi+(q).x)*.25+Clock.x*.000012),((q).y-.5)*.24547+.5),max(ml-3.,0.)).r+(Iz.SampleLevel(IzSampler,(q)*float2(19.546,9.596),max(ml,1.)).r-.5)*.34)
#define VB(q,l) (iki?V1.SampleLevel(V1Sampler,q,l):V0.SampleLevel(V0Sampler,q,l)).rgb
#define VS(q,l) (mo>.001?lerp(VB(q,l),float3(.80,.83,.87)*(.30+.80*pow(saturate(VH(q)*1.05),1.35)),smoothstep(.66-.44*mo,1.00-.30*mo,VH(q))*.96):VB(q,l))
   float3 v=VS(vu,ml);
   // Kasırga (sahibin A9-E-HUR-001 resmi): yalnız hava bozukken, Atlantik'in ortasında. Kuzey yarıkürede saat yönünün tersine döner; göz açık, duvarı güneşe göre gölgeli.
   if(DunyaHava.x>.001){float2 kp=float2(ax-3400.-Clock.x*.004,cr-140.);kp.x-=round(kp.x/40030.)*40030.;float kr=length(kp);if(kr<760.){float ka=atan2(-kp.y,kp.x)+Clock.x*.0006*saturate(60./(kr+40.)),kl=log(max(kr,8.)/20.);
    float2 ks=float2(cos(ka+kl*1.9),sin(ka+kl*1.9));float kb=f.vn(float3(ks*3.2,kl*2.2))*.55+f.vn(float3(ks*8.5+3.,kl*6.))*.30+f.vn(float3(kp/26.,9.))*.15;
    float ko=smoothstep(700.,210.,kr);float kv=saturate(smoothstep(.62-.72*ko,.92-.62*ko,kb))*smoothstep(18.,34.,kr+7.*(f.vn(float3(kp/9.,2.))-.5))*smoothstep(755.,520.,kr);
    float2 kn=kp/max(kr,1.);float kd=dot(kn,float2(dot(sun,normalize(float3(n.z,0.,-n.x))),sun.y));float duvar=smoothstep(62.,34.,kr)*smoothstep(12.,28.,kr);
    float3 kc=float3(.80,.83,.87)*(.74+.30*kb+.10*ko)*(1.-duvar*(.30+.45*kd));v=lerp(v,lerp(v*.55+float3(.012,.030,.045),kc,kv),smoothstep(.10,.55,DunyaHava.x)*max(kv,smoothstep(70.,20.,kr)));}}
   float t=min(v.r,min(v.g,v.b));float ns=dot(n,sun);float sz=max(ns,.16);float2 sh=float2(dot(sun,normalize(float3(n.z,0.,-n.x))),sun.y)/sz;float2 km=float2(1./10007.5,1./4913.);
   float3 vp=VS(vu+sh*2.4*km,ml),vq=VS(vu+sh*7.5*km,ml);float t1=min(vp.r,min(vp.g,vp.b)),t2=min(vq.r,min(vq.g,vq.b));
   float bu=smoothstep(.13,.50,t);
   // 250 m ayrıntı: gerçek bulut kareleri, iki yönde karışır (tekrar görünmez); yakından bakınca belirir
   float ya=1.-smoothstep(.55,2.4,fp);float2 K=float2(ax,cr);float2 dn=float2(0.,0.);
   if(ya>0.){float mi=clamp(log2(fp/.25),0.,6.);float w=smoothstep(.36,.64,f.vn(float3(K/310.,3.)));dn=lerp(Iz.SampleLevel(IzSampler,K/512.,mi).rg,Iz.SampleLevel(IzSampler,float2(dot(K,float2(.616,-.788)),dot(K,float2(.788,.616)))/463.+.37,mi).rg,w)*2.-1.;}
   v*=1.+ya*(dn.x*.55+dn.y*.45)*smoothstep(.04,.30,t)*(1.-smoothstep(.80,.97,t)*.7);v+=ya*max(dn.x-.22,0.)*smoothstep(.02,.12,t)*(1.-bu)*.55;
   v*=1.+clamp((t-t1)*1.5,-.30,.34)*bu;v*=1.-.42*saturate(smoothstep(.13,.50,t2)-bu);       // güneşe bakan yamaç, bulut gölgesi
   float de=smoothstep(.0,.05,v.b-v.r)*(1.-bu);float gn=smoothstep(-.07,.20,ns);float3 gr=lerp(float3(1.25,.46,.17),float3(1.,.98,.95),smoothstep(-.02,.30,ns));
   float3 Hn=normalize(sun-d);float ch=max(dot(n,Hn),.05);float ta=(1.-ch*ch)/(ch*ch);float ru=.020+.016*f.vn(float3(K/140.,8.));float gl=exp(-ta/ru)/(ch*ch*ch*ch)*(.02+.98*pow(1.-saturate(dot(-d,Hn)),5.))*.9;
   float li=Gece.SampleLevel(GeceSampler,float2(frac(ax/40030.),vu.y),clamp(log2(fp/4.9),0.,6.)).r;
   // 4,9 km'lik gece haritası yakından bakınca lekeye dönmesin: mahalle ve cadde ölçeğinde kırılır, toplam ışık aynı kalır.
   if(li>.02){float ye=smoothstep(5.5,1.2,fp);if(ye>0.){float so=f.vn(float3(K/3.1,5.))*.45+f.vn(float3(K/1.15,15.))*.35+f.vn(float3(K/.46,25.))*.20*smoothstep(1.6,.5,fp);li*=lerp(1.,smoothstep(.30,.78,so+li*.16)*1.45,ye);}}
   v=lerp(v,dot(v,float3(.30,.55,.15))*float3(1.15,1.18,1.22),bu*.75);v+=float3(.0,.020,.075)*de*(1.-saturate(t*4.));      // bembeyaz bulut, derin mavi deniz
   float3 vv=v*1.36*gr*gn*(.34+.78*saturate(ns*1.25))+gr*gl*de*gn+(lerp(float3(1.,.62,.27),float3(1.,.86,.65),saturate(li*1.15-.35))*pow(li,1.35)*1.55*(1.-bu*.88)+float3(1.,.62,.30)*pow(li,.55)*bu*(1.-bu*.45)*.30)*(1.-smoothstep(-.14,.04,ns))+float3(.010,.014,.024)*t*(1.-gn);
   s=lerp(s,vv,vi);hk=lerp(hk,float3(.13,.42,1.12)*gr*gn,vi);hi=lerp(hi,.045+.90*exp(-gz*5.6),vi);
  }}
 s=lerp(s,hk,lerp(lo,hi,k));
 if(Safak.x>.001){float uz=1.-exp(-G.z/16.);s=lerp(s,lerp(dot(s,.333)*float3(.17,.19,.30),sfu*.62,uz),Safak.x);}
 col=s;
}
// Kutup ışığı (sahibin CASCADE-09 resmi): üç kıvrımlı perde, kuzeyde. Yeşil 100-160 km (557,7 nm), kırmızı 200-300 km (630 nm), en üstte güneş gören azotun moru. Tools/a9_kutup_dene.py ile aynı hesap.
if(Kutup.x>.001&&h>60.&&d.y<-.002){
 float O=R+h,tg=hit?-b-sqrt(max(disc,0.)):1e9,T=Clock.x;
 [loop] for(int k=0;k<3;k++){
  float Y0=k==0?-820.:(k==1?-1130.:-1500.),t=Y0/d.y,ax=0.;
  [loop] for(int j=0;j<3;j++){ax=atan2(d.x*t,O+d.z*t)*R+RangeKm.x;float kv=(f.vn(float3(ax/520.+T*.004,k*7.,T*.01))-.5)*420.+(f.vn(float3(ax/140.-T*.012,k*3.+11.,T*.02))-.5)*120.+(f.vn(float3(ax/38.+T*.03,k*5.+23.,0.))-.5)*26.;t=(Y0+kv)/d.y;}
  if(t<=0.||t>=tg) continue;
  float3 kp3=float3(d.x*t,d.y*t,O+d.z*t);float a=length(kp3)-R;if(a<85.||a>450.) continue;
  float ince=f.vn(float3(ax/17.+T*.03,k*3.,T*.10))*.68+f.vn(float3(ax/5.5-T*.05,k*9.,5.))*.32;float gen=smoothstep(.30,.72,f.vn(float3(ax/330.-T*.006,k*13.+2.,T*.012)));float isn=smoothstep(.25,.85,ince);
  float yg=smoothstep(94.,108.,a)*exp(-max(a-108.,0.)/(14.+30.*isn))*(.35+.9*isn),kr=smoothstep(120.,210.,a)*exp(-max(a-230.,0.)/60.)*(.55+.45*isn),mr=smoothstep(150.,240.,a)*exp(-max(a-250.,0.)/70.)*isn*isn;
  float pk=(1.-smoothstep(290.,415.,a+70.*(f.vn(float3(ax/60.,k*4.,8.))-.5)))*min(1./max(abs(d.y),.12),5.)*smoothstep(.015,.11,-d.y)*.30*gen*Kutup.x*(k==0?1.:(k==1?.7:.45))*(1.-smoothstep(-.10,.06,dot(kp3/(R+a),sun)));
  col+=pk*(yg*float3(.16,1.,.36)+Kutup.x*(kr*float3(.95,.07,.14)*.34+mr*float3(.42,.10,.85)*.22));
 }}
float fd=exp(-pow((h-2.2)/.17,2.));col=lerp(col,float3(.74,.78,.82),fd*.9);
if(inside>.5&&Plasma.x>.01){
 float3 w=normalize(WakeDir.xyz);float ca=dot(d,w);float ra=acos(clamp(ca,-1.,1.))/3.14159;float3 u=normalize(cross(w,float3(.1,1,.2)));float an=atan2(dot(d,cross(w,u)),dot(d,u))/6.28318;
 float T=Clock.x;float2 cs=float2(cos(an*6.28318),sin(an*6.28318));
 float n1=f.vn(float3(cs*2.6,ra*2.4-T*1.9));float n2=f.vn(float3(cs*8.+n1*1.5,ra*4.-T*4.1+11.));float n3=f.vn(float3(cs*21.+n2*2.,ra*7.-T*7.+37.));
 float st=pow(saturate(n1*.62+n2*.36+n3*.22),4.5)*smoothstep(.0,.22,ra);
 float fl=.82+.18*sin(T*23.)*sin(T*37.);float p=Plasma.x*fl;
 col+=p*(float3(1.,.36,.13)*(.14+.42*ra+.22*n1)+st*lerp(float3(1.,.40,.14),float3(1.,.80,.66),n2*n2)*2.4+float3(1.,.78,.55)*exp(-ra*8.)*.5);
}
return max(col,0.)*Nit.x;''',V=m.n('CameraVectorWS'),mp=('AltKm','RangeKm','Clock','Nit','Plasma','Cockpit','Dark','Kara','Safak','Yagis','DunyaHava','Kutup','BasisX','BasisY','BasisZ','SunDir','WakeDir'),
     Storm=m.tp('Storm',tx('T_ER_StormDeck_Dikissiz')),Atmos=m.tp('Atmos',tx('T_ER_Atmosfer_Dikissiz')),Ocean=m.tp('Ocean',tx('T_ER_OceanSurface_Dikissiz_Albedo')),Earth=m.tp('Earth',eal.load_asset('/Game/_Project/Orbit/Dunya/T_A9_Dunya_Yuzey')),EarthM=dogrusal(m.tp('EarthM',eal.load_asset('/Game/_Project/Orbit/Dunya/T_A9_Dunya_Maske'))),Flame=m.tp('Flame',tx('A9_REENTRY_PlasmaPlume_Alpha_01')),V0=m.tp('Vista0',tx('T_ER_StormDeck_Dikissiz')),V1=m.tp('Vista1',tx('T_ER_StormDeck_Dikissiz')),Q0=m.sp('Ceyrek0',-9.),Q1=m.sp('Ceyrek1',-9.),Iz=m.tp('VistaIz',eal.load_asset('/Game/Aether9/Expedition/Vista/T_A9_VistaIz'),msk=True),Bulut=m.n('TextureObjectParameter',parameter_name='DunyaBulut',texture=_bulut(),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE),Gece=m.n('TextureObjectParameter',parameter_name='VistaGece',texture=eal.load_asset('/Game/Aether9/Expedition/Vista/T_A9_VistaGece'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE))
    m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
# ------------------------------------------------ okyanus
DALGA='''float fd=exp(-length(P.xy)/90000.);float t=Clock.x;'''
@adim('M_Ocean_Base')
def _():
    m=Mat('M_Ocean_Base','Materials/Ocean',shading_model=SM.MSM_UNLIT)
    wp=m.n('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS);ob=m.n('ObjectPositionWS');sub=m.n('Subtract');mel.connect_material_expressions(wp,'',sub,'A');mel.connect_material_expressions(ob,'',sub,'B')
    w=m.h(DALGA+'''
float z=34.*sin(P.x*.00150+P.y*.00060+t*.95)+20.*sin(-P.x*.00110+P.y*.00290+t*1.30)+9.*sin(P.x*.00520+P.y*.00410+t*1.90);
float r=length(P.xy);float s=SplashTime.x;if(s>=0.){float q=(r-s*430.)/260.;z+=34.*exp(-s*.45)*saturate(s*1.5)*exp(-q*q)*sin(r*.018-s*6.);}
return float3(0,0,z*fd);''',P=sub,mp=('Clock','SplashTime'));m.cik(w,'MP_WORLD_POSITION_OFFSET')
    c=m.h(DALGA+r'''
float a1=P.x*.00150+P.y*.00060+t*.95,a2=-P.x*.00110+P.y*.00290+t*1.30,a3=P.x*.00520+P.y*.00410+t*1.90;
float2 g=34.*cos(a1)*float2(.0015,.0006)+20.*cos(a2)*float2(-.0011,.0029)+9.*cos(a3)*float2(.0052,.0041);
float D=length(P-0.)*1.;float dist=Depth.x;float fl=1./(1.+dist/45000.);
float2 n1=UnpackNormalMap(Texture2DSample(NTex,NTexSampler,P.xy/1700.+t*float2(.016,.011))).xy;float2 n2=UnpackNormalMap(Texture2DSample(NTex,NTexSampler,P.yx/610.-t*float2(.027,.019))).xy;float2 n3=UnpackNormalMap(Texture2DSample(NTex,NTexSampler,P.xy/8300.+t*.004)).xy;
float near1=saturate(1.-dist/16000.),near2=saturate(1.-dist/70000.);float2 n4=UnpackNormalMap(Texture2DSample(NTex,NTexSampler,P.yx/39000.+t*.0015)).xy;
float2 n=(n1*.55*near2+n2*.40*near1)*NormalStrength+n3*.30*saturate(1.-dist/260000.)+n4*.22;
float3 N=normalize(float3(-g*fd*1.4+n*.5,1.));float3 L=normalize(SunDir.xyz);float3 Rr=reflect(-V,N);Rr.z=abs(Rr.z);
float F=.02+.98*pow(1.-saturate(dot(N,V)),5.);F=min(F,.62);F=lerp(.02+.50*pow(1.-saturate(V.z),4.),F,near2);
float3 sky=lerp(float3(.50,.61,.74),float3(.085,.21,.50),pow(saturate(Rr.z),.55));
float3 al=lerp(Texture2DSample(ATex,ATexSampler,P.yx/71000.).rgb*.5+Texture2DSample(ATex,ATexSampler,P.xy/23000.).rgb*.5,Texture2DSample(ATex,ATexSampler,P.xy/2600.+n*.02).rgb,near2*.6);
float ro=Texture2DSample(RTex,RTexSampler,P.xy/1700.).g;
float3 deep=lerp(float3(.006,.040,.062),al,.62)*DeepTint.rgb;deep+=float3(.0,.05,.055)*saturate(n.y*.6+g.x*8.)*.5;
float3 col=lerp(deep,sky,F)+pow(saturate(dot(Rr,L)),lerp(420.,60.,ro))*float3(1.,.84,.62)*5.;
float r=length(P.xy);float s=SplashTime.x;float nz=Texture2DSample(HTex,HTexSampler,P.xy/900.+t*.01).g*.6+Texture2DSample(HTex,HTexSampler,P.yx/330.-t*.013).g*.6;nz*=1.9;
float fm=0.;if(s>=0.){fm=saturate(1.3-r/(280.+900.*(1.-exp(-s*.35))))*exp(-s*.16)*.80+exp(-pow((r-s*430.)/200.,2.))*exp(-s*.5)*.6;fm=max(fm,saturate(1.-(r-200.)/150.)*.42);}
float hr=length(P.xy-float2(900.,1500.));fm=max(fm,Downwash.x*saturate(1.2-abs(hr-900.)/900.)*.6*(.6+.4*sin(hr*.02-t*9.)));
fm+=FoamAmount*saturate(g.x*30.-.7)*near2;
col=lerp(col,float3(.80,.84,.86),saturate((fm-(1.-saturate(nz))*.62-.10)*2.4)*.92);
col=lerp(col,float3(.50,.61,.74),1.-exp(-dist/4.2e6));
return col*Nit.x;''',P=sub,V=m.n('CameraVectorWS'),Depth=m.n('PixelDepth'),mp=('Clock','SunDir','Nit','SplashTime','Downwash'),
      ATex=m.tp('Albedo',tx('T_ER_OceanSurface_Dikissiz_Albedo')),NTex=m.tp('Normal',tx('T_ER_OceanSurface_Dikissiz_Normal'),nrm=True),RTex=m.tp('Roughness',tx('T_ER_OceanSurface_Dikissiz_Roughness'),msk=True),HTex=m.tp('Height',tx('T_ER_OceanSurface_Dikissiz_Height'),msk=True),
      NormalStrength=m.sp('NormalStrength',1),FoamAmount=m.sp('FoamAmount',.22),DeepTint=m.vp('DeepTint',(1,1,1)))
    m.cik(c,'MP_EMISSIVE_COLOR');b=m.bit();mi('MI_Ocean_Open','Materials/Ocean',b);mi('MI_Ocean_Recovery','Materials/Ocean',b,{'NormalStrength':1.15,'FoamAmount':.38})
# ------------------------------------------------ isi kalkani
@adim('M_HeatShield_Ablative')
def _():
    m=Mat('M_HeatShield_Ablative','Materials/HeatShield',shading_model=SM.MSM_DEFAULT_LIT);uv=m.n('TextureCoordinate');H=[m.sp('HeatProgress',0),m.sp('EmissiveIntensity',9),m.vp('ThermalColor',(1,.26,.05)),m.sp('AblationAmount',0),m.sp('SurfaceRoughness',.85),m.sp('HeatDistortionIntensity',.4)]
    pa,qa=m.tp('PreAlbedo',tx('A9_REENTRY_HeatShield_PreEntry_Albedo')),m.tp('PostAlbedo',tx('A9_REENTRY_HeatShield_PostEntry_Albedo'))
    alb=m.h('float3 a=Texture2DSample(A,ASampler,UV*1.6).rgb,b=Texture2DSample(B,BSampler,UV*1.6).rgb;return lerp(a*.40,b,saturate(Ab))*(1.-.85*saturate(He));',A=pa,B=qa,UV=uv,Ab=H[3],He=H[0]);m.cik(alb,'MP_BASE_COLOR')
    m.cik(m.h('return normalize(lerp(UnpackNormalMap(Texture2DSample(A,ASampler,UV*1.6)).xyz,UnpackNormalMap(Texture2DSample(B,BSampler,UV*1.6)).xyz,saturate(Ab)));',A=m.tp('PreNormal',tx('A9_REENTRY_HeatShield_PreEntry_Normal'),nrm=True),B=m.tp('PostNormal',tx('A9_REENTRY_HeatShield_PostEntry_Normal'),nrm=True),UV=uv,Ab=H[3]),'MP_NORMAL')
    m.cik(m.h('float a=lerp(Texture2DSample(A,ASampler,UV*1.6).g,Texture2DSample(B,BSampler,UV*1.6).g,saturate(Ab));return saturate(a*S/.85);',out=M1,A=m.tp('PreRoughness',tx('A9_REENTRY_HeatShield_PreEntry_Roughness'),msk=True),B=m.tp('PostRoughness',tx('A9_REENTRY_HeatShield_PostEntry_Roughness'),msk=True),UV=uv,Ab=H[3],S=H[4]),'MP_ROUGHNESS')
    m.cik(m.h('''float2 w=float2(sin(UV.y*41.+Clock.x*7.),cos(UV.x*37.-Clock.x*6.))*.012*Di*H;float n=saturate(Texture2DSample(HT,HTSampler,UV*2.3+w).g*2.1);float r=length(UV-.5)*2.;
float g=saturate(H*1.25-(1.-n)*.45-r*r*.12);float3 c=lerp(Th.rgb,float3(1.,.38,.075),g*g);float3 al=Al*.16*float3(.55,.7,1.);
float3 ee=Texture2DSample(ET,ETSampler,UV*1.6+w).rgb;return (c*g*g*Em*(.10+.32*dot(ee,.333))+ee*ee*g*Em*.10+al)*Nit.x;''',UV=uv,H=H[0],Em=H[1],Th=H[2],Di=H[5],Al=alb,ET=m.tp('DuringEmissive',tx('A9_REENTRY_HeatShield_DuringEntry_Emissive')),HT=m.tp('PostHeight',tx('A9_REENTRY_HeatShield_PostEntry_Height'),msk=True),mp=('Clock','Nit')),'MP_EMISSIVE_COLOR')
    b=m.bit()
    for a,h,q in (('PreEntry',0,0),('DuringEntry',.9,.5),('PostEntry',0,1)): mi('MI_HeatShield_'+a,'Materials/HeatShield',b,{'HeatProgress':h,'AblationAmount':q})
# ------------------------------------------------ kapsul + basit yuzey
@adim('Kapsul ve yuzey malzemeleri')
def _():
    m=Mat('M_ER_CapsuleExterior','Materials/Master',shading_model=SM.MSM_DEFAULT_LIT);uv=m.n('TextureCoordinate');sc=m.sp('Scorch',0);gl=m.sp('Glow',0);n=m.n('VertexNormalWS')
    al=m.h('''float3 a=Texture2DSample(A,ASampler,UV).rgb;float l=dot(a,float3(.3,.5,.2));float b=smoothstep(.10,.75,UV.y);float n=saturate(Texture2DSample(H,HSampler,UV*2.7).g*2.1);
float k=saturate(S*(.35+.75*b)*(.55+.9*n));float3 q=lerp(float3(.30,.20,.12),float3(.055,.042,.036),saturate(b*.8+n*.4-.2))*(.35+l*1.2);return lerp(a*.92,q,k);''',A=m.tp('Exterior_Albedo',tx('A9_REENTRY_Capsule_01')),H=m.tp('Char',tx('A9_REENTRY_HeatShield_PostEntry_Height'),msk=True),UV=uv,S=sc);m.cik(al,'MP_BASE_COLOR')
    m.cik(m.h('return lerp(.18,.03,saturate(S*1.4));',out=M1,S=sc),'MP_METALLIC');m.cik(m.h('float l=dot(A,float3(.33,.33,.33));return lerp(lerp(.55,.34,l),.86,saturate(S*1.2));',out=M1,A=al,S=sc),'MP_ROUGHNESS')
    m.cik(m.h('return (Al*float3(.27,.32,.40)*(.62+.38*N.z)+float3(1.,.30,.07)*Gl*Gl*pow(saturate((UV.y-.30)/.40),3.)*1.6)*Nit.x;',Al=al,N=n,Gl=gl,UV=uv,mp=('Nit',)),'MP_EMISSIVE_COLOR');cm=m.bit()
    mi('MI_CommandModule_Exterior','Materials/Instances',cm);mi('MI_CommandModule_PostEntry','Materials/Instances',cm,{'Scorch':1})
    m=Mat('M_ER_Surface','Materials/Master',shading_model=SM.MSM_DEFAULT_LIT);c=m.vp('Color',(.5,.5,.5));m.cik(c,'MP_BASE_COLOR');m.cik(m.sp('Roughness',.6),'MP_ROUGHNESS');m.cik(m.sp('Metallic',0),'MP_METALLIC')
    m.cik(m.h('return C.rgb*float3(.24,.30,.40)*(.62+.38*N.z)*Nit.x;',C=c,N=m.n('VertexNormalWS'),mp=('Nit',)),'MP_EMISSIVE_COLOR');s=m.bit()
    for a,co,ro,me in (('CM_Detail',(.33,.31,.28),.6,.2),('SM_Body',(.52,.53,.55),.46,.35),('SM_Panel',(.70,.70,.69),.5,.1),('SM_Nozzle',(.13,.12,.115),.55,.5),('SM_RCS',(.42,.38,.31),.45,.6),('SM_Dark',(.05,.05,.052),.8,0),('Collar',(.86,.27,.035),.55,0),('Ball',(.36,.345,.30),.8,0),('Raft_Floor',(.22,.10,.04),.8,0),
       ('Heli_Body',(.60,.62,.63),.5,0),('Heli_Glass',(.02,.03,.04),.08,0),('Heli_Rotor',(.035,.035,.038),.7,0),('Heli_Dark',(.05,.052,.055),.7,0),('Ship_Hull',(.27,.30,.33),.75,0),('Ship_Deck',(.12,.125,.13),.9,0)): mi('MI_'+a,'Materials/Instances',s,{'Roughness':ro,'Metallic':me},{'Color':co})
# ------------------------------------------------ parasut
SEKIL='''struct FC{float3 at(float u,float s,float o,float R,float L,float f,float st,float fl,float t,float ph){
 float a=s*1.5707963;float k=lerp(.045,1.,f);float r,z;float sk=R*k*lerp(.55,1.,smoothstep(.25,.75,f));
 if(s<=1.){float bulb=lerp(1.-.45*pow(s,5.),1.,smoothstep(.25,.75,f));r=R*k*sin(a)*bulb;z=L+R*lerp(1.5,.66,f)*cos(a);r*=1.+.045*abs(sin(u*24.*3.14159265))*s*f;
  r+=R*.022*fl*s*s*(sin(u*31.4159+t*8.+ph)+.6*sin(u*56.549+t*13.));z+=R*.018*fl*s*s*sin(u*25.1327-t*10.+ph);}
 else{float q=2.-s;r=sk*q;z=L*q;}
 r+=o*100.;return float3(cos(6.2831853*u)*r*saturate(st*1.3),sin(6.2831853*u)*r*saturate(st*1.3),z*st);}};FC q;float u=UV.x,s=1.-UV.y;'''
@adim('M_Parachute_Fabric')
def _():
    m=Mat('M_Parachute_Fabric','Materials/Fabric',shading_model=SM.MSM_DEFAULT_LIT,two_sided=True,tangent_space_normal=False)
    uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1);pr={k:m.sp(k,v) for k,v in dict(RadiusCm=860,LineCm=3000,Fill=1,Stream=1,Flutter=.6,Phase=0).items()};ck=m.mpc('Clock')
    AR='RadiusCm,LineCm,Fill,Stream,Flutter,Clock.x,Phase'
    f=m.h(SEKIL+'return q.at(u,s,O.x,%s);'%AR,UV=uv,O=u1,mp=('Clock',),**pr)
    d=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);mel.connect_material_expressions(f,'',d,'')
    wp=m.n('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS);ob=m.n('ActorPositionWS')
    lp=m.n('TransformPosition',transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL);mel.connect_material_expressions(wp,'',lp,'')
    df=m.n('Subtract');mel.connect_material_expressions(f,'',df,'A');mel.connect_material_expressions(lp,'',df,'B');mel.connect_material_expressions(df,'',d,'');m.cik(d,'MP_WORLD_POSITION_OFFSET')
    nl=m.h(SEKIL+'float e=.004;float ss=clamp(s,.08,1.-e*1.01);if(s>1.)return normalize(float3(cos(6.2831853*u),sin(6.2831853*u),.2));float3 a=q.at(u+e,ss,0,%s)-q.at(u-e,ss,0,%s);float3 b=q.at(u,ss+e,0,%s)-q.at(u,ss-e,0,%s);float3 n=normalize(cross(a,b));float3 o=float3(cos(6.2831853*u),sin(6.2831853*u),.6);return dot(n,o)<0.?-n:n;'%(AR,AR,AR,AR),UV=uv,mp=('Clock',),**pr)
    nw=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);mel.connect_material_expressions(nl,'',nw,'')
    fn=m.tp('FabricNormal',tx('A9_REENTRY_ParachuteFabric_Normal'),nrm=True);cv=m.n('CameraVectorWS')
    N=m.h('float2 f=float2(.03+.20*frac(UV.x*48.),.52+.40*frac(UV.y*7.));float3 t=UnpackNormalMap(Texture2DSample(FN,FNSampler,f));float3 n=normalize(A+float3(t.xy*.22,0.));return (dot(n,V)<0.?-n:n)*TS;',A=nw,V=cv,TS=m.n('TwoSidedSign'),FN=fn,UV=uv);m.cik(N,'MP_NORMAL')
    ca,cb,pa=m.vp('ColorA',(.83,.17,.025)),m.vp('ColorB',(.78,.76,.71)),m.sp('Pattern',1)
    al=m.h('''float s=1.-UV.y;float g=floor(UV.x*24.);float k=fmod(g,2.);if(s>.80&&s<.93)k=1.-k;if(s<.16)k=1.;k=lerp(1.,k,Pa);
float2 f=float2(.03+.20*frac(UV.x*48.),.52+.40*frac(UV.y*7.));float3 w=Texture2DSample(FT,FTSampler,f).rgb;float l=clamp(dot(w,.333)/.62,.55,1.2);
float seam=smoothstep(.0,.05,abs(frac(UV.x*24.+.5)-.5))*.25+.75;float rib=smoothstep(0.,.06,abs(frac(s*7.)-.5)*2.)*.15+.85;return lerp(CA.rgb,CB.rgb,k)*l*lerp(1.,seam*rib,Pa);''',UV=uv,CA=ca,CB=cb,Pa=pa,FT=m.tp('FabricAlbedo',tx('A9_REENTRY_ParachuteFabric_Albedo')));m.cik(al,'MP_BASE_COLOR')
    m.cik(m.h('float2 f=float2(.03+.20*frac(UV.x*48.),.52+.40*frac(UV.y*7.));return max(Texture2DSample(R,RSampler,f).g,.6);',out=M1,UV=uv,R=m.tp('FabricRoughness',tx('A9_REENTRY_ParachuteFabric_Roughness'),msk=True)),'MP_ROUGHNESS')
    m.cik(m.h('float3 n=dot(A,V)<0.?-A:A;float t=saturate(-dot(n,normalize(SunDir.xyz)))*.42*Tr;return Al*(float3(.24,.30,.40)*(.7+.3*n.z)*lerp(3.,1.,Tr)+t*float3(1.,.86,.66))*Nit.x;',A=nw,V=cv,Al=al,Tr=m.sp('Transmission',1),mp=('SunDir','Nit')),'MP_EMISSIVE_COLOR')
    b=m.bit();mi('MI_Parachute_Main','Materials/Fabric',b);mi('MI_Parachute_Drogue','Materials/Fabric',b,{'Flutter':1.4},{'ColorA':(.80,.20,.04)});mi('MI_Suspension_Line','Materials/Fabric',b,{'Pattern':0,'Transmission':0},{'ColorB':(.70,.68,.62)})
# ------------------------------------------------ plazma, parcacik, fotograf
@adim('Plazma ve parcacik malzemeleri')
def _():
    m=Mat('M_ER_PlasmaShell','Materials/Master',shading_model=SM.MSM_UNLIT,two_sided=True,blend_mode=BL.BLEND_ADDITIVE)
    c=m.h('''float s=1.-UV.y;float T=Clock.x;float2 q1=float2(s*1.1-T*.95,UV.x*4.),q2=float2(s*2.1-T*1.7+.4,UV.x*6.+.37);q1=abs(frac(q1*.5)*2.-1.)*float2(.42,.62)+float2(.46,.19);q2=abs(frac(q2*.5)*2.-1.)*float2(.42,.62)+float2(.46,.19);float4 a=Flame.SampleLevel(FlameSampler,q1,.5);float4 b=Flame.SampleLevel(FlameSampler,q2,1.);
float fr=1.-abs(dot(N,V));float bow=exp(-pow(max(s-.02,0.)*3.4,2.));float tail=pow(saturate(1.-s),1.6)*smoothstep(.12,.42,s);float n=a.g*a.a+.7*b.g*b.a;
float3 hot=lerp(float3(1.,.30,.08),float3(1.,.62,.30),saturate(P.x));float3 wake=lerp(float3(1.,.30,.10),float3(.85,.22,.55),smoothstep(.45,1.,s));
float fl=.86+.14*sin(T*27.)*sin(T*41.+UV.x*19.);
return P.x*fl*(hot*bow*(.16+1.5*pow(fr,1.6))*(.35+1.3*n)*lerp(1.,.55,s)+wake*tail*(.35+.9*fr)*n*4.2)*smoothstep(1.,.62,fr)*Nit.x*1.15;''',UV=m.n('TextureCoordinate'),V=m.n('CameraVectorWS'),N=m.n('VertexNormalWS'),P=m.mpc('Plasma'),Flame=m.tp('Flame',tx('A9_REENTRY_PlasmaPlume_Alpha_01')),mp=('Clock','Nit'));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_ER_SpriteAdditive','Materials/Master',shading_model=SM.MSM_UNLIT,blend_mode=BL.BLEND_ADDITIVE,used_with_niagara_sprites=True);pc=m.n('ParticleColor')
    c=m.h('float2 q=Swap>.5?float2(1.-UV.y,UV.x):UV;float4 t=Texture2DSample(Tex,TexSampler,q*Sc+Of.xy);float2 e=UV-.5;float ed=saturate(1.-dot(e,e)*4.);float3 tc=lerp(t.rgb,dot(t.rgb,float3(.45,.40,.15))*float3(1.9,.95,.40),.65*Drv);return tc*t.a*C*A*Gain*lerp(1.,ed,Soft)*lerp(1.,P.x,Drv)*Nit.x;',UV=m.n('TextureCoordinate'),C=(pc,''),A=(pc,'A'),P=m.mpc('Plasma'),Tex=m.tp('Sprite',tx('A9_REENTRY_PlasmaPlume_Alpha_01')),Gain=m.sp('Gain',1),Drv=m.sp('PlasmaDriven',0),Soft=m.sp('SoftEdge',1),Sc=m.sp('UVScale',1),Swap=m.sp('FlowAlongV',0),Of=m.vp('UVOffset',(0,0,0)),mp=('Nit',));m.cik(c,'MP_EMISSIVE_COLOR');b=m.bit()
    mi('MI_FX_PlasmaPlume','Materials/Instances',b,{'Gain':2.2,'PlasmaDriven':1,'FlowAlongV':1,'UVScale':.52},{'UVOffset':(.44,.24,0)});mi('MI_FX_PlasmaGlow','Materials/Instances',b,{'Gain':.35,'PlasmaDriven':1},{},{'Sprite':tx('A9_REENTRY_PlasmaPlume_Alpha_01')})
    mi('MI_FX_RCSPlume','Materials/Instances',b,{'Gain':.9,'SoftEdge':0,'UVScale':.42,'FlowAlongV':1},{'UVOffset':(.24,.285,0)},{'Sprite':tx('A9_REENTRY_RCSPlume_Alpha_01')})
    m=Mat('M_ER_Spray','Materials/Master',shading_model=SM.MSM_UNLIT,blend_mode=BL.BLEND_TRANSLUCENT,used_with_niagara_sprites=True);pc=m.n('ParticleColor');pr=m.n('ParticleRelativeTime');rn=m.n('ParticleRandom')
    ns='float2 e=UV-.5;float d=length(e)*2.;float n=Texture2DSample(H,HSampler,UV*.55+R*7.3).g*.65+Texture2DSample(H,HSampler,UV*1.4-R*3.1).g*.5;float a=saturate((1.-d)*1.7)*saturate((n*2.1-.30-.35*T)*Br);'
    ht=m.tp('Noise',tx('T_ER_OceanSurface_Dikissiz_Height'),msk=True);uv=m.n('TextureCoordinate');br=m.sp('Break',3.2);K=dict(UV=uv,H=ht,R=rn,T=pr,Br=br)
    m.cik(m.h(ns+'return saturate(a)*A;',out=M1,A=(pc,'A'),**K),'MP_OPACITY');m.cik(m.h(ns+'return C*lerp(.62,1.,saturate(a*.7+(.5-e.y)*.4))*Nit.x*.9;',C=(pc,''),mp=('Nit',),**K),'MP_EMISSIVE_COLOR');b=m.bit()
    mi('MI_FX_Spray','Materials/Instances',b);mi('MI_FX_Mist','Materials/Instances',b,{'Break':1.4})
    m=Mat('M_ER_Photo','Materials/Master',shading_model=SM.MSM_UNLIT,two_sided=True)
    m.cik(m.h('float2 p=UV-.5;float2 z=float2(.335,.335*.5625);float2 q=p/z*.5+.5;float2 o=abs(p)-z;if(max(o.x,o.y)<0.)return Texture2DSample(Ph,PhSampler,q).rgb*Nit.x*.85;if(max(o.x,o.y)<.012)return float3(.74,.71,.64)*Nit.x*.7;return float3(.006,.006,.007)*Nit.x;',UV=m.n('TextureCoordinate'),Ph=m.tp('Photo',tx('A9_REENTRY_ServiceModuleSep_01')),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
# ------------------------------------------------ mesh
SLOT={'CM_Exterior':'Instances/MI_CommandModule_Exterior','HeatShield':'HeatShield/MI_HeatShield_PreEntry','Fabric':'Fabric/MI_Parachute_Main','Suspension_Line':'Fabric/MI_Suspension_Line','Plasma':'Master/M_ER_PlasmaShell','Ocean':'Ocean/MI_Ocean_Recovery'}
@adim('Modeller')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in sorted(os.listdir(K+'Modeller')):
        if not f.endswith('.fbx'): continue
        ad=f[:-4];x=iceri(K+'Modeller/'+f,'Environments/Meshes',ad)
        if not isinstance(x,unreal.StaticMesh): R['hata'].append('mesh '+f+' '+str(x));continue
        ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns)
        sl=x.get_editor_property('static_materials');adl=[]
        for i,s in enumerate(sl):
            n=str(s.get_editor_property('imported_material_slot_name'));q=SLOT.get(n,'Instances/MI_'+n);mm=eal.load_asset(G+'Materials/'+q)
            if mm: x.set_material(i,mm)
            else: R['hata'].append('yuva %s.%s'%(ad,n))
            adl.append(n)
        try:
            b=sms.get_lod_build_settings(x,0);b.set_editor_property('use_full_precision_u_vs',True);b.set_editor_property('generate_lightmap_u_vs',False);b.set_editor_property('recompute_normals',False);sms.set_lod_build_settings(x,0,b)
        except Exception as e: R['hata'].append('build '+ad+' '+str(e))
        if ad in('SM_ER_Kapsul','SM_ER_ServisModulu','SM_ER_Helikopter','SM_ER_Yaka','SM_ER_Toplar'):
            o=unreal.StaticMeshReductionOptions();o.set_editor_property('auto_compute_lod_screen_size',False)
            o.set_editor_property('reduction_settings',[unreal.StaticMeshReductionSettings(p,s) for p,s in((1.,1.),(.5,.18),(.2,.06))]);sms.set_lods(x,o)
        if ad in('SM_ER_Kapsul','SM_ER_IsiKalkani','SM_ER_ServisModulu','SM_ER_Helikopter','SM_ER_Gemi') and sms.get_simple_collision_count(x)==0: sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX)
        eal.save_loaded_asset(x);bb=x.get_bounding_box()
        R['mesh'].append({'ad':ad,'ucgen':x.get_num_triangles(0),'lod':x.get_num_lods(),'yuva':adl,'min':[round(v) for v in(bb.min.x,bb.min.y,bb.min.z)],'max':[round(v) for v in(bb.max.x,bb.max.y,bb.max.z)],'nanite':False})
# ------------------------------------------------ ses
@adim('Sesler')
def _():
    for f in sorted(os.listdir(K+'Ses')): s=iceri(K+'Ses/'+f,'Audio',f[:-4]);eal.save_loaded_asset(s)
    n=0
    for f in sorted(os.listdir(K+'Telsiz')):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=K+'Telsiz/'+f,destination_path='/Game/_Project/Audio/A9/Telsiz',destination_name=f[:-4],automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);n+=1
    R['telsiz']=n
# ------------------------------------------------ Blueprint + veri
@adim('Blueprintler ve veri varligi')
def _():
    for ad,c in (('BP_EarthReturnController',unreal.A9EarthReturnController),('BP_HeatShieldController',unreal.A9HeatShieldController),('BP_ParachuteController',unreal.A9ParachuteController),('BP_SplashdownController',unreal.A9SplashdownController),('BP_RecoveryController',unreal.A9RecoveryController)):
        y=G+'Blueprints/'+ad
        if not eal.does_asset_exist(y):
            f=unreal.BlueprintFactory();f.set_editor_property('parent_class',c);at.create_asset(ad,G+'Blueprints',unreal.Blueprint,f)
        b=eal.load_asset(y);unreal.BlueprintEditorLibrary.compile_blueprint(b);eal.save_loaded_asset(b);R['adim'].append('%s derlendi, durum %s'%(ad,T.get_property_text(b,'Status')))
    if not eal.does_asset_exist(G+'Data/DA_EarthReturn'):
        f=unreal.DataAssetFactory();f.set_editor_property('data_asset_class',unreal.A9EarthReturnConfig);at.create_asset('DA_EarthReturn',G+'Data',unreal.A9EarthReturnConfig,f)
    eal.save_asset(G+'Data/DA_EarthReturn')
@adim('Dogrulama raporu')
def _():
    os.makedirs(P+'Content/Aether9/EarthReturn/Data',exist_ok=True)
    with open(P+'Content/Aether9/EarthReturn/Data/TEXTURE_VALIDATION.md','w',encoding='utf-8') as f:
        f.write('# Earth Return texture validation\n\nWritten by `Tools/a9_er_kur.py` from the settings read back after import.\n\n| Texture | Folder | Size in engine | Max size | sRGB | Flip green | Compression | Address | Streaming | Result |\n|---|---|---|---|---|---|---|---|---|---|\n')
        for d in R['doku']: f.write('| %s | %s | %dx%d | %s | %s | %s | %s | %s | %s | %s |\n'%(d['ad'],d['yol'].split('/')[-1],*d['son_boyut'],d['azami'],d['srgb'],d['yesil_cevir'],d['sikistirma'],d['adres'],d['akis'],d['sonuc']))
# ------------------------------------------------ Niagara (hafif / stateless yayicilar)
def cu(v): return '%f'%v
def rf(a,b=None): return '(Min=%f,Max=%f,Mode=%s,ChannelConstantsAndRanges=(%s))'%(a,a if b is None else b,'UniformConstant' if b is None else 'UniformRange',cu(a) if b is None else cu(a)+','+cu(b))
def r2(a,b): return '(Min=(X=%f,Y=%f),Max=(X=%f,Y=%f),Mode=NonUniformRange,ChannelConstantsAndRanges=(%f,%f,%f,%f))'%(*a,*b,*a,*b)
def v3(a): return '(Min=(X=%f,Y=%f,Z=%f),Max=(X=%f,Y=%f,Z=%f),Mode=NonUniformConstant,ChannelConstantsAndRanges=(%f,%f,%f))'%(*a,*a,*a)
def rot(p): return '(Min=(Pitch=%f,Yaw=0,Roll=0),Max=(Pitch=%f,Yaw=0,Roll=0),Mode=NonUniformConstant,ChannelConstantsAndRanges=(0,%f,0))'%(p,p,p)
def renk(c): q='(R=%f,G=%f,B=%f,A=%f)'%c;return '(Values=(%s,%s),Mode=NonUniformConstant,ChannelConstantsAndRanges=(%f,%f,%f,%f))'%(q,q,*c)
def egri2(v): return '(Values=(%s),ValuesTimeRange=(X=0,Y=1),Mode=UniformCurve)'%','.join('(X=%f,Y=%f)'%(a,a) for a in v)
def solma(v): return '(Values=(%s),ValuesTimeRange=(X=0,Y=1),Mode=NonUniformCurve)'%','.join('(R=1,G=1,B=1,A=%f)'%a for a in v)
def niagara(ad,sablon,spawn,mat,omur,boy,modul,hiza='VelocityAligned',renkli=(1,1,1,1),sinir=3000):
    y=G+'Niagara/'+ad
    s=eal.load_asset(y) if eal.does_asset_exist(y) else eal.duplicate_asset('/Niagara/DefaultAssets/Templates/Systems/'+sablon,y);A={}   # varsa yerinde ayarla
    for o in T.get_sub_objects(s):
        c=o.get_class().get_name();A[c.replace('NiagaraStatelessModule_','')]=o
    em=A['NiagaraStatelessEmitter'];kotu=[]
    def ya(o,k,v):
        if not T.set_property_text(o,k,v): kotu.append('%s.%s'%(o.get_class().get_name(),k))
    ya(em,'SpawnInfos',spawn);ya(em,'EmitterState','(LoopBehavior=Infinite,LoopCount=1,LoopDuration=(Min=2.0,Max=2.0,Mode=UniformConstant,ChannelConstantsAndRanges=(2.0)))');ya(em,'FixedBounds','(Min=(X=-%d,Y=-%d,Z=-%d),Max=(X=%d,Y=%d,Z=%d),IsValid=1)'%((sinir,)*6))
    modul=dict(modul);modul['InitializeParticle']={'LifetimeDistribution':rf(*omur),'SpriteSizeDistribution':r2(*boy),'ColorDistribution':renk(renkli)};modul['SolveVelocitiesAndForces']={}
    for k,o in A.items():
        if o.get_path_name().find('StatelessModule_')<0: continue
        ya(o,'bModuleEnabled','True' if k in modul else 'False')
        for a,b in modul.get(k,{}).items(): ya(o,a,b)
    rr=A['NiagaraSpriteRendererProperties'];ya(rr,'Material',"/Script/Engine.MaterialInstanceConstant'%sMaterials/Instances/%s.%s'"%(G,mat,mat));ya(rr,'Alignment',hiza)
    ok=T.compile_niagara(s);eal.save_loaded_asset(s);R['adim'].append('Niagara %s gecerli=%s %s'%(ad,ok,'AYARLANAMADI '+str(kotu) if kotu else ''))
    if kotu or not ok: R['hata'].append('niagara %s ok=%s %s'%(ad,ok,kotu))
@adim('Niagara')
def _():
    F,D='FountainLightweight','DirectionalBurstLightweight';oran=lambda n:'((Type=Rate,Rate=(Min=%f,Max=%f,ChannelConstantsAndRanges=(%f))))'%(n,n,n);pat=lambda n:'((Amount=(Min=%d,Max=%d)))'%(n,n)
    kon=lambda a,b,ac,pitch=-90:{'VelocityType':'InCone','ConeVelocityDistribution':rf(a,b),'ConeAngle':cu(ac),'ConeRotation':rot(pitch),'CoordinateSpace':'Local'}
    hal=lambda r,ic=.3:{'ShapePrimitive':'Ring','RingRadius':rf(r),'DiscCoverage':rf(ic),'CoordinateSpace':'Local'}
    niagara('NS_ReEntryPlasma',F,oran(46),'MI_FX_PlasmaPlume',(.45,.85),((90,260),(170,520)),{'AddVelocity':kon(1300,2300,9),'ShapeLocation':hal(205,.25),'ScaleColor':{'ScaleDistribution':solma((0,.5,.8,.6,.3,0))},'ScaleSpriteSize':{'ScaleDistribution':egri2((.6,1,1.5))}},renkli=(1,.95,.82,1))
    niagara('NS_RCSPlume',F,oran(34),'MI_FX_RCSPlume',(.09,.15),((70,190),(95,260)),{'AddVelocity':kon(500,800,5,0),'ScaleColor':{'ScaleDistribution':solma((.9,1,.5,0))},'ScaleSpriteSize':{'ScaleDistribution':egri2((.7,1.2))}},sinir=800)
    niagara('NS_Splashdown',F,oran(260),'MI_FX_Spray',(1.6,3.4),((170,210),(420,560)),{'AddVelocity':kon(900,2500,38),'ShapeLocation':hal(190,.6),'GravityForce':{'GravityDistribution':v3((0,0,-980))},'Drag':{'DragDistribution':rf(.25,.6)},'ScaleColor':{'ScaleDistribution':solma((.7,1,.9,.6,.25,0))},'ScaleSpriteSize':{'ScaleDistribution':egri2((.45,1.2,1.9,2.4))}},hiza='Unaligned')
    niagara('NS_SplashdownRing',F,oran(90),'MI_FX_Mist',(1.8,3.6),((240,240),(460,460)),{'AddVelocity':kon(420,980,84),'ShapeLocation':hal(230,.3),'GravityForce':{'GravityDistribution':v3((0,0,-160))},'Drag':{'DragDistribution':rf(.5,.9)},'ScaleColor':{'ScaleDistribution':solma((.0,.55,.45,.25,0))},'ScaleSpriteSize':{'ScaleDistribution':egri2((.6,1.5,2.2))}},hiza='Unaligned',renkli=(1,1,1,.45))
    niagara('NS_AtmosphericParticles',F,oran(9),'MI_FX_Mist',(1.2,2.2),((500,500),(1100,1100)),{'AddVelocity':kon(2600,3600,4),'ShapeLocation':{'ShapePrimitive':'Cylinder','CylinderRadius':rf(2600),'CylinderHeight':rf(3000),'CoordinateSpace':'Local','TransformOffset':'(Values=((X=0,Y=0,Z=-2500),(X=0,Y=0,Z=-2500)),Mode=NonUniformConstant,ChannelConstantsAndRanges=(0,0,-2500))'},'ScaleColor':{'ScaleDistribution':solma((0,1,1,0))}},hiza='Unaligned',sinir=9000,renkli=(1,1,1,.05))
    niagara('NS_RotorWash',F,oran(26),'MI_FX_Mist',(1.0,2.0),((150,150),(340,340)),{'AddVelocity':kon(500,1100,86),'ShapeLocation':hal(620,.6),'Drag':{'DragDistribution':rf(.6,1.)},'ScaleColor':{'ScaleDistribution':solma((0,1,.6,0))},'ScaleSpriteSize':{'ScaleDistribution':egri2((.6,1.6))}},hiza='Unaligned',renkli=(1,1,1,.30))
R['bitti']=True;kaydet()
