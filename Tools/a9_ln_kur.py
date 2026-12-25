# Seyir odası varlık hattı: ışık haritası, dokular, malzemeler, modeller. Tekrar çalıştırılabilir. Rapor: Saved/A9_LN_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_ln_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_LN_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Moonbase/';KM=P+'Kaynak_Varliklar/Moonbase/';T=unreal.TextureCompressionSettings;PH=P+'Kaynak_Varliklar/Indirilen/PolyHaven/'
D={}
def doku(yol,ad,c,srgb,mx,**kw):
    if not os.path.exists(yol): R['hata'].append('dosya yok '+yol);return None
    x=iceri(yol,'Textures',ad)
    if not x: R['hata'].append('doku '+ad);return None
    for k,v in dict(srgb=srgb,compression_settings=c,max_texture_size=mx,**kw).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x);R.setdefault('doku',[]).append([ad,x.blueprint_get_size_x(),mx]);return x
ESYA=(('mid_century_lounge_chair','mid_century_lounge_chair',1024),('coffee_table_round_01','coffee_table_round_01',1024),('chess_set','chess_set_board',512),('chess_set','chess_set_pieces_white',512),('chess_set','chess_set_pieces_black',512),('tea_set_01','tea_set_01',512),
      ('ceramic_vase_01','ceramic_vase_01',512),('potted_plant_04','potted_plant_04',512),('wall_clock','wall_clock',512),('modern_ceiling_lamp_01','modern_ceiling_lamp_01',256))
@adim('Oda dokulari')
def _():
    D['isik']=doku(KM+'Dokular/T_LN_Isik.png','T_LN_Isik',T.TC_BC7,False,2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP)
    for kl,ad,mx in ESYA:
        L=[]
        for ek,c,s in(('diff',T.TC_DEFAULT,True),('nor_gl',T.TC_NORMALMAP,False),('arm',T.TC_MASKS,False)):
            kw=dict(flip_green_channel=True) if ek=='nor_gl' else {}
            L.append(doku(PH+'%s/textures/%s_%s_2k.jpg'%(kl,ad,ek),'T_LN_%s_%s'%(ad,ek[0].upper()),c,s,mx,**kw))
        D[ad]=L
