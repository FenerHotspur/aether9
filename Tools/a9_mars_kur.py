# Mars ve drone varlık hattı: dokular, malzemeler, modeller, sesler. Tekrar çalıştırılabilir. Rapor: Saved/A9_MARS_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_MARS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Mars/';K=P+'Kaynak_Varliklar/Mars/';UL=unreal.MaterialShadingModel.MSM_UNLIT;TC=unreal.TextureCompressionSettings;PE='*ResolvedView.OneOverPreExposure';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;T={}
GUR='struct N{float h(float3 p){p=frac(p*.3183099+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1.),f.x),f.y),f.z);}float b(float3 p){return n(p)*.5+n(p*2.03)*.27+n(p*4.1)*.15+n(p*8.3)*.08;}};N q;'
# Gün batımı (bat): sahibin A9-M-ATM-001 resmine en küçük karelerle uyduruldu, ortalama sapma .028 (/tmp/fit.py, 25 Aralık 2026).
# Mars göğü (ekran birimi, 1 = beyaz): gündüz toz rengi, ufka doğru açık; ince toz ışığı ileri saçar, güneşin çevresi mavidir ve alçak güneşte belirginleşir. Toz: havadaki toz payı.
GOK='''struct S{float3 g(float3 v,float3 s,float Toz){float u=saturate(v.z);float gun=smoothstep(-.12,.28,s.z);float alc=1.-smoothstep(.02,.45,s.z);
float3 uf=lerp(float3(.050,.045,.052),float3(.52,.375,.245),gun),te=lerp(float3(.004,.005,.010),float3(.245,.165,.105),gun);uf=lerp(uf,float3(.30,.245,.225)*lerp(.35,1.,gun),alc*.75);te=lerp(te,te*float3(.62,.70,.95),alc*.7);
float3 c=lerp(uf,te,pow(u,.40));float a=acos(clamp(dot(v,s),-1.,1.));float3 m=float3(.42,.66,1.);float isi=smoothstep(-.10,.02,s.z);
c+=m*(exp(-a*4.2)*lerp(.10,.34,alc)+exp(-a*17.)*lerp(.25,.70,alc))*isi;float bat=(1.-smoothstep(.05,.30,s.z));float e2=1.-.9*exp(-u*3.24);float bu=(u-.184)/.158;float3 gb=float3(.060,.020,.016)+float3(.306,.292,.258)*exp(-bu*bu)*exp(-a*.99)+float3(1.164,.889,.661)*exp(-a*3.15)*e2+float3(.02,.481,.896)*exp(-a*8.45);c=lerp(c,gb*lerp(.06,1.,isi),bat);c=lerp(c,uf*float3(1.02,.88,.74),Toz*.75);return c;}};S sk;'''
HAVA='float3 vv=wp-cam;float dd=length(vv);float3 vd=vv/max(dd,1.);float tr=exp(-dd/lerp(9.5e5,9.e4,Toz));float3 s=normalize(Gun);float3 pus=sk.g(normalize(float3(vd.xy,max(vd.z,.015))),s,Toz);float3 am=(sk.g(normalize(float3(.3,.2,1.)),s,Toz)*.55+sk.g(float3(1.,0.,.05),s,Toz)*.45)*(.55+.45*nw.z)+float3(.05,.028,.015)*saturate(-nw.z+.3)*smoothstep(-.1,.3,s.z);'
def ortak(m,**x): return dict(wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),nw=m.n('PixelNormalWS'),Gun=m.vp('Gun',(.5,.3,.7)),Toz=m.sp('Toz',.0),**x)
def bagla(m,c,mars='1.'):                                # güneş gerçek yönlü ışık; gökyüzü dolgusu ve uzaklık pusu burada
    o=ortak(m,c=c);x=dict(Mars=m.sp('Mars',1.)) if mars=='Mars' else {}
    m.cik(m.h(GOK+HAVA+'return c*lerp(1.,tr,%s);'%mars,**o,**x),'MP_BASE_COLOR');m.cik(m.h(GOK+HAVA+'return (c*am*tr*1.05+pus*(1.-tr))*%s'%mars+PE+';',**o,**x),'MP_EMISSIVE_COLOR')
