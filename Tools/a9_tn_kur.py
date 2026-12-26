# Cape Halcyon çıkış tüneli: dokular, malzemeler, model, sesler.  Rapor: Saved/A9_TN_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_TN_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
KT=P+'Kaynak_Varliklar/Paket/Tunel/';SLC=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR;TK={};KLA=dict(TN='Tunel',KR='Koridor',BR='Brifing',DV='Dis',MT='Dis',BK='Dis',ED='Dis',SL='Silo/isikli',OY='Orman',BH='Hangar/isikli',AO='Atesleme',YM='Yemekhane',YK='Yatakhane',MD='Medya',MH='Garaj',OF='Arsiv',LB='Lobi',BA='Bar',EI='EvIci',EU='EvUst',LN='Lokanta',EL='Elektrik',BI='Bilgisayar',LA='Laboratuvar')
@adim('Malzemeler')
def _():
    for n,b in(('Sol',2048),('Sag',2048),('Yol',1024),('Tavan',1024),('Kapi',512)):
        t=iceri(KT+'T_TN_%s.png'%n,'Textures','T_TN_'+n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=b).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);TK[n]=t
    # İçerisi: önceden hesaplanmış ışık (Tools/a9_tn_pisir.py) x kabartmanın lambalara göre payı + lambaların ve ağzın yüzeydeki yansıması. Gök ve gerçek ışık içeri girmez.
    LAMBA='''struct LL{
float3 yer(float3 p){float c=cos(-4.537856),s=sin(-4.537856);return float3(p.x*c-p.y*s,p.x*s+p.y*c,p.z);}     // dünya yönü -> tünel ekseni (yaw 260)
float yans(float3 p,float3 R,float3 a,float2 b,float r){if(R.z<.02||p.z>a.z)return 0.;float t=(a.z-p.z)/R.z;float2 h=p.xy+R.xy*t;float so=.02+r*r*t*1.5;float2 d=abs(h-a.xy)-b;float2 m=smoothstep(so,-so,d);float2 kx=b/(b+so);return m.x*m.y*kx.x*kx.y;}
float3 is(float3 p,float3 Ng,float3 N,float3 V,float r,float3 c,float4 L,float met,float Gok,float Kor,float3 G,float Gun,float uz,float zar){   // p metre, UE ekseni
float ga=0.,na=0.,sp=0.;float3 R=reflect(-V,N);float adim=Kor>.5?3.2:3.4,ilk=Kor>1.5?-56.8:Kor>.5?-50.4:-31.2,lz=Kor>.5?2.52:4.565;float son=Kor>1.5?1.:Kor>.5?4.:8.;float q=round((p.x-ilk)/adim);
[loop]for(int i=-1;i<=1;i++){float k=clamp(q+i,0.,son);if(k!=q+i)continue;for(int s=-1;s<=1;s+=2){if(Kor>.5&&s>0)break;float ac=Kor>.5?(k==3.?.55:1.):((s<0&&(k==2.||k==6.))||(s>0&&k==4.)?0.:1.);if(ac<=0.)continue;
float3 a=float3(ilk+adim*k,Kor>.5?-1.1:1.75*s,lz);float3 l=a-p;float d2=dot(l,l)+.05;l/=sqrt(d2);float w=ac/d2;ga+=w*saturate(dot(Ng,l)*.8+.2);na+=w*saturate(dot(N,l)*.8+.2);}}
[loop]for(int j=-2;j<=4;j++){float k=q+j;if(k<0.||k>son)continue;for(int s=-1;s<=1;s+=2){if(Kor>.5&&s>0)break;float ac=Kor>.5?(k==3.?.55:1.):((s<0&&(k==2.||k==6.))||(s>0&&k==4.)?0.:1.);if(ac<=0.)continue;sp+=ac*yans(p,R,float3(ilk+adim*k,Kor>.5?-1.1:1.75*s,lz),float2(.62,.10),r);}}
float fr=lerp(.04,.55,met)+(1.-lerp(.04,.55,met))*pow(1.-saturate(dot(N,V)),5.)*(1.-r)*(1.-r*.6);float pay=lerp(1.,clamp(na/max(ga,1e-4),.35,1.9),.85);
float3 e=c*L.rgb*pay+fr*sp*7.*float3(.97,1.,.93)*saturate(dot(L.rgb,.33)*2.+.12);
if(Kor<.5&&R.x>.02&&p.x<0.){float t=-p.x/R.x;float2 h=float2(p.y+R.y*t,p.z+R.z*t);float so=.05+r*r*t*1.2;float m=smoothstep(so,-so,abs(h.x-.15)-3.8)*smoothstep(so,-so,abs(h.y-2.27)-2.27);e+=fr*m*(3.8/(3.8+so))*Gok*float3(.80,.90,1.05);}
e+=c*L.a*Gok*float3(.85,.93,1.05)*lerp(1.,saturate(N.x*.6+.7),.5)*(1.-saturate(Gun));e+=c*G*Gun*2.;
if(Kor<.5&&Gun>.001&&p.x<0.){float3 S=float3(.6917,-.6917,.2079);float t=-p.x/S.x;float2 h=float2(p.y+S.y*t,p.z+S.z*t);float so=.02+t*.006;float m=smoothstep(so,-so,abs(h.x-.15)-3.8)*smoothstep(so,-so,h.y-4.55);e+=m*Gun*float3(1.,.84,.62)*(c*saturate(dot(N,S))*saturate(dot(Ng,S)*20.)*1.45+fr*pow(saturate(dot(R,S)),2./(r*r*r*r+.002))*.6/(r*r+.02));}
if(Kor<.5&&Gun>.001){   // tozlu havada güneş huzmesi: bakış ışını boyunca 8 örnek, güneş görüyorsa saçar
float3 S=float3(.6917,-.6917,.2079);float ac=0.;[unroll]for(int i=0;i<8;i++){float3 q=p+V*uz*(1.-(i+zar)/8.);if(q.x<0.){float t=-q.x/S.x;float2 h=float2(q.y+S.y*t,q.z+S.z*t);ac+=step(abs(h.x-.15),3.8)*step(h.y,4.55)*step(0.,h.y);}}
float mu=saturate(dot(-V,S));e+=ac/8.*min(uz,40.)*.011*(.35+1.6*mu*mu*mu*mu)*Gun*float3(1.,.86,.66);}
return e;}};LL ll;'''
    def isik_doku(n,ek='Isik'):
        t=iceri(P+'Kaynak_Varliklar/Paket/%s/T_%s_%s.png'%(KLA[n[:2]],n,ek),'Textures','T_%s_%s'%(n,ek))
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);return t
    LM=dict(TN=isik_doku('TN'),KR=isik_doku('KR'),BR=isik_doku('BR'));NT={};GN=isik_doku('TN','Gun')
    for n in('TN_Sol','TN_Sag','TN_Yol','TN_Tavan','TN_Kapi','KR_Duvar','KR_Yol','KR_Kapi','KR_Esya','BR_Duvar','BR_Ahsap','BR_Karo','BR_Esya'):
        t=iceri(P+'Kaynak_Varliklar/Paket/%s/T_%s_N.png'%(KLA[n[:2]],n),'Textures','T_%s_N'%n)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=True,max_texture_size=512 if n=='TN_Kapi' else 1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);NT[n]=t
    LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    def ic(ad,t=None,renk=None,kaz=1.7,puruz='.78',metal=0.,ek='',kor=None):
        kisa=ad[2:];kor=(kisa[:2]=='KR') if kor is None else kor;sabit=ad in('M_KR_Kapi_Kanat',)
        m=Mat(ad,'Materials',two_sided=kisa in('TN_Sag','TN_Tavan','TN_Boya','TN_Boya_K','KR_Celik','KR_Koyu','KR_Kirmizi','KR_Ibre','KR_IbreK'),tangent_space_normal=True);lp=m.n('LocalPosition');uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1)
        g=dict(s=m.n('TextureSample',texture=t)) if t else {}
        kt=kisa.replace('_K','') if kisa[-2:]=='_K' else kisa;nt=NT.get(kt)
        c=m.h('return %s;'%('saturate(s.rgb*%s)'%kaz if t else 'float3(%s)'%renk),**g);m.cik(m.h('return c*0.;',c=c),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
        if nt:
            ns=m.n('TextureSample',texture=nt,sampler_type=LIN);m.cik(m.h('float2 a=n.rg*2.-1.;return normalize(float3(a.x,a.y,sqrt(saturate(1.-dot(a,a)))));',n=ns),'MP_NORMAL');r=m.h('return n.b;',M1,n=ns)
        else: r=m.h('return %s;'%puruz,M1,c=c)
        su='float2 z=p.xy;' if kt!='TN_Yol' else 'float b=q.b(float3(lp.xy*.0052,3.))*.7+q.b(float3(lp.xy*.021,9.))*.3;float su=smoothstep(.535,.60,b+.05*smoothstep(-24.,-4.,p.x)-.05);float ne=smoothstep(.47,.56,b);r=lerp(lerp(r,r*.72,ne),.10,su);c*=(1.-.22*ne)*(1.-.38*su);N=normalize(lerp(N,Ng,su*.86));'
        m.cik(r,'MP_ROUGHNESS')
        L=m.n('TextureSample',texture=LM['BR' if kor==2 else 'KR' if kor else 'TN'],sampler_type=LIN);mel.connect_material_expressions(u1,'',L,'UVs')
        fark=ad in('M_KR_Dolap','M_KR_DolapIc','M_KR_Tup','M_KR_Etiket','M_KR_DolapKoyu','M_KR_DolapCelik','M_KR_Saat','M_KR_Kanat','M_BR_Kanat','M_KR_Ibre','M_KR_IbreK')
        kod=(GUR if kt=='TN_Yol' else '')+LAMBA+'float3 p=lp*.01%s;float3 Ng=ll.yer(normalize(ng)),N=ll.yer(normalize(n)),V=ll.yer(normalize(cam-wp));float uz=length(cam-wp)*.01;%sfloat4 l=%s;l=l*l*4.;float3 e=ll.is(p,Ng,N,V,saturate(r),c,l,%s,Gok*Ac,%s,%s,Gun*Ac,uz,frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584)))));%s;float pu=1.-exp(-uz/70.);e=lerp(e,float3(.105,.105,.092),pu*.55);return e*Nit.x/Ac;'%('+float3(-52.1,-.566,0.)' if ad=='M_BR_Kanat' else '+float3(-34.22,-.566,0.)' if ad=='M_KR_Kanat' else '+float3(-49.,.40,1.45)' if ad in('M_KR_Dolap','M_KR_DolapIc','M_KR_Tup','M_KR_Etiket','M_KR_DolapKoyu','M_KR_DolapCelik') else '*0.+float3(-44.7,.08,2.16)' if fark and ad!='M_KR_Saat' else '',su,'float4(.47,.47,.45,.0)' if ad=='M_KR_Saat' else 'float4(.33,.33,.31,.0)' if ad=='M_KR_DolapIc' else 'float4(.42,.42,.40,.0)' if ad in('M_KR_Dolap','M_KR_Tup','M_KR_Etiket','M_KR_DolapKoyu','M_KR_DolapCelik') else 'float4(.36,.37,.34,.0)' if fark else 'L',metal,'2.' if kor==2 else '1.' if kor else '0.','0.' if kor or fark else 'G.rgb*G.rgb*4.',ek)
        ac=m.n('ScalarParameter',parameter_name='Ac',default_value=1.,use_custom_primitive_data=True,primitive_data_index=0);gk=m.n('ScalarParameter',parameter_name='Gok',default_value=.6,use_custom_primitive_data=True,primitive_data_index=1)
        gu=m.n('ScalarParameter',parameter_name='Gun',default_value=1.,use_custom_primitive_data=True,primitive_data_index=2)
        gir=dict(Gun=gu,lp=lp,ng=m.n('VertexNormalWS'),n=m.n('PixelNormalWS'),cam=m.n('CameraPositionWS'),wp=m.n('WorldPosition'),c=c,r=r,Ac=ac,Gok=gk,mp=('Nit',))
        if not fark: gir['L']=(L,'RGBA')
        if not(kor or fark): g_=m.n('TextureSample',texture=GN,sampler_type=LIN);mel.connect_material_expressions(u1,'',g_,'UVs');gir['G']=g_
        m.cik(m.h(kod,**gir),'MP_EMISSIVE_COLOR');m.bit()
    for n in('Sol','Sag','Tavan'): ic('M_TN_'+n,TK[n])
    ic('M_TN_Yol',TK['Yol'],puruz='.6');ic('M_TN_Kapi',TK['Kapi'],kaz=1.25,puruz='.5',metal=.2)
    ic('M_TN_Sari',renk='.50,.33,.035',puruz='.5');ic('M_TN_Boya',renk='.34,.35,.31',puruz='.55');ic('M_TN_Koyu',renk='.035,.035,.032',puruz='.6');ic('M_TN_Tup',renk='.8,.85,.78',puruz='.3',ek='e=float3(.95,1.,.90)*3.4');ic('M_TN_Tup_K',renk='.8,.85,.78',puruz='.3',ek='e=float3(.95,1.,.90)*3.4',kor=True);ic('M_TN_Boya_K',renk='.34,.35,.31',puruz='.55',kor=True);ic('M_TN_Tavan_K',TK['Tavan'],kor=True)
    KK=P+'Kaynak_Varliklar/Paket/Koridor/'
    for n,b in(('Duvar',1024),('Yol',2048),('Kapi',2048),('Esya',2048)):
        t=iceri(KK+'T_KR_%s.png'%n,'Textures','T_KR_'+n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=b).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);TK['KR_'+n]=t
    for n,kz,pz in(('Duvar',1.25,'.62'),('Yol',1.25,'.55'),('Kapi',1.3,'.48'),('Esya',1.2,'.45')): ic('M_KR_'+n,TK['KR_'+n],kaz=kz,puruz=pz)
    ic('M_KR_Kanat',TK['KR_Kapi'],kaz=1.3,puruz='.45');ic('M_KR_Saat',TK['KR_Esya'],kaz=1.2,puruz='.4');DO=('M_KR_Dolap','M_KR_DolapIc','M_KR_Tup','M_KR_Etiket','M_KR_DolapKoyu','M_KR_DolapCelik')
    ic('M_KR_Dolap',TK['KR_Esya'],kaz=1.2,puruz='.36');ic('M_KR_DolapIc',renk='.16,.016,.012',puruz='.5');ic('M_KR_Tup',renk='.52,.022,.016',puruz='.22');ic('M_KR_Etiket',renk='.62,.57,.46',puruz='.5');ic('M_KR_DolapKoyu',renk='.03,.03,.03',puruz='.5');ic('M_KR_DolapCelik',renk='.42,.42,.43',puruz='.28',metal=.6)
    # dolap camı: tozlu, üstünde beyaz FIRE
    t_=iceri(KK+'T_KR_Cam.png','Textures','T_KR_Cam')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=512).items(): t_.set_editor_property(k,v)
    eal.save_loaded_asset(t_);m=Mat('M_KR_Cam','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);s_=m.n('TextureSample',texture=t_,sampler_type=LIN);ac=m.n('ScalarParameter',parameter_name='Ac',default_value=1.,use_custom_primitive_data=True,primitive_data_index=0)
    m.cik(m.h('return lerp(float3(.30,.31,.29),float3(.36,.35,.32),s.r)*Nit.x/max(Ac,.1);',s=s_,Ac=ac,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.cik(m.h('return saturate(s.r*.92+s.b*.9+.03);',M1,s=s_),'MP_OPACITY');m.bit()
    ic('M_KR_Ibre',renk='.03,.03,.032',puruz='.6');ic('M_KR_IbreK',renk='.5,.02,.015',puruz='.6');ic('M_KR_Celik',renk='.24,.25,.26',puruz='.42',metal=.5);ic('M_KR_Koyu',renk='.045,.047,.052',puruz='.45');ic('M_KR_Kirmizi',renk='.5,.02,.015',puruz='.4')
    # brifing odası: koridorla aynı kalıp, kendi ışık dokusu (kor=2: iki lamba)
    KB=P+'Kaynak_Varliklar/Paket/Brifing/'
    for n,b,kz,pz in(('Duvar',1024,1.15,'.45'),('Ahsap',1024,1.2,'.4'),('Karo',1024,1.1,'.35'),('Esya',2048,1.15,'.42')):
        t=iceri(KB+'T_BR_%s.png'%n,'Textures','T_BR_'+n)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=b).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);ic('M_BR_'+n,t,kaz=kz,puruz=pz,kor=2)
    ic('M_BR_Ampul',renk='.8,.6,.4',puruz='.4',ek='e=float3(1.,.74,.42)*4.',kor=2);ic('M_TN_Tup_B',renk='.8,.85,.78',puruz='.3',ek='e=float3(.95,1.,.90)*3.4',kor=2);ic('M_TN_Boya_B',renk='.34,.35,.31',puruz='.55',kor=2);ic('M_TN_Tavan_B',TK['Tavan'],kor=2);ic('M_BR_Kanat',TK['KR_Kapi'],kaz=1.3,puruz='.45',kor=2)
    def dis(ad,kod,t):                                                      # dışarısı: a9_ex_kur.dunya ile aynı ışık
        m=Mat(ad,'Materials',two_sided=True);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate')
        k=m.h(GUR+kod,lp=lp,nw=nw,uv=uv,wp=wp,cam=cam,Y=m.n('TextureObject',texture=t,sampler_type=SLC))
        m.cik(m.h(HAVA+'return c*T;',c=k,wp=wp,cam=cam,nw=nw),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.88),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR')
        m.cik(m.h(ISK+HAVA+SAF(acik=1)+'return ((c*am+isl*.3)*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,nw=nw,mp=ISM),'MP_EMISSIVE_COLOR');m.bit()
    S='Y.Sample(View.MaterialTextureBilinearWrapedSampler,'
    dis('M_TN_Dis','return saturate(%suv).rgb*2.4)*(.8+.35*q.b(lp*.004));'%S,TK['Sag']);dis('M_TN_YolDis','return saturate(%suv).rgb*float3(2.02,1.86,1.62))*(.8+.3*q.b(lp*.006));'%S,TK['Yol'])
    dis('M_TN_Toprak','float a=q.b(lp*.011),b=q.b(lp*.0011),d=q.n(lp*.17);return lerp(float3(.070,.085,.030),float3(.165,.155,.080),smoothstep(.35,.68,b*.6+a*.4))*(.62+.62*d);',TK['Yol'])
def ad_(n,k):
    k=__import__('re').sub(r'_\d{3}$','',k)
    if k[:2]=='M_': k=k[2:]                                                 # yuva adı M_ ile gelirse de aynı malzeme (odalar bir kez malzemesiz kaldı)
    if k[:3]=='HV_' and n[:5]=='SM_DV': k='DV_'+k[3:]                       # a9_hv_ucak.py'nin Is sınıfı yuvayı HV_ ile adlandırır
    if k=='DV_Orgu': return 'TN_Tel'
    if n[:5]=='SM_SL': return k+dict(Kabuk='',Demir='',Tunel='_T',Son='_S',Giris='_G').get(n[6:],'')
    if n[:5]=='SM_BR': return 'BR_Kanat' if k=='KR_Kapi' else k+'_B' if k[:2]=='TN' else k
    return dict(KR_Koyu='KR_DolapKoyu',KR_Celik='KR_DolapCelik').get(k,k) if 'Dolap' in n else 'KR_Kanat' if n=='SM_KR_Kanat' and k=='KR_Kapi' else 'KR_Ibre' if n in('SM_KR_Akrep','SM_KR_Yelkovan') else 'KR_IbreK' if n=='SM_KR_Saniye' else k+'_K' if n=='SM_KR_Koridor' and k in('TN_Tup','TN_Boya','TN_Tavan') else k
def durur(x,n):                                                             # dosyası değişmemiş ve malzemeleri yerinde olan model olduğu gibi kalır
    return G+'Meshes/'+n in AYNI and not x.get_editor_property('nanite_settings').get_editor_property('enabled') and all(q.material_interface and q.material_interface.get_path_name().split('.')[0]==G+'Materials/M_'+ad_(n,str(q.material_slot_name).split('.')[0]) for q in x.static_materials)
def model(sms,n):
    kl=KLA[n[3:5]];kl=kl+'/isikli' if kl=='Dis' and os.path.exists(P+'Kaynak_Varliklar/Paket/Dis/isikli/'+n+'.fbx') else kl      # ışığı pişmiş olan varsa o
    x=iceri(P+'Kaynak_Varliklar/Paket/%s/'%kl+n+'.fbx','Meshes',n)
    if durur(x,n): b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),sms.has_vertex_colors(x),str(b.min),str(b.max)]);return
    z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
    [x.set_material(i,eal.load_asset(G+'Materials/M_'+ad_(n,str(q.material_slot_name).split('.')[0]))) for i,q in enumerate(x.static_materials)]
    sms.remove_collisions(x)
    if n[6:] in('Fener','Anahtar','Tornavida','Cekic','Yagdanlik','Baret','Kupa'): sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX)   # elde tutulur, düşer
    eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),sms.has_vertex_colors(x),str(b.min),str(b.max)]);R['hata']+=['malzemesiz yuva %s / %s'%(n,q.material_slot_name) for q in x.static_materials if not q.material_interface];R['yuva']+=[(str(q.material_slot_name),str(q.material_interface and q.material_interface.get_name())) for q in x.static_materials]
