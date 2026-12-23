# Görev merkezi varlık hattı: dokular, malzemeler, modeller, sesler. Tekrar çalıştırılabilir. Rapor: Saved/A9_OC_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_oc_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_OC_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Operations/';KO=P+'Kaynak_Varliklar/Operations/';T=unreal.TextureCompressionSettings;D={}
def doku(ad,c,srgb,mx,**kw):
    y=KO+'Dokular/'+ad+'.png'
    if not os.path.exists(y): R['hata'].append('dosya yok '+y);return None
    x=iceri(y,'Textures',ad)
    if not x: R['hata'].append('doku '+ad);return None
    for k,v in dict(srgb=srgb,compression_settings=c,max_texture_size=mx,**kw).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x);R.setdefault('doku',[]).append([ad,x.blueprint_get_size_x(),mx]);return x
@adim('Gorev merkezi dokulari')
def _():
    CL=dict(address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP)
    D['isik']=doku('T_OC_Isik',T.TC_BC7,False,2048,**CL);D['etiket']=doku('T_OC_Etiket',T.TC_DEFAULT,True,1024,**CL)
    # Pano dokusu tuvale çizilir: her zaman tam çözünürlükte bulunmalı.
    D['pano']=doku('T_OC_Pano',T.TC_DEFAULT,True,1024,never_stream=True,**CL)
