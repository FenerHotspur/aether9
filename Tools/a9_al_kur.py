# Sahibin eşyaları (osiloskop, dozimetre, kartuş, telsiz, tablet, numune tüpü). Rapor: Saved/A9_AL_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_AL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
PE='*ResolvedView.OneOverPreExposure';G='/Game/Aether9/Moonbase/';K=P+'Kaynak_Varliklar/Alet/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;AD=('Osiloskop','Dozimetre','Kartus','Telsiz','Tablet','Tup','Bilgisayar','Yasam','Kapi','Dolap','Yemek','Bitki','Medikal','Sandik','Yatak','Masa','Tutamak','Oda','Kure','Ikmal','UsKapi','Sigorta','ArizaKutu','Olcer','Tup9','Tripod','Aletler','Panel','Kubbe','Yiyecek','Uclu','Radar','Kamera','Erzak','Kart','Yan','Konsol','Koltuk')
YE=tuple('Y_'+x for x in('Guvec','Yumurta','Seftali','Kahve','Tavuk','Elma','KupA','KupB','Su','Portakal','KahveB','Termos'))+tuple('K_'+x for x in('Defter','Foto','Kronometre','Teyp','Canta'))
# Dis=1: güneşte duran eşya. Eskimiş boya beyaz değildir (yansıtma .55 dolayı); alttan yukarı ve yatay yüzlerde Ay tozu oturur. Taban: eşyanın dibi, dünya cm.
TOZ='''struct Q{float h(float3 p){return frac(sin(dot(p,float3(12.9898,78.233,37.719)))*43758.5453);}float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);}};Q q;
if(Dis<.5)return c*.92;float3 p=float3(fmod(wp.xy,8192.),wp.z);float y=wp.z-Taban;float a=q.n(p*.045),b=q.n(p*.21),d=q.n(p*1.1);float ak=q.n(float3(p.xy*.55,p.z*.035));float leke=(.62+.38*smoothstep(.25,.75,a*.6+b*.4))*(.80+.20*smoothstep(.30,.62,ak))*(.93+.14*d);float cz=smoothstep(.70,.76,q.n(p*.62)*.6+q.n(p*2.3)*.4);
float t=saturate((1.-y/85.)*1.05-.50*b-.25*d+.12)*.92+saturate(nw.z*1.25-.35)*saturate(.35+.75*b)*.62+.10*b;t=saturate(t);float3 k=lerp(c*.40*leke,float3(.16,.155,.15),cz*.75);return lerp(k,float3(.150,.146,.138)*(.75+.5*d),t);'''
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_yansima.py',encoding='utf-8').read())   # odaların lamba ve oda yansıması
@adim('Esya malzemeleri')
def _():
    for a in AD:
        t=iceri(K+'Doku/T_AL_%s.png'%a,'Textures','T_AL_'+a)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_AL_'+a,'Materials',two_sided=False);s=m.n('TextureSample',texture=t);n=m.n('VertexNormalWS')
        c=m.h(TOZ,c=s,Dis=m.sp('Dis',0),Taban=m.sp('Taban',0),wp=m.n('WorldPosition'),nw=n) if a!='Bilgisayar' else m.h('''float2 p=uv*1024.;[unroll]for(int k=0;k<2;k++){float2 o=k?float2(340.,173.):float2(150.,174.);float2 d=p-o;float r=length(d);if(r<72.){float t=T*(k?.62:.55);float s,c;sincos(t,s,c);p=o+float2(d.x*c-d.y*s,d.x*s+d.y*c);}}
float3 r=B.SampleGrad(BSampler,p/1024.,ddx(uv),ddy(uv)).rgb*.92;float2 g=(uv*1024.-float2(74.,403.))/float2(200./12.,57./3.);if(all(g>0.)&&g.x<12.&&g.y<3.){float2 h=floor(g);float n=frac(sin(dot(h,float2(12.9,78.2))+floor(T*(.35+.5*frac(h.x*.37+h.y*.61)))*3.7)*43758.5);r*=lerp(.30,1.25,step(.42,n));}return r;''',uv=m.n('TextureCoordinate'),T=m.n('Time'),B=m.n('TextureObjectParameter',parameter_name='Renk',texture=t));m.cik(c,'MP_BASE_COLOR');m.cik(s,'MP_METALLIC','A')
        m.cik(m.h('float l=dot(c,float3(.3,.59,.11));return clamp(.62-.22*l-.18*a,.25,.9);',M1,c=s,a=m.h('return 0.;',M1)),'MP_ROUGHNESS')
        # Seyir odasının pişmiş ışığı bu eşyalara kabaca üstten gelir; başka yerde Guc sıfırdır, yalnız gerçek ışıklar aydınlatır.
        m.cik(m.h('float e=u1.x*u1.x*4.;float w=saturate(1.-u1.y);e=pow(max(e,1e-4),.62)*.90+.07;float3 b=e*float3(1.+.12*w,1.-.02*w,1.-.35*w);return c*lerp((1.05+.55*n.z)*float3(1.,.965,.91),b,Pis)*Guc*Olcek'+PE+('+c*c*Yanik*(1.-smoothstep(.92,1.04,length((uv*1024.-float2(262.,342.))/float2(236.,296.))))*(uv.x<.54)*9.'+PE if a=='Tripod' else '')+';',**(dict(uv=m.n('TextureCoordinate'),Yanik=m.sp('Yanik',0)) if a=='Tripod' else {}),c=c,n=n,u1=m.n('TextureCoordinate',coordinate_index=1),Pis=m.sp('Pis',0),Guc=m.sp('Guc',0),Olcek=m.sp('Olcek',.31)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Uyari lambasi')
def _():
    t=iceri(K+'Doku/T_AL_Uyari.png','Textures','T_AL_Uyari')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_AL_Uyari','Materials',two_sided=False);H=m.sp('Hangi',0);uv=m.n('TextureCoordinate')
    ku=m.h('float2 u=uv;if(all(u<.25))u+=float2(fmod(H+.01,4.)-.01,floor((H+.01)/4.))*.25;return u;',unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv,H=H)
    s=m.n('TextureSample',texture=t,mip_value_mode=unreal.TextureMipValueMode.TMVM_NONE);mel.connect_material_expressions(ku,'',s,'UVs')
    me=m.h('float2 q=uv*4.;if(any(q>1.))return 0.;float2 a=smoothstep(.20,.23,q)*(1.-smoothstep(.77,.80,q));return a.x*a.y;',M1,uv=uv)
    m.cik(m.h('return c*lerp(1.,.16,L)*lerp(1.,.34,Dis);',c=s,L=me,Dis=m.sp('Dis',0)),'MP_BASE_COLOR');m.cik(s,'MP_METALLIC','A');m.cik(m.h('return lerp(.55,.22,L);',M1,L=me),'MP_ROUGHNESS')
    m.cik(m.h('return (c*c*L*Yanik*Parlak+c*lerp(1.,.16,L)*Guc*.31)'+PE+';',c=s,L=me,Guc=m.sp('Guc',0),Yanik=m.sp('Yanik',0),Parlak=m.sp('Parlak',2.6)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Etiketler')
def _():
    t=iceri(K+'Doku/T_AL_Isaret.png','Textures','T_AL_Isaret')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_AL_Isaret','Materials',two_sided=False,blend_mode=unreal.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.45);s=m.n('TextureSample',texture=t)
    m.cik(m.h('return c*lerp(.92,.30,Dis);',c=s,Dis=m.sp('Dis',0)),'MP_BASE_COLOR');m.cik(s,'MP_OPACITY_MASK','A');m.cik(m.h('return .62;',M1),'MP_ROUGHNESS')
    m.cik(m.h('return c*1.0*Guc*Olcek'+PE+';',c=s,Guc=m.sp('Guc',0),Olcek=m.sp('Olcek',.31)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Ekran cami')
def _():
    # Tip: 0 yörünge, 1 telsiz dalgası, 2 kenetlenme nişanı, 3 radar, 4 kamera. Görüntü oyunun değerlerinden çizilir; Acik 0 ise tüp sönüktür.
    F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3;bos=eal.load_asset('/Engine/EngineResources/Black');m=Mat('M_AL_Ekran','Materials',two_sided=False);uv=m.n('TextureCoordinate');I={'N%d'%k:m.vp('N%d'%k,(0,0,0)) for k in range(8)}
    kod='''struct S{float c(float d,float w){return 1.-smoothstep(w*.5,w*1.6,abs(d));}float h(float2 p){return frac(sin(dot(p,float2(12.9898,78.233)))*43758.5453);}};S s;
float2 u=uv;u.y=1.-u.y;float2 q=(u-.5)*2.;q*=1.+.045*dot(q,q);float2 p=float2(q.x*En,q.y);float w=.013;float I=0.;float3 R=0.;
if(Tip<.5){float2 b=p-float2(-.30,.0);float r=length(b),t=atan2(b.y,b.x);I+=(1.-smoothstep(.0,.02,r-Yol.x))*.55;float a=Yol.y,e=Yol.z;float o=a*(1.-e*e)/(1.+e*cos(t-Aci));I+=s.c(r-o,w)*.8;for(int k=1;k<4;k++)I+=s.c(r-Yol.x-.30*k,w*.7)*.22*step(.5,frac(t*6.37));
  float n=Nu;float on=a*(1.-e*e)/(1.+e*cos(n));float2 g=on*float2(cos(n+Aci),sin(n+Aci));I+=(1.-smoothstep(.022,.04,length(b-g)))*1.4+s.c(length(b-g)-.075,w)*(.5+.5*sin(T*5.));}
else if(Tip<1.5){float2 g=abs(frac(float2(p.x*4.,p.y*4.)+.5)-.5);I+=.16*(1.-smoothstep(.0,.05,min(g.x,g.y)));float x=p.x*9.-T*3.1;float k=sin(x*2.3)*.5+sin(x*5.7+1.3)*.3+sin(x*11.9+.4)*.2;float zarf=.25+.75*pow(saturate(.5+.5*sin(x*.42)),2.);float y=k*zarf*Ses*.62+(s.h(float2(floor(p.x*140.),floor(T*24.)))-.5)*.05;I+=s.c(p.y-y,w*1.5)*1.25;}
else if(Tip<2.5){for(int k=1;k<4;k++)I+=s.c(length(p)-.23*k,w)*.6;I+=(s.c(p.x,w)*step(abs(p.y),.86)+s.c(p.y,w)*step(abs(p.x),1.05))*.45;float2 g=p-Yol.xy;I+=(s.c(g.x,w*1.3)*step(abs(g.y),.16)+s.c(g.y,w*1.3)*step(abs(g.x),.16))*1.3;}
else if(Tip<3.5){float r=length(p);if(r<1.){float t=atan2(p.y,p.x);float a=T*1.05;float d=frac((a-t)/6.2831853);I+=pow(1.-d,6.)*.42;for(int k=1;k<4;k++)I+=s.c(r-.31*k,w*.8)*.35;I+=(s.c(p.x,w*.7)+s.c(p.y,w*.7))*.22;float2 M[8]={N0.xy,N1.xy,N2.xy,N3.xy,N4.xy,N5.xy,N6.xy,N7.xy};float K[8]={N0.z,N1.z,N2.z,N3.z,N4.z,N5.z,N6.z,N7.z};
  for(int k=0;k<8;k++)if(K[k]>.01){float2 c=M[k];float z=frac((a-atan2(c.y,c.x))/6.2831853);I+=(1.-smoothstep(.02,.05,length(p-c)))*K[k]*(.25+1.3*exp(-z*3.2));}}I*=1.-smoothstep(.97,1.0,r);}
else{float2 v=float2(uv.x,1.-uv.y);v.x+=.004*sin(v.y*90.+T*13.)*step(.985,s.h(float2(floor(T*3.),1.)));float l=dot(G.SampleLevel(GSampler,v,0.).rgb,float3(.3,.59,.11));float av=dot(G.SampleLevel(GSampler,float2(.5,.5),7.).rgb,float3(.3,.59,.11));l*=.42/max(av,1e-5);l=pow(saturate(l/(1.+.55*l)),.8);float b=frac(v.y*.8-T*.07);l=l*.85+.05+.07*smoothstep(.9,1.,b)+(s.h(v*float2(311.,173.)+floor(T*25.))-.5)*.10;R=l*float3(.86,.95,1.);}
float iz=.80+.20*sin(uv.y*(Tip>3.5?760.:520.));float k=1.-smoothstep(.86,1.02,max(abs(q.x),abs(q.y)));float3 c=(Tip>3.5?R:(I+.035)*Renk)*iz*k;return c*Acik*Parlak'''+PE+';'
    c=m.h(kod,F3,uv=uv,T=m.n('Time'),Tip=m.sp('Tip',0),En=m.sp('En',1.25),Acik=m.sp('Acik',1),Parlak=m.sp('Parlak',1.1),Aci=m.sp('Aci',0),Nu=m.sp('Nu',0),Ses=m.sp('Ses',.5),Yol=m.vp('Yol',(.12,.6,.2)),Renk=m.vp('Renk',(1.,.62,.22)),G=m.n('TextureObjectParameter',parameter_name='Goruntu',texture=bos),**I)
    m.cik(c,'MP_EMISSIVE_COLOR');m.cik(m.h('return float3(.012,.014,.013);'),'MP_BASE_COLOR');m.cik(m.h('return .16;',M1),'MP_ROUGHNESS');m.bit()
@adim('Esya modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for a in tuple(x for x in AD if x not in('Yatak','Masa','Tutamak','Aletler','Yiyecek','Kart','Yan','Konsol','Koltuk'))+('Hub','Gozlem','Bahce','HubCam','GozlemCam','BahceCam')+tuple('Is_'+x for x in('Yama','Cikis','Duman','Basinc','Ok','Oklar','Bol1','Bol2','Bol3','Bol4'))+YE+('Kart1','Kart2','Kart3','Kart4','Bidon','Cam','Ibre','Cark','ArizaKapak','Uyari','SigortA','SigortB','OlcerIbre','OlcerDugme','ProbK','ProbS','Sigort','Tork','Tornavida'):
        n='SM_AL_'+a;x=iceri(K+'Modeller/'+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);[x.set_material(i,eal.load_asset('/Game/Aether9/Itv/Materials/M_IV_Isik' if 'Isik' in str(q.material_slot_name) else '/Game/Aether9/Itv/Materials/M_IV_Cam' if a[-3:]=='Cam' and a!='Cam' else G+'Materials/'+(str(q.material_slot_name) if a in('Oda','Hub','Gozlem','Bahce') else 'M_AL_'+{'Kart1':'Kart','Kart2':'Kart','Kart3':'Kart','Kart4':'Kart','Bidon':'Erzak','Cark':'Kapi','ArizaKapak':'ArizaKutu','SigortA':'ArizaKutu','SigortB':'ArizaKutu','OlcerIbre':'Olcer','OlcerDugme':'Olcer','ProbK':'Olcer','ProbS':'Olcer','Sigort':'Aletler','Tork':'Aletler','Tornavida':'Aletler','Ibre':'Panel','Cam':'Ekran'}.get(a,'Isaret' if a[:3]=='Is_' else 'Yiyecek' if a in YE else a)))) for i,q in enumerate(x.static_materials)]
        sms.remove_collisions(x);sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);a=='Kubbe' and x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