@adim('Fiskiye suyu')
def _():
    # Meydan fıskiyesi (Tools/a9_dv_cesme.py): su serbest düşer; desen düşüş zamanında akar (t = kök 2h/g), aşağıda kendiliğinden uzar. uv1.x: 0 örtü, 1 fışkıran, 2 durgun yüz, 3 köpük
    m=Mat('M_DV_CesmeSu','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
    SU=GUR+"""float2 p=wp.xy*.01;float ty=u1.x;float a=0.,b=0.;
if(ty<.5){float f=sqrt(max(uv.y,0.)*.204);float s1=q.n(float3(uv.x*26.,(f-tt)*9.,1.)),s2=q.n(float3(uv.x*70.+s1*3.,(f-tt)*21.,2.));b=smoothstep(.42,.86,s1*.6+s2*.5);a=lerp(.30,.62,b)*lerp(1.,smoothstep(.22,.55,s1*.55+s2*.5),saturate(uv.y*1.6));b=b*.8+.1;}
else if(ty<1.5){float s1=q.n(float3(uv.x*9.,(abs(uv.y)-tt*2.2)*7.,3.)),s2=q.n(float3(uv.x*21.,(abs(uv.y)-tt*2.2)*19.,4.));b=.55+.45*s2;a=smoothstep(.30,.75,s1*.55+s2*.55)*.85;}
else if(ty<2.5){float s1=q.n(float3(p*5.,tt*.9)),s2=q.n(float3(p*13.+7.,tt*1.7));float3 V=normalize(wp-cam);float fz=.04+.96*pow(1.-saturate(-V.z),5.);b=.28+.5*fz+.35*smoothstep(.62,.8,s1*.5+s2*.55);a=.46+.4*fz;}
else {float s1=q.n(float3(p*14.,tt*3.1)),s2=q.n(float3(p*37.,tt*5.3));b=.9;a=smoothstep(.36,.80,s1*.5+s2*.55)*.8*smoothstep(1.,.35,uv.y);}"""
    m.cik(m.h(SU+'float3 gun=float3(.86,.93,.97),aks=float3(.10,.11,.15);float3 dip=float3(.17,.25,.26);return lerp(dip*lerp(1.,.12,Safak.x),lerp(gun,aks,Safak.x),saturate(b))*Nit.x;',wp=wp,cam=cam,uv=uv,u1=u1,tt=tm,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.cik(m.h(SU+'return saturate(a);',M1,wp=wp,cam=cam,uv=uv,u1=u1,tt=tm),'MP_OPACITY');m.bit()
@adim('Kopya kullanimi')
def _():
    # Halcyon'un çiti, direkleri, çalıları kopya (instanced) çizilir: bayrak eksikse oyun yedek malzeme gösterir (çalılar siyahtı)
    R['kopya']=[]
    for n in('KuleKorkuluk','Beton','Koyu','Tel','Celik','Projektor','Ahsap','Beyaz','Cali'):
        m=eal.load_asset(G+'Materials/M_ED_'+n);v=m.get_editor_property('used_with_instanced_static_meshes');m.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(m);eal.save_loaded_asset(m,False);R['kopya'].append([n,v])
@adim('Cimen')
def _():
    # yaprak: dipte koyu, uçta açık; güneş arkadan vurunca içinden geçer (ek ışık, gölgesiz)
    m=Mat('M_TN_Cim','Materials',two_sided=True);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');uv=m.n('TextureCoordinate');saat=m.n('Time')
    k=m.h('float t=uv.x,h=uv.y;float3 a=lerp(float3(.045,.085,.016),float3(.13,.19,.035),t);a=lerp(a,float3(.30,.27,.10),step(.86,t));return a*(.35+.85*h);',uv=uv)
    m.cik(m.h('return c*.6;',c=k),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.7),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.1),'MP_SPECULAR')
    m.cik(m.h('float3 nw=float3(0.,0.,1.);'+HAVA+'am=float3(.30,.40,.56)*.62;am=lerp(am,float3(.030,.040,.070),Safak.x);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float ge=pow(saturate(dot(V,S)),3.)*.9+.22;float3 g=float3(1.75,1.45,.65)*ge*uv.y*(1.-Safak.x);return (c*am+c*g)*Nit.x;',c=k,wp=wp,cam=cam,uv=uv,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float a=sin(t*1.7+p.x*.004+p.y*.003)*.6+sin(t*4.1+p.y*.02)*.25;return float3(a*3.2,a*1.6,0.)*uv.y*uv.y;',t=saat,p=wp,uv=uv),'MP_WORLD_POSITION_OFFSET');m.bit()
@adim('Minibus')
def _():
    t=iceri(KT+'T_TN_Van.png','Textures','T_TN_Van')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t)
    # çevre yansıması formülle: mavi gök, ak ufuk, yeşil çayır; güneşin parlaması gerçek ışıktandır
    CEV='float3 V=normalize(wp-cam);float3 R=reflect(V,normalize(nw));float3 gk=lerp(float3(.72,.80,.92),float3(.16,.30,.62),pow(saturate(R.z),.55));gk=lerp(gk,float3(.030,.036,.070),Safak.x);float3 yr=lerp(float3(.10,.13,.045),float3(.012,.014,.016),Safak.x);float3 cv=lerp(yr,gk,smoothstep(-.06,.05,R.z));float fz=pow(1.-saturate(dot(-V,normalize(nw))),5.);'
    # saçak altında gök ve güneşli yer görünmez, ama aydınlık döşeme ve karşı duvar ışık seker: son terim (1-R) o payı verir, giriş simsiyah kalmaz
    # köşe rengi pişmiş olanlar (Tools/a9_dv_isik.py): R gök payı, G yerden seken güneş, B yakın köşe
    PISEN=['M_DV_'+k for k in('Kontrol','Kasaba','Mahalle','Hangar','Basin','Vagon','Tanker','Romork','Vinc','Agir','Iskele','Hurda','Uzak','Pist','Renk','Otobus')];DURAN=['M_DV_'+k for k in('Kontrol','Kasaba','Mahalle','Hangar','Yollar','Pist','Basin')]
    LINR=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;DTY=iceri(P+'Kaynak_Varliklar/Paket/Dis/T_DV_Detay.png','Textures','T_DV_Detay')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=True,max_texture_size=1024).items(): DTY.set_editor_property(k,v)
    eal.save_loaded_asset(DTY)
    def m_(ad,taban,met,puruz,isi,tek=False):
        m=Mat(ad,'Materials',used_with_instanced_static_meshes=ad in('M_DV_Bisiklet2','M_DV_Lamba','M_DV_Pompa'),two_sided=ad in('M_TN_Van','M_DV_Esya','M_DV_Uzak','M_DV_Basin','M_DV_Agir','M_DV_Pist','M_DV_Romork','M_DV_Vagon','M_DV_Ahsap','M_DV_Sedan','M_DV_Kontrol','M_DV_Iskele','M_DV_Yollar','M_DV_Kasaba','M_DV_Kabin','M_DV_Kabin2','M_DV_Kamyonet','M_DV_EvKamyonet','M_DV_Traktor','M_DV_Ismaend','M_DV_Tanker','M_DV_Vinc','M_DV_VincKabin','M_DV_Hurda','M_DV_Bisiklet2','M_DV_Gol','M_DV_Renk','M_DV_Otobus','M_DV_Garaj','M_DV_Arsiv','M_DV_Pompa','M_DV_Bar','M_DV_Elk'));uv=m.n('TextureCoordinate');s=m.n('TextureSample',texture=t);g=dict(s=(s,'RGBA')) if tek else {}
        c=m.h('return %s;'%taban,**g) if tek else m.h('return float3(%s);'%taban)
        if ad[:5]=='M_DV_' and ad not in('M_DV_Yollar','M_DV_Uzak'):      # iki-üç metreden yakında gerçek tane (Tools/a9_dv_detay.py): mat yüzeyde beton, parlakta boyalı sac
            c=m.h('float uz=length(wp-cam);float yk=exp(-uz/620.);float3 n=abs(vn);float2 p=(n.z>.7?lp.xy:(n.x>n.y?lp.yz:lp.xz))/128.;float e=max(length(ddx(lp)),length(ddy(lp)))/128.;float2 t=DT.SampleGrad(View.MaterialTextureBilinearWrapedSampler,p,float2(e,0.),float2(0.,e)).rg*2.;float k=lerp(t.g,t.r,smoothstep(.45,.72,s.a));return c*lerp(1.,k,yk);',c=c,vn=m.n('VertexNormalWS'),lp=m.n('LocalPosition'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),DT=m.n('TextureObject',texture=DTY,sampler_type=LINR),**g)
        if ad in DURAN:      # duran yapılar ve yol: yakında tane, uzakta büyük leke; döşeme tekrarı ve bulanık yüz kaybolur. Yol dokusundaki çim çayırla aynı olur.
            c=m.h(GUR+'float uz=length(wp-cam);float t1=q.n(lp*.55),t2=q.n(lp*.17),b1=q.b(lp*.0045),b2=q.b(lp*.028);float yk=exp(-uz/1400.),or_=exp(-uz/5200.);float3 r=c*(1.+(t1-.5)*.34*yk+(t2-.5)*.26*or_)*(.84+.32*b1)*(.92+.16*b2);'+('if(uv.x>.396&&uv.x<.588&&uv.y>.346&&uv.y<.537){float3 ot=lerp(float3(.040,.078,.014),float3(.115,.155,.035),smoothstep(.32,.70,b1*.55+b2*.45));ot=lerp(ot,float3(.17,.15,.075),smoothstep(.60,.74,b2)*.55);r=ot*(.50+.75*q.n(lp*.31))*(.8+.4*q.n(lp*.09));}' if ad=='M_DV_Yollar' else '')+'return max(r,0.);',c=c,lp=m.n('LocalPosition'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),uv=uv)
        m.cik(m.h('return c*%s;'%(1-met*.9),c=c),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
        r=m.h('return %s;'%puruz,M1,**(g or dict(c=c)));m.cik(r,'MP_ROUGHNESS');nw=m.n('PixelNormalWS')
        isk=ad in PISEN;ORT='float3 is2=vc.rgb*vc.rgb;float3 am=(lerp(float3(.29,.40,.60),float3(.026,.036,.068),Safak.x)*(.17+.80*is2.r)+float3(.40,.345,.215)*is2.g*saturate(.25+is2.r*2.2)*(1.-Safak.x))*lerp(.42,1.,is2.b)+float3(.36,.335,.28)*(1.-is2.r)*(.45+.55*is2.b)*(1.-Safak.x);' if isk else 'float3 am=lerp(float3(.30,.40,.56),float3(.026,.036,.068),Safak.x)*(.42+.30*nw.z)%s;'%('' if ad=='M_TN_Van' else '*1.22+float3(.20,.18,.12)*(1.-nw.z)*.5*(1.-Safak.x)')
        if isk: g=dict(g,vc=m.n('VertexColor'))
        if ad=='M_DV_Mahalle':      # gece bazı evlerin bazı pencereleri yanar: aynı evin aynı tip pencereleri birlikte
            isi='('+isi+'+pn)';g=dict(g,uv=uv,op=m.n('ObjectPositionWS'));PEN='float3 pn=0.;{float2 px=uv*2048.;float4 K[3]={float4(808,4,390,520),float4(780,1102,560,448),float4(1556,592,400,424)};float ly=dot(c,.3333);for(int i=0;i<3;i++){float2 q=(px-K[i].xy)/K[i].zw;if(q.x>.03&&q.x<.97&&q.y>.03&&q.y<.97){float h=frac(sin(dot(floor(op.xy*.01),float2(12.9898,78.233))+i*4.7)*43758.5453);pn=float3(1.9,1.18,.52)*step(.42,h)*smoothstep(.30,.17,ly)*(.35+4.*ly)*(.75+.35*q.y)*Safak.x;}}}'
        else: PEN=''
        if ad=='M_DV_Lamba': isi='('+isi+'+((uv.y>.80)?float3(4.6,5.9,6.2)*Safak.x:0.))';g=dict(g,uv=uv)      # sokak lambasının merceği gün ağarmadan yanar
        if ad in('M_DV_Bar','M_DV_Elk','M_DV_Bil','M_DV_Lab'): isi='('+isi+'+c*float3(2.2,1.6,.9)*Safak.x)'      # tabelanın kendi lambası
        if ad=='M_DV_Kontrol': isi='('+isi+'+((uv.x<.488&&uv.y>.489&&uv.y<.659)?c*float3(.62,.58,.50):0.))';g=dict(g,uv=uv)      # giriş holünün kendi ışığı yanar
        m.cik(m.h(ORT+CEV+PEN+('cv*=lerp(.35,1.,is2.r);' if isk else '')+'return (c*am+%s)*Nit.x;'%isi,c=c,r=r,nw=nw,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak'),**g),'MP_EMISSIVE_COLOR');m.bit()
    if os.path.exists(P+'Kaynak_Varliklar/Paket/Dis/T_MT_Moto.png'):      # motosiklet: köşe renginin R'si metal payı; krom çevreyi (gök, ufuk, yer) keskin yansıtır, boya cilalıdır
        t=iceri(P+'Kaynak_Varliklar/Paket/Dis/T_MT_Moto.png','Textures','T_MT_Moto')
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=4096).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_MT_Moto','Materials',two_sided=True);s=m.n('TextureSample',texture=t);vc=m.n('VertexColor');nw=m.n('PixelNormalWS')
        m.cik(m.h('return s.rgb*(1.-vc.r*.92);',s=(s,'RGBA'),vc=vc),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.55),'MP_SPECULAR');r=m.h('return lerp(.05,.92,s.a);',M1,s=(s,'RGBA'));m.cik(r,'MP_ROUGHNESS')
        KESK=CEV.replace('smoothstep(-.06,.05,R.z)','smoothstep(-.05-r*.5,.03+r*.5,R.z)').replace('float fz=','gk=lerp(gk,float3(.95,.93,.88),exp(-abs(R.z-.03)*14.)*.55*(1.-Safak.x)*(1.-r));cv=lerp(yr,gk,smoothstep(-.05-r*.5,.03+r*.5,R.z));float fz=')
        m.cik(m.h('float3 am=lerp(float3(.30,.40,.56),float3(.026,.036,.068),Safak.x)*(.42+.30*normalize(nw).z);'+KESK+'float mt=vc.r;float3 c=s.rgb;float3 yn=cv*lerp((.045+.95*fz)*(1.-.88*r),1.,mt)*lerp(float3(1.,1.,1.),c*1.18,mt);return (c*am*(1.-mt*.80)+yn)*Nit.x;',s=(s,'RGBA'),vc=vc,nw=nw,r=r,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    m_('M_TN_Van','s.rgb*.95',0.,'lerp(.06,.40,s.a)','cv*lerp(.05+.95*fz,.035+.40*fz,s.a)',True);m_('M_TN_Krom','.55,.56,.57',1.,'.2','cv*c*1.05');m_('M_TN_Lastik','.020,.020,.019',0.,'.85','0.');m_('M_TN_Merdiven','.45,.45,.43',.6,'.4','cv*c*.5')
    # saha eşyası aynı kalıpla; örgü tel yarı saydam çizilir: uzakta pırıldamaz, incelir
    t=iceri(KT+'T_TN_Saha.png','Textures','T_TN_Saha')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m_('M_TN_Saha','s.rgb*.92',0.,'lerp(.08,.62,s.a)','cv*lerp(.05+.95*fz,.012+.10*fz,s.a)',True)
    # sokak eşyası ve A-9 hangarı (sahibin dış mekân paketi); hangar uzakta durur, hava katmanı onu soldurur
    for ad in('Esya','Hangar','Uzak','Basin','Agir','Pist','Romork','Vagon','Ahsap','Sedan','Kontrol','Iskele','Yollar','Kasaba','Mahalle','Kabin','Kabin2','Kamyonet','EvKamyonet','Traktor','Ismaend','KamyonetIc','HueyIc','Tanker','Vinc','VincKabin','Hurda','Bisiklet2','Gol','Renk','Otobus','Not','Garaj','Arsiv','Lamba','Pompa','Bar','Elk','Bil','Lab','Tabela','Tabela2','Cesme'):
        t=iceri(P+'Kaynak_Varliklar/Paket/Dis/T_DV_%s.png'%ad,'Textures','T_DV_'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=4096 if ad=='Ahsap' else 2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m_('M_DV_'+ad,'s.rgb*%s'%('1.' if ad in('Esya','Basin') else 'lerp(dot(s.rgb,float3(.3,.59,.11)).xxx,s.rgb,1.55)*.66' if ad=='Mahalle' else '1.45' if ad in('KamyonetIc','HueyIc') else '.95'),0.,'lerp(.08,.97,s.a)' if ad in('Yollar','Kontrol','Kasaba','Mahalle','Hurda') else 'lerp(.08,.60,s.a)','cv*lerp(.05+.95*fz,.015+.12*fz,s.a)' if ad in('Kontrol','Otobus','Esya','Basin','Agir','Pist','Romork','Vagon','Sedan','Iskele','Kasaba','Mahalle','Kabin','Kabin2','Kamyonet','EvKamyonet','Traktor','Ismaend','KamyonetIc','HueyIc','Tanker','Vinc','Bisiklet2','Gol','Renk') else 'float3(0.,0.,0.)',True)
    m=Mat('M_DV_Cam','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);nw=m.n('VertexNormalWS');m.cik(m.h(CEV+'return cv*Nit.x;',nw=nw,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.cik(m.h('float f=pow(1.-saturate(abs(dot(normalize(wp-cam),normalize(nw)))),4.);return .10+.55*f;',M1,nw=nw,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS')),'MP_OPACITY');m.bit()
    t=iceri(KT+'T_TN_Tel.png','Textures','T_TN_Tel')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=False).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_TN_Tel','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);s=m.n('TextureSample',texture=t)
    m.cik(m.h('return float3(.27,.28,.27)*lerp(float3(1.25,1.18,1.02),float3(.050,.060,.095),Safak.x)*Nit.x;',s=(s,'RGBA'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.cik(m.h('return s.a;',M1,s=(s,'RGBA')),'MP_OPACITY');m.bit()
    m=Mat('M_TN_Golge','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_MODULATE,used_with_instanced_static_meshes=True);uv=m.n('TextureCoordinate');m.cik(m.h('float2 d=abs(uv-.5)*2.;float a=(1.-smoothstep(.40,.98,d.x))*(1.-smoothstep(.22,.96,d.y));return lerp(1.,.14,a*a*(3.-2.*a)).xxx;',uv=uv),'MP_EMISSIVE_COLOR');m.bit()
@adim('Saha')
def _():
    # tünel ağzındaki çimenlik (yalnız bu sahnede): kıyısı titrek örtüyle zemine karışır; saha zemininin camsı parlaması kapanır
    CIMD='float2 p=lp.xy*.01;float gu=length(wp-cam)*.01;float gy=1.-smoothstep(9.,34.,gu);float3 ct=Y3.SampleGrad(View.MaterialTextureBilinearWrapedSampler,p/1.7,ddx(p)/1.7,ddy(p)/1.7).rgb*.62+Y3.SampleGrad(View.MaterialTextureBilinearWrapedSampler,p.yx/4.9+.31,ddx(p.yx)/4.9,ddy(p.yx)/4.9).rgb*.38;float cl=dot(ct,float3(.3,.59,.11))/.15;'
    _cz=iceri(P+'Kaynak_Varliklar/Paket/Orman/T_OY_Orman_Zemin.png','Textures','T_OY_Orman_Zemin');CIMT=lambda m:m.n('TextureObject',texture=_cz,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    m=Mat('M_TN_Cayir','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    k=m.h(GUR+'float a=q.b(lp*.0031),b=q.b(lp*.019),d=q.n(lp*.31),e=q.n(lp*.09);float3 c=lerp(float3(.040,.078,.014),float3(.115,.155,.035),smoothstep(.32,.70,a*.55+b*.45));c=lerp(c,float3(.17,.15,.075),smoothstep(.60,.74,b)*.55);'+CIMD+'return lerp(c*(.50+.75*d)*(.8+.4*e),lerp(c,ct*.80,.45)*lerp(1.,cl,.85),gy);',lp=lp,wp=wp,cam=cam,Y3=CIMT(m))
    m.cik(m.h(HAVA.replace('nw.z','1.')+'return c*T;',c=k,wp=wp,cam=cam),'MP_BASE_COLOR');m.cik(m.n('Constant',r=1.),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR')
    m.cik(m.h(HAVA.replace('nw.z','1.')+'am=lerp(am,float3(.030,.040,.070),Safak.x);float3 S=normalize(SunDir.xyz);float g=.42+.55*pow(saturate(dot(normalize(wp-cam),S)*.5+.5),3.);return (c*(am+float3(1.40,1.15,.62)*g*(1.-Safak.x)*(1.-.92*smoothstep(.30,.50,S.z)))*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h(GUR+'float r=length(lp.xy-float2(1500.,0.))*.01+14.*(q.b(lp*.0012)-.5);return step(frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584)))),1.-smoothstep(38.,66.,r));',M1,lp=lp),'MP_OPACITY_MASK');m.bit()
    m=Mat('M_DV_Cayir','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    k=m.h(GUR+'float a=q.b(lp*.0031),b=q.b(lp*.019),d=q.n(lp*.31),e=q.n(lp*.09);float3 c=lerp(float3(.040,.078,.014),float3(.115,.155,.035),smoothstep(.32,.70,a*.55+b*.45));c=lerp(c,float3(.17,.15,.075),smoothstep(.60,.74,b)*.55);'+CIMD+'return lerp(c*(.50+.75*d)*(.8+.4*e),lerp(c,ct*.80,.45)*lerp(1.,cl,.85),gy);',lp=lp,wp=wp,cam=cam,Y3=CIMT(m))
    m.cik(m.h(HAVA.replace('nw.z','1.')+'return c*T;',c=k,wp=wp,cam=cam),'MP_BASE_COLOR');m.cik(m.n('Constant',r=1.),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR')
    m.cik(m.h(HAVA.replace('nw.z','1.')+'am=lerp(am,float3(.030,.040,.070),Safak.x);float3 S=normalize(SunDir.xyz);float g=.42+.55*pow(saturate(dot(normalize(wp-cam),S)*.5+.5),3.);return (c*(am+float3(1.40,1.15,.62)*g*(1.-Safak.x)*(1.-.92*smoothstep(.30,.50,S.z)))*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h(GUR+'float2 p=lp.xy*.01;float d=min(min(p.x+38.,236.-p.x),min(p.y+108.,206.-p.y))+16.*(q.b(lp*.0012)-.5);return step(frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584)))),smoothstep(2.,26.,d));',M1,lp=lp),'MP_OPACITY_MASK');m.bit()
    z=eal.load_asset(G+'Materials/M_ED_Zemin');mel.connect_material_property(mel.create_material_expression(z,unreal.MaterialExpressionConstant,-300,900),'',unreal.MaterialProperty.MP_SPECULAR);mel.recompile_material(z);eal.save_loaded_asset(z)
@adim('Bitkiler')
def _():
    # Florida bitkileri: sahibin resminden kesilmiş çapraz yüzler; güneş yaprağın içinden geçer
    t=iceri(P+'Kaynak_Varliklar/Paket/Dis/T_DV_Bitki.png','Textures','T_DV_Bitki')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=False,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_DV_Bitki','Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=t);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.h('return s.rgb*0.;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.25;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h('float3 nw=float3(0.,0.,1.);'+HAVA+'float l0=dot(s.rgb,float3(.3,.59,.11));float3 c=max(lerp(l0.xxx,s.rgb,1.18),0.)*.86;am=lerp(float3(.34,.42,.55),float3(.078,.090,.125),Safak.x);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.40+.30*pow(saturate(dot(V,S)*.5+.5),2.);float3 e=c*am+c*float3(1.30,1.08,.72)*g*(1.-Safak.x);return (e*T+pus*(1.-T)*.92)*Nit.x;',s=(s,'RGBA'),wp=wp,cam=cam,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR');m.bit()
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for n in('Cam1','Cam2','Cam3','Cam4','Palm1','Palm2','Palm3','Palm4','Sabal1','Sabal2','Sabal3','Yulaf1','Yulaf2','Yulaf3','Yulaf4','Bisiklet','Cali1','Cali2','Cali3','Cali4','Cali5','Cicek1','Cicek2','Ot1','Ot2'):
        x=iceri(P+'Kaynak_Varliklar/Paket/Dis/SM_DV_%s.fbx'%n,'Meshes','SM_DV_'+n);x.set_material(0,eal.load_asset(G+'Materials/M_DV_Bitki'));sms.remove_collisions(x);eal.save_loaded_asset(x)
@adim('Silo')
def _():
    # SILO-4 (Tools/a9_sl_silo.py, a9_sl_pisir.py): önceden hesaplanmış ışık x doku; ıslak zeminde lambaların yansıması. Kapı ağzı (_G) gün ışığındadır.
    D={};KS=P+'Kaynak_Varliklar/Paket/Silo/'
    par=lambda m,ad,i,d=1.:m.n('ScalarParameter',parameter_name=ad,default_value=d,use_custom_primitive_data=True,primitive_data_index=i)
    for ad,b,sr,al in(('Beton',2048,True,False),('Zemin',2048,True,False),('Esya',2048,True,False),('Alet',1024,True,False),('Uyan',2048,True,False),('Beton_N',1024,False,True),('Zemin_N',1024,False,True),('Kabuk_Isik',2048,False,True),('Kabuk_Gun',2048,False,True),('Tunel_Isik',1024,False,True)):
        t=iceri(KS+'T_SL_%s.png'%ad,'Textures','T_SL_'+ad);kn=unreal.TextureAddress.TA_CLAMP if 'Isik' in ad or 'Gun' in ad or ad=='Esya' else unreal.TextureAddress.TA_WRAP
        for k,v in dict(srgb=sr,compression_settings=unreal.TextureCompressionSettings.TC_BC7 if not sr or 'Esya' in ad else unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=al,max_texture_size=b,address_x=kn,address_y=kn).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad]=t
    LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    # lamba yansıması: silo ekseninde (UE, y ters) beş sarkan lamba ve altı floresan; tünelde duvar lambaları
    YAN="""float c0=cos(-4.537856),s0=sin(-4.537856);float3 Vw=normalize(wp-cam);float3 V=float3(Vw.x*c0-Vw.y*s0,Vw.x*s0+Vw.y*c0,Vw.z);float3 R=reflect(V,N);float sp=0.;float so=.02+r*r*.9;
#define L_(X,Y,Z,B,G) {float3 d=float3(X,Y,Z)-p;float l=length(d);float k=saturate(dot(R,d/l));float w=B/l+so;sp+=G*(B*B/(w*w))/(1.+l*l*.004)*smoothstep(1.-w*w*.5-.0002,1.-w*w*.08,k);}
"""
    # tepe kapağından gelen gün: x güneş payı (/16, karekök), y gök payı (/4). Yarımlar +-Y'ye kayar, güneş +X yönünde indiği için gölgenin kenarı y'de kalır: kapak açılırken ışık şeridi genişler.
    GUN='float gx=gn.x*gn.x*16.,gy=gn.y*gn.y*4.;float wy=Ac*5.2;float ser=smoothstep(wy+.12,wy-.12,abs(p.y))*step(.004,Ac);float gd=smoothstep(.55,1.6,gx);float gs=Gs*lerp(gx*Ac,gx*ser,gd);float3 gl=float3(1.,.86,.66)*gs*.62+float3(.50,.72,1.)*gy*Gk*1.10;gl=gl/(1.+.10*dot(gl,.33));'
    LS='L_(-6.5,-7.2,11.2,.40,7.)L_(-6.5,7.2,11.2,.40,7.)L_(5.4,-5.6,12.,.40,7.)L_(5.4,5.6,12.,.40,7.)L_(-14.5,0.,12.4,.40,7.)L_(-18.8,-10.8,11.5,.5,3.)L_(-18.8,10.8,11.5,.5,3.)L_(-10.2,-19.1,3.5,.5,3.)L_(-10.2,19.1,3.5,.5,3.)L_(.75,-21.6,11.5,.5,3.)L_(.75,21.6,11.5,.5,3.)'
    LT='float q0=round(p.x/7.);[unroll]for(int i=-2;i<=2;i++){float kx=q0+i;float yn=(((int)abs(kx))%2==0)?-2.8:2.8;L_(kx*7.,yn,3.55,.12,9.)}'
    for ad,isk in(('SL_Beton','Kabuk_Isik'),('SL_Zemin','Kabuk_Isik'),('SL_Beton_T','Tunel_Isik'),('SL_Zemin_T','Tunel_Isik'),('SL_Beton_S',None)):
        kt=ad[3:8];m=Mat('M_'+ad,'Materials',tangent_space_normal=True);s=m.n('TextureSample',texture=D[kt]);nt=m.n('TextureSample',texture=D[kt+'_N'],sampler_type=LIN);g=m.n('PixelNormalWS');vg=m.n('VertexNormalWS');lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
        m.cik(m.h('return s.rgb;',s=s),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.cik(m.h('return clamp(s.a,.16,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
        m.cik(m.h('float2 a=n.rg*2.-1.;return normalize(float3(a.x,a.y,sqrt(saturate(1.-dot(a,a)))));',n=nt),'MP_NORMAL')
        if isk: u1=m.n('TextureCoordinate',coordinate_index=1);L=m.n('TextureSample',texture=D[isk],sampler_type=LIN);mel.connect_material_expressions(u1,'',L,'UVs');lk=dict(l0=L)
        else: lk=dict(l0=m.n('VertexColor'))
        KON='l=pow(l/.30,1.38)*.245;l=l*'+('.68/(1.+.95*dot(l,.33));' if 'SL_' in ad else '1.15/(1.+1.1*dot(l,.33));') if ad[-2:] not in('_T','_S') else '';Lk='float3 l=l0.rgb;l=l*l*4.;'+KON if isk else 'float3 l=l0.rgb;l=l*l*4.;'
        gun=isk=='Kabuk_Isik'
        if gun: gt=m.n('TextureSample',texture=D['Kabuk_Gun'],sampler_type=LIN);mel.connect_material_expressions(u1,'',gt,'UVs');lk.update(gn=gt,Ac=par(m,'Ac',4,0.),Gs=par(m,'Gs',5,0.),Gk=par(m,'Gk',6,0.))
        Gc=1. if isk=='Tunel_Isik' or not isk else par(m,'Guc',0,1.);Gc=m.n('Constant',r=1.) if Gc==1. else Gc;m.cik(m.h('float3 p=lp*.01;float r=s.a;float c1=cos(-4.537856),s1=sin(-4.537856);float3 Nw=normalize(n);float3 N=float3(Nw.x*c1-Nw.y*s1,Nw.x*s1+Nw.y*c1,Nw.z);float3 Gw=normalize(vg);'+Lk+YAN+(LT if ad[-2:]=='_T' else '' if ad[-2:]=='_S' else LS)+'float gorel=1.+1.6*(dot(Nw,Gw)-1.)+.55*(Nw.z-Gw.z);float f=.04+.96*pow(1.-saturate(dot(-V,N)),5.)*(1.-r);float ort=dot(l,.33);float3 e=s.rgb*l*max(gorel,.2)*1.55+f*sp*float3(1.,.78,.52)*saturate(ort*5.+.15)+f*ort*.5*(1.-r);e*=Guc;'+(GUN+'e+=s.rgb*gl*max(gorel,.2)*1.55+f*float3(.50,.72,1.)*gy*Gk*.8*(1.-r);' if gun else '')+'return e*Nit.x;',s=(s,'RGBA'),n=g,vg=vg,lp=lp,wp=wp,cam=cam,Guc=Gc,mp=('Nit',),**lk),'MP_EMISSIVE_COLOR');m.bit()
    for ad in('SL_Esya','SL_Esya_T','SL_Esya_S'):
        gun=ad=='SL_Esya';m=Mat('M_'+ad,'Materials',two_sided=True);s=m.n('TextureSample',texture=D['Esya']);m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.cik(m.h('return clamp(s.a,.2,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION');uv=m.n('TextureCoordinate');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
        if ad[-2:]=='_T': u1=m.n('TextureCoordinate',coordinate_index=1);l0=m.n('TextureSample',texture=D['Tunel_Isik'],sampler_type=LIN);mel.connect_material_expressions(u1,'',l0,'UVs')
        else: l0=m.n('VertexColor')
        m.cik(m.h('float3 l=l0.rgb;l=max(l*l*4.,.045);'+('l=pow(l/.30,1.30)*.255;' if ad=='SL_Esya' else '')+'float2 t=uv*2048.;float lamba=step(1898.,t.x)*step(t.x,1962.)*step(610.,t.y)*step(t.y,674.);float f=.04+.5*pow(1.-abs(dot(normalize(wp-cam),normalize(vg))),4.);float3 e=s.rgb*l*1.55+f*dot(l,.33)*(1.-s.a)*.8;e=lerp(e*Guc,Renk*saturate(Guc*1.6-.18),lamba);'+('float3 p=lp*.01;float2 gn=float2(g1.x,1.-g1.y);'+GUN+'e+=s.rgb*gl*1.55*(1.-lamba)*step(.001,Ac);' if gun else '')+'return e*Nit.x;',**(dict(lp=m.n('LocalPosition'),g1=m.n('TextureCoordinate',coordinate_index=1),Ac=par(m,'Ac',4,0.),Gs=par(m,'Gs',5,0.),Gk=par(m,'Gk',6,0.)) if gun else {}),s=(s,'RGBA'),Guc=par(m,'Guc',0,1.),Renk=m.h('return float3(a,b,c);',a=par(m,'LR',1,5.5),b=par(m,'LG',2,4.4),c=par(m,'LB',3,2.9)),l0=l0,uv=uv,vg=vg,wp=wp,cam=cam,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    # dokunulan aletler: gerçek ışık (silonun lambaları, el feneri) + az çevre ışığı; fenerin camı yanınca parlar
    m=Mat('M_SL_Alet','Materials');s=m.n('TextureSample',texture=D['Alet']);uv=m.n('TextureCoordinate');nw=m.n('PixelNormalWS')
    m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('float mx=max(s.r,max(s.g,s.b)),mn=min(s.r,min(s.g,s.b));return smoothstep(.62,.30,s.a)*step(mx-mn,.08);',M1,s=(s,'RGBA')),'MP_METALLIC');m.cik(m.n('Constant',r=.45),'MP_SPECULAR');m.cik(m.h('return clamp(s.a,.22,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS')
    m.cik(m.h('float2 t=uv*1024.;float cam=step(123.,t.x)*step(t.x,185.)*step(377.,t.y)*step(t.y,439.);float3 e=s.rgb*float3(1.,.80,.56)*lerp(.09,.30,nw.z*.5+.5)*Guc;return lerp(e,float3(14.,10.6,6.4)*Cam+e*.4,cam)*Nit.x;',s=(s,'RGBA'),uv=uv,nw=nw,Guc=par(m,'Guc',0,1.),Cam=par(m,'Cam',1,0.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_SL_Uyan','Materials');s=m.n('TextureSample',texture=D['Uyan']);uv=m.n('TextureCoordinate');nw=m.n('PixelNormalWS')
    m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('float mx=max(s.r,max(s.g,s.b)),mn=min(s.r,min(s.g,s.b));return smoothstep(.62,.30,s.a)*step(mx-mn,.08);',M1,s=(s,'RGBA')),'MP_METALLIC');m.cik(m.n('Constant',r=.45),'MP_SPECULAR');m.cik(m.h('return clamp(s.a,.22,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS')
    m.cik(m.h('float2 t=uv*2048.;float cam=step(1759.,t.x)*step(t.x,1961.)*step(t.y,201.);float3 e=s.rgb*float3(1.,.80,.56)*lerp(.09,.30,nw.z*.5+.5)*Guc;return lerp(e,s.rgb*float3(13.,6.2,1.5)*Cam+e*.8,cam)*Nit.x;',s=(s,'RGBA'),uv=uv,nw=nw,Guc=par(m,'Guc',0,1.),Cam=par(m,'Cam',1,0.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    # lamba huzmesi: havadaki ince toz ışığı saçar; kenarı ve dibi yumuşak, yüzeye değdiği yerde erir
    m=Mat('M_SL_Huzme','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);uv=m.n('TextureCoordinate');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');df=m.n('DepthFade',fade_distance_default=140.)
    m.cik(m.h(GUR+'float3 V=wp-cam;float u=length(V);V/=u;float k=abs(dot(V,normalize(vg)));k=k*k*k;float3 p=wp*.0042+float3(t*.006,-t*.004,-t*.010);float g=.62+.55*q.b(p)+.35*q.b(p*3.1);float d=pow(saturate(1.-uv.y),1.35)*(.35+.65*smoothstep(0.,.05,uv.y))/(.55+uv.y*1.6);return float3(1.,.76,.48)*k*g*d*df*saturate(u*.004)*.34*Guc*Nit.x;',uv=uv,vg=vg,wp=wp,cam=cam,df=df,t=m.n('Time'),Guc=par(m,'Guc',0,1.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    # tepe kapağından inen gün huzmesi (yalnız açık şerit) ve üstteki gök
    # acil duşun suyu: aşağı akan ince teller; kenarda yoğun, ortada seyrek
    m=Mat('M_SL_Su','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);uv=m.n('TextureCoordinate');zt=m.n('Time');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    TEL='struct H{float h(float n){return frac(sin(n*127.1)*43758.5453);}float tel(float2 p,float n,float t){float k=floor(p.x*n);float a=h(k),b=h(k+17.3);float x=frac(p.x*n)-.5-(b-.5)*.5;float y=frac(p.y*(1.2+a)+t*(1.9+a*.8)+b*7.);return exp(-x*x*(60.+80.*a))*smoothstep(0.,.15,y)*smoothstep(1.,.55,y);}};H q;float w=q.tel(uv,22.,t)+q.tel(uv+.37,37.,t*1.1)*.7+q.tel(uv+.71,58.,t*.93)*.5;'
    m.cik(m.h(TEL+'return (float3(.30,.36,.40)*(.5+.6*saturate(w)))*Nit.x;',uv=uv,t=zt,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.cik(m.h(TEL+'float r=1.-abs(dot(normalize(wp-cam),normalize(vg)));return saturate(w*.42+.05+r*.10);',M1,uv=uv,t=zt,vg=vg,wp=wp,cam=cam),'MP_OPACITY');m.bit()
    m=Mat('M_SL_Gunes','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);uv=m.n('TextureCoordinate');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');df=m.n('DepthFade',fade_distance_default=220.)
    m.cik(m.h(GUR+'float3 V=wp-cam;float u=length(V);V/=u;float k=abs(dot(V,normalize(vg)));k=k*k;float yy=abs(sin(uv.x*6.2831853))*5.;float wy=Ac*5.2;float ser=smoothstep(wy+.25,wy-.25,yy);float3 p=wp*.0026+float3(t*.004,-t*.003,-t*.006);float g=.55+.6*q.b(p)+.45*q.b(p*2.7);float d=smoothstep(0.,.05,uv.y)*(1.-.75*uv.y);return float3(1.,.86,.62)*pow(k,1.6)*g*d*ser*df*saturate(u*.002)*Gs*.15*Nit.x;',uv=uv,vg=vg,wp=wp,cam=cam,df=df,t=m.n('Time'),Ac=par(m,'Ac',4,0.),Gs=par(m,'Gs',5,0.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_SL_Gok','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);wp=m.n('WorldPosition')
    m.cik(m.h(GUR+'float3 p=float3(wp.xy*.0011+float2(t*.012,t*.005),.3);float c=q.b(p)+.5*q.b(p*2.3)+.25*q.b(p*5.1);c=smoothstep(.55,1.15,c);float3 mavi=float3(.20,.42,.86)*2.6,bulut=float3(1.,.97,.92)*4.2,gri=float3(.55,.60,.66)*2.;return lerp(gri,lerp(mavi,bulut,c),Gs)*Pr*Nit.x;',wp=wp,t=m.n('Time'),Pr=par(m,'Pr',4,1.),Gs=par(m,'Gs',5,1.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    for ad in('SL_Beton_G','SL_Zemin_G','SL_Esya_G'):                     # dışarıda: üssün öbür betonlarıyla aynı kalıp
        kt=ad[3:].replace('_G','');m=Mat('M_'+ad,'Materials',two_sided=kt=='Esya');s=m.n('TextureSample',texture=D[kt]);nw=m.n('PixelNormalWS')
        m.cik(m.h('return s.rgb*.80;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return lerp(.5,.95,s.a);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.06),'MP_SPECULAR')
        if kt!='Esya': nt=m.n('TextureSample',texture=D[kt+'_N'],sampler_type=LIN);m.cik(m.h('float2 a=n.rg*2.-1.;return normalize(float3(a.x,a.y,sqrt(saturate(1.-dot(a,a)))));',n=nt),'MP_NORMAL')
        m.cik(m.h('float3 am=lerp(float3(.30,.40,.56),float3(.026,.036,.068),Safak.x)*(.42+.30*nw.z)*1.22+float3(.20,.18,.12)*(1.-nw.z)*.5*(1.-Safak.x);float ic=smoothstep(-20.,140.,lp.x);return s.rgb*.80*am*(1.-.50*ic)*Nit.x;',s=(s,'RGBA'),nw=nw,lp=m.n('LocalPosition'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Gol')
def _():
    # Göl (Tools/a9_dv_gol.py): kum, çamur ve ot kıyıya uzaklığa göre; su, sallanan bitki, bot izi, su halkası
    D={}
    for ad,b,al,sr in(('GolKum',1024,True,True),('GolCamur',1024,True,True),('GolDip',1024,True,True),('GolAg',1024,True,False),('GolBitki',2048,False,True),('GolIz',512,False,True)):
        t=iceri(P+'Kaynak_Varliklar/Paket/Dis/T_DV_%s.png'%ad,'Textures','T_DV_'+ad);kn=unreal.TextureAddress.TA_WRAP if al else unreal.TextureAddress.TA_CLAMP
        for k,v in dict(srgb=sr,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=al,max_texture_size=b,address_x=kn,address_y=kn).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad]=t
    GN_='float3 S=normalize(SunDir.xyz);float g=.42+.55*pow(saturate(dot(normalize(wp-cam),S)*.5+.5),3.);return (c*(am+float3(1.40,1.15,.62)*g*(1.-Safak.x)*(1.-.92*smoothstep(.30,.50,S.z)))*T+pus*(1.-T)*.92)*Nit.x;'
    m=Mat('M_DV_GolZemin','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1)
    def dok(t,b): u=m.n('TextureCoordinate',u_tiling=b,v_tiling=b);x=m.n('TextureSample',texture=t);mel.connect_material_expressions(u,'',x,'UVs');return x
    def kay(t,b,hx,hy): u=m.n('TextureCoordinate',u_tiling=b,v_tiling=b);w=m.n('Panner',speed_x=hx,speed_y=hy);mel.connect_material_expressions(u,'',w,'Coordinate');x=m.n('TextureSample',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);mel.connect_material_expressions(w,'',x,'UVs');return x
    k=m.h(GUR+'float a=q.b(lp*.0031),b=q.b(lp*.019),d=q.n(lp*.31),e=q.n(lp*.09);float3 ot=lerp(float3(.040,.078,.014),float3(.115,.155,.035),smoothstep(.32,.70,a*.55+b*.45));ot=lerp(ot,float3(.17,.15,.075),smoothstep(.60,.74,b)*.55);ot*=(.50+.75*d)*(.8+.4*e);float s=uv.x*40.-20.+2.2*(b-.5);float2 p=lp.xy*.01;float yol=(1.-smoothstep(1.2,3.4,abs(p.x-(48.5+max(0.,(-p.y-88.))*.0+max(0.,p.y-88.)*.45))+1.6*(b-.5)))*step(70.,p.y)*step(p.y,107.);float3 kum=lerp(k1.rgb,k2.rgb,.5)*1.02;float3 cam_=lerp(c1.rgb,c2.rgb,.4);float3 r=lerp(cam_,kum,smoothstep(.5,2.1,s));r*=lerp(.55,1.,smoothstep(-.1,.9,s));float dz=min(1.7,max(0.,-s)*.16);float3 dp=d1.rgb*1.15;float ag=min(a1.r,a2.r);dp*=1.+9.*max(ag-.09,0.)*smoothstep(.02,.18,dz)*exp(-dz*1.6)*(1.-Safak.x);r=lerp(r,dp,smoothstep(.05,-.5,s));r*=exp(-dz*float3(1.15,1.85,3.5));return lerp(r,ot,smoothstep(3.0,5.6,s+3.*(d-.5))*(1.-yol));',lp=lp,uv=u1,k1=dok(D['GolKum'],3.2),k2=dok(D['GolKum'],.83),c1=dok(D['GolCamur'],3.6),c2=dok(D['GolCamur'],.97),d1=dok(D['GolDip'],3.4),a1=kay(D['GolAg'],4.2,.013,.007),a2=kay(D['GolAg'],3.1,-.010,.011),mp=('Safak',))
    m.cik(m.h(HAVA.replace('nw.z','1.')+'return c*T;',c=k,wp=wp,cam=cam),'MP_BASE_COLOR');m.cik(m.h('float s=uv.x*40.-20.;return lerp(.35,1.,smoothstep(.1,1.4,s));',M1,uv=u1),'MP_ROUGHNESS');m.cik(m.h('float s=uv.x*40.-20.;return lerp(.35,0.,smoothstep(.1,1.4,s));',M1,uv=u1),'MP_SPECULAR')
    m.cik(m.h(HAVA.replace('nw.z','1.')+'am=lerp(am,float3(.030,.040,.070),Safak.x);'+GN_,c=k,wp=wp,cam=cam,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('return step(frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584)))),1.-smoothstep(.05,.95,1.-uv.y));',M1,uv=u1),'MP_OPACITY_MASK');m.bit()   # içe aktarırken v ters döner
    # su: gök, bulut, ağaç çizgisi ve roket dalgalı yüzeyde yansır (yansıma formülle; ekran yansıması yok). Isı alan koyu lagün suyu.
    SUK=GUR+"""float c0=cos(-4.537856),s0=sin(-4.537856);float2 p=lp.xy*.01;float uz=length(wp-cam)*.01;float tt=Time;float son=1./(1.+uz*uz*.0012);
float2 h=0.;float2 yn[5]={float2(.86,.51),float2(.35,.94),float2(-.52,.85),float2(.97,-.24),float2(.10,-.99)};float dl[5]={2.7,1.45,.83,.52,.33};float ge[5]={.010,.011,.013,.013,.012};
[unroll]for(int i=0;i<5;i++){float k=6.2832/dl[i];float w=sqrt(9.81*k);float f=dot(p,yn[i])*k-w*tt*.55+q.n(float3(p*.35,i*7.))*5.;h+=yn[i]*cos(f)*ge[i]*(i>2?son:1.);}
float esinti=smoothstep(.35,.75,q.b(float3(p*.045+float2(tt*.03,tt*.012),2.)));h*=.35+1.5*esinti;
float3 Nl=normalize(float3(-h,1.));float3 Vw=normalize(wp-cam);float3 V=float3(Vw.x*c0-Vw.y*s0,Vw.x*s0+Vw.y*c0,Vw.z);float3 R=reflect(V,Nl);R.z=abs(R.z)+.004;"""
    globals()['SUK_']=SUK
    m=Mat('M_DV_GolSu','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
    m.cik(m.h(SUK+"""float3 Rf=R;float3 gk=lerp(float3(.72,.80,.92),float3(.16,.30,.62),pow(saturate(Rf.z),.55));gk=lerp(gk,float3(.030,.036,.070),Safak.x);
float2 b0=R.xy/max(R.z,.03);float bl=smoothstep(.50,.72,q.b(float3(b0*.55+float2(tt*.004,0.),4.)))*smoothstep(.03,.16,R.z);gk=lerp(gk,float3(.92,.93,.95)*lerp(1.,.05,Safak.x),bl*.75);
float az=atan2(R.y,R.x);float ag=.045+.05*q.n(float3(az*22.,1.,1.))+.05*q.n(float3(az*7.,3.,1.));float3 yes=float3(.045,.065,.022)*lerp(1.,.06,Safak.x);gk=lerp(yes,gk,smoothstep(ag-.012,ag+.012,R.z));
float2 ro=float2(330.,.3)-p;float2 rd=normalize(R.xy);float t0=dot(ro,rd);float yan=ro.x*rd.y-ro.y*rd.x;float yk=t0*R.z/max(length(R.xy),.01);if(t0>0.){float w=5.2;float ic=smoothstep(w,w-1.2,abs(yan))*step(12.,yk)*smoothstep(121.,117.,yk);float3 rk=float3(.80,.80,.78);rk*=(yk>52.&&yk<57.)||(yk>80.&&yk<83.)?.12:1.;gk=lerp(gk,rk*lerp(1.,.8,Safak.x),ic*.9);float ku=smoothstep(4.6,3.6,abs(yan-14.))*step(12.,yk)*step(yk,128.);gk=lerp(gk,float3(.34,.10,.06),ku*.55);}
float fz=.02+.98*pow(1.-saturate(dot(-V,Nl)),5.);float3 Sw=normalize(SunDir.xyz);float3 S=float3(Sw.x*c0-Sw.y*s0,Sw.x*s0+Sw.y*c0,Sw.z);float pr=pow(saturate(dot(R,S)),1400.)*2.2*(1.-Safak.x);
float d9=uv.x*2.1-.4;float kp=smoothstep(.09,.0,abs(d9-.012-.010*sin(tt*.9+p.x*2.)))*smoothstep(.52,.70,q.n(float3(p*9.,tt*.10))*.6+q.n(float3(p*2.2,3.))*.5);float3 govde=lerp(float3(.075,.048,.014),float3(.024,.036,.018),smoothstep(.2,1.3,d9))*lerp(1.25,.05,Safak.x);float d=uv.x*2.1-.4;float em=1.-exp(-max(d,0.)*1.05);float op=max(max(em*.96,fz),kp*.8);float3 su9=(govde*em*(1.-fz)+gk*fz+pr*float3(1.,.9,.7)*fz*6.)/max(op,.05);return lerp(su9,float3(.70,.70,.64)*lerp(1.,.06,Safak.x),kp*.8)*Nit.x;""",lp=lp,wp=wp,cam=cam,uv=u1,Time=tm,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h(SUK+'float fz=.02+.98*pow(1.-saturate(dot(-V,Nl)),5.);float d=uv.x*2.1-.4;float kp=smoothstep(.09,.0,abs(d-.012-.010*sin(tt*.9+p.x*2.)))*smoothstep(.52,.70,q.n(float3(p*9.,tt*.10))*.6+q.n(float3(p*2.2,3.))*.5);return max(max((1.-exp(-max(d,0.)*1.05))*.96,fz)*smoothstep(-.03,.05,d+.02*sin(tt*.9+p.x*2.)),kp*.8);',M1,lp=lp,wp=wp,cam=cam,uv=u1,Time=tm),'MP_OPACITY');m.bit()
    YAP='float3 nw=float3(0.,0.,1.);'+HAVA+'float l0=dot(s.rgb,float3(.3,.59,.11));float3 c=max(lerp(l0.xxx,s.rgb,1.12),0.)*.90;am=lerp(float3(.34,.42,.55),float3(.030,.040,.070),Safak.x);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.40+.30*pow(saturate(dot(V,S)*.5+.5),2.);float3 e=c*am+c*float3(1.30,1.08,.72)*g*(1.-Safak.x);return (e*T+pus*(1.-T)*.92)*Nit.x;'
    m=Mat('M_DV_GolBitki','Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=D['GolBitki']);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.h('return s.rgb*0.;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.25;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h(YAP,s=(s,'RGBA'),wp=wp,cam=cam,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float h=uv.x;float f=uv.y*6.2832;float a=26.*h*h/(1.+2.6*h*h);float r=.55+.45*sin(Time*.31+wp.x*.0006);return float3((sin(Time*1.35+f+wp.x*.004)+.45*sin(Time*2.9+f*2.3))*a*r,(.7*sin(Time*1.1+f*1.7+wp.y*.004))*a*r,0.);',uv=u1,wp=wp,Time=tm),'MP_WORLD_POSITION_OFFSET');m.bit()
    m=Mat('M_DV_GolIz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT);s=m.n('TextureSample',texture=D['GolIz']);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    m.cik(m.h(YAP.replace('*.90;','*1.25;'),s=(s,'RGBA'),wp=wp,cam=cam,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR');m.cik(m.h('return s.a*.85*(1.-smoothstep(1800.,3200.,length(wp-cam)));',M1,s=(s,'RGBA'),wp=wp,cam=cam),'MP_OPACITY');m.bit()
    m=Mat('M_DV_Halka','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT);uv=m.n('TextureCoordinate');y=m.n('ScalarParameter',parameter_name='Yas',default_value=0.,use_custom_primitive_data=True,primitive_data_index=0)
    m.cik(m.h('return lerp(float3(.62,.70,.80),float3(.03,.035,.06),Safak.x)*Nit.x;',mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.cik(m.h('float r=length(uv*2.-1.);float o=0.;[unroll]for(int i=0;i<3;i++){float c=y*(1.-.24*i);float w=.030+.03*y;o+=exp(-pow((r-c)/w,2.))*(1.-.3*i);}return saturate(o*.42*(1.-y)*(1.-y)*smoothstep(1.,.92,r));',M1,uv=uv,y=y),'MP_OPACITY');m.bit()
@adim('Gok ve canli')
def _():
    t=iceri(P+'Kaynak_Varliklar/Paket/Dis/T_DV_Bulut.png','Textures','T_DV_Bulut')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);TR=dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True)
    par=lambda m,ad,i,d=1.:m.n('ScalarParameter',parameter_name=ad,default_value=d,use_custom_primitive_data=True,primitive_data_index=i)
    m=Mat('M_DV_Bulut','Materials',blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,**TR);s=m.n('TextureSample',texture=t);m.cik(m.h('float3 gun=float3(1.10,1.10,1.12),aks=lerp(float3(.62,.34,.24),float3(.070,.064,.095),smoothstep(.45,1.,Safak.x));return s.rgb*lerp(gun,aks,smoothstep(0.,.45,Safak.x))*Nit.x;',s=(s,'RGBA'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.cik(m.h('return s.a*o*.96;',M1,s=(s,'RGBA'),o=par(m,'Ortu',0)),'MP_OPACITY');m.bit()
    # martı: uv.x kanat payı, uv.y renk; çırpma kanat ucunda en büyük
    m=Mat('M_DV_Marti','Materials',**TR);uv=m.n('TextureCoordinate');nw=m.n('VertexNormalWS');m.cik(m.h('float3 c=uv.y>.9?float3(.03,.03,.035):uv.y>.7?float3(.55,.34,.05):uv.y>.4?float3(.33,.35,.38):float3(.78,.79,.78);float b=.62+.38*abs(nw.z);return c*b*float3(1.05,1.02,.98)*Nit.x;',uv=uv,nw=nw,mp=('Nit',)),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float f=sin(t*17.+z*6.28)*g;return float3(0.,0.,(f*.60+.14)*pow(uv.x,1.3)*44.);',uv=uv,t=m.n('Time'),z=par(m,'Evre',0,0.),g=par(m,'Cirp',1,1.)),'MP_WORLD_POSITION_OFFSET');m.bit()
    # güneş huzmesinde uçuşan toz: yalnız güneşin girdiği yerde parlar
    m=Mat('M_DV_Toz','Materials',blend_mode=unreal.BlendMode.BLEND_ADDITIVE,**TR);uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1);lp=m.n('LocalPosition')
    m.cik(m.h('float3 V=normalize(cam-wp);float3 R=normalize(cross(float3(0.,0.,1.),V));float3 U=cross(V,R);float b=.16+.42*r.x*r.x;float3 k=float3(sin(t*.21+r.x*40.)+.5*sin(t*.53+r.y*31.),cos(t*.17+r.y*37.),.6*sin(t*.13+r.x*r.y*90.))*22.;return k+(R*(uv.x-.5)+U*(uv.y-.5))*2.*b;',uv=uv,r=u1,t=m.n('Time'),cam=m.n('CameraPositionWS'),wp=m.n('WorldPosition')),'MP_WORLD_POSITION_OFFSET')
    m.cik(m.h('float3 p=lp*.01;float3 S=float3(.6917,-.6917,.2079);float q=1.;if(p.x<0.){float a=-p.x/S.x;float2 h=float2(p.y+S.y*a,p.z+S.z*a);q=smoothstep(.1,-.1,abs(h.x-.15)-3.8)*smoothstep(.1,-.1,h.y-4.55);}float d=length(uv-.5)*2.;float pr=.35+.65*pow(.5+.5*sin(t*(.7+r.y)+r.x*50.),3.);return float3(1.,.84,.58)*saturate(1.-d*d)*q*pr*G*1.5*Nit.x/max(A,.1);',uv=uv,r=u1,lp=lp,t=m.n('Time'),A=par(m,'Ac',0),G=par(m,'Gun',2),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
CEV_='float3 V=normalize(wp-cam);float3 R=reflect(V,normalize(nw));float3 gk=lerp(float3(.72,.80,.92),float3(.16,.30,.62),pow(saturate(R.z),.55));gk=lerp(gk,float3(.030,.036,.070),Safak.x);float3 yr=lerp(float3(.10,.13,.045),float3(.012,.014,.016),Safak.x);float3 cv=lerp(yr,gk,smoothstep(-.06,.05,R.z));float fz=pow(1.-saturate(dot(-V,normalize(nw))),5.);'
@adim('Bakim hangari')
def _():
    # HANGAR B (Tools/a9_bh_hangar.py, a9_bh_pisir.py): önceden hesaplı iki ışık, gün (rgb) ve asılı lambalar (alfa); zeminde kapının, pencerelerin ve ışıklığın yansıması. Bina 170 derece dönüktür.
    D={};KS=P+'Kaynak_Varliklar/Paket/Hangar/';LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;TC=unreal.TextureCompressionSettings
    for ad,b,sr,al in(('Sac',1024,True,False),('Sac_N',1024,False,True),('Esya',2048,True,False),('Isik',2048,False,False)):
        t=iceri(KS+'T_BH_%s.png'%ad,'Textures','T_BH_'+ad);kn=unreal.TextureAddress.TA_WRAP if 'Sac' in ad else unreal.TextureAddress.TA_CLAMP
        for k,v in dict(srgb=sr,compression_settings=TC.TC_DEFAULT if ad=='Sac' else TC.TC_BC7,compression_no_alpha=al,max_texture_size=b,address_x=kn,address_y=kn).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad]=t
    for ad in('Zemin','Zemin_N','Beton','Beton_N'): D[ad]=eal.load_asset(G+'Textures/T_SL_'+ad)
    ISI='float3 lg=gunI.rgb;lg=lg*lg*4.*lerp(float3(.44,.42,.39),float3(.012,.015,.024),Safak.x);float ll=gunI.a*gunI.a*4.*lerp(.75,1.25,Safak.x);float3 l=lg+ll*float3(1.,.80,.54);'
    for ad,kt in(('BH_Zemin','Zemin'),('BH_Blok','Beton'),('BH_Sac','Sac')):
        m=Mat('M_'+ad,'Materials',tangent_space_normal=True);s=m.n('TextureSample',texture=D[kt]);nt=m.n('TextureSample',texture=D[kt+'_N'],sampler_type=LIN);g=m.n('PixelNormalWS');vg=m.n('VertexNormalWS');lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);L=m.n('TextureSample',texture=D['Isik'],sampler_type=LIN);mel.connect_material_expressions(u1,'',L,'UVs')
        m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.cik(m.h('return clamp(s.a,.16,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
        m.cik(m.h('float2 a=n.rg*2.-1.;return normalize(float3(a.x,a.y,sqrt(saturate(1.-dot(a,a)))));',n=nt),'MP_NORMAL')
        yan="float3 p=lp*.01;float r=s.a;float c1=cos(-2.9670597),s1=sin(-2.9670597);float3 Vw=normalize(wp-cam);float3 V=float3(Vw.x*c1-Vw.y*s1,Vw.x*s1+Vw.y*c1,Vw.z);float3 Nn=normalize(n);float3 Nl=float3(Nn.x*c1-Nn.y*s1,Nn.x*s1+Nn.y*c1,Nn.z);float3 R=reflect(V,Nl);float gc=lerp(1.,.05,Safak.x);float3 yn=0.;float so=.08+r*r*1.6;if(R.x>.02){float t=(19.6-p.x)/R.x;float3 h=p+R*t;float e=so*t*.5+.05;yn+=float3(.86,.93,1.)*1.5*gc*smoothstep(e,-e,abs(h.y)-7.)*smoothstep(-e,e,h.z)*smoothstep(e,-e,h.z-8.);}if(R.z>.02){float t=(12.6-p.z)/R.z;float3 h=p+R*t;float e=so*t*.5+.05;yn+=float3(.80,.90,1.)*1.7*gc*smoothstep(e,-e,abs(abs(h.y)-4.3)-1.3)*step(abs(h.x),20.);}{float sy=R.y>0.?1.:-1.;float t=(14.*sy-p.y)/(abs(R.y)<.02?.02*sy:R.y);float3 h=p+R*t;float e=so*t*.5+.05;yn+=float3(.80,.90,1.)*1.6*gc*smoothstep(e,-e,abs(h.z-7.8)-.9)*step(abs(h.x),20.);}" if kt=='Zemin' else ''
        m.cik(m.h(ISI+yan+'float3 Nw=normalize(n);float3 Gw=normalize(vg);float gorel=1.+1.4*(dot(Nw,Gw)-1.)+.45*(Nw.z-Gw.z);float3 e=s.rgb*l*max(gorel,.2)*1.55;'+('float f=.03+.97*pow(1.-saturate(dot(-V,Nl)),5.);e+=yn*f*(1.-r)*(1.-r);' if yan else '')+'return e*Nit.x;',s=(s,'RGBA'),n=g,vg=vg,lp=lp,wp=wp,cam=cam,gunI=(L,'RGBA'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_BH_Esya','Materials');s=m.n('TextureSample',texture=D['Esya']);uv=m.n('TextureCoordinate');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');vc=m.n('VertexColor')
    m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.cik(m.h('return clamp(s.a,.2,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
    m.cik(m.h(ISI.replace('gunI.rgb','vk.rgb').replace('gunI.a','va')+'float2 t=uv*2048.;float k=step(254.,t.y)*step(t.y,316.);float lamba=k*step(1773.,t.x)*step(t.x,1835.);float gok=k*step(1837.,t.x)*step(t.x,1900.);l=max(l,.02);float fz=.04+.5*pow(1.-abs(dot(normalize(wp-cam),normalize(vg))),4.);float3 e=s.rgb*l*1.55+fz*dot(l,.33)*(1.-s.a)*.8;e=lerp(e,float3(5.4,4.5,3.1)*lerp(.8,1.,Safak.x),lamba);e=lerp(e,float3(.80,.90,1.02)*lerp(1.35,.05,Safak.x),gok);return e*Nit.x;',s=(s,'RGBA'),uv=uv,vg=vg,wp=wp,cam=cam,vk=vc,va=(vc,'A'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    for ad,kt in(('BH_SacD','Sac'),('BH_EsyaD','Esya'),('BH_ZeminD','Zemin')):       # dışarıda: üssün öbür yapılarıyla aynı ışık
        m=Mat('M_'+ad,'Materials',two_sided=kt=='Esya');s=m.n('TextureSample',texture=D[kt]);nw=m.n('PixelNormalWS');m.cik(m.h('return s.rgb*%s;'%('.95' if kt=='Sac' else '.8'),s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return lerp(.45,.95,s.a);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.10),'MP_SPECULAR')
        if kt!='Esya': nt=m.n('TextureSample',texture=D[kt+'_N'],sampler_type=LIN);m.cik(m.h('float2 a=n.rg*2.-1.;return normalize(float3(a.x,a.y,sqrt(saturate(1.-dot(a,a)))));',n=nt),'MP_NORMAL')
        m.cik(m.h('float3 am=lerp(float3(.30,.40,.56),float3(.026,.036,.068),Safak.x)*(.42+.30*nw.z)*1.22+float3(.20,.18,.12)*(1.-nw.z)*.5*(1.-Safak.x);return s.rgb*.85*am*Nit.x;',s=(s,'RGBA'),nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    # yük asansörünün kuyusu: beton akar, sekiz metrede bir duvar lambası geçer (0: yükseklik, m)
    # ÜSSÜN ODALARI (Tools/a9_ao_oda.py, a9_ym_yemek.py; ışık a9_oda_pisir.py): ışık haritasında gün (rgb) ve floresan (alfa); dokunun alfası 40/255 altında kendi ışığı, 60-67 parlak çelik.
    # Yansıma hesabı ucuzdur: bakışın yansıdığı yön pencereye giderse gök, tavana giderse odanın ışığı görünür. Yon: pencere duvarının dünya yönü (260 - oda dönüklüğü).
    for kod,kls,yon,met in(('AO','Atesleme',282.2,0.),('YM','Yemekhane',260.,1.),('YK','Yatakhane',260.,0.),('MH','Garaj',350.,1.),('OF','Arsiv',80.,0.),('LB','Lobi',350.,0.),('BA','Bar',80.,0.),('EI','EvIci',350.,0.),('EU','EvUst',350.,0.),('LN','Lokanta',260.,0.),('EL','Elektrik',260.,0.),('BI','Bilgisayar',80.,0.),('LA','Laboratuvar',350.,0.)):
        if not __import__('os').path.exists(P+'Kaynak_Varliklar/Paket/%s/T_%s_Isik.png'%(kls,kod)): unreal.log_warning('[A9] ISIK PISMEDI '+kod);continue      # ışığı hesaplanmamış oda kurulmaz
        D2={}
        for ad,b,sr in(('Esya',4096,True),('Isik',2048,False)):
            t=iceri(P+'Kaynak_Varliklar/Paket/%s/T_%s_%s.png'%(kls,kod,ad),'Textures','T_%s_%s'%(kod,ad))
            for k,v in dict(srgb=sr,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
            eal.save_loaded_asset(t);D2[ad]=t
        wx,wy=__import__('math').cos(__import__('math').radians(yon)),__import__('math').sin(__import__('math').radians(yon))
        m=Mat('M_%s_Esya'%kod,'Materials');s=m.n('TextureSample',texture=D2['Esya']);u1=m.n('TextureCoordinate',coordinate_index=1);L=m.n('TextureSample',texture=D2['Isik'],sampler_type=LIN);mel.connect_material_expressions(u1,'',L,'UVs');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
        m.cik(m.h('return s.a<.18?0.:s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.3),'MP_SPECULAR');m.cik(m.h('return s.a<.18?.35:clamp(s.a,.25,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
        m.cik(m.h('float gun=lerp(1.,.03,Safak.x);float3 lg=vk.rgb;lg=lg*lg*4.*lerp(float3(.50,.48,.45),float3(.012,.015,.024),Safak.x);float3 l=max(lg+va*va*4.*lerp(1.10,1.30,Safak.x)*float3(1.,.95,.84),.012)*%.2f;float3 V=normalize(wp-cam);float3 N=normalize(vg);float3 R=reflect(V,N);float nv=saturate(-dot(V,N));float met=%.1f*step(.225,s.a)*step(s.a,.268);float r=saturate(s.a);float g=(1.-r)*(1.-r);'%(dict(EI=2.1,EU=2.0).get(kod,1.),met)
            +('float pen=0.*' if kod in('EL','BI') else 'float pen=')+'smoothstep(.05,.30,dot(R.xy,float2(%.5f,%.5f)))*(1.-smoothstep(.30,.55,abs(R.z-.12)))*(.55+.45*smoothstep(.35,.65,abs(frac(atan2(R.y,R.x)*2.9)-.5)*2.));float3 cev=l*lerp(.55,1.25,saturate(R.z*.5+.5))+pen*gun*float3(.80,.92,1.08)*.95;'%(wx,wy)
            +'float F=lerp(.04,.62,met);F+=(1.-F)*pow(1.-nv,5.);float3 e=s.rgb*l*1.55*(1.-.72*met)+cev*F*g*lerp(1.,s.rgb*1.15,met)*1.35;float p=1.-smoothstep(.10,.19,s.a);e=lerp(e,s.rgb*lerp(2.4,1.9,Safak.x),p);return e*Nit.x;',s=(s,'RGBA'),vg=vg,wp=wp,cam=cam,vk=L,va=(L,'A'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    # OSİLOSKOBUN İZİ (A9ExpeditionShop.cpp): 10 x 8 bölme. 4: uç (0 DC bara, 1 400 Hz, 2 darbe dizisi, 3 kalp, 9 boş), 5: nabız, 6: vuruş sayacı, 7: saat. P31 fosforu: yeşil, kısa iz bırakır.
    pr_=lambda m,ad,i,d=0.:m.n('ScalarParameter',parameter_name=ad,default_value=d,use_custom_primitive_data=True,primitive_data_index=i)
    m=Mat('M_EL_Iz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);m.cik(m.h("""struct S{
 float g(float x,float o,float w){float a=(x-o)/w;return exp(-a*a);}
 float kalp(float f){f=frac(f);return .22*g(f,.18,.028)-.18*g(f,.285,.010)+2.3*g(f,.305,.011)-.42*g(f,.330,.012)+.42*g(f,.56,.050);}
 float bit(float n){return step(.5,frac(sin(n*12.9898)*43758.5453));}
};S f;float2 p=float2(uv.x*10.,(.5-uv.y)*8.);float2 a=abs(frac(p-.5)-.5);float2 w=fwidth(p)*.9+.012;
float iz=max(1.-smoothstep(0.,w.x,a.x),1.-smoothstep(0.,w.y,a.y));float2 b=abs(frac(p*5.-.5)-.5)/5.;iz=max(iz,max((1.-smoothstep(0.,w.x,b.x))*step(abs(p.y),.09),(1.-smoothstep(0.,w.y,b.y))*step(abs(p.x-5.),.09)));
float k=smoothstep(0.,.35,p.x)*smoothstep(10.,9.65,p.x);float y=0.,y1=0.,e=.012,g=1.;float n=floor(t*4.);
if(s<.5){y=2.81+.05*abs(sin(p.x*5.65+t*31.))-.025;y1=2.81+.05*abs(sin((p.x+e)*5.65+t*31.))-.025;y-=2.;y1-=2.;}
else if(s<1.5){y=3.25*sin(6.28318*p.x*.2);y1=3.25*sin(6.28318*(p.x+e)*.2);}
else if(s<2.5){float q=p.x+.35;float u=q-floor(q);float c0=f.bit(floor(q)+n*17.),c1=f.bit(floor(q)-1.+n*17.);float r=smoothstep(0.,.06,u);y=lerp(c1,c0,r)*2.5-.6;q+=e;u=q-floor(q);c0=f.bit(floor(q)+n*17.);c1=f.bit(floor(q)-1.+n*17.);y1=lerp(c1,c0,smoothstep(0.,.06,u))*2.5-.6;}
else{float x0=frac(t*.5)*10.;float d=x0-p.x;d=d<0.?d+10.:d;float ago=d*.2;y=f.kalp(v-ago*bpm/60.)-.5;y1=f.kalp(v-(ago-e*.2)*bpm/60.)-.5;g=exp(-ago*1.5)*1.25+2.*exp(-ago*60.);}
float eg=(y1-y)/e;float d1=abs(p.y-y)/sqrt(1.+eg*eg);float2 fw=fwidth(p);float kl=max(.045,fw.y*.8);float L=(exp(-d1*d1/(kl*kl))+.20*exp(-d1*d1/.10))*k*g*lerp(1.,.55,saturate(abs(eg)*.10));
float d2=abs(p.y+3.);L+=(exp(-d2*d2/(kl*kl))+.12*exp(-d2*d2/.06))*k*.55;if(s>8.)L=0.;
float2 kose=abs(uv-.5)*2.;float gol=1.-.45*pow(max(kose.x,kose.y),6.);
return (float3(.010,.026,.016)+iz*float3(.020,.060,.034)+L*float3(.22,1.25,.42)*1.5)*gol*Nit.x;""",uv=m.n('TextureCoordinate'),s=pr_(m,'Uc',4),bpm=pr_(m,'Nabiz',5,64.),v=pr_(m,'Vurus',6),t=pr_(m,'Saat',7),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    # bant makarası ve saat kolları: resmin kendisi; 0: odanın ışığı
    t=iceri(P+'Kaynak_Varliklar/Paket/Bilgisayar/T_BI_Makara.png','Textures','T_BI_Makara');[t.set_editor_property(k,v) for k,v in dict(address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items()];eal.save_loaded_asset(t)
    m=Mat('M_BI_Makara','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);m.cik(m.h('return s.rgb*Guc*Nit.x;',s=(m.n('TextureSample',texture=t),'RGBA'),Guc=pr_(m,'Guc',0,.62),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    t=iceri(P+'Kaynak_Varliklar/Paket/Laboratuvar/T_LA_Terazi.png','Textures','T_LA_Terazi');[t.set_editor_property(k,v) for k,v in dict(address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items()];eal.save_loaded_asset(t)
    m=Mat('M_LA_Terazi','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);m.cik(m.h('return s.rgb*Guc*Nit.x;',s=(m.n('TextureSample',texture=t),'RGBA'),Guc=pr_(m,'Guc',0,.62),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_EL_Ibre','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);m.cik(m.h('return float3(.085,.012,.010)*Nit.x;',mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    # Çalışan radyo ve televizyon (Tools/a9_md_alici.py, A9MediaSet): gövde odanın ışığını sabit veriden alır (0), kadranın lambası 1; ekran: 0 güç, 1 resim, 2 sinyal
    D3={}
    par=lambda m,ad,i,d=1.:m.n('ScalarParameter',parameter_name=ad,default_value=d,use_custom_primitive_data=True,primitive_data_index=i)
    for ad,b in(('Kasa',2048),('Kare',1024),('Gazete',2048),('Plaka',2048),('Teyp',1024),('Dosya',1024)):
        t=iceri(P+'Kaynak_Varliklar/Paket/Medya/T_MD_%s.png'%ad,'Textures','T_MD_'+ad)
        for k,v in dict(srgb=True,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D3[ad]=t
    t=iceri(P+'Kaynak_Varliklar/Paket/Medya/T_MD_Film.png','Textures','T_MD_Film')                                        # film şeritleri: Tools/a9_md_film.py; tek kanal, 4 bit
    for k,v in dict(srgb=False,compression_settings=TC.TC_ALPHA,max_texture_size=4096,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);D3['Film']=t
    for tur in('Kasa','Gazete','Plaka','Teyp','Dosya'):
        m=Mat('M_MD_'+tur,'Materials');s=m.n('TextureSample',texture=D3[tur]);vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
        m.cik(m.h('return s.a<.18?s.rgb*.25:s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.cik(m.h('return s.a<.18?.3:clamp(s.a,.22,1.);',M1,s=(s,'RGBA')),'MP_ROUGHNESS')
        m.cik(m.h('float3 V=normalize(wp-cam);float3 N=normalize(vg);float3 R=reflect(V,N);float nv=saturate(-dot(V,N));float r=saturate(s.a);float g=(1.-r)*(1.-r);float l=(.30+.20*N.z+.10*saturate(dot(N,normalize(float3(.5,-.4,.3)))))*Guc;float F=.05+.6*pow(1.-nv,5.);float3 e=s.rgb*l*1.55+F*g*Guc*lerp(.10,.50,saturate(R.z*.5+.5));float p=1.-smoothstep(.10,.18,s.a);e=lerp(e,s.rgb*(l*.9+Isik*float3(2.3,1.75,1.05)),p);return e*Nit.x;',s=(s,'RGBA'),vg=vg,wp=wp,cam=cam,Guc=par(m,'Guc',0,1.),Isik=par(m,'Isik',1,0.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_MD_Ekran','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);uv=m.n('TextureCoordinate');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    m.cik(m.h('float t=frac(T/64.)*64.;float2 u=uv;float zayif=1.-saturate(Sinyal);u.y=frac(u.y+zayif*(.10*sin(t*1.3)+.05*sin(t*7.1)));u.x+=zayif*.020*sin(u.y*37.+t*11.)+.0012*sin(u.y*210.+t*5.);u=clamp(u,.004,.996);float n=floor(Resim+.5);float2 k=(u+float2(frac(n*.5)*2.,floor(n*.5)))*.5;float a=dot(Kare.SampleGrad(View.MaterialTextureBilinearClampedSampler,k,ddx(uv)*.5,ddy(uv)*.5).rgb,.3333);if(n>9.5){float fz=T/10.;float fi=(n-10.)*80.+min(floor(frac(fz)*80.),79.);float2 fk=float2(fmod(fi,25.),floor(fi/25.))*float2(160.,120.);float2 fp=clamp(u*float2(160.,120.)+float2(0.,.6*sin(floor(T*8.)*2.4)),.6,float2(159.4,119.4));a=Film.SampleLevel(View.MaterialTextureBilinearClampedSampler,(fk+fp)/float2(4096.,2048.),0).r;a*=a;}float2 h=floor(uv*float2(300.,226.));float c=frac(sin(dot(h+floor(t*24.)*float2(3.7,9.1),float2(12.9898,78.233)))*43758.5453);float s=lerp(c*.85,a*1.05+(c-.5)*.11,saturate(Sinyal*1.15));s*=.86+.14*sin(uv.y*226.*6.2832);s*=1.+.05*sin(t*50.)+.10*smoothstep(.12,0.,abs(frac(uv.y-t*.11)-.5));float2 q=abs(uv-.5)*2.;s*=1.-.45*pow(saturate(dot(q,q)*.5),2.);float ac=saturate(Acik*1.35-.35);s*=smoothstep(0.,.03,ac*.52-abs(uv.y-.5))*(1.+5.*(1.-ac)*step(.001,ac));float3 V=normalize(wp-cam);float3 N=normalize(vg);float3 R=reflect(V,N);float F=.04+.6*pow(1.-saturate(-dot(V,N)),5.);float3 cam_=float3(.018,.021,.020)+F*lerp(.10,.55,smoothstep(.0,.6,R.z));return (cam_+s*float3(.80,.93,1.10)*1.75)*Nit.x;',uv=uv,vg=vg,wp=wp,cam=cam,T=m.n('Time'),Kare=m.n('TextureObject',texture=D3['Kare'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),Film=m.n('TextureObject',texture=D3['Film'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_ALPHA),Acik=par(m,'Acik',0,0.),Resim=par(m,'Resim',1,0.),Sinyal=par(m,'Sinyal',2,0.),mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_BH_Kuyu','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);uv=m.n('TextureCoordinate');kay=m.n('ScalarParameter',parameter_name='Kay',default_value=0.,use_custom_primitive_data=True,primitive_data_index=0);k2=m.h('return float2(uv.x,uv.y+k*.25);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv,k=kay);s=m.n('TextureSample',texture=D['Beton']);mel.connect_material_expressions(k2,'',s,'UVs')
    m.cik(m.h('float z=uv.y*4.+k;float d=abs(frac(z/8.)-.5)*8.;float lm=exp(-d*d*.9);float cz=step(frac(z/4.),.012);return s.rgb*(float3(.050,.045,.036)+float3(1.,.78,.50)*lm*.42)*(1.-.6*cz)*Nit.x;',s=(s,'RGBA'),uv=uv,k=kay,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    # kapıdan giren tozlu güneş: dikey perdeler; yandan bakınca silinir, zemine ve kapıya doğru yumuşar
    m=Mat('M_BH_Huzme','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);uv=m.n('TextureCoordinate');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');df=m.n('DepthFade',fade_distance_default=160.)
    m.cik(m.h(GUR+'float3 V=wp-cam;float u=length(V);V/=u;float k=abs(dot(V,normalize(vg)));k=smoothstep(.05,.55,k);float3 q0=wp*.0030+float3(t*.008,-t*.006,-t*.010);float g=.55+.60*q.b(q0)+.40*q.b(q0*3.3);float d=smoothstep(0.,.05,uv.x)*pow(saturate(1.-uv.x),.8)*smoothstep(0.,.16,uv.y)*smoothstep(1.02,.80,uv.y);return float3(1.,.84,.58)*k*g*d*df*saturate(u*.003)*.034*(1.-Safak.x)*Nit.x;',uv=uv,vg=vg,wp=wp,cam=cam,df=df,t=m.n('Time'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Orman yolu')
def _():
    # Orman yolu ve Ulumay Lagünü (Tools/a9_oy_orman.py): zeminlere tepedeki dallardan benek benek güneş düşer, benekler rüzgârla kıpırdar
    D={};KS=P+'Kaynak_Varliklar/Paket/Orman/';sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for ad,b,al,wr in(('Asfalt',1024,True,True),('Toprak',1024,True,True),('Orman_Zemin',512,True,True),('Esya',2048,False,False),('Bitki',2048,False,False),('Sincap',1024,False,False),('Arac',1024,False,False)):
        t=iceri(KS+'T_OY_%s.png'%ad,'Textures','T_OY_'+ad);kn=unreal.TextureAddress.TA_WRAP if wr else unreal.TextureAddress.TA_CLAMP
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=al,max_texture_size=b,address_x=kn,address_y=kn).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad]=t
    D['Kum']=eal.load_asset(G+'Textures/T_DV_GolKum')
    BEN='float2 sl=float2(sin(tt*.55+wp.y*.0011),cos(tt*.43+wp.x*.0013))*14.;float3 bp=float3(wp.xy+sl,0.);float bk=smoothstep(.30,.45,q.b(bp*.0024)*.62+q.b(bp*.0098)*.38);'
    for ad,kat in(('Asfalt',1.),('Toprak',1.),('Taban',.95),('Kum',1.02),('Esya',1.),('Arac',1.)):
        T_=D['Orman_Zemin' if ad=='Taban' else ad];es=ad in('Esya','Arac');m=Mat('M_OY_'+ad,'Materials',used_with_instanced_static_meshes=True,two_sided=es);s=m.n('TextureSample',texture=T_);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time');nw=m.n('PixelNormalWS')
        c=m.h(GUR+'float yk=q.b(wp*.00031);return s.rgb*%s*(.86+.28*yk);'%kat,s=(s,'RGBA'),wp=wp);bk=m.n('Constant',r=1.) if ad=='Kum' else m.h(GUR+BEN+'return bk;',M1,wp=wp,tt=tm)
        m.cik(m.h('return c*lerp(float3(.40,.42,.40),float3(1.12,1.07,.96),bk);',c=c,bk=bk),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.88),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR')
        m.cik(m.h(HAVA+'am=lerp(float3(.44,.46,.45)*%s,float3(.030,.040,.070),Safak.x);return (c*(am+float3(.15,.14,.06)*(1.-Safak.x))*T+pus*(1.-T)*.92)*Nit.x;'%('(.55+.45*nw.z)' if es else '.86'),c=c,wp=wp,cam=cam,nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    # bitki: kök sabit, tepe ve dallar rüzgârda; arkadan güneş vurunca yaprak ışığı geçirir
    m=Mat('M_OY_Bitki','Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=D['Bitki']);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.h('return s.rgb*0.;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.25;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h(GUR+'float3 nw=float3(0.,0.,1.);'+HAVA+'float l0=dot(s.rgb,float3(.3,.59,.11));float3 c=max(lerp(l0.xxx,s.rgb,1.22),0.);float ye=saturate((s.g-max(s.r*.94,s.b))*14.);c*=lerp(float3(1.12,1.12,1.10),float3(1.12,1.50,.86),ye);float ci=saturate((max(s.r,max(s.g,s.b))-.30)*4.)*(1.-ye);am=lerp(float3(.50,.56,.54),float3(.030,.040,.070),Safak.x);float kb=step(uv.x,-.5);float yk=lerp(saturate(uv.x*5./9.),1.,kb);float is_=lerp(.35+.65*smoothstep(.40,.62,q.b(wp*.0052)),1.,yk*.8);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.50+.80*pow(saturate(dot(V,S)*.5+.5),3.);float3 e=c*am*(.55+.45*yk)+c*float3(1.36,1.12,.66)*g*is_*(1.-Safak.x);e=lerp(e,c*(am*1.1+float3(1.9,1.7,1.3)*(1.-Safak.x)),saturate(max(ci*.75,kb)));return (e*T+pus*(1.-T)*.92)*Nit.x;',s=(s,'RGBA'),wp=wp,cam=cam,uv=u1,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('if(uv.x<-.5){float w=-uv.x-1.;float f=uv.y*6.28;float ac=sin(t*(19.+6.*uv.y)+f*9.)*saturate(.55+.9*sin(t*1.7+f));return float3(sin(t*.8+f)*90.+sin(t*2.1+f*3.)*26.,cos(t*.63+f*2.)*70.,sin(t*1.3+f*4.)*34.)+float3(0.,0.,ac*w*4.6);}float h=max(uv.x,0.);float e=.55+.45*sin(t*.23+p.x*.0004+p.y*.0003);float a=sin(t*.9+uv.y*6.28+p.x*.002)*.6+sin(t*2.3+uv.y*17.+p.y*.004)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.10;return float3(a+ti,a*.6-ti,-abs(a)*.08)*min(h*h*9.,h*16.)*e;',t=tm,p=wp,uv=u1),'MP_WORLD_POSITION_OFFSET');m.bit()
    m=Mat('M_OY_Sincap','Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED);s=m.n('TextureSample',texture=D['Sincap']);m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.h('return s.rgb*.25;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.1;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h('return s.rgb*lerp(float3(.86,.80,.70),float3(.030,.040,.070),Safak.x)*Nit.x;',s=(s,'RGBA'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    # tekerin kaldırdığı kum tozu: büyür, incelir, rüzgârla gider (0 yaş, 1 tohum, 2 koyuluk)
    pr_=lambda m,ad,i,d=0.:m.n('ScalarParameter',parameter_name=ad,default_value=d,use_custom_primitive_data=True,primitive_data_index=i)
    m=Mat('M_OY_Duman','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);uv=m.n('TextureCoordinate');yas=pr_(m,'Yas',0);toh=pr_(m,'Tohum',1);koy_=pr_(m,'Koyu',2)
    m.cik(m.h('float3 V=normalize(cam-op);float3 R=normalize(cross(float3(0.,0.,1.),V));float3 U=cross(V,R);float b=lerp(9.,62.,sqrt(saturate(a)));float c0=cos(z*6.28+a*.7),s0=sin(z*6.28+a*.7);float2 k=float2(uv.x-.5,.5-uv.y)*2.;k=float2(k.x*c0-k.y*s0,k.x*s0+k.y*c0);return (R*k.x+U*k.y)*b;',uv=uv,a=yas,z=toh,cam=m.n('CameraPositionWS'),op=m.n('ObjectPositionWS')),'MP_WORLD_POSITION_OFFSET')
    m.cik(m.h('return float3(.92,.84,.70)*lerp(1.05,.06,Safak.x)*Nit.x;',mp=('Nit','Safak')),'MP_EMISSIVE_COLOR')
    m.cik(m.h(GUR+'float2 k=uv*2.-1.;float d=saturate(1.-dot(k,k));float g=q.b(float3(uv*2.6+z*17.,a*1.3+z*5.));return saturate(d*d*smoothstep(.22+.30*a,.78,g)*2.2*pow(1.-a,1.6)*smoothstep(0.,.06,a)*o*df);',M1,uv=uv,a=yas,z=toh,o=koy_,df=m.n('DepthFade',fade_distance_default=22.)),'MP_OPACITY');m.bit()
    # lagün: gölün dalga hesabı, dünya ekseninde; ufka kadar. Dipteki kum sığda görünür, açıkta tanenli kahve yeşil
    SU2=SUK_.replace('float2 p=lp.xy*.01','float2 p=wp.xy*.01').replace('float3 V=float3(Vw.x*c0-Vw.y*s0,Vw.x*s0+Vw.y*c0,Vw.z);','float3 V=Vw;')
    assert SU2.count('V=Vw;')==1 and SU2.count('p=wp.xy')==1
    m=Mat('M_OY_Su','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');uv=m.n('TextureCoordinate');tm=m.n('Time');ks=m.n('TextureSample',texture=D['Kum'])
    ku=m.n('TextureCoordinate',u_tiling=.25,v_tiling=.25);mel.connect_material_expressions(ku,'',ks,'UVs')
    m.cik(m.h(SU2+"""float3 gk=lerp(float3(.40,.56,.78),float3(.10,.24,.56),pow(saturate(R.z),.45));gk=lerp(gk,float3(.030,.036,.070),Safak.x);float2 b0=R.xy/max(R.z,.03);float bl=smoothstep(.50,.72,q.b(float3(b0*.55+float2(tt*.004,0.),4.)))*smoothstep(.03,.16,R.z);gk=lerp(gk,float3(.92,.93,.95)*lerp(1.,.05,Safak.x),bl*.28);
float fz=.02+.80*pow(1.-saturate(dot(-V,Nl)),5.);float3 S=normalize(SunDir.xyz);float pr=pow(saturate(dot(R,S)),900.)*2.4*(1.-Safak.x);float x=uv.x;float sm=saturate((x+74.)/134.);float d=max(.9*sm*sm*(3.-2.*sm)-.52,0.)+max(x-60.,0.)*.004;
float gun=lerp(1.45,.05,Safak.x);float3 dip=kum.rgb*gun*exp(-d*float3(1.1,.75,1.5)*1.7);float em=1.-exp(-d*1.25);float3 gv=lerp(dip,float3(.050,.062,.036)*gun,em);float kp=smoothstep(.10,.0,abs(d-.020-.016*sin(tt*.8+uv.y*.35)))*smoothstep(.42,.66,q.n(float3(p*5.,tt*.15))*.6+q.n(float3(p*1.3,3.))*.5);
float3 su=gv*(1.-fz)+gk*fz+pr*float3(1.,.9,.7);su=lerp(su,float3(.80,.80,.76)*lerp(1.,.06,Safak.x),kp*.75);float T=exp(-length(wp-cam)/1.1e6);return lerp(float3(.50,.63,.80)*lerp(1.,.06,Safak.x),su,T)*Nit.x;""",wp=wp,cam=cam,uv=uv,Time=tm,kum=ks,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Vagon renkleri ve bayrak')
def _():
    # otoparktaki arabalar aynı kalıptan çıkar; boyası örnek başına değişir (0 mavi, 1 krem, 2 kırmızı, 3 yeşil, 4 ten, 5 koyu mavi). Ahşap kaplamalı yan da boyanır.
    for ar in('Vagon','Sedan','Ahsap'):
        t=eal.load_asset(G+'Textures/T_DV_'+ar);m=Mat('M_DV_'+ar,'Materials',two_sided=True,used_with_instanced_static_meshes=True);uv=m.n('TextureCoordinate');s=m.n('TextureSample',texture=t);r=m.n('PerInstanceCustomData',data_index=0)
        if ar=='Ahsap': c=m.h('float l=dot(s.rgb,float3(.25,.55,.20));int k=(int)(r+.5);float bo=smoothstep(.22,.40,(s.r-s.b)/max(s.r,.02))*step(.30,s.g/max(s.r,.001));float3 b=k==1?float3(.62,.60,.53):k==2?float3(.27,.045,.032):k==3?float3(.15,.25,.17):k==4?float3(.40,.29,.17):k==5?float3(.045,.080,.18):float3(.10,.19,.29);return k==0?s.rgb:lerp(s.rgb,b*lerp(.80+l*1.6,l*2.05,smoothstep(.12,.30,l)),bo);',s=(s,'RGBA'),r=r)      # 0 resimdeki ahşap kaplama; öbürleri düz boya
        else: c=m.h('float mv=saturate((s.b-s.r)*9.);float l=dot(s.rgb,float3(.25,.55,.20));int k=(int)(r+.5);if(k==7){float bz=(lp.x<-112.&&lp.x>-282.&&lp.z>32.)||lp.z>104.?1.:0.;return lerp(s.rgb,lerp(float3(.075,.078,.086),float3(2.25,2.2,2.05),bz)*l,mv);}float3 b=k==1?float3(2.15,2.05,1.72):k==2?float3(1.55,.20,.13):k==3?float3(.42,.98,.55):k==4?float3(1.70,1.28,.80):k==5?float3(.22,.42,1.05):float3(0.,0.,0.);return k==0?s.rgb:lerp(s.rgb,b*l,mv);',s=(s,'RGBA'),r=r,lp=m.n('LocalPosition'))
        m.cik(m.h('return c;',c=c),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');rr=m.h('return lerp(.08,.60,s.a);',M1,s=(s,'RGBA'));m.cik(rr,'MP_ROUGHNESS');nw=m.n('PixelNormalWS')
        m.cik(m.h('float3 is2=vc.rgb*vc.rgb;float3 am=(lerp(float3(.29,.40,.60),float3(.026,.036,.068),Safak.x)*(.17+.80*is2.r)+float3(.40,.345,.215)*is2.g*saturate(.25+is2.r*2.2)*(1.-Safak.x))*lerp(.42,1.,is2.b)+float3(.36,.335,.28)*(1.-is2.r)*(.45+.55*is2.b)*(1.-Safak.x);'+CEV_+'return (c*am+cv*lerp(.05+.95*fz,.015+.12*fz,s.a))*Nit.x;',c=c,s=(s,'RGBA'),vc=m.n('VertexColor'),nw=nw,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    t=eal.load_asset(G+'Textures/T_DV_Yollar');m=Mat('M_DV_Bayrak','Materials',two_sided=True);s=m.n('TextureSample',texture=t);lp=m.n('LocalPosition');nw=m.n('PixelNormalWS')
    m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.85),'MP_ROUGHNESS');m.cik(m.h('return s.rgb*lerp(float3(.55,.58,.62),float3(.03,.04,.07),Safak.x)*Nit.x;',s=(s,'RGBA'),mp=('Nit','Safak')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float k=saturate(lp.x/300.);float a=sin(lp.x*.032-t*4.6)*.7+sin(lp.x*.055-t*7.1+lp.z*.02)*.3;return float3(0.,a*22.*k,-26.*k*k-4.*k*sin(t*2.1));',lp=lp,t=m.n('Time')),'MP_WORLD_POSITION_OFFSET');m.bit()
@adim('Geri sayim saati')
def _():
    # uv.x = basamak (0-5 rakam, 6 eksi, 7 iki nokta), uv.y = çubuk; rakamları oyun yazar
    m=Mat('M_DV_Saat','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);uv=m.n('TextureCoordinate')
    d={'d%d'%i:m.n('ScalarParameter',parameter_name='Rakam%d'%i,default_value=8.,use_custom_primitive_data=True,primitive_data_index=i) for i in range(6)};e=m.n('ScalarParameter',parameter_name='Eksi',default_value=1.,use_custom_primitive_data=True,primitive_data_index=6)
    m.cik(m.h('int k=(int)floor(uv.x*16.),c=(int)floor(uv.y*8.);float v[8]={d0,d1,d2,d3,d4,d5,0.,0.};int B[10]={63,6,91,79,102,109,125,7,127,111};int b=B[clamp((int)(v[k]+.5),0,9)];float y=k==6?e:k==7?1.:fmod(floor(b/pow(2.,c)+.001),2.);return lerp(float3(.040,.044,.043),float3(3.4,.62,.36),y)*Nit.x;',uv=uv,e=e,mp=('Nit',),**d),'MP_EMISSIVE_COLOR');m.bit()
@adim('Surucu eldiveni')
def _():      # yeryüzünde binek ve iş araçlarında: kahverengi deri; eldiven modeli ve malzeme yapısı a9_hd_kur.py'den, uzay giysisinin kilit halkası burada deri manşettir
    h=open(P+'Tools/a9_hd_kur.py',encoding='utf-8').read();i=h.index('    tx=lambda n');b=h[i:h.index("    # iç basınç eldiveni")];b='\n'.join(l[4:] for l in b.split('\n'));d=dict(globals());exec(b,d)
    d['yap']('M_HD_Surucu','float3(.150,.078,.038)','float3(.105,.052,.026)','float3(.082,.041,.021)','float3(.090,.105,.150)','.62','.56')
@adim('Model')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[];R['yuva']=[]
    for n in('SM_LA_Oda','SM_LA_Kol','SM_LA_Kefe','SM_LA_Agirlik','SM_LA_Su','SM_LA_Kapi','SM_BI_Oda','SM_BI_MakaraA','SM_BI_MakaraB','SM_BI_Akrep','SM_BI_Yelkovan','SM_BI_Kapi','SM_SL_UyDirek','SM_SL_UyVana','SM_SL_UyCark','SM_SL_UyIbre','SM_SL_UyKutu','SM_SL_UyKol','SM_SL_UyMik','SM_SL_UyDus','SM_SL_UyUcgen','SM_SL_UySu','SM_DV_Cesme','SM_DV_CesmeSu','SM_DV_TbMotel','SM_DV_TbAuto','SM_DV_TbHardware','SM_DV_TbGeneral','SM_DV_TbGarage','SM_DV_TbService','SM_DV_TbStorage','SM_DV_TbDepot','SM_DV_TbBay2','SM_DV_TbLoading','SM_DV_TbNoSmoke','SM_DV_TbBait','SM_DV_TbDiner','SM_DV_TbFuel','SM_DV_TbOpen','SM_DV_TbCoffee','SM_DV_TbLake','SM_DV_Ahsap','SM_DV_HueyIc','SM_DV_HueyIbre','SM_DV_HueyKart','SM_DV_HueyTop','SM_DV_HueyCubuk','SM_DV_HueyKol','SM_DV_HueyKapi','SM_LN_Oda','SM_EL_Oda','SM_EL_Iz','SM_EL_Ibre','SM_EL_Kapi','SM_EU_Oda','SM_EI_Oda','SM_MD_Dosya_6','SM_MD_Dosya_7','SM_BA_Oda','SM_BA_Tabela','SM_BA_Sut','SM_MD_Dosya_5','SM_DV_Direksiyon4','SM_DV_Vites4','SM_DV_Ismaend','SM_DV_Kabin6','SM_DV_Direksiyon6','SM_DV_Vites6','SM_DV_IsKapak','SM_MT_Govde','SM_MT_Catal','SM_MT_Kizak','SM_MT_OnTeker','SM_MT_ArkaTeker','SM_MT_Salincak','SM_MT_Mars','SM_MT_Ayak','SM_DV_Traktor','SM_DV_Kabin5','SM_DV_OnTeker5','SM_DV_Direksiyon5','SM_DV_Vites5','SM_LB_Oda','SM_LB_Su','SM_MD_Dosya_4','SM_MD_Dosya_0','SM_MD_Dosya_1','SM_MD_Dosya_2','SM_MD_Dosya_3','SM_DV_Pompa','SM_DV_Tabanca','SM_DV_Hortum','SM_DV_PompaIbre','SM_DV_Lamba','SM_DV_LambaKol','SM_OF_Oda','SM_OF_Dis','SM_MD_Teyp','SM_MD_Makara','SM_MD_Bant','SM_MD_TeypIbre','SM_DV_Not','SM_DV_EvA','SM_DV_EvB','SM_DV_EvC','SM_DV_EvD','SM_DV_Blok','SM_TN_Tunel','SM_TN_Cim','SM_TN_Van','SM_TN_Saha','SM_DV_Sokak','SM_DV_Hangar','SM_DV_SuKulesi','SM_DV_Trafo','SM_DV_CanakTaban','SM_DV_CanakBoyun','SM_DV_Canak','SM_DV_Bulut','SM_DV_Marti','SM_DV_Toz','SM_DV_Basin','SM_DV_Saat','SM_DV_Paletli','SM_DV_OptikTaban','SM_DV_OptikBoyun','SM_DV_OptikBas','SM_DV_Pist','SM_DV_Tulum','SM_DV_Romork','SM_DV_Vagon','SM_DV_Sedan','SM_DV_SedanTeker','SM_DV_Kontrol','SM_DV_Iskele','SM_DV_Yollar','SM_DV_Hurda','SM_DV_Bahce','SM_DV_Borular','SM_DV_EvBahceA','SM_DV_EvBahceB','SM_DV_BisikletRaf','SM_DV_Otobus','SM_DV_Durak','SM_SL_Kabuk','SM_SL_Demir','SM_SL_Tunel','SM_SL_Son','SM_SL_Salter','SM_SL_Kol','SM_SL_Pilot','SM_SL_Huzme','SM_SL_Kapak','SM_SL_Levha','SM_SL_Gunes','SM_SL_Gok','SM_SL_Tezgah','SM_SL_Sandik','SM_SL_Fener','SM_SL_Anahtar','SM_SL_Tornavida','SM_SL_Cekic','SM_SL_Yagdanlik','SM_SL_Baret','SM_SL_Kupa','SM_AO_Oda','SM_YM_Oda','SM_YK_Oda','SM_MH_Oda','SM_MH_Dis','SM_MD_Plaka','SM_MD_Radyo','SM_MD_Ibre','SM_MD_Dugme','SM_MD_Tv','SM_MD_Ekran','SM_MD_Gazete_0','SM_MD_Gazete_1','SM_MD_Gazete_2','SM_MD_Gazete_3','SM_MD_Gazete_4','SM_BH_Kabuk','SM_BH_Demir','SM_BH_Dis','SM_BH_Huzme','SM_BH_Arazi','SM_BH_Kabin','SM_BH_Kuyu','SM_BH_KapiUst','SM_BH_KapiAlt','SM_BH_Sove','SM_BH_Kadran','SM_BH_Ibre','SM_OY_Asfalt','SM_OY_Toprak','SM_OY_Kume0','SM_OY_Kume1','SM_OY_Kume2','SM_OY_Kume3','SM_OY_Kume4','SM_OY_Kume5','SM_OY_Direk','SM_OY_Tel','SM_OY_Cit','SM_OY_Tas','SM_OY_LevhaGol','SM_OY_LevhaSon','SM_OY_LevhaUs','SM_OY_Kutu','SM_OY_Bariyer','SM_OY_Duman','SM_OY_GolKum','SM_OY_GolSu','SM_OY_GolKiyi','SM_OY_Sincap0','SM_OY_Sincap1','SM_OY_Sincap2','SM_OY_Sincap3','SM_OY_Sincap4','SM_OY_Supurge','SM_OY_Firca','SM_OY_Kurek','SM_OY_Pano','SM_OY_Durbun','SM_SL_Giris','SM_ED_ZeminGol','SM_DV_GolZemin','SM_DV_GolSu','SM_DV_GolEsya','SM_DV_GolBitki','SM_DV_GolIz','SM_DV_Kefal','SM_DV_Yavru','SM_DV_Halka','SM_BK_Kadro','SM_BK_Catal','SM_BK_Teker','SM_BK_Krank','SM_BK_Pedal','SM_BK_Tas','SM_DV_Cayir','SM_DV_Tanker','SM_DV_Kamyonet','SM_DV_Kabin4','SM_DV_Kabin2','SM_DV_Direksiyon2','SM_DV_Vites2','SM_DV_Kabin3','SM_DV_Direksiyon3','SM_DV_Vites3','SM_DV_VincAlt','SM_DV_VincUst','SM_DV_VincBom','SM_DV_VincKanca','SM_DV_VincKabin','SM_DV_VincKol','SM_DV_Halat','SM_DV_Yuk1','SM_DV_Yuk2','SM_DV_Yuk3','SM_DV_Santiye','SM_DV_Bayrak','SM_DV_Ev','SM_DV_Lojman','SM_DV_Postane','SM_DV_Kabin','SM_DV_Direksiyon','SM_DV_Ibre','SM_DV_Vites','SM_BR_Oda','SM_BR_Kanat','SM_KR_Koridor','SM_KR_Dolap','SM_KR_DolapKapak','SM_KR_Kanat','SM_KR_Akrep','SM_KR_Yelkovan','SM_KR_Saniye'):
        if n in('SM_AO_Oda','SM_YM_Oda','SM_YK_Oda','SM_MH_Oda','SM_OF_Oda','SM_LB_Oda','SM_BA_Oda','SM_EI_Oda','SM_EU_Oda','SM_LN_Oda','SM_EL_Oda','SM_BI_Oda','SM_LA_Oda') and not __import__('os').path.exists(P+'Kaynak_Varliklar/Paket/%s/T_%s_Isik.png'%(KLA[n[3:5]],n[3:5])): continue
        model(sms,n)
ZEMIN=['SW_DV_'+k for k in('Asfalt','Toprak','Islak','Fren','Lastik','Disli','Tikirti')]                                    # Tools/a9_arac_ses.py
MOTOR=['SW_OY_Cam','SW_OY_Palm','SW_OY_Bocek','SW_OY_Gol','SW_SL_Kubbe','SW_SL_Kapak','SW_MT_Surt','SW_GL_Su','SW_GL_Sazlik','SW_DV_Yol']+['SW_BK_'+k for k in('Asfalt','Cakil','Cimen','Ruzgar','Zincir','Tikirti','Fren')]+['SW_DV_M%d_%d_%s'%(e,i,t) for e in range(6) for i in range(4) for t in'YB']   # Tools/a9_motor_ses.py, a9_v8_ses.py
@adim('Sesler')
def _():
    YAYIN=[];_id=''
    for _l in open(P+'Content/Data/Media/yayin.txt',encoding='utf-8'):
        if _l[0]=='@': _id=_l[1:].split('|')[0];_n=0
        elif _l[0] in'SMPA': (YAYIN.append('SW_MD_%s_%d'%(_id,_n)) if _l[0] in'SA' else None);_n+=1
    for f in ['SW_LA_Oda','SW_LA_Tom_0','SW_LA_Tom_1','SW_TE_Vur_0','SW_TE_Vur_1','SW_TE_Vur_2','SW_TE_Vur_3','SW_TE_Vur_4','SW_TE_Bosluk','SW_TE_Satir','SW_TE_Zil','SW_TE_Yirt','SW_TE_Motor','SW_BI_Oda','SW_EL_Oda','SW_EL_Prob','SW_EL_Tom_0','SW_EL_Tom_1','SW_EL_Tom_2','SW_EL_Tom_3','SW_EL_Bas','SW_SL_UyCark','SW_SL_UyHava','SW_SL_UyNefes','SW_SL_UyHis','SW_SL_UyBas','SW_SL_UySu','SW_SL_UyZincir','SW_SL_UyD_0','SW_SL_UyD_1']+['SW_SL_UyT_%d'%i for i in range(6)]+['SW_SL_UyB_%d'%i for i in range(4)]+['SW_EL_Dol_%d'%i for i in range(6)]+['SW_LN_Plak0','SW_LN_Plak1','SW_LN_Plak2','SW_LN_Kol']+YAYIN+['SW_TN_Adim_%d'%i for i in(1,2,3,4)]+['SW_OY_Kus_%d'%i for i in range(1,6)]+['SW_AO_Go_%d'%i for i in range(11)]+['SW_YK_Ara_%d'%i for i in range(11)]+['SW_TN_Ugultu','SW_TN_Kus','SW_DV_Korna','SW_SL_Kapi','SW_SL_Kol','SW_SL_Lamba_1','SW_SL_Lamba_2','SW_SL_Gicirti','SW_SL_KapakSon','SW_PM_Akis','SW_PM_Zil','SW_PM_Tetik']+[_s for _s in('SW_YM_Soh_%d_%d'%(i,j) for i in range(12) for j in range(9)) if __import__('os').path.exists(P+'Kaynak_Varliklar/08_Ses/Expedition/'+_s+'.wav')]+['SW_EI_Oda','SW_BA_Oda','SW_BA_Bardak','SW_BA_Walt_0','SW_BA_Walt_1','SW_BA_Walt_2','SW_BA_Walt_3','SW_BA_Walt_4','SW_LB_Oda','SW_LB_Su','SW_LB_Ruth_0','SW_LB_Ruth_1','SW_LB_Ruth_2','SW_LB_Ruth_3','SW_LB_Ruth_4','SW_OF_Joan_0','SW_OF_Joan_1','SW_OF_Joan_2','SW_OF_Joan_3','SW_OF_Joan_4','SW_OF_Oda','SW_BT_Sputnik','SW_BT_Kennedy','SW_BT_Apollo8','SW_BT_Joan','SW_BT_Nine','SW_BT_Sar','SW_BT_Tus','SW_AO_Go_Yagmur','SW_AO_Go_Yedi','SW_AO_Oda','SW_YM_Oda','SW_YM_Tepsi','SW_YM_Asci','SW_MD_Parazit','SW_MD_Islik','SW_MD_Saat','SW_MD_Tik','SW_YK_Oda','SW_YK_Cal','SW_YK_Kapa','SW_BH_Kapi','SW_BH_Asansor','SW_BH_Dugme','SW_BH_Zil','SW_GL_Sicrama_1','SW_GL_Sicrama_2','SW_BK_Vur','SW_BK_Tas','SW_BK_Zil']+['SW_DV_'+k for k in('KapiAc_0','KapiAc_1','KapiAc_2','KapiKapa_0','KapiKapa_1','KapiKapa_2','Vites_1','Vites_2','Vites_3','ElFren_Cek','ElFren_Birak','Hava','Korna_0','Korna_1','Korna_2','Korna_4','Yay_1','Yay_2','Yay_3','Carpma')]+ZEMIN+MOTOR+['SW_DV_M%d_%s'%(e,n) for e in range(6) for n in('Mars','Dur')]+['SW_DV_Anons_%d'%i for i in range(1,7)]:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/%s.wav'%f,destination_path=EX+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);eal.does_asset_exist(EX+'Audio/'+f) or R['hata'].append('ses '+f)
    for i in(1,2,3):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Dokunma/SW_DK_Celik_%d.wav'%i,destination_path='/Game/Aether9/Moonbase/Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);eal.does_asset_exist('/Game/Aether9/Moonbase/Audio/SW_DK_Celik_%d'%i) or R['hata'].append('ses celik')
    for f in['SW_TN_Ugultu','SW_SL_UyHava','SW_SL_UyHis','SW_SL_UySu','SW_BI_Oda','SW_LA_Oda','SW_EL_Oda','SW_TN_Kus','SW_OF_Oda','SW_LB_Oda','SW_LB_Su','SW_BA_Oda','SW_EI_Oda','SW_BT_Sar','SW_PM_Akis','SW_AO_Oda','SW_YM_Oda','SW_YK_Oda','SW_MD_Parazit','SW_MD_Islik']+ZEMIN+MOTOR: w=eal.load_asset(EX+'Audio/'+f);w.set_editor_property('looping',True);eal.save_loaded_asset(w)
@adim('Dunya muzigi')
def _():
    # Tools/muzik: üç temanın kökleri; hepsi döngülü, aynı temanın kökleri aynı uzunlukta
    KM=P+'Kaynak_Varliklar/08_Ses/Dunya_Muzigi/'
    for f in sorted(x[:-4] for x in os.listdir(KM) if x.endswith('.ogg')):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=KM+f+'.ogg',destination_path='/Game/_Project/Audio/A9/Dunya',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);y='/Game/_Project/Audio/A9/Dunya/'+f
        if not eal.does_asset_exist(y): R['hata'].append('muzik '+f);continue
        w=eal.load_asset(y);w.set_editor_property('looping',True);eal.save_loaded_asset(w);R.setdefault('muzik',{})[f]=round(w.get_editor_property('duration'),2)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
