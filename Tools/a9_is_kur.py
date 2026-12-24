# Meridian istasyonu varlık hattı: dokular, malzemeler, modeller, sesler, telsiz. Tekrar çalıştırılabilir. Rapor: Saved/A9_IS_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_is_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_IS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Station/';KI=P+'Kaynak_Varliklar/Station/';AV='/Game/Aether9/Vehicles/';IND=P+'Kaynak_Varliklar/Indirilen/ambientCG/'
T=unreal.TextureCompressionSettings
def doku(yol,ad,c,srgb,mx):
    x=iceri(yol,'Textures',ad)
    if not x: R['hata'].append('doku '+ad);return None
    for k,v in dict(srgb=srgb,compression_settings=c,max_texture_size=mx,never_stream=False).items(): x.set_editor_property(k,v)
    if c==T.TC_NORMALMAP: x.set_editor_property('flip_green_channel',False)
    eal.save_loaded_asset(x);R.setdefault('doku',[]).append([ad,x.blueprint_get_size_x(),mx]);return x
@adim('Istasyon dokulari')
def _():
    doku(KI+'Dokular/T_IS_Pano.png','T_IS_Pano',T.TC_DEFAULT,True,4096);doku(KI+'Dokular/T_IS_Pano_I.png','T_IS_Pano_I',T.TC_DEFAULT,True,2048);doku(KI+'Dokular/T_IS_Pano_M.png','T_IS_Pano_M',T.TC_MASKS,False,2048);doku(KI+'Dokular/T_IS_Pano_N.png','T_IS_Pano_N',T.TC_NORMALMAP,False,2048)
    # ambientCG (CC0), kaynak 2K; oyunda 1K
    for k,ad in(('Fabric030','Kumas'),('Rubber004','Kaucuk'),('Metal009','Metal')):
        for ek,c,s in(('NormalDX',T.TC_NORMALMAP,False),('Roughness',T.TC_MASKS,False)):
            y=IND+'%s/%s_2K-JPG_%s.jpg'%(k,k,ek)
            if os.path.exists(y): doku(y,'T_IS_%s_%s'%(ad,ek[0]),c,s,1024)
            else: R.setdefault('indirilmemis',[]).append(y)
