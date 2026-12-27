# EVE GİDEN YOL VE EV (Tools/a9_ev_tarla.py, a9_ev_ev.py): dokular, malzemeler, modeller.  Rapor: Saved/A9_EV_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_EV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
KV=P+'Kaynak_Varliklar/Paket/Ev/'
@adim('Ev malzemeleri')
def _():
    D={}
    for ad,b,al,wr in(('Yol',1024,True,True),('Cim',1024,True,True),('Saman',1024,True,True),('Cakil',1024,True,True),('Tarla',1024,True,True),('Esya',1024,False,False),('Bitki',2048,False,False),('Ev',2048,False,False)):
        if not os.path.exists(KV+'T_EV_%s.png'%ad): R['hata'].append('doku yok '+ad);continue
        t=iceri(KV+'T_EV_%s.png'%ad,'Textures','T_EV_'+ad);kn=unreal.TextureAddress.TA_WRAP if wr else unreal.TextureAddress.TA_CLAMP
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=al,max_texture_size=b,address_x=kn,address_y=kn).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad]=t
    KK=P+'Kaynak_Varliklar/Paket/Kasaba/';KBN=('Motel','Lokanta','Tamir','Benzin','Bakkal','DukA','DukB','Kafe','Tugla','Sinema','Park','ParkCim','EvA','EvB','EvC','EvD','Kilise','Okul','Klinik','Itfaiye','CarsiA','CarsiB','CarsiC','Havuz','MotelTabela','SiloKapi','FcEv','FcYol','FcLevha','FcKapi');KBD={'FcCim':'Cim','KB_FcEv':'KB_FcEv','KB_FcLevha':'KB_FcEv','KB_FcKapi':'KB_FcEv','KB_FcYol':'KB_FcEv','KB_SiloKapi':'KB_SiloKapi','KB_Motel':'KB_Motel','KB_Havuz':'KB_Motel','KB_MotelTabela':'KB_Motel','KB_CarsiA':'KB_Carsi','KB_CarsiB':'KB_Carsi','KB_CarsiC':'KB_Carsi','KB_Kilise':'KB_Kamu','KB_Okul':'KB_Kamu','KB_Klinik':'KB_Kamu','KB_Itfaiye':'KB_Kamu','KB_EvA':'KB_Evler','KB_EvB':'KB_Evler','KB_EvC':'KB_Evler','KB_EvD':'KB_Evler','KB_Kafe':'KB_Kose','KB_Tugla':'KB_Kose','KB_Sinema':'KB_Kose','KB_Park':'KB_Park','KB_ParkCim':'Cim'}      # Port Halcyon (Tools/a9_kb_bina.py, a9_kb_sokak.py)
    for ad,b in(('Bina',2048),('Sokak',1024),('Park',2048),('Bitki',2048),('Kose',4096),('Evler',4096),('Kamu',4096),('Carsi',4096),('Motel',2048),('SiloKapi',2048),('FcEv',4096)):
        t=iceri(KK+'T_KB_%s.png'%ad,'Textures','T_KB_'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D['KB_'+ad]=t
    for ad in KBN:
        t=iceri(KK+'T_KB_%s_Isik.png'%ad,'Textures','T_KB_%s_Isik'%ad)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=True,max_texture_size=2048 if ad in('Park','FcEv') else 1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D['KB_'+ad+'_Isik']=t
    for ad in('Ev','Ahir'):      # dış ışığın önceden hesaplanan payı (Tools/a9_ev_isik.py): R gök, G yer; karekök saklanır
        t=iceri(KV+'T_EV_%s_Isik.png'%ad,'Textures','T_EV_%s_Isik'%ad)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=True,max_texture_size=2048 if ad=='Ev' else 1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad+'_Isik']=t
    BU='float3 bp=float3(wp.xy+tt*float2(310.,140.),0.);float bk=smoothstep(.36,.56,q.b(bp*.000085)*.7+q.b(bp*.00031)*.3);'      # tarlanın üstünden geçen bulut gölgeleri
    # evin yüzü: tahtada akan kir, dökülen boya, ayak ucunda çamur sıçraması; sacda geniş pas (yalnız ilgili doku karesinde)
    ESKI='if(uv.y<.44){float ak=q.b(float3(wp.xy*.021,wp.z*.0022)),ge=q.b(wp*.0052),in_=q.n(wp*.035);if(uv.x<.44){float kir=smoothstep(.40,.72,ak*.6+ge*.45);c0*=lerp(float3(.97,.95,.90),float3(.70,.66,.56),kir*.75);float dok=smoothstep(.60,.70,ge*.6+in_*.42);c0=lerp(c0,float3(.36,.32,.27)*(.75+.5*in_),dok*.72);}else if(uv.x<.885){float pa=smoothstep(.40,.66,ge*.62+ak*.42);c0=lerp(c0,dot(c0,.3333)*float3(2.10,1.02,.56),pa*.88)*(1.-.18*pa);}}'
    BEN='float2 sl=float2(sin(tt*.55+wp.y*.0011),cos(tt*.43+wp.x*.0013))*14.;float3 bp=float3(wp.xy+sl,0.);float bk=smoothstep(.30,.45,q.b(bp*.0024)*.62+q.b(bp*.0098)*.38);'
    KIR='float g1=q.b(wp*.012),g2=q.n(wp*.05);if(s.a>.24){c0*=lerp(float3(.58,.52,.43),float3(1.,1.,1.),smoothstep(-10.,75.,lp.z+(g1-.5)*70.+(g2-.5)*20.));c0*=.86+.24*g1;}'      # duvar dibine sıçrayan çamur
    YAN='float ca_=1.-smoothstep(.18,.26,s.a);yan_=c*float3(3.6,2.15,.92)*ca_*smoothstep(.20,.62,Safak.x);'      # cam (alfa 44) ve ampul (30) akşam içeriden yanar
    for ad,kat in(('Yol',1.),('Cim',1.),('FcCim',1.),('Saman',1.),('Cakil',1.),('Tarla',1.),('Esya',1.),('Ev',1.),('Ahir',1.),('Kule',1.),('KB_Bina',1.),('KB_Sokak',1.),('KB_Kose',1.),('KB_Evler',1.),('KB_Kamu',1.))+tuple(('KB_'+k,1.) for k in KBN):
        kb=ad[:3]=='KB_';T_=D[KBD[ad] if ad in KBD else 'Ev' if ad in('Ahir','Kule') else 'KB_Bina' if kb and ad not in('KB_Sokak','KB_Park','KB_Kose','KB_Evler','KB_Kamu') else ad];pis=ad in('Ev','Ahir') or ad[3:] in KBN;es=kb or ad in('Esya','Ev','Ahir','Kule');m=Mat(('M_' if kb else 'M_EV_')+ad,'Materials',used_with_instanced_static_meshes=True,two_sided=es);s=m.n('TextureSample',texture=T_);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time');nw=m.n('PixelNormalWS')
        c=m.h(GUR+'float yk=q.b(wp*.00031);float3 c0=s.rgb*%s*(.86+.28*yk);'%kat+(ESKI if ad in('Ev','Ahir','Kule') else 'c0*=float3(.98,1.34,.70)*(.66+.62*q.b(wp*.0040));float kr=smoothstep(.56,.80,q.b(wp*.0015+9.)*.7+q.b(wp*.011)*.3);c0=lerp(c0,dot(c0,float3(.4,.4,.4))*float3(1.35,1.10,.55),kr*.55);' if ad=='FcCim' else 'c0*=float3(2.1,1.95,1.25)*(.72+.52*q.b(wp*.0040));float kr=smoothstep(.50,.72,q.b(wp*.0015+9.));c0=lerp(c0,dot(c0,float3(.4,.4,.4))*float3(1.30,1.12,.62),kr*.5);' if ad in('KB_ParkCim','Cim') else 'float ye=smoothstep(.40,.62,(min(s.r,s.g)-s.b)/max(s.g,.01))*smoothstep(1.16,1.06,s.r/max(s.g,.001));float3 cy=c0*float3(1.75,1.72,.92)*(.72+.52*q.b(wp*.0040));float kr=smoothstep(.50,.72,q.b(wp*.0015+9.));cy=lerp(cy,dot(cy,float3(.4,.4,.4))*float3(1.30,1.12,.62),kr*.5);c0=lerp(c0,cy,ye);' if ad=='Yol' else KIR if kb and ad not in KBD and ad not in('KB_Kose','KB_Evler','KB_Kamu') else '')+'return c0;',s=(s,'RGBA'),wp=wp,**(dict(uv=m.n('TextureCoordinate')) if ad in('Ev','Ahir','Kule') else dict(lp=m.n('LocalPosition')) if kb else {}));bk=m.h(GUR+BU+'return bk;',M1,wp=wp,tt=tm)
        if ad in('KB_FcEv','KB_FcYol','KB_FcLevha','KB_FcKapi'):      # FUTURE CITY: pişmiş eskitme (mavi kanal) ve evden eve değişen boya (özel veri 0-2, yalnız sıva karesi)
            l3=m.n('TextureSample',texture=D[ad+'_Isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);mel.connect_material_expressions(m.n('TextureCoordinate',coordinate_index=1),'',l3,'UVs')
            bo=[m.n('ScalarParameter',parameter_name='Boya%d'%i,default_value=1.,use_custom_primitive_data=True,primitive_data_index=i) for i in range(3)]
            c=m.h('float sv=step(uv.x,1000./4096.)*step(uv.y,1000./4096.);float3 r=c*lerp(float3(1.,1.,1.),float3(b0,b1,b2),sv);return r*lerp(float3(1.,1.,1.),%s,l3.b);'%('float3(.50,.42,.31)' if ad!='KB_FcYol' else 'float3(.42,.44,.30)'),c=c,l3=(l3,'RGB'),uv=m.n('TextureCoordinate'),b0=bo[0],b1=bo[1],b2=bo[2])
        m.cik(m.h('return c*lerp(float3(.62,.66,.70),float3(1.10,1.06,.96),bk);',c=c,bk=bk),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.88),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR')
        if pis:
            l2=m.n('TextureSample',texture=D[ad+'_Isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);mel.connect_material_expressions(m.n('TextureCoordinate',coordinate_index=1),'',l2,'UVs')
            m.cik(m.h(HAVA+'float2 pi=l2.rg*l2.rg;am=lerp(float3(.60,.67,.76),float3(.030,.040,.070),Safak.x)*pi.r+float3(.46,.37,.22)*pi.g*(1.-Safak.x);float3 yan_=0.;'+YAN+'return (c*am*T+yan_*T+pus*(1.-T)*.92)*Nit.x;',c=c,wp=wp,cam=cam,nw=nw,l2=(l2,'RGB'),s=(s,'RGBA'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit();continue
        m.cik(m.h(HAVA+'am=lerp(float3(.44,.46,.45)*%s,float3(.030,.040,.070),Safak.x);float3 yan_=0.;%sreturn (c*(am+float3(.15,.14,.06)*(1.-Safak.x))*T+yan_*T+pus*(1.-T)*.92)*Nit.x;'%('(.55+.45*nw.z)' if es else '.86',YAN if ad=='Ev' or kb else ''),c=c,wp=wp,cam=cam,nw=nw,mp=('Nit','Safak'),**(dict(s=(s,'RGBA')) if ad in('Ev','Ahir','Kule') or kb else {})),'MP_EMISSIVE_COLOR');m.bit()
    # avlu: çim ile çakıl tek yüzeyde; halka ve ahıra giden iz metre olarak UV'den bulunur, kenarı gürültüyle kırılır, üstünde tekerlek izi ve ezik ot
    AV="""float2 m=uv*3.;float2 e=(m-float2(-24.,0.))/float2(15.5,13.);float d=(length(e)-1.)*13.;float2 P[4]={float2(-24.,-9.),float2(-10.,-15.),float2(4.,-21.),float2(17.,-27.)};float dy=99.;for(int i=0;i<3;i++){float2 a=P[i],b=P[i+1];float t=saturate(dot(m-a,b-a)/dot(b-a,b-a));dy=min(dy,length(m-a-(b-a)*t));}
float n1=q.b(float3(m*.42,1.)),n2=q.n(float3(m*2.3,2.)),n3=q.b(float3(m*.09,3.));float g=max(-d,1.75-dy)+(n1-.5)*3.2+(n2-.5)*.9;float ck=smoothstep(-.25,.55,g+(dot(t2.rgb,.333)-.4)*1.6);float iz=smoothstep(.42,.12,abs(dy-.85))*step(m.x,18.);"""
    m=Mat('M_EV_Avlu','Materials');uv=m.n('TextureCoordinate');s=m.n('TextureSample',texture=D['Cim']);s2=m.n('TextureSample',texture=D['Cakil']);s3=m.n('TextureSample',texture=D['Saman']);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time');nw=m.n('PixelNormalWS')
    c=m.h(GUR+AV+'float3 ci=s.rgb*float3(1.55,1.62,1.20)*(.74+.52*n1);ci=lerp(ci,t3.rgb*float3(.92,.86,.62),smoothstep(.50,.72,n3*.6+n2*.4)*.62);float3 to=t3.rgb*.72;ci=lerp(ci,to,saturate(smoothstep(-1.6,-.1,g)*.75));float3 ca=t2.rgb*(.74+.30*n1)*lerp(1.,.80,iz);ca=lerp(ca,s.rgb*1.2,smoothstep(.70,.80,n2*.5+n1*.5)*.6);return lerp(ci,ca,ck);',uv=uv,s=(s,'RGBA'),t2=(s2,'RGBA'),t3=(s3,'RGBA'));bk=m.h(GUR+BU+'return bk;',M1,wp=wp,tt=tm)
    m.cik(m.h('return c*lerp(float3(.62,.66,.70),float3(1.10,1.06,.96),bk);',c=c,bk=bk),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.92),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.08),'MP_SPECULAR')
    m.cik(m.h(HAVA+'am=lerp(float3(.50,.50,.45),float3(.030,.040,.070),Safak.x);return (c*(am+float3(.17,.14,.06)*(1.-Safak.x))*T+pus*(1.-T)*.92)*Nit.x;',c=c,wp=wp,cam=cam,nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    # bitki: kök sabit, tepe ve dallar rüzgârda; arkadan güneş vurunca yaprak ışığı geçirir
    for ad_,tx_ in(('M_EV_Bitki','Bitki'),('M_KB_Bitki','KB_Bitki')):      # ikincisi Halcyon Park'ın ağaçları (Tools/a9_pk_agac.py)
        m=Mat(ad_,'Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=D[tx_]);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
        m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.h('return s.rgb*0.;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.25*smoothstep(45.,95.,length(wp-cam));',M1,s=(s,'RGBA'),wp=wp,cam=cam),'MP_OPACITY_MASK')
        m.cik(m.h(GUR+'float3 nw=float3(0.,0.,1.);'+HAVA+'float l0=dot(s.rgb,float3(.3,.59,.11));float3 c=max(lerp(l0.xxx,s.rgb,1.22),0.);float ye=saturate((s.g-max(s.r*.94,s.b))*14.);c*=lerp(float3(1.12,1.12,1.10),float3(1.12,1.50,.86),ye);float ci=saturate((max(s.r,max(s.g,s.b))-.30)*4.)*(1.-ye);am=lerp(float3(.50,.56,.54),float3(.030,.040,.070),Safak.x);float kb=step(uv.x,-.5);float yk=lerp(saturate(uv.x*5./9.),1.,kb);float is_=lerp(.45,1.,yk);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.50+.80*pow(saturate(dot(V,S)*.5+.5),3.);float3 e=c*am*(.55+.45*yk)+c*float3(1.36,1.12,.66)*g*is_*(1.-Safak.x);e=lerp(e,c*(am*1.1+float3(1.9,1.7,1.3)*(1.-Safak.x)),saturate(max(ci*.75,kb)));return (e*T+pus*(1.-T)*.92)*Nit.x;',s=(s,'RGBA'),wp=wp,cam=cam,uv=u1,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
        m.cik(m.h('if(uv.x<-.5){float w=-uv.x-1.;float f=uv.y*6.28;float ac=sin(t*(19.+6.*uv.y)+f*9.)*saturate(.55+.9*sin(t*1.7+f));return float3(sin(t*.8+f)*90.+sin(t*2.1+f*3.)*26.,cos(t*.63+f*2.)*70.,sin(t*1.3+f*4.)*34.)+float3(0.,0.,ac*w*4.6);}float h=max(uv.x,0.);float e=.55+.45*sin(t*.23+p.x*.0004+p.y*.0003);float a=sin(t*.9+uv.y*6.28+p.x*.002)*.6+sin(t*2.3+uv.y*17.+p.y*.004)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.10;return float3(a+ti,a*.6-ti,-abs(a)*.08)*min(h*h*9.,h*16.)*e;',t=tm,p=wp,uv=u1),'MP_WORLD_POSITION_OFFSET');m.bit()
@adim('Akşam göğü')
def _():
    # sahibin dört göğü çepeçevre (Tools/a9_ev_gok.py); yalnız kasaba ve evde yüklenir
    G_=[]
    for ad in('GokAltin','GokFirtina','GokAlaca','GokGece','Simsek','GokOgle','GokMavi','GokYildiz'):
        t=iceri(P+'Kaynak_Varliklar/Paket/Gok/T_EV_%s.png'%ad,'Textures','T_EV_'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=True,max_texture_size=4096 if ad!='Simsek' else 1024,address_x=unreal.TextureAddress.TA_WRAP if ad!='Simsek' else unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);G_.append(t)
    m=Mat('M_EV_Gok','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    par=lambda ad,i:m.n('ScalarParameter',parameter_name=ad,default_value=1. if i==0 else 0.,use_custom_primitive_data=True,primitive_data_index=i)
    w=[par('A%d'%i,i) for i in range(4)];gy=par('Gunes',4);fl=par('Cak',5);sa=par('SimYon',6);yk=par('SimYakin',7);w5=par('Ogle',8);w6=par('Mavi',9);wd=par('Derin',10);ag=par('AyIsi',11);ay_=par('AyYon',12);al_=par('AyYuk',13)      # Derin: gerçek yıldızlı gece (Tools/a9_ev_yildiz.py), Ay doğdukça çevresi aydınlanır
    KU='float3 d=normalize(wp-cam);float az=atan2(d.y,d.x);float el=asin(clamp(d.z,-1.,1.));'
    O_=[m.n('TextureObject',texture=t) for t in G_]
    m.cik(m.h(KU+'''SamplerState B=View.MaterialTextureBilinearWrapedSampler;float2 u=float2((az-gy)/6.2831853,1.-saturate(el/1.0471976)*.998-.001);
float3 s=0.;[branch]if(w0>.001)s+=t0.SampleLevel(B,u,0.).rgb*w0;[branch]if(w1>.001)s+=t1.SampleLevel(B,u,0.).rgb*w1;[branch]if(w2>.001)s+=t2.SampleLevel(B,u,0.).rgb*w2*.62;[branch]if(w3>.001)s+=t3.SampleLevel(B,u,0.).rgb*w3*.55;[branch]if(w5>.001)s+=t5.SampleLevel(B,u,0.).rgb*float3(.83,.90,.99)*w5;[branch]if(w6>.001){float3 mv=t6.SampleLevel(B,u,0.).rgb;s+=mv*lerp(float3(.52,.62,.78),1.,smoothstep(.35,.85,mv.r))*w6*.78;}s/=max(w0+w1+w2+w3+w5+w6,.001);
float l=max(s.r,max(s.g,s.b));s*=1.+3.5*pow(saturate(l),9.);
[branch]if(wd>.001){float e1=saturate(el/1.35);float3 g=lerp(float3(.0105,.0145,.0235),float3(.0024,.0040,.0100),pow(e1,.55));float2 yu=float2(frac((az-2.9670597)/6.2831853),1.-saturate(el/1.0471976)*.998-.001);float ti=.80+.20*sin(View.GameTime*(5.+3.*frac(yu.x*917.))+yu.x*4000.+yu.y*2300.);g+=t7.SampleLevel(B,yu,0.).rgb*lerp(1.,ti,exp(-max(el,0.)*2.2))*(1.-.35*ag);float3 md=float3(cos(al_)*cos(ay_),cos(al_)*sin(ay_),sin(al_));float ma=acos(clamp(dot(d,md),-1.,1.));g+=ag*(float3(.060,.048,.034)*exp(-ma*9.)+float3(.0075,.0085,.0110)*exp(-ma*1.6));s=lerp(s,g,wd);}
[branch]if(fl>.002){float a=az-sa;a-=6.2831853*floor(a/6.2831853+.5);s+=s*float3(3.2,3.5,4.6)*fl*exp(-a*a*1.6)*exp(-max(el,0.)*1.4);float k=max(yk,.25);float2 su=float2(.5+a/(.62*k),1.-el/(.70*k));if(all(su>0.)&&all(su<1.)){float3 b=t4.SampleLevel(B,su,0.).rgb;s+=b*b*float3(7.,7.4,9.5)*saturate(fl*1.6);}}
return s*1.12*Nit.x;''',t0=O_[0],t1=O_[1],t2=O_[2],t3=O_[3],t4=O_[4],t5=O_[5],t6=O_[6],t7=O_[7],wd=wd,ag=ag,ay_=ay_,al_=al_,w5=w5,w6=w6,w0=w[0],w1=w[1],w2=w[2],w3=w[3],gy=gy,fl=fl,sa=sa,yk=yk,wp=wp,cam=cam,mp=('Nit',)),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float el=normalize(wp-cam).z;return saturate(w0+w1+w2+w3+w5+w6+wd)*smoothstep(-.03,-.005,el);',M1,wd=wd,w5=w5,w6=w6,w0=w[0],w1=w[1],w2=w[2],w3=w[3],wp=wp,cam=cam),'MP_OPACITY');m.bit()
    for i in range(3):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/SW_EV_Gok%d.wav'%i,destination_path=EX+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);eal.does_asset_exist(EX+'Audio/SW_EV_Gok%d'%i) or R['hata'].append('ses SW_EV_Gok%d'%i)
@adim('Can sesi')
def _():      # Tools/a9_kb_can.py
    t=unreal.AssetImportTask()
    for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/SW_KB_Can.wav',destination_path=EX+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);eal.does_asset_exist(EX+'Audio/SW_KB_Can') or R['hata'].append('ses SW_KB_Can')
@adim('Kir ve izler')
def _():
    # yağ, lastik, pas: çarpan malzeme, gölgede de doğru durur; yaprak: kesmeli, ışık alır (Tools/a9_dv_kir.py)
    t=iceri(P+'Kaynak_Varliklar/Paket/Kir/T_DV_Kir.png','Textures','T_DV_Kir')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_DV_Iz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_MODULATE,two_sided=True);s=m.n('TextureSample',texture=t);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    m.cik(m.h('float T=exp(-length(wp-cam)/9.e4);float3 k=clamp(s.rgb/.27,.05,1.15);return lerp(float3(1.,1.,1.),k,s.a*T);',s=(s,'RGBA'),wp=wp,cam=cam),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_DV_Yaprak','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED,two_sided=True);s=m.n('TextureSample',texture=t);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
    m.cik(m.h('return s.rgb*.82;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.92),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.08),'MP_SPECULAR');m.cik(m.h('return s.a*1.2;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h(HAVA+'am=lerp(float3(.46,.47,.45),float3(.030,.040,.070),Safak.x);float3 c=s.rgb*.82;return (c*(am+float3(.15,.13,.06)*(1.-Safak.x))*T+pus*(1.-T)*.92)*Nit.x;',s=(s,'RGBA'),wp=wp,cam=cam,nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Ev modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    KK=P+'Kaynak_Varliklar/Paket/Kasaba/'
    for KD_,f in [(KV,f) for f in sorted(os.listdir(KV))]+[(KK,f) for f in sorted(os.listdir(KK))]+[(P+'Kaynak_Varliklar/Paket/Kir/',f) for f in('SM_KB_Kir.fbx','SM_DV_Kir.fbx')]:
        if f[:6] not in('SM_EV_','SM_KB_','SM_DV_') or f[-4:]!='.fbx': continue
        n=f[:-4];x=iceri(KD_+f,'Meshes',n)
        if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)]);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,q in enumerate(x.static_materials):
            k=__import__('re').sub(r'_\d{3}$','',str(q.material_slot_name).split('.')[0]);k=k[2:] if k[:2]=='M_' else k;k='EV_Kule' if n=='SM_EV_Kule' and k=='EV_Ev' else k;m=eal.load_asset(G+'Materials/M_'+k)
            if m: x.set_material(i,m)
            else: R['hata'].append('malzeme yok %s / %s'%(n,k))
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