UST='4.'
@adim('Gorev merkezi malzemeleri')
def _():
    LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    TX=lambda m:m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    def yerel(m,x): t=TX(m);mel.connect_material_expressions(x,'',t,'');return t
    # Odanın yansıması hesapla: üç floresan ve pencere. Işın, tüpün eksenine ne kadar yakın geçiyor (oda cm, UE yönü).
    YAN='''struct Y{float3 L(float3 o,float3 r,float3 a,float3 b,float w,float g){float3 u=b-a;float l=length(u);u/=l;float3 v=a-o;float3 c=cross(r,u);float d2=max(dot(c,c),1e-4);float s=clamp(dot(cross(v,r),c)/d2,0.,l);float3 q=a+u*s-o;float t=dot(q,r);float k=length(q-r*max(t,0.));float ge=w+g*max(t,0.);return step(0.,t)*exp(-k*k/(ge*ge))*min(1.,w*3.5/ge);}
float3 E(float3 o,float3 r,float g){return float3(1.,.955,.87)*(L(o,r,float3(186.,24.,216.),float3(186.,160.,216.),5.,g)+L(o,r,float3(9.,-237.,186.),float3(95.,-237.,186.),5.,g)*.8+L(o,r,float3(-122.,0.,237.),float3(2.,0.,237.),5.,g))*5.+float3(1.,.97,.92)*L(o,r,float3(52.,-246.,112.),float3(52.,-246.,140.),24.,g)*2.2+float3(1.,.74,.42)*L(o,r,float3(154.,-50.,123.),float3(156.,-50.,125.),4.,g)*3.;}};Y y;'''
    def ortak(m):
        uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS')
        d=yerel(m,m.h('return normalize(wp-cam);',wp=wp,cam=cam));n=yerel(m,nw);return uv,u1,lp,d,n
    def yuz(ad,renk,puruz,kabuk,metal=0.,yan=(.0,.3),kir='0.',doku_=None,bump=''):
        """yan: (ayna payı, yayılma). kir: n'e eklenecek yerel sapma."""
        m=Mat(ad,'Materials',two_sided=False);uv,u1,lp,d,n=ortak(m)
        c=m.h(GUR+renk,uv=uv,lp=lp,P=m.tp('Renk',doku_)) if doku_ else m.h(GUR+renk,uv=uv,lp=lp)
        i=m.h('float3 q=I.Sample(ISampler,uv).rgb;return q*q*%s+float3(.042,.041,.037);'%UST,uv=u1,I=m.n('TextureObjectParameter',parameter_name='Isik',texture=D['isik'],sampler_type=LIN)) if kabuk else m.h('float e=u1.x*u1.x*%s;float s=saturate(1.-u1.y);return e*float3(1.+.12*s,1.-.02*s,1.-.35*s)+float3(.042,.041,.037);'%UST,u1=u1)
        m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR+'return %s;'%puruz,M1,uv=uv,lp=lp),'MP_ROUGHNESS')
        m.cik(m.h(GUR+YAN+'''float3 N_=normalize(n+(%s));float f=%s+(1.-%s)*pow(1.-saturate(-dot(N_,d)),5.)*.5;float3 r=reflect(d,N_);float3 e=y.E(lp,r,%s)*saturate(dot(i,.6)+.25);
return (c*i*%s+lerp(float3(1.,1.,1.),c*1.6,%s)*e*f)*Guc*Olcek'''%(kir,yan[0],yan[0],yan[1],'(1.-%.2f)'%(min(.7,yan[0])),'1.' if metal>.2 else '0.')+PE+';',c=c,i=i,lp=lp,d=d,n=n,Guc=m.sp('Guc',1),Olcek=m.sp('Olcek',2.2)),'MP_EMISSIVE_COLOR');m.bit()
    # leke, akıntı, aşınma: her izin sebebi var (perçin altı akıntı, köşe ve ayak hizası çizik)
    BOYA='float k=q.n(lp*.035)*.6+q.n(lp*.4)*.4;float ak=smoothstep(.56,.80,q.n(float3(lp.x*.16,lp.y*.16,lp.z*.012)))*smoothstep(20.,120.,lp.z);float al=smoothstep(42.,4.,lp.z)*(.35+.65*q.n(lp*.09));float ci=smoothstep(.80,.86,q.n(lp*float3(1.7,1.7,3.1)))*smoothstep(.5,.66,q.n(lp*.03));'
    P_=lambda c,g='1.':BOYA+'float3 c=float3(%s)*(.90+.16*k);c*=1.-.24*ak*%s;c=lerp(c,float3(.105,.100,.090),al*.42*%s);return lerp(c,float3(.30,.30,.29),ci*.16*%s);'%(c,g,g,g)
    yuz('M_OC_Duvar',P_('.335,.345,.325'),'.52+.12*q.n(lp*.06)',1,yan=(.035,.16));yuz('M_OC_Kaburga',P_('.42,.425,.40'),'.44+.14*q.n(lp*.08)',1,yan=(.05,.12));yuz('M_OC_Kapak',P_('.36,.37,.335'),'.46',1,yan=(.045,.12));yuz('M_OC_Kutu',P_('.41,.415,.37','.6'),'.45',1,yan=(.045,.12))
    yuz('M_OC_Folyo','float k=q.n(lp*.09)*.55+q.n(lp*.6)*.45;return float3(.56,.55,.52)*(.78+.34*k);','.34',1,metal=.35,yan=(.26,.24),kir='(float3(q.n(lp*.13),q.n(lp*.13+7.),q.n(lp*.13+13.))-.5)*.34')
    yuz('M_OC_Zemin','float k=q.n(lp*.03)*.5+q.n(lp*.25)*.5;float2 g=abs(frac(lp.xy/7.)-.5);float b=smoothstep(.17,.13,length(g*float2(1.,2.2)));float yol=smoothstep(105.,30.,length((lp.xy-float2(-30.,-10.))*float2(.8,1.)));return float3(.21,.21,.20)*(.72+.42*k)*(1.+.30*b)*(1.+.35*yol*q.n(lp*.12));','.42+.25*q.n(lp*.05)',1,yan=(.05,.20))
    yuz('M_OC_Koyu','return float3(.028,.028,.029)*(.8+.4*q.n(lp*.2));','.5',1,yan=(.04,.10));yuz('M_OC_Kirmizi','return float3(.40,.045,.022)*(.8+.3*q.n(lp*.1));','.4',1,yan=(.05,.08));yuz('M_OC_Yesil','return float3(.05,.20,.06);','.35',1,yan=(.05,.08))
    yuz('M_OC_Kablo','return float3(.026,.026,.027);','.48',1,yan=(.05,.10));yuz('M_OC_KabloK','return float3(.23,.045,.025);','.48',1,yan=(.05,.10));yuz('M_OC_Alu','return float3(.52,.52,.51)*(.84+.22*q.n(float3(lp.x*.3,lp.y*.02,lp.z*2.)));','.38',1,metal=.5,yan=(.26,.12))
    ET='float3 c=P.Sample(PSampler,uv).rgb;return c*.88;';yuz('M_OC_Etiket',ET,'.5',1,yan=(.03,.1),doku_=D['etiket'])
    for ad,c,ro,me,ya in(('Masa',P_('.225,.235,.225','.55'),'.36+.12*q.n(lp*.09)',0.,(.07,.09)),('MasaK','return float3(.050,.050,.051)*(.8+.35*q.n(lp*.15));','.5',0.,(.04,.1)),('Alu','return float3(.47,.47,.46)*(.85+.22*q.n(lp*.5));','.32',.5,(.30,.09)),('Kasa','float k=q.n(lp*.06)*.6+q.n(lp*.5)*.4;float el=smoothstep(.60,.80,q.n(lp*.11));return float3(.545,.515,.425)*(.90+.14*k)*(1.-.13*el);','.42+.1*q.n(lp*.2)',0.,(.05,.10)),
        ('Siyah','return float3(.030,.030,.031)*(.85+.3*q.n(lp*.4));','.42',0.,(.05,.09)),('Bakalit','return float3(.072,.028,.016)*(.8+.4*q.n(lp*.12));','.20',0.,(.08,.045)),('Bej','return float3(.43,.39,.30)*(.9+.15*q.n(lp*.2));','.35',0.,(.06,.08)),('Pirinc','return float3(.42,.31,.16)*(.85+.25*q.n(lp*.4));','.32',.5,(.30,.08)),
        ('Deri','float k=q.n(lp*.10);float ce=smoothstep(.60,.72,q.n(lp*.55));return float3(.046,.049,.041)*(.75+.6*k)+float3(.03,.028,.022)*ce;','.40+.15*q.n(lp*.3)',0.,(.07,.13)),('Sandik','float k=q.n(lp*.05)*.6+q.n(lp*.45)*.4;float ci=smoothstep(.78,.86,q.n(lp*float3(1.9,.8,1.4)));return lerp(float3(.37,.35,.245)*(.82+.28*k),float3(.17,.16,.13),ci*.35);','.55',0.,(.035,.13)),
        ('KabloK','return float3(.23,.045,.025);','.48',0.,(.05,.1)),('Kalem','return float3(.52,.29,.04);','.35',0.,(.06,.08)),('Kagit2','return float3(.64,.59,.47);','.8',0.,(.0,.2)),('Kapak0','return float3(.15,.040,.024)*(.8+.4*q.n(lp*.3));','.55',0.,(.04,.1)),('Kapak1','return float3(.105,.075,.034)*(.8+.4*q.n(lp*.3));','.55',0.,(.04,.1)),('Kapak2','return float3(.035,.055,.080)*(.8+.4*q.n(lp*.3));','.55',0.,(.04,.1))):
        yuz('M_OE_'+ad,c,ro,0,metal=me,yan=ya)
    yuz('M_OE_Etiket',ET,'.55',0,yan=(.025,.1),doku_=D['etiket']);yuz('M_OE_Kagit','return P.Sample(PSampler,uv).rgb*.92;','.8',0,yan=(.0,.2),doku_=D['etiket']);yuz('M_OE_Tus','return P.Sample(PSampler,uv).rgb*.80;','.40',0,yan=(.06,.08),doku_=D['etiket'])
    # çizim masasının kâğıdı: kareli zemin, iki yörünge ve bir geçiş yayı
    yuz('M_OE_Cizim','float2 p=(uv-float2(.44,.5))*float2(112.,70.);float2 g=abs(frac(p/2.)-.5);float iz=smoothstep(.47,.495,max(g.x,g.y))*.16;float r=length(p);float w=.13;float a=smoothstep(w,0.,abs(r-14.))+smoothstep(w,0.,abs(r-27.))+smoothstep(.9,.5,r);float2 e=p-float2(-6.5,0.);float el=smoothstep(w*1.6,0.,abs(length(e/float2(20.5,19.4))-1.)*20.)*step(p.y,0.);float ka=smoothstep(w,0.,abs(p.x-34.))*step(abs(p.y),28.)+smoothstep(w,0.,min(abs(p.y-8.),abs(p.y+10.)))*step(34.,p.x)*step(p.x,52.);float s=saturate(a+ka);return lerp(lerp(float3(.70,.685,.62)*(.95+.07*q.n(lp*.1)),float3(.30,.40,.52),iz),float3(.07,.07,.085),s*.85)*lerp(float3(1.,1.,1.),float3(.60,.09,.07),el*(1.-s));','.75',0,yan=(.0,.2))
    for ad,c,g in(('M_OC_Isik','1.,.955,.87','1.9'),('M_OE_Ampul','1.,.74,.42','2.6')):
        m=Mat(ad,'Materials',shading_model=UL);m.cik(m.h('return float3(%s)*%s*%s'%(c,'(.03+Guc*%s)'%g if 'Isik' in ad else g,'1.')+PE+';',**({'Guc':m.sp('Guc',1)} if 'Isik' in ad else {'Guc':m.sp('Guc',1)})),'MP_EMISSIVE_COLOR');m.bit()
    for ad,c in(('M_OC_Isik2','1.,.55,.16'),('M_OE_LAmber','1.,.52,.14'),('M_OE_LKirmizi','1.,.10,.04'),('M_OE_LYesil','.22,1.,.32')):
        m=Mat(ad,'Materials',shading_model=UL);lp=m.n('LocalPosition');t=m.n('Time');m.cik(m.h(GUR+'float s=frac(sin(dot(floor(lp/3.),float3(12.99,78.23,37.72)))*43758.5);return (float3(%s)*(.55+.75*step(.30,frac(t*(.16+.10*s)+s)))+Guc*.02)'%c+PE+';',lp=lp,t=t,Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # pencere: güneş süzgeci (dışarısı içeriden yüz kat parlak), eğik bakışta yansır
    m=Mat('M_OC_Cam','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);n=m.n('VertexNormalWS');v=m.n('CameraVectorWS')
    m.cik(m.h('float f=pow(1.-saturate(abs(dot(normalize(n),normalize(v)))),3.);return float3(.012,.013,.012)+float3(.16,.17,.16)*f'+PE+';',n=n,v=v),'MP_EMISSIVE_COLOR');m.cik(m.h('return .72+.20*pow(1.-saturate(abs(dot(normalize(n),normalize(v)))),3.);',M1,n=n,v=v),'MP_OPACITY');m.bit()
    m=Mat('M_OC_Fener','Materials',shading_model=UL);m.cik(m.h('return float3(1.,.70,.36)*2.2'+PE+';',Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # tüp: bombeli cam arkasında tek fosfor; yumuşak hale doku basamaklarından, tarama çizgisi hafif
    TUP='''uv=float2(uv.x,uv.y);float2 qx=ddx(uv)*.5,qy=ddy(uv)*.5;float a=0.;for(int j=0;j<9;j++)a+=S.SampleLevel(SSampler,uv+qx*((j%3)-1.)*.8+qy*((j/3)-1.)*.8,0.).r;a/=9.;float h=0.;for(int k=0;k<20;k++){float g=k*2.39996;float ra=.0016+.0013*k;h+=S.SampleLevel(SSampler,uv+float2(cos(g),sin(g)*1.333)*ra,0.).r*exp(-k*.11);}float v=a*1.45+h*.075;
float2 c=uv-.5;float ke=1.-.38*smoothstep(.24,.75,dot(c,c)*1.6);float ta=.90+.10*sin(uv.y*960.*3.14159);float ti=1.-.025*sin(t*37.);float3 f=lerp(float3(.62,.70,.10),float3(1.,1.,.52),saturate(v*.55));float3 e=f*v*ta*ti+float3(.010,.013,.003);return e*ke*%s'''
    m=Mat('M_OE_Ekran','Materials');uv=m.n('TextureCoordinate');t=m.n('Time');m.cik(m.h('return float3(.006,.007,.005);',uv=uv),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.10),'MP_ROUGHNESS');m.cik(m.h(TUP%'1.45'+PE+';',uv=uv,t=t,S=m.n('TextureObjectParameter',parameter_name='Goruntu',texture=eal.load_asset('/Engine/EngineResources/Black'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)),'MP_EMISSIVE_COLOR');m.bit()
    # pano: tuvale çizilen yüz x pişmiş ışık
    m=Mat('M_OC_Pano','Materials');uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1)
    c=m.h('float2 qx=ddx(uv)*.5,qy=ddy(uv)*.5;float3 a=0.;for(int j=0;j<16;j++)a+=S.SampleLevel(SSampler,uv+qx*((j%4)-1.5)*.6+qy*((j/4)-1.5)*.6,0.).rgb;return a/16.;',uv=uv,S=m.n('TextureObjectParameter',parameter_name='Goruntu',texture=D['pano'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR))
    i=m.h('float3 q=I.Sample(ISampler,uv).rgb;return q*q*%s;'%UST,uv=u1,I=m.n('TextureObjectParameter',parameter_name='Isik',texture=D['isik'],sampler_type=LIN));m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=.85),'MP_ROUGHNESS');m.cik(m.h('return c*i*Guc*Olcek'+PE+';',c=c,i=i,Guc=m.sp('Guc',1),Olcek=m.sp('Olcek',1.3)),'MP_EMISSIVE_COLOR');m.bit()
    # radar: dönen huzme ve sönen izler
    m=Mat('M_OE_Radar','Materials');uv=m.n('TextureCoordinate');t=m.n('Time');m.cik(m.h('return float3(.006,.008,.005);',uv=uv),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.12),'MP_ROUGHNESS')
    m.cik(m.h('float2 p=(uv-.5)*2.;float r=length(p);float a=atan2(p.y,p.x)/6.28318+.5;float w=frac(a-t*.16);float iz=pow(w,7.);float2 g=abs(frac(r*4.)-.5);float h=smoothstep(.035,0.,abs(frac(r*4.+.5)-.5)*.5)*.35+smoothstep(.006,0.,min(abs(p.x),abs(p.y)))*.25;float b=0.;for(int k=0;k<5;k++){float2 q=float2(sin(k*2.4+1.),cos(k*2.4+1.))*(.28+.13*k);b+=smoothstep(.035,.0,length(p-q))*pow(frac(atan2(q.y,q.x)/6.28318+.5-t*.16),3.);}return (float3(.55,.66,.10)*(iz*.30+h)+float3(1.,1.,.5)*b)*step(r,.97)*.8'+PE+';',uv=uv,t=t),'MP_EMISSIVE_COLOR');m.bit()
@adim('Gorev merkezi modelleri')
def _():
    EXM='/Game/Aether9/Expedition/Materials/M_';Y={k:eal.load_asset(EXM+k) for k in('EX_Alu','EX_Folyo','EX_Beyaz','EX_Panel','EX_Koyu','EX_Turuncu')};Y['EX_Lamba']=eal.load_asset(G+'Materials/M_OC_Fener')
    for k,n in(('EX_Beyaz','MI_KP_Panel_Us'),('EX_Folyo','MI_KP_Folyo_Us')):
        for a in('/Game/Aether9/Kaplama/','/Game/Aether9/Moonbase/Materials/','/Game/Aether9/Expedition/Materials/'):
            if eal.does_asset_exist(a+n): Y[k]=eal.load_asset(a+n)
    Y['MB_Cam']=eal.load_asset(G+'Materials/M_OC_Cam')
    R['dis']={k:v.get_name() if v else None for k,v in Y.items()};modeller(KO+'Modeller/','M_','',Y)
@adim('Gorev merkezi sesleri')
def _():
    S=P+'Kaynak_Varliklar/08_Ses/Operasyon/';R['ses']=[]
    for f in sorted(os.listdir(S)):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=G+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(G+'Audio/'+f[:-4]);R['ses'].append([f,bool(x)])
        if x and 'Ugultu' in f: x.set_editor_property('looping',True);eal.save_loaded_asset(x)
R['bitti']=True;kaydet()
