# Vizör tozu (sahibin dokusu). Rapor: Saved/A9_TOZ_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_TOZ_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Immersion/'
@adim('Vizor tozu')
def _():
    t=iceri(P+'Kaynak_Varliklar/Alet/Doku/T_TZ_Vizor.png','Textures','T_TZ_Vizor')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,never_stream=True).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);mk=iceri(P+'Kaynak_Varliklar/Paketler_2512/kokpit_eva/temiz/T_TZ_MikroCizik.png','Textures','T_TZ_MikroCizik')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_GRAYSCALE,max_texture_size=2048).items(): mk.set_editor_property(k,v)
    eal.save_loaded_asset(mk);F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4
    m=Mat('M_TZ_Vizor','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,two_sided=True,disable_depth_test=True)
    c=m.h('''float2 u=uv;float3 d=D.Sample(DSampler,u).rgb;float o=O.Sample(OSampler,u).r;
float tane=d.r,cz=d.g,bul=d.b;float k=saturate(o*1.15-.10*bul);
float toz=k*(.16+.84*bul)*.75+smoothstep(.95-o*.95,1.02-o*.62,tane)*saturate(o*3.);toz=saturate(toz);
float ciz=saturate(cz*(.10+1.1*Cizik));
float3 c=float3(.58,.565,.54)*toz*Isik*.34+float3(.9,.92,.95)*ciz*Isik*.45;float a=saturate(toz*.50);
// eldiven: gözün 11 cm önünde, odak dışı ve büyük; avuç, dört parmak, başparmak, aşağıdan çapraz gelen kol
float el=0.;float3 ec=0.;
[branch]if(Eldiven.z>.001){float2 g=(u-Eldiven.xy)*float2(16./9.,1.);g.x*=Yon;g/=1.75;g.x+=max(g.y-.05,0.)*.62;float ka=length(g/float2(.135,.17));el=1.-smoothstep(.62,1.20,ka);float ucu=0.;
for(int i=0;i<4;i++){float2 f=g-float2(-.078+.052*i+.010*(i-1.5)*(-g.y*4.),-.185+.020*abs(i-1.5));float q=1.-smoothstep(.45,1.30,length(f/float2(.036,.120)));el=max(el,q);ucu=max(ucu,q*smoothstep(-.16,-.27,g.y));}
float2 b=g-float2(-.150,.030);b=float2(b.x*.77-b.y*.64,b.x*.64+b.y*.77);el=max(el,1.-smoothstep(.45,1.25,length(b/float2(.095,.042))));
el=max(el,(1.-smoothstep(.085,.150,abs(g.x)))*smoothstep(.08,.18,g.y));el*=Eldiven.z;
float yan=saturate(.62-g.y*.9+g.x*2.2);float kat=.88+.12*sin(g.y*62.+sin(g.x*21.)*1.4);
ec=lerp(float3(.60,.585,.555)*kat,float3(.20,.21,.22),ucu)*(.22+.78*yan)*(min(Isik,1.6)*.42+.012);ec=lerp(ec,ec*.55,smoothstep(.10,.16,g.y)*(1.-smoothstep(.16,.20,g.y)));}
// çatlak: ışınsal kollar ve yarım halkalar; ışığa göre parlar. Orta görüş açık kalır, yama bir şerittir.
[branch]if(Catlak.z>.001){float2 q=(uv-Catlak.xy)*float2(16./9.,1.);float r=length(q),an=atan2(q.y,q.x);float cr=0.;
for(int i=0;i<9;i++){float s=frac(sin(i*12.9898+4.1)*43758.5);float s2=frac(sin(i*78.233+1.7)*24634.6);float a0=(i+.75*s)*.698;float L=Catlak.z*(.10+.42*s2);float w=.030*sin(r*(13.+11.*s)+s*20.)+.007*sin(r*83.+s2*9.);float d=abs(sin(clamp(an-a0-w,-1.57,1.57)*1.))*r;float da=cos(an-a0-w);cr=max(cr,(da>0.?1.:0.)*(1.-smoothstep(.0006,.0026*(1.-r/max(L,.001))+.0008,d))*(1.-smoothstep(L*.75,L,r)));}
for(int j=1;j<4;j++){float R=Catlak.z*(.035+.055*j)*(1.+.10*sin(an*5.+j*2.)+.05*sin(an*11.+j));float g0=step(.15,sin(an*2.+j*1.9)+.3*sin(an*5.));cr=max(cr,g0*(1.-smoothstep(.0005,.0018,abs(r-R)))*.8);}
float hale=exp(-r*r*900.)*Catlak.z;float ya=0.;if(Yama>0.){float2 b2=float2(q.x*.94+q.y*.34,q.y*.94-q.x*.34);ya=(1.-smoothstep(.115,.122,abs(b2.x)))*(1.-smoothstep(.034,.038,abs(b2.y)))*Yama;}
float ck=saturate(cr+hale*.35);c=c*(1.-ck*.3)+float3(.92,.96,1.)*ck*(.05+Isik*.30);a=saturate(a+ck*.34);
float3 yc=float3(.70,.69,.65)*(.05+Isik*.34)*(.93+.07*sin(uv.x*900.));c=lerp(c,yc,ya);a=lerp(a,1.,ya*.97);}
// sahibin vizör paketi: doğuştan ince çizik ve toz, yalnız güneşe bakınca parlar; çerçevede keskin güneş; kenardan yürüyen nefes buğusu
float kn=smoothstep(.28,.72,length(uv-.5));float mk=MK.Sample(MKSampler,uv*float2(1.,.5625)+.11).r;float pr=pow(saturate(Parla),6.);
c+=float3(.92,.95,1.)*mk*(.003+1.5*pr)*(.45+.9*kn)*min(Isik,2.2)*.30;
float bg=saturate(Bugu*1.25-(1.-kn)*.9);bg*=.80+.20*d.b;c=lerp(c,float3(.75,.80,.85)*(.035+.26*min(Isik,2.)),bg*.62);a=saturate(a+(1.-a)*bg*.55);
c=lerp(c,ec,el);a=lerp(a,1.,el);return float4(c*ResolvedView.OneOverPreExposure,a);''',F4,uv=m.n('TextureCoordinate'),D=m.n('TextureObjectParameter',parameter_name='Doku',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),O=m.n('TextureObjectParameter',parameter_name='Orten',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),Isik=m.sp('Isik',0),Cizik=m.sp('Cizik',0),Eldiven=m.vp('Eldiven',(-1,.5,0)),Yon=m.sp('Yon',1),Catlak=m.vp('Catlak',(.6,.4,0)),Yama=m.sp('Yama',0),Parla=m.sp('Parla',0),Bugu=m.sp('Bugu',0),MK=m.n('TextureObjectParameter',parameter_name='Mikro',texture=mk,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR')
    a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
@adim('Zikzak teker izi')
def _():
    t=iceri(P+'Kaynak_Varliklar/Paketler_2512/kokpit_eva/temiz/T_EX_TekeriziZ.png','Textures','T_EX_TekeriziZ')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_MASKS,max_texture_size=1024).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_EX_TekeriziZ','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_MODULATE,used_with_instanced_static_meshes=True)
    m.cik(m.h('float2 e=float2(1./512.,1./1024.)*2.;float h0=T.Sample(TSampler,uv).r;float hx=T.Sample(TSampler,uv+float2(e.x,0)).r-T.Sample(TSampler,uv-float2(e.x,0)).r;float hy=T.Sample(TSampler,uv+float2(0,e.y)).r-T.Sample(TSampler,uv-float2(0,e.y)).r;float a=T.Sample(TSampler,uv).g;float3 L=normalize(Gunes.xyz);float3 N=normalize(tx*(-hx*3.4)+ty*(-hy*3.4)+tz);float s=saturate(dot(N,L))/max(dot(tz,L),.06);s=lerp(s,.35,saturate((.5-h0)*1.6));return lerp(1.,clamp(s,.20,1.7),a*(1.-saturate(So))).xxx;',So=m.n('PerInstanceCustomData',data_index=0),uv=m.n('TextureCoordinate'),T=m.n('TextureObjectParameter',parameter_name='T',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),Gunes=m.vp('Gunes',(.5,.5,.4)),tx=m.n('VertexTangentWS'),ty=m.h('return normalize(cross(n,t));',n=m.n('VertexNormalWS'),t=m.n('VertexTangentWS')),tz=m.n('VertexNormalWS')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Buz taneleri')
def _():
    t=iceri(P+'Kaynak_Varliklar/Alet/Doku/T_TZ_Buz.png','Textures','T_TZ_Buz')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_TZ_Buz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    c=m.h('''float x=uv.x;float y=(uv.y-.5)/(.015+.46*x);if(abs(y)>1.)return 0.;float a=0.;
for(int i=0;i<3;i++){float v=.55+.35*i;a+=T0.Sample(T0Sampler,float2(x*.42-T*v,y*.22*(1.-.2*i)+.31*i)).r*(.5+.2*i);}
float f=(1.-smoothstep(.55,1.,abs(y)))*pow(1.-x,1.4)*smoothstep(0.,.03,x)*(.75+.25*sin(T*31.)*sin(T*7.3));
return (float3(.86,.93,1.)*a*1.6+.05*(1.-x)*(1.-x))*f*Guc*ResolvedView.OneOverPreExposure;''',uv=m.n('TextureCoordinate'),T=m.n('Time'),T0=m.n('TextureObjectParameter',parameter_name='Doku',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),Guc=m.sp('Guc',1));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
@adim('Elektrik arizasi')
def _():
    AD=unreal.BlendMode.BLEND_ADDITIVE;UL=unreal.MaterialShadingModel.MSM_UNLIT;LC=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;W=dict()
    for a in('Duman','Ark','Kivilcim'):
        t=W[a]=iceri(P+'Kaynak_Varliklar/Alet/Doku/T_TZ_%s.png'%a,'Textures','T_TZ_'+a)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t)
    GOZ='float2 h=float2(fmod(Goz+.01,2.)-.01,floor((Goz+.01)/2.));float s,c;sincos(Don,s,c);float2 q=uv-.5;q=float2(q.x*c-q.y*s,q.x*s+q.y*c);if(any(abs(q)>.492))return %s;float2 u=(q+.5+floor(h))*.5;'
    # yerçekimsiz duman: yuvarlak bulut; kare kenarı görünmez
    m=Mat('M_TZ_Duman','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,two_sided=True)
    c=m.h(GOZ%'0.'+'''float2 u2=clamp(u,floor(h)*.5+.03,floor(h)*.5+.47);float t=.72*D.SampleLevel(DSampler,u2,4.6).r+.28*D.SampleLevel(DSampler,u2,2.2).r;float r=length(q)*2.;float y=1.-smoothstep(.12,1.,r);float g=saturate(t*1.5*y+.42*y*y);return float4(float3(.40,.385,.37)*g*Isik*Guc*ResolvedView.OneOverPreExposure,g*Guc*.80);''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,uv=m.n('TextureCoordinate'),D=m.n('TextureObjectParameter',parameter_name='Doku',texture=W['Duman'],sampler_type=LC),Goz=m.sp('Goz',0),Don=m.sp('Don',0),Guc=m.sp('Guc',0),Isik=m.sp('Isik',.26))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR');a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
    for ad in('Ark','Kivilcim'):
        m=Mat('M_TZ_'+ad,'Materials',shading_model=UL,blend_mode=AD,two_sided=True)
        c=m.h(GOZ%'0.'+'float3 t=D.SampleGrad(DSampler,u,ddx(uv)*.5,ddy(uv)*.5).rgb;t=t*t*(1.-smoothstep(.86,1.,length(q)*2.));return t*Guc*ResolvedView.OneOverPreExposure;',uv=m.n('TextureCoordinate'),D=m.n('TextureObjectParameter',parameter_name='Doku',texture=W[ad],sampler_type=LC),Goz=m.sp('Goz',0),Don=m.sp('Don',0),Guc=m.sp('Guc',0));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
    # yerçekimsiz alev: yuvarlak, soluk mavi kabuk, içi az sarı
    m=Mat('M_TZ_Alev','Materials',shading_model=UL,blend_mode=AD,two_sided=True)
    c=m.h('float r=length(uv-.5)*2.;float d=r+.05*sin(atan2(uv.y-.5,uv.x-.5)*3.+T*2.1)+.03*sin(T*7.);float k=exp(-pow((d-.62)/.13,2.));float i=1.-smoothstep(.0,.62,d);return (float3(.16,.38,1.)*k+float3(1.,.62,.20)*i*.55)*Guc*ResolvedView.OneOverPreExposure*(1.-smoothstep(.86,1.,r));',uv=m.n('TextureCoordinate'),T=m.n('Time'),Guc=m.sp('Guc',0));m.cik(c,'MP_EMISSIVE_COLOR');m.bit()
@adim('Teyp bantlari')
def _():
    D='/Game/Aether9/Itv/Audio'
    for i in(1,2,3,4,5,'Lokma'):
        f='SW_A9_TB_%s'%i;t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Teyp/'+f+'.wav',destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        if not eal.does_asset_exist(D+'/'+f): R['hata'].append(f)
@adim('Gok izleri')
def _():
    AD=dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    # Kuyruklu yıldız: baş (yeşilimsi beyaz), düz mavi gaz kuyruğu, kıvrık sarımsı toz kuyruğu. uv.x baştan uca.
    m=Mat('M_TZ_Kuyruklu','Materials',**AD)
    m.cik(m.h('''float x=uv.x-.08,y=(uv.y-.5)*.42;float r=length(float2(x,y));float3 c=float3(.80,1.,.92)*(exp(-r*r*52000.)*1.6+exp(-r*95.)*.55+exp(-r*26.)*.10);float t=saturate(x/.90);float on=smoothstep(-.012,.02,x);
float ig=.0035+.016*t;float lif=.75+.25*sin(y*900.+x*14.)*sin(y*410.-x*9.);c+=float3(.36,.58,1.)*exp(-y*y/(ig*ig))*pow(1.-t,1.5)*on*.26*lif;
float yc=.105*t*t;float dg=.007+.050*t;float d=(y-yc)/dg;c+=float3(1.,.86,.62)*exp(-d*d*(d<0.?2.2:.8))*pow(1.-t,1.15)*on*.34;
float k=saturate((1.-uv.x)*8.)*saturate(uv.x*30.)*saturate((.5-abs(uv.y-.5))*14.);return c*k*Guc*.62*ResolvedView.OneOverPreExposure;''',uv=m.n('TextureCoordinate'),Guc=m.sp('Guc',.5)),'MP_EMISSIVE_COLOR');m.bit()
    # Atmosferde yanan göktaşı: iğne ucu kadar baş, kıl gibi ince yeşil iz, kısa turuncu soğuma. Oran = boy / en; Cizgi=0 iken yuvarlak parlama (Ay).
    m=Mat('M_TZ_Goktasi','Materials',**AD)
    m.cik(m.h('''float2 c=(uv-.5)*2.;float r=length(c);float3 g=float3(1.,.90,.74)*(exp(-r*r*26.)*1.6+exp(-r*5.)*.35)*saturate((1.-r)*4.);
float t=saturate(uv.x/.90);float2 h=float2((uv.x-.90)*2.*Oran,c.y);float d=length(h);float3 b=float3(1.,1.,.95)*(exp(-d*d*420.)*2.2+exp(-d*d*60.)*.30+exp(-d*5.5)*.10);
float w=lerp(.012,.050,t*t);float on=smoothstep(.905,.885,uv.x);float ip=exp(-c.y*c.y/(w*w));float hl=exp(-abs(c.y)*9.);float kir=.82+.18*sin(uv.x*61.)*sin(uv.x*23.+1.);
float3 s=lerp(float3(.22,.85,.50),float3(.80,1.,.90),smoothstep(.62,1.,t))*(ip*1.1+hl*.045*t)*pow(t,2.1)*on*kir;s=lerp(s,s*float3(1.5,.75,.45),smoothstep(.45,.10,t)*.6);
s=lerp(s,dot(s,.4)*float3(1.,.97,.92),Beyaz);
return lerp(g,(s+b)*saturate((1.-abs(c.y))*5.)*saturate((1.-uv.x)*14.),Cizgi)*Guc*ResolvedView.OneOverPreExposure;''',uv=m.n('TextureCoordinate'),Guc=m.sp('Guc',1),Cizgi=m.sp('Cizgi',0),Oran=m.sp('Oran',8),Beyaz=m.sp('Beyaz',0)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_TZ_Yildiz','Materials',used_with_instanced_static_meshes=True,**AD)
    m.cik(m.h('float2 c=(uv-.5)*2.;float r2=dot(c,c);return float3(1.,.93,.80)*(exp(-r2*260.)*1.5+exp(-r2*22.)*.07)*ResolvedView.OneOverPreExposure;',uv=m.n('TextureCoordinate')),'MP_EMISSIVE_COLOR');m.bit()
    # Ay'da savrulan taze toprak: güneşte çevresinden açık, sıkı çekirdekli tane kümesi. Saydamlık = tane verisi.
    m=Mat('M_TZ_Tane','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True,used_with_instanced_static_meshes=True)
    m.cik(m.h('return float3(.80,.785,.75)*lerp(.55,1.,saturate(1.2-uv.y))*ResolvedView.OneOverPreExposure;',uv=m.n('TextureCoordinate')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float2 c=(uv-.5)*2.;float a=atan2(c.y,c.x);float r=length(c)*(1.+.22*sin(a*3.+al*9.)+.13*sin(a*7.+al*31.));return smoothstep(1.,.35,r)*saturate(al*.9);',uv=m.n('TextureCoordinate'),al=m.n('PerInstanceCustomData',data_index=0)),'MP_OPACITY');m.bit()
    # Taze küçük krater: koyu çukur, açık renkli halka ve ışınlar (uzay aşındırmasına uğramamış toprak daha parlaktır).
    m=Mat('M_TZ_TazeKrater','Materials',material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT);uv=m.n('TextureCoordinate')
    m.cik(m.h('float r=length((uv-.5)*2.);return lerp(float3(.07,.068,.064),float3(.46,.45,.43),smoothstep(.07,.13,r));',uv=uv),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.96),'MP_ROUGHNESS')
    m.cik(m.h('float2 c=(uv-.5)*2.;float r=length(c),a=atan2(c.y,c.x);float ray=.5+.28*sin(a*9.+1.7*sin(a*2.))+.22*sin(a*17.+2.3*sin(a*3.));float u=.42+.55*ray;return saturate(smoothstep(u,.10,r)*(.45+.55*ray)+smoothstep(.13,.07,r))*.9;',uv=uv),'MP_OPACITY');m.bit()
R['bitti']=True;kaydet()