@adim('Istasyon malzemeleri')
def _():
    var=lambda n: eal.load_asset(G+'Textures/'+n) if eal.does_asset_exist(G+'Textures/'+n) else None
    PA,PI=var('T_IS_Pano'),var('T_IS_Pano_I')
    # iç yüzeyler: UV metre cinsinden. Isık yoksa bile okunur kalsın diye çok az dolgu ışığı (Dolgu).
    DOL='return c*float3(1.,.93,.82)*.022'+PE+';'
    def ic(ad,renk,puruz,metal=0.,nk='',ndoku=None,olcek=1.,gucu=1.,dolgu=True,rdoku=None,mk=None):
        m=Mat(ad,'Materials',two_sided=True);uv=m.n('TextureCoordinate');lp=m.n('LocalPosition')
        c=m.h(GUR+renk,uv=uv,lp=lp);m.cik(c,'MP_BASE_COLOR');m.cik(m.h(GUR+mk,M1,uv=uv,lp=lp) if mk else m.n('Constant',r=metal),'MP_METALLIC')
        if rdoku: m.cik(m.h('return saturate(%s+(DR.Sample(DRSampler,uv*%s).r-.5)*.5);'%(puruz,olcek),M1,uv=uv,DR=m.tp('Puruzluluk',rdoku,msk=True)),'MP_ROUGHNESS')
        else: m.cik(m.h(GUR+'return %s;'%puruz,M1,lp=lp,uv=uv),'MP_ROUGHNESS')
        if ndoku: m.cik(m.h('float3 a=DN.Sample(DNSampler,uv*%s).rgb;float2 q=a.rg;if(max(q.x,q.y)<=1.01&&a.b>=0.)q=q*2.-1.;float2 k=float2(0.,0.);%s q=q*%s+k;return normalize(float3(q,1.));'%(olcek,nk,gucu),uv=uv,DN=m.tp('Yuzey',ndoku,nrm=True)),'MP_NORMAL')
        elif nk: m.cik(m.h('float2 q=float2(0.,0.),k=float2(0.,0.);%s q+=k;return normalize(float3(q,1.));'%nk,uv=uv),'MP_NORMAL')
        if dolgu: m.cik(m.h(DOL,c=c),'MP_EMISSIVE_COLOR')
        m.bit()
    KN,KR,CN,CR,MN,MR=[var('T_IS_'+a) for a in('Kumas_N','Kumas_R','Kaucuk_N','Kaucuk_R','Metal_N','Metal_R')]
    # duvar: 0,60 x 0,75 m boyalı alüminyum panel, dört vidalı. Üstü kirli krem, alt kuşağı koyu gri-yeşil (çizgi z = -18 cm, her modülde aynı hizada).
    # Yıpranmanın sebebi var: boya panel kenarında ve elin/botun değdiği alt kuşakta kalkar; yağ ve toz derzlerde ve zemine yakın birikir.
    KAP='float2 g=float2(uv.x/.60,uv.y/.75);float2 f=frac(g)-.5;'
    YIP=KAP+'float2 e=abs(f);float d=max(e.x,e.y);float s=smoothstep(.484,.492,d);float alt=saturate((-lp.z-30.)/62.);float kus=smoothstep(-17.4,-18.6,lp.z);float n1=q.b(float3(uv*7.,2.)),n2=q.b(float3(uv*31.,5.)),n3=q.n(float3(uv*120.,1.));float kop=smoothstep(.70,.735,n1*.62+n2*.38+.17*smoothstep(.40,.485,d)+.10*alt*kus);float2 vp=(e-float2(.445,.456))*float2(.60,.75);float vd=length(vp);float vida=1.-smoothstep(.0065,.0080,vd);float vk=(1.-smoothstep(.0080,.0120,vd))*(1.-vida);'
    ic('M_IS_Duvar',YIP+'float3 c=lerp(float3(.56,.545,.475),float3(.150,.165,.140),kus);c*=(.92+.13*q.n(float3(floor(g),3.)))*(.95+.07*n3);c=lerp(c,float3(.055,.052,.046),smoothstep(1.1,.5,abs(lp.z+18.)));float kir=saturate(smoothstep(.42,.80,q.b(float3(uv.x*5.,uv.y*1.1,8.)))*.45+smoothstep(.34,.49,d)*.42*n1*1.6+alt*.40*(.5+n1)+smoothstep(.55,.9,n2)*.10);c=lerp(c,c*float3(.40,.34,.26),kir);c=lerp(c,float3(.36,.355,.34)*(.8+.3*n3),kop);c=lerp(c,float3(.30,.295,.28),vida);c*=1.-.6*vk;return lerp(c,float3(.020,.019,.017),s);',
       '.50+.0',nk='float2 f=float2(frac(uv.x/.60),frac(uv.y/.75))-.5;k+=-f*pow(saturate(max(abs(f.x),abs(f.y))*2.),14.)*2.2;',ndoku=MN,olcek=1.4,gucu=.35,mk=YIP+'return saturate(kop*.85+vida*.9)*(1.-s);')
    _z='float k=q.n(float3(lp.xy*.023,1.)),n1=q.b(float3(lp.xy*.031,4.)),n2=q.b(float3(lp.xy*.17,9.));float iz=smoothstep(.56,.74,n1);float cz=smoothstep(.74,.80,max(q.n(float3(lp.x*.16+lp.y*.05,lp.y*1.5,6.)),q.n(float3(lp.x*1.3,lp.y*.14-lp.x*.06,8.))))*smoothstep(.50,.66,q.b(float3(lp.xy*.06,11.)));float3 c=float3(%s)*(.74+.36*k);c=lerp(c,c*1.55+float3(.018,.017,.014),iz*.55);c=lerp(c,c*.45,smoothstep(.55,.8,n2)*.5);return lerp(c,c*1.7,cz*.5);'
    ic('M_IS_Zemin',_z%'.095,.103,.080','.74',ndoku=CN,rdoku=CR,olcek=1.6,gucu=.9);ic('M_IS_Zemin2',_z%'.140,.124,.098','.74',ndoku=CN,rdoku=CR,olcek=1.6,gucu=.9)
    ic('M_IS_Alu','float n=q.b(lp*.06);return float3(.44,.44,.43)*(.84+.18*q.n(float3(lp.x*.05,lp.y*.05,lp.z*2.2)))*lerp(1.,.62,smoothstep(.45,.8,n));','.42+.16*q.n(float3(lp.x*.04,lp.y*.04,lp.z*1.7))',.88);ic('M_IS_Kaucuk','return float3(.022,.022,.022)*(.8+.4*q.n(lp*.3));','.86')
    BOY=lambda r: 'float k=q.n(lp*.03)*.6+q.n(lp*.35)*.4;float n1=q.b(lp*.045),n2=q.b(lp*.28);float3 c=float3(%s)*(.84+.20*k);c=lerp(c,c*float3(.48,.42,.33),smoothstep(.46,.80,n1)*.55);return lerp(c,float3(.30,.295,.28)*(.8+.3*k),smoothstep(.715,.745,n1*.5+n2*.5));'%r
    BOE=lambda r: 'float ka=q.b(lp*.09),n=q.n(lp*.28)*.40+q.n(lp*.95+3.)*.34+q.n(lp*2.9+7.)*.26;float3 c=float3(%s)*(.74+.34*ka);c=lerp(c,c*float3(.42,.35,.28),smoothstep(.44,.76,q.b(lp*.16+5.))*.62);float as=smoothstep(.655,.668,n+(ka-.5)*.22);float me=smoothstep(.715,.728,n+(ka-.5)*.22);c*=1.-.4*smoothstep(.635,.655,n+(ka-.5)*.22)*(1.-as);c=lerp(c,float3(.58,.56,.50)*(.8+.3*q.n(lp*1.7)),as);return lerp(c,float3(.36,.355,.34),me);'%r
    ic('M_IS_Beyaz',BOY('.62,.60,.53'),'.52+.14*q.n(lp*.08)');ic('M_IS_Zeytin',BOY('.135,.155,.092'),'.56+.12*q.n(lp*.08)');ic('M_IS_Koyu',BOY('.040,.040,.041'),'.60');ic('M_IS_Sari',BOE('.50,.285,.022'),'.42+.26*q.b(lp*.3)');ic('M_IS_Turuncu',BOE('.44,.130,.016'),'.50+.22*q.b(lp*.3)')
    # El çarkı: UV.x = elin tuttuğu yer. Kırmızı boya önce orada pul pul kalkar, altından beyaz astar çıkar; en çok tutulan yerde astar da biter, çelik parlar.
    _v='float w=uv.x;float n=q.n(lp*.62)*.46+q.n(lp*1.7+3.)*.33+q.n(lp*4.6+7.)*.21;float a=n*1.05+w*.30;float as=smoothstep(.800,.818,a);float me=smoothstep(.925,.945,a);float ku=q.b(lp*.22);float yg=smoothstep(.42,.75,q.b(lp*.55+5.));'
    ic('M_IS_Vana',_v+'float3 c=float3(.33,.022,.014)*(.78+.34*ku);c=lerp(c,c*float3(.36,.30,.26),yg*.60*(1.1-w*.55));float kn=smoothstep(.770,.798,a)*(1.-as);c*=1.-.45*kn;float3 b=float3(.62,.60,.54)*(.80+.24*q.n(lp*2.3))*lerp(1.,.62,yg*.6);c=lerp(c,b,as);return lerp(c,float3(.40,.395,.38),me);','.34+.30*q.b(lp*.4)+.12*smoothstep(.76,.78,q.n(lp*.62)*.46+q.n(lp*1.7+3.)*.33+q.n(lp*4.6+7.)*.21+uv.x*.285)',mk=_v+'return me*.95;')
    ic('M_IS_Kirmizi',BOE('.30,.022,.014'),'.40+.26*q.b(lp*.3)');ic('M_IS_Mavi',BOY('.040,.105,.25'),'.42');ic('M_IS_Yesil',BOY('.040,.14,.085'),'.40');ic('M_IS_Kagit',BOY('.70,.67,.58'),'.9')
    ic('M_IS_Kumas','return float3(.36,.135,.036)*(.86+.24*q.n(float3(uv*9.,1.)));','.92',ndoku=KN,olcek=5.);ic('M_IS_Kumas2','return float3(.17,.185,.125)*(.86+.24*q.n(float3(uv*9.,1.)));','.92',ndoku=KN,olcek=5.)
    m=Mat('M_IS_Pano','Materials',two_sided=True);uv=m.n('TextureCoordinate');a=m.tp('Pano',PA);b=m.tp('PanoIsik',PI);sa=m.n('ScalarParameter',parameter_name='Saat',default_value=0.);PM,PN=var('T_IS_Pano_M'),var('T_IS_Pano_N')
    # Hücre 12'deki altı tambur penceresine hücre 43'ün rakam şeridi oturur (Tools/a9_is_doku.py SAAT); Saat = günün saniyesi, oyunun saatinden gelir.
    TAM='float2 q=uv*4096.-float2(2048.,512.);if(q.y>136.&&q.y<250.&&q.x>50.&&q.x<460.){float X[6]={58.,118.,200.,260.,342.,402.};float s=floor(Saat),h=floor(s/3600.),d=floor(fmod(s,3600.)/60.),n=fmod(s,60.);float R[6]={floor(h/10.),fmod(h,10.),floor(d/10.),fmod(d,10.),floor(n/10.),fmod(n,10.)};for(int i=0;i<6;i++){float x=q.x-X[i];if(x>=2.&&x<52.)uv=(float2(1536.+R[i]*50.+x-2.,2560.+q.y-136.))/4096.;}}'
    k=m.h('float2 ax=ddx(uv),ay=ddy(uv);'+TAM+'return P.SampleGrad(PSampler,uv,ax,ay).rgb*.86;',uv=uv,P=a,Saat=sa);m.cik(k,'MP_BASE_COLOR')
    mr=m.h('return M.Sample(MSampler,uv).rgb;',uv=uv,M=m.tp('PanoMaske',PM,msk=True));m.cik(m.h('return clamp(m.r,.08,.95);',M1,m=mr),'MP_ROUGHNESS');m.cik(m.h('return m.g;',M1,m=mr),'MP_METALLIC')
    m.cik(m.h('float3 a=D.Sample(DSampler,uv).rgb;float2 q=a.rg;if(max(q.x,q.y)<=1.01&&a.b>=0.)q=q*2.-1.;return normalize(float3(q,1.));',uv=uv,D=m.tp('PanoYuzey',PN,nrm=True)),'MP_NORMAL')
    m.cik(m.h('float2 ax=ddx(uv),ay=ddy(uv);'+TAM+'return (c*float3(1.,.93,.82)*.020+I.SampleGrad(ISampler,uv,ax,ay).rgb*1.15)'+PE+';',c=k,uv=uv,I=b,Saat=sa),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_IS_Isik','Materials',shading_model=UL);m.cik(m.h('return float3(1.,.90,.74)*1.7'+PE+';'),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_IS_Cam','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);n=m.n('VertexNormalWS');v=m.n('CameraVectorWS')
    m.cik(m.h('float f=pow(1.-saturate(abs(dot(normalize(n),normalize(v)))),3.);return lerp(float3(.004,.006,.007),float3(.11,.13,.14),f)'+PE+';',n=n,v=v),'MP_EMISSIVE_COLOR');m.cik(m.h('return .035+.30*pow(1.-saturate(abs(dot(normalize(n),normalize(v)))),3.);',M1,n=n,v=v),'MP_OPACITY');m.bit()
    # dış yüzeyler: araç kaplama malzemesi (4K panel çizgileri), yörüngedeki gök dolgusu onun içindedir
    ana=eal.load_asset(AV+'Materials/M_AV_Kaplama')
    def ornek(ad,**kw):
        i=mi(ad,'Materials',ana)
        for k,v in kw.items():
            if isinstance(v,tuple): mel.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*(v+(1,)*(4-len(v)))))
            else: mel.set_material_instance_scalar_parameter_value(i,k,v)
        mel.update_material_instance(i);eal.save_loaded_asset(i)
    dis=[('M_IS_DisAlu','return float3(.50,.50,.50)*(.8+.3*q.n(lp*.05));',.85,'.38'),('M_IS_DisBeyaz','float a=q.b(lp*.03),b=q.b(lp*float3(.10,.10,.012)+3.);float3 c=float3(.30,.29,.262)*(.72+.40*a);float3 g=abs(frac(lp/46.)-.5);float s=smoothstep(.485,.496,max(g.x,max(g.y,g.z)));c=lerp(c,c*float3(.48,.30,.18),smoothstep(.50,.78,b)*.85);c*=1.-.45*smoothstep(.52,.80,q.b(lp*.011+9.));c=lerp(c,float3(.21,.205,.20),smoothstep(.63,.67,a*.6+q.n(lp*.4)*.4));return c*(1.-.55*s);',0.,'.42'),
         ('M_IS_Dis','float2 g=float2(uv.x/.90,uv.y/.62);float2 f=abs(frac(g)-.5);float s=smoothstep(.482,.494,max(f.x,f.y));float2 v=frac(uv/.09)-.5;float vd=(1.-smoothstep(.10,.16,length(v)))*smoothstep(.440,.446,max(f.x,f.y))*(1.-s);float n=q.n(float3(floor(g),5.));float k=q.b(lp*.012);float3 c=float3(.47,.455,.41)*(.72+.34*n)*(.78+.32*k);float ak=smoothstep(.56,.80,q.b(float3(uv.x*15.,uv.y*.8,3.)))*smoothstep(.40,.62,q.b(lp*.006+7.));c=lerp(c,c*float3(.46,.28,.16),ak*.9);float kop=smoothstep(.70,.735,q.b(float3(uv*3.6,2.))*.68+q.n(float3(uv*46.,1.))*.24+.17*smoothstep(.41,.485,max(f.x,f.y)));c=lerp(c,float3(.33,.325,.315),kop);return c*(1.-.62*s)*(1.-.25*vd);',0.,'.48+.14*q.n(lp*.03)'),
         ('M_IS_Gunes','return float3(.012,.018,.055);',.25,'.16')]
    exec(_e.split("# Ortak aydınlatma")[1].split('\n',1)[1].split("@adim('Dunya malzemeleri')")[0],globals())   # HAVA ve dunya()
    for ad,kod,me,pu in dis[:3]: dunya(ad,kod,me,pu,two=ad=='M_IS_Dis')
    m=Mat('M_IS_Gunes','Materials',two_sided=True);uv=m.n('TextureCoordinate');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');k=m.h('return P.Sample(PSampler,uv).rgb;',uv=uv,P=m.tp('Pano',PA));m.cik(k,'MP_BASE_COLOR');m.cik(m.n('Constant',r=.18),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.30),'MP_METALLIC')
    m.cik(m.h(HAVA+'return c*am*Nit.x;',c=k,wp=wp,cam=cam,nw=nw,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
# Poly Haven (CC0) eşyaları: kaynak 2K, oyunda 1K ya da 512. Paketlenmiş ARM dokusu: R örtme, G pürüz, B metal
PH=P+'Kaynak_Varliklar/Indirilen/PolyHaven/'
ESYA=[(m,mx) for mx,L in((1024,'vintage_radio_transceiver vintage_spacecraft_instrument television_02 metal_tool_chest industrial_microscope'),(512,'vintage_radio_transceiver_accessories power_box_01 industrial_pastic_container small_lpg_tank metal_toolbox korean_fire_extinguisher_01_body retro_multimeter bench_vice_01 Drill_01 adjustable_wrench combination_wrench measuring_tape_01 pastic_torch_6v fire_alarm binoculars Camera_01_body Camera_01_lens_body Camera_01_strap cassette_player_body cassette_player_tape')) for m in L.split()]
@adim('Istasyon esyalari')
def _():
    V={}
    for r,_d,fs in os.walk(PH):
        for f in fs: V[f]=os.path.join(r,f)
    D={}
    for ad,mx in ESYA:
        L=[]
        for ek,c,s in(('diff',T.TC_DEFAULT,True),('nor_gl',T.TC_NORMALMAP,False),('arm',T.TC_MASKS,False)):
            y=V.get('%s_%s_2k.jpg'%(ad,ek)) or V.get('%s_orangeblue_%s_2k.jpg'%(ad,ek))
            if not y: R['hata'].append('esya dokusu %s %s'%(ad,ek));L.append(None);continue
            x=doku(y,'T_PH_%s_%s'%(ad,ek[0].upper()),c,s,mx)
            if ek=='nor_gl': x.set_editor_property('flip_green_channel',True);eal.save_loaded_asset(x)
            L.append(x)
        D[ad]=L
    a,b,c=D[ESYA[0][0]]
    m=Mat('M_PH_Ana','Materials');uv=m.n('TextureCoordinate');k=m.h('return P.Sample(PSampler,uv).rgb;',uv=uv,P=m.tp('Renk',a));m.cik(k,'MP_BASE_COLOR')
    q=m.h('return A.Sample(ASampler,uv).rgb;',uv=uv,A=m.tp('ARM',c,msk=True));m.cik(m.h('return clamp(q.g,.12,1.);',M1,q=q),'MP_ROUGHNESS');m.cik(m.h('return q.b;',M1,q=q),'MP_METALLIC')
    m.cik(m.h('float3 a=DN.Sample(DNSampler,uv).rgb;float2 q=a.rg;if(max(q.x,q.y)<=1.01&&a.b>=0.)q=q*2.-1.;return normalize(float3(q,1.));',uv=uv,DN=m.tp('Yuzey',b,nrm=True)),'MP_NORMAL')
    m.cik(m.h('return c*q.r*float3(1.,.93,.82)*.022'+PE+';',c=k,q=q),'MP_EMISSIVE_COLOR');m.bit()
    for ad,mx in ESYA:
        if all(D[ad]): mi('M_PH_'+ad,'Materials',m.m,te=dict(Renk=D[ad][0],Yuzey=D[ad][1],ARM=D[ad][2]))
    R['esya']=len(D)
@adim('Istasyon modelleri')
def _():
    Y={'IS_Folyo':eal.load_asset(EX+'Materials/M_EX_Folyo'),'IS_Altin':eal.load_asset('/Game/Aether9/Immersion/Materials/M_IM_AltinVizor')};R['eksik']=[k for k,v in Y.items() if not v]
    modeller(KI+'Modeller/','M_','IS_',Y)
    # ortak kaplama (Tools/a9_kp_kur.py): perçinli panel ve kırışık folyo; yoksa eski malzeme kalır
    KP={k:eal.load_asset('/Game/Aether9/Moonbase/Materials/'+n) for k,n in(('IS_Dis','MI_KP_Panel_Istasyon'),('IS_Folyo','MI_KP_Folyo_Istasyon')) if eal.does_asset_exist('/Game/Aether9/Moonbase/Materials/'+n)}
    for f in sorted(os.listdir(KI+'Modeller')):
        if not f.endswith('.fbx'): continue
        x=eal.load_asset(G+'Meshes/'+f[:-4]);d=False
        for i,s in enumerate(x.get_editor_property('static_materials')):
            k=str(s.get_editor_property('imported_material_slot_name')).split('.')[0]
            if k in KP: x.set_material(i,KP[k]);d=True;R.setdefault('kaplama',[]).append([f[:-4],k])
        if d: eal.save_loaded_asset(x)
@adim('Istasyon sesleri')
def _():
    R['ses']=[]
    L=[(KI+'Ses/'+f,G+'Audio') for f in sorted(os.listdir(KI+'Ses')) if f.endswith('.wav')]+[(P+'Kaynak_Varliklar/08_Ses/Telsiz/'+f,'/Game/_Project/Audio/A9/Telsiz') for f in sorted(os.listdir(P+'Kaynak_Varliklar/08_Ses/Telsiz')) if f.startswith('SW_A9_T_IS_')]
    for y,D in L:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=y,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);n=os.path.basename(y)[:-4];R['ses'].append([n,bool(eal.load_asset(D+'/'+n))])
R['bitti']=True;kaydet()