@adim('Mars dokulari')
def _():
    for n,k in(('T_MR_Zemin',0),('T_MR_Bazalt',0),('T_MR_Kum',0),('T_MR_ZeminN',1),('T_MR_Kaya',0),('T_DR_Govde',0),('T_MU_Us',0),('T_MU_Mhlv',0),('T_MU_Is',0),('T_MR_Duvar',0)):
        t=iceri(K+'Doku/%s.png'%n,'Textures',n)
        for a,v in dict(srgb=not k,compression_settings=TC.TC_NORMALMAP if k else TC.TC_BC7,max_texture_size=2048 if n[:5]=='T_MU_' or n=='T_MR_Duvar' else 1024).items(): t.set_editor_property(a,v)
        eal.save_loaded_asset(t);T[n]=t
def ornek(m,n): return m.n('TextureObjectParameter',parameter_name=n,texture=T[n],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if n.endswith('N') else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
@adim('Mars malzemeleri')
def _():
    m=Mat('M_MR_Zemin','Materials');lp=m.n('LocalPosition');u1=m.n('TextureCoordinate',coordinate_index=1);vn=m.n('VertexNormalWS');cam=m.n('CameraPositionWS');wp=m.n('WorldPosition')
    c=m.h(GUR+'''float3 p=lp;float dd=length(wp-cam);float uz=smoothstep(1200.,9000.,dd);float2 a=p.xy/300.,b=float2(p.x*.819-p.y*.574,p.x*.574+p.y*.819)/1130.;
float3 z=lerp(Z.Sample(ZSampler,a).rgb,Z.Sample(ZSampler,b).rgb,.35+.45*uz);float mk=q.b(float3(p.xy*.00045,1.)),mo=q.b(float3(p.xy*.006,7.));z*=.62+.42*mk+.22*mo;z=lerp(z,z*float3(.80,.74,.72),smoothstep(.45,.72,q.b(float3(p.xy*.00012,3.))));
float3 bz=lerp(B.Sample(BSampler,p.xy/420.).rgb,B.Sample(BSampler,b*.9).rgb,.5*uz);float bw=smoothstep(.35,.62,u1.x+(q.n(float3(p.xy*.011,2.))-.5)*.5+(bz.r-.35)*.4);
float2 ks=abs(nv.x)>abs(nv.y)?float2(p.y,p.z):float2(p.x,p.z);float ol=lerp(1.,9.,smoothstep(6000.,60000.,dd));float3 ka=lerp(Q.Sample(QSampler,float2(ks.x/560.,-ks.y/380.)).rgb,Q.Sample(QSampler,float2(ks.x/5200.,-ks.y/3600.)).rgb,smoothstep(1500.,12000.,dd));
float bant=q.n(float3(p.z*.021,1.,4.))*.6+q.n(float3(p.z*.0042,5.,2.))*.4;ka*=lerp(.62,1.16,bant);ka=lerp(ka,ka*float3(.86,.66,.55),smoothstep(.5,.7,q.n(float3(p.z*.0013,8.,1.)))*.7);float kw=smoothstep(.30,.60,u1.y+(q.n(float3(p.xy*.02,p.z*.02))-.5)*.35);
float3 c=lerp(z,bz*.85,bw*.85);c=lerp(c,ka*.9,kw);c=lerp(c,z,smoothstep(.90,.975,nv.z)*kw*.96);float L=dot(c,float3(.3,.59,.11));c=(L+(c-L)*.80)*.92;float kr=Kir*smoothstep(.55,.93,nv.z)*smoothstep(.40,.60,q.b(float3(p.xy*.0011,5.))*.55+q.b(float3(p.xy*.013,6.))*.45+.10*(1.-bz.r))*(.55+.45*q.n(float3(p.xy*.21,1.)));return lerp(c,float3(.60,.62,.64),kr*.72);''',Kir=m.sp('Kir',0.),lp=lp,u1=u1,nv=vn,wp=wp,cam=cam,Z=ornek(m,'T_MR_Zemin'),B=ornek(m,'T_MR_Bazalt'),Q=ornek(m,'T_MR_Kum'))
    n=m.h('float f=saturate(1.-length(wp-cam)/6000.);float2 a=lp.xy/300.;float3 n=T1.Sample(T1Sampler,a).xyz;n=normalize(float3(n.xy*(.35+1.1*f)*(1.-.7*u1.y),1.));return n;',lp=lp,u1=u1,wp=wp,cam=cam,T1=ornek(m,'T_MR_ZeminN'));m.cik(n,'MP_NORMAL')
    bagla(m,c);m.cik(m.n('Constant',r=.94),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.15),'MP_SPECULAR');m.bit()
    m=Mat('M_MR_Kaya','Materials');lp=m.n('LocalPosition');u1=m.n('TextureCoordinate',coordinate_index=1);vn=m.n('VertexNormalWS')
    c=m.h(GUR+'''float3 a=K1.Sample(K1Sampler,uv).rgb;float3 b=lerp(B.Sample(BSampler,lp.xz/90.).rgb,Z.Sample(ZSampler,lp.yz/120.).rgb,.35);float l=dot(a,float3(.3,.59,.11));b*=lerp(.8,1.2,l)*lerp(float3(1.,1.,1.),a/max(l,.05),.5);
float3 c=lerp(a,b,smoothstep(.45,.85,u1.x));float t=smoothstep(.55,.95,nv.z)*(.35+.5*q.n(lp*.06))+smoothstep(.30,.02,u1.y)*.7;c=lerp(c,Z.Sample(ZSampler,lp.xy/140.).rgb*.85,saturate(t));float L=dot(c,float3(.3,.59,.11));c=(L+(c-L)*.80)*.88;return lerp(c,float3(.62,.64,.66),Kir*smoothstep(.50,.92,nv.z)*smoothstep(.34,.56,q.b(lp*.05))*.75);''',Kir=m.sp('Kir',0.),lp=lp,u1=u1,nv=vn,uv=m.n('TextureCoordinate'),K1=ornek(m,'T_MR_Kaya'),B=ornek(m,'T_MR_Bazalt'),Z=ornek(m,'T_MR_Zemin'))
    bagla(m,c);m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');m.m.set_editor_property('used_with_instanced_static_meshes',True);m.bit()
    # drone gövdesi: Ay'da yalnız güneş, Mars'ta gök dolgusu ve pus; üste ve ayağa yerin tozu oturur
    m=Mat('M_DR_Govde','Materials');s=m.n('TextureSample',texture=T['T_DR_Govde']);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS')
    c=m.h(GUR+'float n=q.b(lp*.09);float t=saturate((nv.z-.35)*.5*n+saturate(1.-lp.z/26.)*(.25+.5*n))*Kir;return lerp(c*c*.35+c*.62,lerp(float3(.13,.126,.118),float3(.42,.235,.13),Mars),t);',c=s,lp=lp,nv=vn,Kir=m.sp('Kir',.8),Mars=m.sp('Mars',1.))
    bagla(m,c,'Mars');m.cik(m.h('float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b));float al=smoothstep(.28,.55,(mx-mn)/max(mx,.05))*step(c.b,c.r)*step(uv.x,.40);return saturate(al*.9);',M1,c=s,uv=m.n('TextureCoordinate')),'MP_METALLIC');m.cik(m.h('return .44+.25*(1.-dot(c,float3(.3,.59,.11)));',M1,c=s),'MP_ROUGHNESS');m.bit()
    # yerleşim: boyalı metal ve bez; dipten yükselen pas rengi toz, üstlerde ince toz
    for ad,dk in(('M_MR_Us','T_MU_Us'),('M_MR_Mhlv','T_MU_Mhlv'),('M_MR_Is','T_MU_Is')):
        m=Mat(ad,'Materials',two_sided=False);t=m.n('TextureSample',texture=T[dk]);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS')
        c=m.h(GUR+'float a=q.b(lp*.013),b=q.n(lp*.11),d=q.n(lp*.6);float t=saturate(1.-lp.z/(70.+110.*a))*(.35+.6*b)+saturate(nv.z*1.3-.4)*(.18+.42*a);t=saturate(t*(.8+.4*d));float3 k=c*c*.55+c*.38;k=lerp(k*(.90+.16*b),%s*(.8+.4*d),t*%s);return lerp(k,float3(.62,.64,.66),Kir*smoothstep(.45,.9,nv.z)*smoothstep(.34,.58,a*.6+d*.4)*.7);'%(('lerp(float3(.13,.126,.118),float3(.40,.215,.115),Mars)','(.45+.40*Mars)') if ad=='M_MR_Is' else ('float3(.40,.215,.115)','.85')),Kir=m.sp('Kir',0.),c=t,lp=lp,nv=vn,**(dict(Mars=m.sp('Mars',1.)) if ad=='M_MR_Is' else {}));bagla(m,c,'Mars' if ad=='M_MR_Is' else '1.')
        m.cik(m.h('return .50+.35*(1.-dot(c,float3(.3,.59,.11)));',M1,c=t),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.bit()
    # yaşam kümesi (Tools/a9_mu_kume.py): doku yok, tür numarası köşede. UV0 metre, UV1 = (tür, köşe karanlığı). Tozlu yüzeylerin pürüzlülüğü .78-.92; toz yukarı bakan yüzeye oturur.
    m=Mat('M_MR_Kume','Materials');u0=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS')
    KC=m.h(GUR+'''int k=(int)floor(u1.x);float3 p=lp;float a=q.b(p*.012),b=q.n(p*.09),d=q.n(p*.55);float3 zt=Z.Sample(ZSampler,p.xy/300.).rgb;float3 c=float3(.40,.39,.37)*(.85+.25*b);float r=.50;float me=.55;float tz=1.;
if(k==0){float2 w=frac(u.xy/.011)-.5;float or=.97+.06*(abs(w.x)-abs(w.y))*saturate(1.-dd/900.);float2 ek=abs(frac(u.xy/float2(1.59,.92))-.5);float dk=smoothstep(.487,.494,max(ek.x,ek.y));float ak=smoothstep(.45,.75,q.n(float3(u.x*7.,u.y*.8,3.))*.6+q.n(float3(u.x*19.,u.y*1.7,9.))*.4)*saturate(1.-nv.z);float cz=smoothstep(.07,.0,abs(q.b(float3(u.xy*2.3,5.))-.5));c=float3(.60,.565,.505)*(.84+.22*a+.10*b)*or*(1.-.30*dk)*(1.-.16*cz);c=lerp(c,float3(.42,.27,.17),ak*.34);r=.82;me=0.;}
else if(k==2){float2 ek=abs(frac(u.xy/float2(1.02,.86)+.31)-.5);float dk=smoothstep(.488,.494,max(ek.x,ek.y));float sy=smoothstep(.63,.70,q.b(p*.045+3.)+.10*d);c=float3(.60,.575,.53)*(.86+.18*a+.08*b)*(1.-.55*dk);c=lerp(c,float3(.23,.115,.06),sy*.8);r=.60+.2*sy;me=0.;}
else if(k==3){float2 g=u.xy/.158;float2 f=abs(frac(g)-.5);float cl=smoothstep(.455,.48,max(f.x,f.y));float ko=step(.86,f.x+f.y);float in_=smoothstep(.40,.46,abs(frac(g.y*3.)-.5))*saturate(1.-dd/700.);float ton=q.h(float3(floor(g),1.));c=float3(.014,.019,.045)*(.7+.7*ton);c=lerp(c,float3(.24,.24,.24),saturate(cl*.55+ko*.7+in_*.18));r=.20;me=.0;tz=1.35;}
else if(k==4){c=float3(.040,.037,.035)*(.8+.4*b);r=.88;me=0.;tz=1.5;}
else if(k==5){c=float3(.006,.007,.008);r=.10;me=0.;tz=.55;}
else if(k==6){c=float3(.60,.59,.565)*(.82+.25*b);r=.34;me=.72;tz=.8;}
else if(k==7){float L=dot(zt,float3(.3,.59,.11));c=(L+(zt-L)*.80)*.92*(.70+.30*a);r=.94;me=0.;tz=0.;}
else if(k==8){c=float3(.40,.135,.040)*(.75+.35*b);r=.66;me=0.;}
else if(k==9){c=float3(.085,.085,.085)*(.8+.4*b);r=.55;me=.4;}
else if(k==10){c=float3(.40,.38,.35)*(.8+.3*d);r=.92;me=0.;}
float t=saturate(nv.z*1.25-.30)*(.20+.75*smoothstep(.30,.72,a*.75+b*.35))+saturate(1.-p.z/(45.+90.*a))*(.40+.5*b)*saturate(1.-abs(nv.z)*.4);t=saturate(t*tz*(.85+.3*d))*.86;float3 tc=zt*float3(.98,.92,.88);c=lerp(c,tc,t);r=lerp(r,.90,t);me*=1.-t;
c=lerp(c,float3(.62,.64,.66),Kir*smoothstep(.45,.9,nv.z)*smoothstep(.34,.58,a*.6+d*.4)*.8);if(k!=5)r=max(r,k==3?.30:.34);return float4(c,floor(r*63.+.5)+saturate(me)*.98);''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,u=u0,u1=u1,lp=lp,nv=vn,dd=m.h('return length(wp-cam);',M1,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS')),Z=ornek(m,'T_MR_Zemin'),Kir=m.sp('Kir',0.))
    o=ortak(m,c=KC,u1=u1);m.cik(m.h(GOK+HAVA+'return c.rgb*lerp(1.,tr,1.);',**o),'MP_BASE_COLOR')
    m.cik(m.h(GOK+HAVA+'''float ao=saturate(u1.y);ao=lerp(ao,sqrt(ao),.35);float me=frac(c.a);float3 rf=reflect(vd,normalize(nw));float3 gk=sk.g(normalize(float3(rf.xy,abs(rf.z)+.02)),s,Toz)*(rf.z>0.?1.:.45);float cam_=step(5.,u1.x)*step(u1.x,6.);float fr=.05+.95*pow(1.-saturate(-dot(vd,normalize(nw))),5.);
float3 e=c.rgb*am*ao*(1.-.6*me)*1.05+c.rgb*gk*me*ao*.9+gk*fr*cam_*.85;return (e*tr+pus*(1.-tr))'''+PE+';',**o),'MP_EMISSIVE_COLOR')
    m.cik(m.h('return floor(c.a)/63.;',M1,c=KC),'MP_ROUGHNESS');m.cik(m.h('return frac(c.a);',M1,c=KC),'MP_METALLIC');m.cik(m.n('Constant',r=.35),'MP_SPECULAR');m.bit()
    m=Mat('M_MR_UsCam','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);o=ortak(m)
    m.cik(m.h(GOK+HAVA+'float3 r=reflect(vd,normalize(nw));return sk.g(normalize(float3(r.xy,abs(r.z)+.02)),s,Toz)*.9'+PE+';',**o),'MP_EMISSIVE_COLOR');m.cik(m.h('float f=pow(1.-saturate(abs(dot(normalize(nw),normalize(cam-wp)))),3.);return .14+.6*f;',M1,nw=o['nw'],cam=o['cam'],wp=o['wp']),'MP_OPACITY');m.bit()
    m=Mat('M_MR_Gok','Materials',shading_model=UL,two_sided=True);o=dict(wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Gun=m.vp('Gun',(.5,.3,.7)),Toz=m.sp('Toz',0.),Fobos=m.vp('Fobos',(-.5,.2,.6)),Duvar=m.vp('Duvar',(1.,0.,0.)),Bulut=m.sp('Bulut',.6),Zmn=m.n('Time'),Dv=ornek(m,'T_MR_Duvar'))
    # Fobos en çok 0.20 derece görünür, patates biçimli; Deimos parlak bir nokta. Güneş 0.35 derece: Dünya'dakinin üçte ikisi.
    m.cik(m.h(GUR+GOK+'''float3 v=normalize(wp-cam),s=normalize(Gun);float3 c=sk.g(v,s,Toz);float a=acos(clamp(dot(v,s),-1.,1.));c+=float3(1.,.97,.92)*(1.-smoothstep(.0028,.0034,a))*lerp(5.,.6,Toz)*smoothstep(-.02,.01,s.z);
float3 f=normalize(Fobos);float3 e=normalize(cross(f,float3(0,0,1))),g=cross(e,f);float2 p=float2(dot(v,e),dot(v,g))/.00175;float r=length(p*float2(1.,1.28));float i=dot(v,f)>0.?1.-smoothstep(.88,1.04,r+.12*q.n(float3(p*2.,1.))):0.;float gun=smoothstep(-.12,.28,s.z);c=lerp(c,c+float3(.16,.15,.145)*lerp(1.,.35,gun)*saturate(.35+p.x*.7),i);
float bk=1./(max(v.z,0.)+.12);float2 bp=v.xy*bk+Zmn*.0004;float bw=q.b(float3(bp*.5,4.)),bu=q.b(float3(bp.x*.55+bw*1.6,bp.y*3.1+bw*2.2,2.));float bm=smoothstep(.46,.80,bu)*smoothstep(.03,.22,v.z)*Bulut*(1.-Toz);c=lerp(c,c*1.12+float3(.13,.135,.15)*lerp(.12,1.,gun),bm*.6);
if(Duvar.z>.0005){float2 dy=normalize(Duvar.xy);float az=atan2(dy.x*v.y-dy.y*v.x,dot(dy,v.xy)),el=asin(clamp(v.z,-1.,1.));float ek=saturate(1.-pow(abs(az)/1.45,4.));float yk=Duvar.z*1.35*(.72+.55*q.n(float3(az*3.1,3.,5.)))*ek+1e-4;float kk=az/(Duvar.z*4.1);float2 du=float2(lerp(.13,.5,abs(frac(kk*.5+.27)*2.-1.)),1.-el/yk);float2 kay=(float2(q.b(float3(du*float2(26.,5.),Zmn*.05)),q.b(float3(du*float2(26.,5.)+7.,Zmn*.05)))-.5)*float2(.010,.07);du+=kay*saturate(1.2-du.y);
if(du.x>0.&&du.x<1.&&du.y>0.){float4 t=Dv.SampleLevel(DvSampler,float2(du.x,min(du.y,.985)),0.);float3 tc=t.rgb*1.30*lerp(.16,1.,gun);tc*=lerp(1.02,.72,saturate(dot(dy,normalize(s.xy+1e-4))*.5+.5));c=lerp(c,lerp(tc,sk.g(normalize(float3(v.xy,.02)),s,Toz),.22),t.a);}}
float gec=1.-smoothstep(-.16,.02,s.z);float3 d=v*420.;float3 h=floor(d);float w=q.h(h);c+=step(.9975,w)*(1.-smoothstep(.10,.32,length(frac(d)-.5)))*frac(w*913.)*gec*.8*saturate(v.z*6.);return c'''+PE+';',**o),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_MR_Hortum','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);uv=m.n('TextureCoordinate');o=ortak(m,uv=uv,Zmn=m.n('Time'))
    KD='float y=1.-uv.y;float n=q.b(float3(uv.x*9.+Zmn*1.1,y*7.-Zmn*.55,Zmn*.08)),n2=q.n(float3(uv.x*28.+Zmn*2.6,y*22.-Zmn*1.3,3.));float k=pow(saturate(abs(dot(normalize(nw),normalize(cam-wp)))),1.4);float op=k*smoothstep(.24,.70,n*.8+n2*.25)*smoothstep(0.,.03,y)*(1.-smoothstep(.45,1.,y));'
    m.cik(m.h(GUR+GOK+HAVA+KD+'return lerp(pus*1.25,float3(.62,.42,.27),.45)*lerp(.75,1.05,n)'+PE+';',**o),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+KD+'return op*.42;',M1,uv=uv,Zmn=o['Zmn'],nw=o['nw'],cam=o['cam'],wp=o['wp']),'MP_OPACITY');m.bit()
@adim('Kazilan toprak')
def _():
    m=Mat('M_MR_Toprak','Materials');lp=m.n('LocalPosition');Ma=m.sp('Mars',1.)
    c=m.h(GUR+'float a=q.b(lp*.05),b=q.n(lp*.5);return lerp(float3(.115,.112,.105),float3(.36,.185,.095),Mars)*(.62+.45*a+.25*b);',lp=lp,Mars=Ma);bagla(m,c,'Mars');m.cik(m.n('Constant',r=.95),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.15),'MP_SPECULAR');m.m.set_editor_property('used_with_instanced_static_meshes',True);m.bit()
@adim('Inis tozu')
def _():
    # Yüzü kameraya dönük kart: örnek başına tohum ve saydamlık. Renk havadaki tozla aynı pus işlevinden gelir.
    m=Mat('M_MR_Toz','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);m.m.set_editor_property('used_with_instanced_static_meshes',True)
    uv=m.n('TextureCoordinate');D=[m.n('PerInstanceCustomData',data_index=i) for i in range(2)];S=m.sp('Saat',0);o=ortak(m,uv=uv,sd=D[0],Saat=S)
    KD='float2 c=(uv-.5)*2.;float r=length(c);float nz=q.b(float3(uv*2.2,sd*37.+Saat*.12)),n2=q.b(float3(uv*6.+sd*11.,Saat*.25+sd*5.));float a=saturate((1.-r)*1.5)*smoothstep(.22,.66,nz*.72+n2*.36-r*.10);'
    m.cik(m.h(GUR+GOK+HAVA+KD+'return lerp(pus*1.5,float3(.92,.66,.45),.55)*lerp(.66,1.12,nz)'+PE+';',**o),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+KD+'return saturate(a*al)*saturate(length(cam-wp)/600.-.4);',M1,uv=uv,sd=D[0],al=D[1],Saat=S,cam=o['cam'],wp=o['wp']),'MP_OPACITY');m.bit()
@adim('Drone kamerasi')
def _():
    m=Mat('M_DR_Kamera','Materials',material_domain=unreal.MaterialDomain.MD_POST_PROCESS,blendable_location=unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING);I=unreal.SceneTextureId;st=lambda k:(m.n('SceneTexture',scene_texture_id=k),'Color')
    # Kip: 0 görünür, 1 ısı (güneş açısından kestirim, gölge resimden), 2 gece (parlaklık yükseltme), 3 mineral (yüzey renginin oranları). Kopuk: telsiz payı düştükçe satır kayar, karlanır.
    m.cik(m.h('''float2 u=GetViewportUV(Parameters);float t=floor(View.RealTime*24.);float kar=frac(sin(dot(floor(u*float2(960.,540.))+frac(t*.618)*97.,float2(12.9898,78.233)))*43758.5453);
float kop=saturate((.30-Isaret)/.30);float sat=frac(sin(floor(u.y*70.)*7.1+t*3.3)*4375.85);float2 w=u+float2(step(1.-kop*.55,sat)*(sat-.5)*.10*kop,0.);float2 d=w-.5;w=.5+d*(1.+.018*dot(d,d)*4.-.018);
float3 r=SceneTextureLookup(ViewportUVToSceneTextureUV(clamp(w,.001,.999),14),14,false).rgb;float l=dot(r,float3(.3,.59,.11));float3 c=r;float gok=step(3.e6,De.r);float3 n=normalize(No.rgb);float3 s=normalize(Gun);
if(Kip>.5&&Kip<1.5){float lin=l*l;float al=max(dot(Bc.rgb,float3(.3,.59,.11)),.04);float isik=saturate(lin/al*1.6);float cs=saturate(dot(n,s))*smoothstep(.10,.45,isik);float T4=Yut*cs/(.95*5.670374e-8)+pow(Taban,4.);float K=pow(T4,.25);float x=saturate((K-Alt)/(Ust-Alt));x=lerp(x,.02,gok);x=saturate(x+(kar-.5)*.035);
c=x<.33?lerp(float3(.02,.01,.10),float3(.42,.05,.52),x/.33):x<.66?lerp(float3(.42,.05,.52),float3(.96,.45,.10),(x-.33)/.33):lerp(float3(.96,.45,.10),float3(1.,.97,.72),(x-.66)/.34);}
else if(Kip>1.5&&Kip<2.5){float g=1.-exp(-pow(l,1.25)*Kazanc);g+=(kar-.5)*(.05+.012*Kazanc)*(1.-g*.6);float vg=1.-dot(d,d)*1.3;c=saturate(g)*vg*float3(.80,1.,.96);}
else if(Kip>2.5){float3 b=Bc.rgb+1e-3;float dm=b.r/b.b,pa=dot(b,float3(.33,.34,.33));float hem=smoothstep(1.9,3.4,dm),baz=1.-smoothstep(.06,.13,pa),tab=smoothstep(.20,.34,pa)*smoothstep(.95,.70,n.z);float3 f=lerp(float3(.55,.42,.34),float3(.95,.58,.16),hem);f=lerp(f,float3(.28,.40,.72),baz);f=lerp(f,float3(.20,.85,.86),tab);c=lerp(l*f*2.1,l.xxx*.8,gok);}
else c+=(kar-.5)*.022*(1.+Yakin*.12);
c=lerp(c,lerp(l.xxx,kar.xxx,.75),kop*kop*.85);c*=1.-.05*kop*sin(u.y*1400.);return c;''',De=st(I.PPI_SCENE_DEPTH),No=st(I.PPI_WORLD_NORMAL),Bc=st(I.PPI_BASE_COLOR),R0=st(I.PPI_POST_PROCESS_INPUT0),Kip=m.sp('Kip',0),Isaret=m.sp('Isaret',1),Kazanc=m.sp('Kazanc',6),Yakin=m.sp('Yakin',1),Gun=m.vp('Gun',(.5,.3,.7)),Yut=m.sp('Yut',1211.),Taban=m.sp('Taban',120.),Alt=m.sp('Alt',120.),Ust=m.sp('Ust',390.)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Mars modelleri')
def _():
    R['mesh']=[]
    for f in sorted(os.listdir(K+'Modeller')):
        n=f[:-4];x=iceri(K+'Modeller/'+f,'Meshes',n)
        if not x: R['hata'].append('mesh '+n);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,s in enumerate(x.static_materials):
            k=str(s.material_slot_name).split('.')[0];y=G+'Materials/'+k
            x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,k))
        if n!='SM_MR_Hortum': x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
@adim('Drone sesleri')
def _():
    for f in sorted(os.listdir(K+'Ses')): x=iceri(K+'Ses/'+f,'Audio',f[:-4]);x.set_editor_property('looping',True);eal.save_loaded_asset(x)
R['bitti']=True;kaydet()
