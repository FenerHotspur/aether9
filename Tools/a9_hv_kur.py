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
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_'+n[2:],'Materials',shading_model=UL,two_sided=True);s=m.n('TextureSample',texture=t);nw=m.n('PixelNormalWS');vc=m.n('VertexColor');a={k:par(m,k,i,v) for i,(k,v) in enumerate((('Pus',0.),('PR',.50),('PG',.61),('PB',.74)))}
        m.cik(m.h('float3 S=normalize(SunDir.xyz);float3 n=normalize(nw);float nd=saturate(dot(n,S));float is_=vc.r*vc.r;float3 V=normalize(wp-cam);float3 R=reflect(V,n);float3 gk=lerp(lerp(float3(.20,.22,.20),float3(.72,.80,.92),smoothstep(-.15,.05,R.z)),float3(.16,.30,.62),pow(saturate(R.z),.6));gk=lerp(gk,float3(.03,.036,.07),Safak.x);float fz=pow(1.-saturate(dot(-V,n)),5.);float3 am=lerp(float3(.34,.42,.55)*(.25+.75*is_)*(.62+.38*n.z)+float3(.20,.18,.14)*saturate(-n.z),float3(.035,.045,.075),Safak.x);float3 e=s.rgb*(am+nd*float3(1.35,1.20,.98)*(1.-Safak.x))+gk*(.05+.8*fz)*lerp(1.2,.25,s.a)+pow(saturate(dot(R,S)),lerp(180.,24.,s.a))*lerp(1.6,.25,s.a)*(1.-Safak.x);e=lerp(e,float3(PR,PG,PB),Pus);'+('if(uv.x>.2247&&uv.x<.3808&&uv.y<.1293)e+=float3(7.4,8.,7.6)*saturate(Safak.x*1.6);' if n=='T_HV_MkDis' else '')+'return e*Nit.x;',uv=m.n('TextureCoordinate'),s=(s,'RGBA'),nw=nw,vc=vc,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak','SunDir'),**a),'MP_EMISSIVE_COLOR');m.bit()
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
@adim('Ucak modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for f in sorted(os.listdir(KD)):
        if f[-4:]!='.fbx': continue
        n=f[:-4];x=iceri(KD+f,'Meshes',n)
        if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): R['mesh'].append([n,'ayni']);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/M_'+('RC_Deniz' if n=='SM_HV_RcDeniz' else 'HV_RcGemi' if n=='SM_HV_RcGemi' else 'HV_Rc' if n[3:8]=='HV_Rc' else 'HV_MkDis' if n in('SM_HV_MkProjektor','SM_HV_MkPist') else 'HV_MkYer' if n in('SM_HV_MkCekici','SM_HV_MkAzot','SM_HV_MkMerdiven','SM_DV_Kabin7','SM_DV_Direksiyon7','SM_DV_Vites7') else 'HV_MkJen' if n in('SM_HV_MkJen','SM_HV_MkIbre','SM_HV_MkHortum','SM_HV_MkSalter') else 'HV_MkVar' if n in('SM_HV_MkVarilMavi','SM_HV_MkVarilYesil','SM_HV_MkVarilKirmizi','SM_HV_MkPompa','SM_HV_MkPompaKol') else 'HV_MkFork' if n in('SM_HV_MkFork','SM_HV_MkCatal','SM_DV_Kabin8','SM_DV_Direksiyon8','SM_DV_Vites8') else 'HV_MkSan' if n in('SM_HV_MkSandik','SM_HV_MkKapak','SM_HV_MkMandal','SM_HV_MkPalet') else 'HV_MkCev' if n in('SM_HV_MkSiren','SM_HV_MkDuba','SM_HV_MkBeton','SM_HV_MkBariyer') else n[3:]).replace('Takim','').replace('Rotor','').replace('Kuyruk',''));ma or R['hata'].append('malzeme yok '+n)
        for i in range(len(x.static_materials)): x.set_material(i,ma)
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
