# KENDİ KENDİNE UÇAN UÇAKLAR (Tools/a9_hv_ucak.py): doku, uzaklık pusu taşıyan gök malzemesi, modeller.  Rapor: Saved/A9_HV_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_HV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
UL=unreal.MaterialShadingModel.MSM_UNLIT
KD=P+'Kaynak_Varliklar/Paket/Hava/'
@adim('Ucak malzemeleri')
def _():
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    for f in sorted(os.listdir(KD)):
        if f[-4:]!='.png': continue
        n=f[:-4];t=iceri(KD+f,'Textures',n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=4096 if 'MkDm' in n else 2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_'+n[2:],'Materials',shading_model=UL,two_sided=True,**(dict(used_with_instanced_static_meshes=True) if 'MkDm' in n else {}));s=m.n('TextureSample',texture=t);nw=m.n('PixelNormalWS');vc=m.n('VertexColor');a={k:par(m,k,i,v) for i,(k,v) in enumerate((('Pus',0.),('PR',.50),('PG',.61),('PB',.74)))}
        m.cik(m.h('float3 S=normalize(SunDir.xyz);float3 n=normalize(nw);float nd=saturate(dot(n,S));float is_=vc.r*vc.r;float3 V=normalize(wp-cam);float3 R=reflect(V,n);float3 gk=lerp(lerp(float3(.20,.22,.20),float3(.72,.80,.92),smoothstep(-.15,.05,R.z)),float3(.16,.30,.62),pow(saturate(R.z),.6));gk=lerp(gk,float3(.03,.036,.07),Safak.x);float fz=pow(1.-saturate(dot(-V,n)),5.);float3 am=lerp('+('float3(.56,.62,.72)*(.70+.30*is_)*(.76+.24*n.z)+float3(.26,.24,.20)*saturate(.55-n.z)' if n[5:7]=='Mk' else 'float3(.34,.42,.55)*(.25+.75*is_)*(.62+.38*n.z)+float3(.20,.18,.14)*saturate(-n.z)')+',float3(.035,.045,.075),Safak.x);float3 e=s.rgb*(am+nd*float3(1.35,1.20,.98)*(1.-Safak.x))+gk*(.05+.8*fz)*lerp(1.2,.25,s.a)+pow(saturate(dot(R,S)),lerp(180.,24.,s.a))*lerp(1.6,.25,s.a)*(1.-Safak.x);e=lerp(e,float3(PR,PG,PB),Pus);'+('if(uv.x>.2247&&uv.x<.3808&&uv.y<.1293)e+=float3(7.4,8.,7.6)*saturate(Safak.x*1.6);' if n=='T_HV_MkDis' else '')+'return e*Nit.x;',uv=m.n('TextureCoordinate'),s=(s,'RGBA'),nw=nw,vc=vc,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak','SunDir'),**a),'MP_EMISSIVE_COLOR');m.bit()
# deniz: beş sinüs dalgası (128 m'de bir yinelenen kafes, A9ExpeditionRecovery.cpp SeaUp ile aynı toplam); 0 saat, 4-5 rotorun yeri (dünya, cm), 6 rotor rüzgârı 0-1, 7-8 kapsülün yeri
DALGA='struct W_{float4 f(float2 p,float t){float H=0.;float2 g=0.;const float3 w[5]={float3(3,1,.38),float3(4,-2,.26),float3(7,3,.14),float3(2,6,.12),float3(11,-5,.06)};for(int i=0;i<5;i++){float2 k=w[i].xy*6.2831853/12800.;float o=sqrt(981.*length(k));float a=dot(k,p)-o*t+i*1.7;H+=w[i].z*100.*sin(a);g+=k*w[i].z*100.*cos(a);}return float4(H,g,0.);}};W_ q;'
@adim('Deniz')
def _():
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    m=Mat('M_RC_Deniz','Materials',shading_model=UL,two_sided=True);uv=m.n('TextureCoordinate');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');a={k:par(m,k,i) for i,k in((0,'Saat'),(4,'RX'),(5,'RY'),(6,'Ruz'),(7,'KX'),(8,'KY'))}
    m.cik(m.h(DALGA+'return float3(0.,0.,q.f(wp.xy,Saat).x*saturate(1.-uv.x*16.));',wp=m.n('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),uv=uv,Saat=a['Saat']),'MP_WORLD_POSITION_OFFSET')
    G_='struct G_{float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y);}};G_ z;'
    m.cik(m.h(DALGA+G_+'float D=length(wp-cam);float4 d=q.f(wp.xy,Saat);float2 lp=frac(wp.xy/12800.)*128.;float ya=saturate(1.-D/90000.);float bn=z.n(wp.xy*.000071+Saat*.004)*.6+z.n(wp.xy*.00019-Saat*.006)*.4;float2 g=d.yz*pow(saturate(1.-D/120000.),1.6)*lerp(.55,1.25,bn);float2 u=lp*1.6;float2 e=0.;float am=.16;for(int i=0;i<4;i++){float2 s=u+Saat*float2(.55,.25)*(i+1)*.8;float h0=z.n(s);e+=float2(z.n(s+float2(.12,0.))-h0,z.n(s+float2(0.,.12))-h0)/.12*am;u=float2(u.y*1.73-u.x*.9,u.x*1.73+u.y*.9)+3.7;am*=.62;}g+=e*lerp(.35,1.,ya)*.55;'
     'float2 rr=wp.xy-float2(RX,RY);float rd=length(rr)/100.;float ru=Ruz*smoothstep(26.,9.,rd)*smoothstep(1.5,6.,rd);g+=normalize(rr+.01)*cos(rd*2.2-Saat*11.)*.45*ru;float3 n=normalize(float3(-g,1.));float3 V=normalize(wp-cam);float3 R=reflect(V,n);R.z=abs(R.z);float fz=.02+.98*pow(1.-saturate(dot(-V,n)),5.)*.86;float3 S=normalize(SunDir.xyz);float3 gk=lerp(float3(.66,.76,.88),float3(.17,.33,.66),pow(saturate(R.z),.55));'
     'float3 su=lerp(float3(.006,.050,.085),float3(.018,.130,.150),saturate(.35+d.x/110.*ya)*.8)*lerp(.72,1.22,bn);float3 c=su*(.55+.65*saturate(S.z))+gk*fz;float gl=pow(saturate(dot(R,S)),lerp(900.,90.,saturate(D/60000.)));c+=float3(1.3,1.2,1.)*gl*lerp(6.,1.1,saturate(D/60000.));float kp=z.n(lp*.9+Saat*.12)*.6+z.n(lp*3.1-Saat*.2)*.4;float kf=z.n(lp*7.3+Saat*.35)*.55+z.n(lp*17.-Saat*.5)*.45;float ko=smoothstep(1.00,1.34,d.x/84.+(kp-.5)*.9+(kf-.5)*.7)*ya*smoothstep(.34,.62,bn);float kd=length(wp.xy-float2(KX,KY))/100.;ko=max(ko,smoothstep(3.9,1.9,kd+(kp-.5)*2.4)*smoothstep(.30,.66,kf)*.8);ko=max(ko,.55*ru*smoothstep(.50,.86,kp*.45+kf*.55+.10*cos(rd*2.2-Saat*11.)));'
     'c=lerp(c,float3(.72,.77,.80),ko*.85);c=lerp(c,float3(.52,.63,.76),1.-exp(-max(D-20000.,0.)/900000.));return c*lerp(1.,.12,Safak.x)*Nit.x;',wp=wp,cam=cam,mp=('Nit','Safak','SunDir'),**a),'MP_EMISSIVE_COLOR');m.bit()
# kaynak alevi ve dikişi (A9ExpeditionWeld.cpp). Alev: 0 oksijen payı 0-1, 1 iç koni mi, 2 saat; U boyunca. Dikiş: 0 dolan pay 0-1, 1 sıcaklık (kK), 2 sıcak yerin payı
@adim('Kaynak malzemeleri')
def _():
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    SICAK='struct S_{float3 r(float T){float x=saturate((T-.75)/.95);return float3(pow(x,1.4)*3.2,pow(x,2.9)*2.1,pow(x,5.5)*1.3);}float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y);}};S_ z;'
    m=Mat('M_HV_Alev','Materials',shading_model=UL,two_sided=True,blend_mode=unreal.BlendMode.BLEND_ADDITIVE);a=dict(uv=m.n('TextureCoordinate'),nw=m.n('PixelNormalWS'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Oks=par(m,'Oks',0),Ic=par(m,'Ic',1),Saat=par(m,'Saat',2))
    m.cik(m.h(SICAK+'float3 V=normalize(cam-wp);float y=abs(dot(normalize(nw),V));float u=uv.x;float t=Saat;float f=z.n(float2(u*5.-t*lerp(5.,16.,Oks),uv.y*6.+t*.7));float g=z.n(float2(u*11.-t*lerp(9.,28.,Oks),uv.y*9.));'
     'float3 sari=lerp(float3(1.5,.86,.30),float3(1.1,.30,.05),smoothstep(.2,1.,u))*(.45+.9*f)*pow(y,1.1)*smoothstep(1.,.45,u+.35*g);sari=lerp(float3(.12,.22,.60)*pow(y,1.5),sari,smoothstep(.02,.16,u));'
     'float3 mavi=lerp(float3(.16,.30,.95),float3(.20,.16,.55),u)*(.34+.22*f)*pow(y,1.6)*smoothstep(1.,.2,u);float3 koni=float3(1.6,2.3,3.2)*pow(y,.8)*smoothstep(1.,.80,u);return (Ic>.5?koni*Oks:lerp(sari,mavi,smoothstep(.15,.75,Oks)))*Nit.x*1.1;',mp=('Nit',),**a),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_HV_Dikis','Materials',shading_model=UL,two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED);a=dict(uv=m.n('TextureCoordinate'),nw=m.n('PixelNormalWS'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Dol=par(m,'Dol',0),Isi=par(m,'Isi',1,.3),Yer=par(m,'Yer',2))
    m.cik(m.h(SICAK+'float u=uv.x,v=uv.y;float d=u<Dol?1.:0.;float r=frac(u*26.+.35*cos((v-.5)*3.14));float pul=.55+.45*r;float3 c=lerp(float3(.020,.018,.016),lerp(float3(.30,.27,.24),float3(.20,.15,.22),z.n(uv*float2(60.,7.)))*pul,d);float3 S=normalize(SunDir.xyz);float is_=.42+.58*saturate(dot(normalize(nw),S));float3 V=normalize(cam-wp);c*=is_*lerp(1.,.12,Safak.x);c+=d*pow(saturate(dot(normalize(nw),normalize(V+S))),40.)*.5*lerp(1.,.1,Safak.x);'
     'float yk=exp(-pow((u-Yer)*4.2,2.));float iz=exp(-max(Yer-u,0.)*2.2)*step(u,Yer);float T=.3+(Isi-.3)*max(yk,iz*.8);return (c+z.r(T)*(.85+.3*z.n(uv*90.)))*Nit.x;',mp=('Nit','Safak','SunDir'),**a),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float w=uv.x<Dol?1.:.16+.10*sin(uv.x*41.)+.07*sin(uv.x*97.);return w-abs(uv.y-.5)*2.;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,uv=a['uv'],Dol=a['Dol']),'MP_OPACITY_MASK');m.bit()
@adim('Ucak modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for f in sorted(os.listdir(KD)):
        if f[-4:]!='.fbx': continue
        n=f[:-4];x=iceri(KD+f,'Meshes',n)
        if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): R['mesh'].append([n,'ayni']);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/M_'+('HV_'+n[6:] if n[:10]=='SM_HV_MkDm' and os.path.exists(KD+'T_HV_'+n[6:]+'.png') else 'RC_Deniz' if n=='SM_HV_RcDeniz' else 'HV_RcGemi' if n=='SM_HV_RcGemi' else 'HV_Rc' if n[3:8]=='HV_Rc' else 'HV_MkDis' if n in('SM_HV_MkProjektor','SM_HV_MkPist') else 'HV_MkYer' if n in('SM_HV_MkCekici','SM_HV_MkAzot','SM_HV_MkMerdiven','SM_DV_Kabin7','SM_DV_Direksiyon7','SM_DV_Vites7') else 'HV_Alev' if n=='SM_HV_MkAlev' else 'HV_Dikis' if n=='SM_HV_MkDikis' else 'HV_MkKay' if n in('SM_HV_MkKaynak','SM_HV_MkKayTeker','SM_HV_MkVanaBas','SM_HV_MkKayIbre','SM_HV_MkSaloma') else 'HV_MkVin' if n in('SM_HV_MkVinc','SM_HV_MkZincir','SM_HV_MkElZincir','SM_HV_MkKanca','SM_HV_MkPortal') else 'HV_MkJen' if n in('SM_HV_MkJen','SM_HV_MkIbre','SM_HV_MkHortum','SM_HV_MkSalter') else 'HV_MkVar' if n in('SM_HV_MkVarilMavi','SM_HV_MkVarilYesil','SM_HV_MkVarilKirmizi','SM_HV_MkPompa','SM_HV_MkPompaKol') else 'HV_MkFork' if n in('SM_HV_MkFork','SM_HV_MkCatal','SM_DV_Kabin8','SM_DV_Direksiyon8','SM_DV_Vites8') else 'HV_MkSan' if n in('SM_HV_MkSandik','SM_HV_MkKapak','SM_HV_MkMandal','SM_HV_MkPalet') else 'HV_MkCev' if n in('SM_HV_MkSiren','SM_HV_MkDuba','SM_HV_MkBeton','SM_HV_MkBariyer') else n[3:]).replace('Takim','').replace('Rotor','').replace('Kuyruk',''));ma or R['hata'].append('malzeme yok '+n)
        for i in range(len(x.static_materials)): x.set_material(i,ma)
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
# daktilo (Tools/a9_te_daktilo.py): gövde ve tuşların ışığı pişmiş; basılan iki tuşu materyal indirir; kâğıtta mürekkep, oyunun çizdiği halka dokudan okunur
KT=P+'Kaynak_Varliklar/Paket/Daktilo/'
@adim('Daktilo')
def _():
    par=lambda m,ad,i,v=0.:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i)
    if not os.path.exists(KT+'T_TE_IsikG.png'): R['hata'].append('daktilo isigi yok');return
    TC=unreal.TextureCompressionSettings;D={}
    for n,c,sr in(('T_TE_Alb',TC.TC_BC7,True),('T_TE_IsikG',TC.TC_BC7,False),('T_TE_IsikT',TC.TC_BC7,False),('T_TE_Harf',TC.TC_GRAYSCALE,False),('T_TE_Zarf',TC.TC_BC7,True)):
        t=iceri(KT+n+'.png','Textures',n)
        for k,v in dict(srgb=sr,compression_settings=c,max_texture_size=4096 if n=='T_TE_Alb' else 2048,never_stream=n=='T_TE_Harf').items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[n]=t
    LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    for ad,isik in(('Govde','T_TE_IsikG'),('Tus','T_TE_IsikT'),('Kafa',None)):
        m=Mat('M_TE_'+ad,'Materials',shading_model=UL,two_sided=True);a=dict(s=(m.n('TextureSample',texture=D['T_TE_Alb']),'RGBA'),nw=m.n('PixelNormalWS'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Guc=par(m,'Guc',0,1.))
        if isik: a['l']=(m.n('TextureSample',texture=D[isik],coordinates=None) if 0 else m.n('TextureSample',texture=D[isik],sampler_type=LIN),'RGB');u1=m.n('TextureCoordinate',coordinate_index=1);unreal.MaterialEditingLibrary.connect_material_expressions(u1,'',a['l'][0],'UVs')
        m.cik(m.h(('float3 L=l*l*4.;' if isik else 'float3 L=.62;')+'float3 V=normalize(cam-wp),n=normalize(nw);if(dot(n,V)<0.)n=-n;float3 H=normalize(V+normalize(float3(.35,.25,.9)));float g=1.-s.a;float pr=pow(saturate(dot(n,H)),lerp(8.,160.,g*g));float fz=pow(1.-saturate(dot(n,V)),5.);float k=dot(L,.333);return (s.rgb*L+(pr*lerp(.02,.55,g*g)+fz*.22*g)*k*float3(1.,.95,.86))*Guc*Nit.x'+('*((int)floor(u.x*64.)==(int)round(Sec)?float3(2.1,1.9,1.45):1.)' if ad=='Tus' else '')+';',mp=('Nit',),**(a|(dict(u=m.n('TextureCoordinate',coordinate_index=2),Sec=par(m,'Sec',5,-1.)) if ad=='Tus' else {}))),'MP_EMISSIVE_COLOR')
        if ad=='Tus':
            o=m.h('int k=(int)floor(u.x*64.);float d=(k==(int)round(T1)?D1:0.)+(k==(int)round(T2)?D2:0.);return float3(0.,-.51898,-.85479)*d;',u=m.n('TextureCoordinate',coordinate_index=2),T1=par(m,'T1',1,-1.),D1=par(m,'D1',2),T2=par(m,'T2',3,-1.),D2=par(m,'D2',4))
            tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);unreal.MaterialEditingLibrary.connect_material_expressions(o,'',tr,'');m.cik(tr,'MP_WORLD_POSITION_OFFSET')
        m.bit()
    # kâğıt: 1 Kay = kâğıdın baskı satırının üstündeki boyu (m); mürekkep halkası 0,3175 m; delikler 12,7 mm'de bir
    m=Mat('M_TE_Kagit','Materials',shading_model=UL,two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED);uv=m.n('TextureCoordinate');K_=par(m,'Kay',1,.025);G_=par(m,'Guc',0,1.);ij=m.n('TextureObjectParameter',parameter_name='Murekkep',texture=D['T_TE_Harf'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    m.cik(m.h('struct Z_{float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y);}};Z_ z;float h=(1.-uv.y)*.254;float2 p=float2(uv.x*.254,Kay-h);float3 V=normalize(cam-wp);float3 n=normalize(nw);bool ark=dot(n,V)<0.;if(ark)n=-n;'
     'float m=0.;if(!ark&&h<.285&&h>-.028)m=Tex.SampleGrad(TexSampler,float2(uv.x,frac(p.y/.3175)),ddx(uv),ddy(uv)*.8).r;float lf=z.n(p*2600.)*.5+z.n(p*900.)*.5;float3 c=float3(.80,.735,.58)*(.955+.06*lf+.03*z.n(p*60.));float kn=min(uv.x,1.-uv.x)*.254;c*=1.-.10*smoothstep(.010,.0095,abs(kn-.0118)*20.);float ps=abs(frac(p.y/.2794+.5)-.5)*.2794;c*=1.-.16*step(ps,.00022)*step(.35,frac(p.x*420.));'
     'float mu=saturate(m*(.86+.22*z.n(p*4200.)+.10*(lf-.5)));c=lerp(c,float3(.030,.030,.040),mu*.94);float isi=.60+.34*saturate(dot(n,normalize(float3(.2,.1,1.)))*.5+.5)+.10*saturate(h*4.);isi*=lerp(.42,1.,smoothstep(.004,.040,h));if(ark)isi*=.72;return c*isi*Guc*Nit.x;',uv=uv,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),nw=m.n('PixelNormalWS'),Kay=K_,Guc=G_,Tex=ij,mp=('Nit',)),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float h=(1.-uv.y)*.254;float x=uv.x*.254;float y=Kay-h;float kn=min(x,.254-x);float2 d=float2(kn-.0062,(frac(y/.0127)-.5)*.0127);return step(h,Kay)*step(.0021,length(d));',unreal.CustomMaterialOutputType.CMOT_FLOAT1,uv=uv,Kay=K_),'MP_OPACITY_MASK');m.bit()
    m=Mat('M_TE_Cam','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);uv=m.n('TextureCoordinate');a=dict(uv=uv,nw=m.n('PixelNormalWS'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Guc=par(m,'Guc',0,1.))
    CK='float3 V=normalize(cam-wp),n=normalize(nw);if(dot(n,V)<0.)n=-n;float fz=pow(1.-saturate(dot(n,V)),4.);float e=min(min(uv.x,1.-uv.x)*3.,1.);float kr=smoothstep(.22,0.,e);float pr=pow(saturate(dot(n,normalize(V+normalize(float3(.3,.2,.9))))),90.);'
    m.cik(m.h(CK+'return (lerp(float3(.78,.74,.62),float3(.62,.48,.24),kr*.7)*.55+pr*.9)*Guc*Nit.x;',mp=('Nit',),**a),'MP_EMISSIVE_COLOR');m.cik(m.h(CK+'return saturate(.055+.30*fz+.34*kr+pr*.5);',unreal.CustomMaterialOutputType.CMOT_FLOAT1,**a),'MP_OPACITY');m.bit()
    m=Mat('M_TE_Zarf','Materials',shading_model=UL,two_sided=True);m.cik(m.h('float3 n=normalize(nw);return s.rgb*(.42+.34*saturate(n.z)+.10*saturate(n.x))*Guc*Nit.x;',s=(m.n('TextureSample',texture=D['T_TE_Zarf']),'RGB'),nw=m.n('PixelNormalWS'),Guc=par(m,'Guc',0,1.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for n,mm in(('SM_TE_Zarf','Zarf'),('SM_TE_Govde','Govde'),('SM_TE_Tus','Tus'),('SM_TE_Kafa','Kafa'),('SM_TE_Vurucu','Kafa'),('SM_TE_Kagit','Kagit'),('SM_TE_Cam','Cam')):
        x=iceri(KT+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/M_TE_'+mm)
        for i in range(len(x.static_materials)): x.set_material(i,ma)
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),x.get_num_uv_channels(0) if hasattr(x,'get_num_uv_channels') else sms.get_num_uv_channels(x,0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