UST='4.'   # a9_ln_mesh.py ISIK_UST
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_yansima.py',encoding='utf-8').read())   # odaların lamba ve oda yansıması
@adim('Oda malzemeleri')
def _():
    # Işık önceden pişti: taban renk x ışık, ışıma çıkışından verilir (Guc = lambaların açıklığı). Güneş ve üs lambaları yine gerçek zamanlıdır.
    def pis(m): u1=m.n('TextureCoordinate',coordinate_index=1);return m.h('float3 q=I.Sample(ISampler,uv).rgb;return q*q*%s;'%UST,uv=u1,I=m.tp('Isik',D['isik'],msk=False) if 0 else m.n('TextureObjectParameter',parameter_name='Isik',texture=D['isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
    ISIMA='return c*i*Guc*Olcek'+PE+';'
    def yuz(ad,renk,puruz,metal=0.,ek='',nk=''):
        m=Mat(ad,'Materials',two_sided=False);uv=m.n('TextureCoordinate');lp=m.n('LocalPosition');c=m.h(GUR+renk,uv=uv,lp=lp);i=pis(m);G_=m.sp('Guc',1);O=m.sp('Olcek',.40)
        m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR+'return %s;'%puruz,M1,uv=uv,lp=lp),'MP_ROUGHNESS')
        if nk: m.cik(m.h(GUR+nk,uv=uv,lp=lp),'MP_NORMAL')
        if ek:
            lc=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');ob=m.n('TransformVector') if 0 else None
            tx=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL);d=m.h('return normalize(wp-cam);',wp=wp,cam=cam);mel.connect_material_expressions(d,'',tx,'')
            m.cik(m.h(GUR+ek,lp=lc,d=tx,c=c,i=i,uv=uv,Guc=G_,Olcek=O),'MP_EMISSIVE_COLOR')
        else: m.cik(m.h(ISIMA,c=c,i=i,Guc=G_,Olcek=O),'MP_EMISSIVE_COLOR')
        m.bit()
    LEKE='float k=q.n(lp*.035)*.6+q.n(lp*.4)*.4;'
    yuz('M_LN_Panel',LEKE+'return float3(.80,.795,.775)*(.965+.045*k);','.44+.10*q.n(lp*.06)');yuz('M_LN_Cerceve',LEKE+'return float3(.84,.835,.815)*(.97+.04*k);','.34');yuz('M_LN_Kapi',LEKE+'return float3(.60,.61,.60)*(.95+.07*k);','.40')
    yuz('M_LN_Konsol',LEKE+'return float3(.82,.815,.795)*(.98+.03*k);','.20+.05*q.n(lp*.05)');yuz('M_LN_Koyu',LEKE+'return float3(.028,.028,.030)*(.85+.3*k);','.55');yuz('M_LN_Radyo',LEKE+'return float3(.055,.053,.050)*(.85+.3*k);','.46')
    yuz('M_LN_Alu','return float3(.58,.58,.575)*(.88+.16*q.n(float3(lp.y*.2,lp.z*14.,lp.x*.2)));','.34+.12*q.n(float3(lp.y*.2,lp.z*11.,2.))',.35);yuz('M_LN_Kirmizi','return float3(.42,.020,.014);','.32')
    # Parlak zemin: tavandaki ışık panellerinin yansıması hesapla çizilir (ayna yok, ek görüntü yok). Oda cm: eksen y=0,z=95; yarıçap 238; ışık açıları .80..pi-.80; bölme 74 cm
    DER='float2 g=abs(frac(uv/float2(.74,.74)+float2(.35,.5))-.5);float dz=smoothstep(.4925,.4975,max(g.x,g.y));'
    YAN='''float3 w=q.n(float3(uv*1.3,1.))*float3(.006,.006,0.)+float3(d.x,d.y,-d.z);float3 r=normalize(w);float3 o=lp-float3(0.,0.,95.);
float a=r.y*r.y+r.z*r.z,b=o.y*r.y+o.z*r.z,e=o.y*o.y+o.z*o.z-238.*238.;float t=(-b+sqrt(max(b*b-a*e,0.)))/max(a,1e-4);float3 h=o+r*t;float ac=atan2(h.z,abs(h.y));
float yu=saturate(t*.0035)*.10+.012;float ic=smoothstep(.80-yu,.80+yu,ac)*smoothstep(-270.-t*.10,-262.+t*.04,h.x)*(1.-smoothstep(92.-t*.04,100.+t*.08,h.x));
float bx=abs(frac((h.x+270.)/74.)-.5);float by=abs(frac((ac-.80)/(1.5416/3.))-.5);float ce=(1.-smoothstep(.44-yu*2.,.44+yu*2.,bx))*(1.-smoothstep(.465-yu*2.,.465+yu*2.,by));
float f=.045+.80*pow(1.-saturate(-d.z),4.5);float3 yk=float3(1.,.955,.885)*ic*lerp(.55,1.,ce)*5.2+float3(.72,.71,.69)*(1.-ic)*1.15*step(h.x,100.);
return (c*i+yk*f)*Guc*Olcek'''+PE+';'
    yuz('M_LN_Zemin',DER+'float k=q.n(float3(uv*1.7,1.))*.5+q.n(float3(uv*13.,2.))*.5;return float3(.64,.635,.615)*(.94+.08*k)*(1.-.30*dz);','.16+.10*q.n(float3(uv*2.2,3.))',ek=YAN)
    for ad,renk,g in(('M_LN_Isik','float3(1.,.955,.885)','1.15'),('M_LN_Kure','float3(1.,.84,.62)','1.45')):
        m=Mat(ad,'Materials',shading_model=UL);m.cik(m.h('return %s*(.02+Guc*%s)'%(renk,g)+PE+';',Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # Poly Haven eşyaları: UV1.x = karekök ışık, UV1.y (ters) = sıcaklık
    def esya(ad,te,ton='return c;',cift=False,metal='q.b',vars_=None):
        a,b,c=te;m=Mat('M_'+ad,'Materials',two_sided=cift);uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1)
        k=m.h('float3 c=P.Sample(PSampler,uv).rgb;'+ton,uv=uv,P=m.tp('Renk',a));m.cik(k,'MP_BASE_COLOR');q=m.h('return A.Sample(ASampler,uv).rgb;',uv=uv,A=m.tp('ARM',c,msk=True))
        m.cik(m.h('return clamp(q.g,.14,1.);',M1,q=q),'MP_ROUGHNESS');m.cik(m.h('return %s;'%metal,M1,q=q),'MP_METALLIC')
        m.cik(m.h('float3 a=DN.Sample(DNSampler,uv).rgb;float2 q=a.rg;if(max(q.x,q.y)<=1.01&&a.b>=0.)q=q*2.-1.;return normalize(float3(q,1.));',uv=uv,DN=m.tp('Yuzey',b,nrm=True)),'MP_NORMAL')
        m.cik(m.h('float e=u1.x*u1.x*%s;float s=saturate(1.-u1.y);float3 i=e*float3(1.+.12*s,1.-.02*s,1.-.35*s);return c*i*lerp(1.,q.r,.6)*Guc*Olcek'%UST+PE+';',u1=u1,c=k,q=q,Guc=m.sp('Guc',1),Olcek=m.sp('Olcek',.40)),'MP_EMISSIVE_COLOR');m.bit()
    K=D['mid_century_lounge_chair']
    esya('PH_koltuk_deri',K,'float l=dot(c,float3(.3,.59,.11));return float3(1.,.040,.028)*(.05+l*2.3);',metal='0.');esya('PH_koltuk_kabuk',K,'return c*.92;',metal='0.');esya('PH_koltuk_ayak',K)
    for kl,ad,mx in ESYA[1:]:
        if all(D[ad]): esya('PH_'+ad,D[ad],cift=ad=='potted_plant_04')
@adim('Oda modelleri')
def _():
    Y={'MB_Ekran':eal.load_asset(G+'Materials/M_MB_Ekran')};_l=os.listdir
    import types;ex=types.SimpleNamespace(**{k:getattr(os,k) for k in dir(os) if not k.startswith('__')});ex.listdir=lambda y:[f for f in _l(y) if f.startswith(('SM_MB_LOUNGE','SM_LN_'))]
    globals()['os']=ex
    try: modeller(KM+'Modeller/','M_','LN_',{**Y,**{k:eal.load_asset('/Game/Aether9/Expedition/Materials/M_'+k) for k in('EX_Alu','EX_Folyo','EX_Beyaz','EX_Panel','EX_Koyu','EX_Turuncu','EX_Cam','EX_Tel')}})
    finally: globals()['os']=__import__('os')
@adim('Oda carpismasi ve sesleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in sorted(os.listdir(KM+'Modeller')):
        n=f[:-4]
        if not n.startswith(('SM_MB_LOUNGE','SM_LN_')): continue
        x=eal.load_asset(G+'Meshes/'+n);b=x.get_editor_property('body_setup')
        if n.startswith('SM_LN_'): sms.remove_collisions(x);k=sms.set_convex_decomposition_collisions(x,4 if 'Fincan' in n else 2,16,100000);b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX);R.setdefault('disbukey',[]).append([n,bool(k),sms.get_convex_collision_count(x)])
        else: b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(x,False)
    S=P+'Kaynak_Varliklar/08_Ses/Oda/';R['ses']=[]
    for f in sorted(os.listdir(S)):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=G+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);R['ses'].append([f,bool(eal.load_asset(G+'Audio/'+f[:-4]))])
R['bitti']=True;kaydet()
