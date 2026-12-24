# Araç yenileme varlık hattı: 4K kaplama dokuları, kaplama malzemesi ve örnekleri, modeller. Rapor: Saved/A9_AV_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_av_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_AV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Vehicles/';KV=P+'Kaynak_Varliklar/Vehicles/'
@adim('Arac dokulari')
def _():
    T=unreal.TextureCompressionSettings
    for ad,c,mx in(('T_AV_Kaplama_N',T.TC_NORMALMAP,4096),('T_AV_Kaplama_M',T.TC_MASKS,2048),('T_AV_Govde',T.TC_BC7,2048),('T_AV_Izler',T.TC_ALPHA,2048),('T_AV_Yazi',T.TC_ALPHA,4096)):
        x=iceri(KV+'Dokular/%s.png'%ad,'Textures',ad)
        for k,v in dict(srgb=False,compression_settings=c,max_texture_size=mx,never_stream=False).items(): x.set_editor_property(k,v)
        if ad=='T_AV_Govde': x.set_editor_property('compression_no_alpha',False)
        if ad.endswith('_N'): x.set_editor_property('flip_green_channel',False)
        eal.save_loaded_asset(x);R.setdefault('doku',[]).append([ad,x.blueprint_get_size_x()])
# silindir eşlemesi: UV gerekmez. a = açı x yarıçap, v = yükseklik; türevler elle verilir, dikişte bulanıklık olmaz.
SIL='float ang=atan2(lp.y,lp.x);float3 T3=float3(-sin(ang),cos(ang),0.);float3 B3=float3(0.,0.,-1.);float2 uv=float2(ang*Yaricap,-lp.z)/400.;float2 gx=float2(dot(T3,ddx(lp)),-ddx(lp).z)/400.;float2 gy=float2(dot(T3,ddy(lp)),-ddy(lp).z)/400.;'
KIR='float ks=max(smoothstep(Kiris.x,Kiris.x+3.,lp.z)*smoothstep(Kiris.y,Kiris.y-3.,lp.z),smoothstep(Kiris.z,Kiris.z+3.,lp.z)*smoothstep(Kiris.w,Kiris.w-3.,lp.z));float kf=frac(ang*Yaricap/15.)*6.28318;float kn=saturate(1.-length(float2(ddx(ang*Yaricap),ddy(ang*Yaricap)))/6.);'
def yz(i): return 'yaz=max(yaz,Isaret(Yazi,YaziSampler,lp,ang,Yaricap,Yer%d,Huc%d));'%(i,i)
ISR='struct I{float f(Texture2D t,SamplerState s,float3 lp,float ang,float R,float4 y,float4 h){float da=ang-y.x;da-=6.2831853*round(da/6.2831853);float2 p=float2(.5-da*R/y.z,.5-(lp.z-y.y)/y.w);if(any(p<0.)||any(p>1.))return 0.;float2 gx=float2(-ddx(da*R)/y.z,-ddx(lp.z)/y.w)*h.zw,gy=float2(-ddy(da*R)/y.z,-ddy(lp.z)/y.w)*h.zw;return t.SampleGrad(s,h.xy+p*h.zw,gx,gy).r;}};I isr;float yaz=0.;'
@adim('Arac malzemesi')
def _():
    TN,TM,TY,TW=[eal.load_asset(G+'Textures/'+n) for n in('T_AV_Kaplama_N','T_AV_Kaplama_M','T_AV_Yazi','T_AV_Govde')]
    BUZ=iceri(P+'Kaynak_Varliklar/Yuzey/Doku/T_YZ_buzlu_metal_C.png','Textures','T_AV_Buz');BUZ.set_editor_property('max_texture_size',1024);eal.save_loaded_asset(BUZ)   # sahibin buzlu metal dokusu: soğuk depoların kırağısı
    m=Mat('M_AV_Kaplama','Materials',tangent_space_normal=False);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS')
    nl=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL);mel.connect_material_expressions(nw,'',nl,'')
    v4=lambda k,v: m.n('VectorParameter',parameter_name=k,default_value=unreal.LinearColor(*v),group='Kaplama')
    YR=m.sp('Yaricap',537);KI=v4('Kiris',(-9999,-9998,-9999,-9998));tn=lambda: m.tp('Kaplama_N',TN,nrm=True);tm=lambda: m.tp('Kaplama_M',TM,msk=True);ek=lambda k,o='RGBA': (k,o)
    ty=m.n('TextureObjectParameter',parameter_name='Yazi',texture=TY,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_ALPHA)
    yer={};
    for i in(1,2,3): yer['Yer%d'%i]=ek(v4('Yer%d'%i,(0,-99999,100,100)));yer['Huc%d'%i]=ek(v4('Huc%d'%i,(0,0,.125,1)))
    renk=m.vp('Renk',(.74,.73,.70));yr=m.vp('YaziRengi',(.035,.035,.038));KR=m.sp('Kir',.35)
    # Yıpranma: Eski 0-1. Yanik (z0, z1): motor tarafında isin en koyu olduğu ve bittiği yükseklik, cm. Doku gövdeyi bir kez sarar, tekrar etmez (Tools/a9_rampa_doku.py): r akıntı, g kalkan boya, b levha tonu, a kırağı erimesi.
    YIP='float cev=6.2831853*Yaricap;float2 gk=400./float2(cev,cev*1.25);float4 GV=DW.SampleGrad(DWSampler,uv*gk+float2(0.,Eski*.37),gx*gk,gy*gk);float ton=GV.b-.5;float kop=saturate(GV.g)*Eski;float yn=saturate((Yanik.y-lp.z)/max(Yanik.y-Yanik.x,1.));float is_=saturate(yn*yn*1.1+yn*(GV.r-.25)*1.3+yn*ton*1.1)*step(-9000.,Yanik.x);'
    tw=lambda: m.n('TextureObjectParameter',parameter_name='Govde',texture=TW,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);ES=m.sp('Eski',.85);YA=v4('Yanik',(-9999,-9998,0,0));yg=lambda: dict(DW=tw(),Eski=ES,Yanik=ek(YA))
    k=m.h(SIL+KIR+ISR+''.join('yaz=max(yaz,isr.f(Yazi,YaziSampler,lp,ang,Yaricap,Yer%d,Huc%d));'%(i,i) for i in(1,2,3))+'float3 M=DM.SampleGrad(DMSampler,uv,gx,gy).rgb;float3 c=lerp(Renk,YaziRengi,yaz*.94);c*=lerp(1.,M.g,.8);c=lerp(c,c*float3(.52,.46,.39),saturate(M.b*Kir*1.6));c*=1.-ks*kn*.22*smoothstep(-.2,-1.,cos(kf));'+YIP+'if(dot(Renk,1.)>.3){c*=1.+ton*.80*Eski;c=lerp(c,c*float3(1.02,.965,.86),saturate(.5-ton*2.)*Eski);c=lerp(c,c*float3(.52,.46,.40),saturate(GV.r*1.7)*Eski);c=lerp(c,float3(.17,.165,.155),kop*.9);}else{c=c*(1.+ton*1.2)+float3(.030,.028,.025)*saturate(GV.r*.9+ton*.6)*Eski;c=lerp(c,float3(.30,.29,.27),kop*.9);}float iz=IZ.SampleGrad(DWSampler,uv*gk+float2(0.,Eski*.37),gx*gk,gy*gk).r;c=lerp(c,dot(Renk,1.)>.3?float3(.035,.034,.036):float3(.50,.49,.46),iz*.88);c=lerp(c,c*float3(.62,.47,.34),saturate(is_*1.8)*.8);c=lerp(c,float3(.022,.018,.015),saturate(is_*1.2-.2));float er=GV.a-.5;float bm=smoothstep(Buz.x-260.+er*900.,Buz.x+40.+er*300.,lp.z)*(1.-smoothstep(Buz.y-60.+er*120.,Buz.y+er*120.,lp.z))*Buz.z*Buzlu.x;if(bm>.001){float bt=BZ.SampleGrad(View.MaterialTextureBilinearWrapedSampler,uv*1.7,gx*1.7,gy*1.7).g;c=lerp(c,lerp(float3(.44,.49,.55),float3(.88,.91,.95),saturate(bt*1.5-.1+er)),saturate(bm*(.45+.9*saturate(er*2.+.5)))*.85);}return c;',mp=('Buzlu',),IZ=m.n('TextureObject',texture=eal.load_asset(G+'Textures/T_AV_Izler'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_ALPHA),Buz=ek(v4('Buz',(-9999,-9998,0,0))),BZ=m.n('TextureObject',texture=BUZ,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),lp=lp,**yg(),Yaricap=YR,Kiris=ek(KI),Yazi=ty,DM=tm(),Renk=renk,YaziRengi=yr,Kir=KR,**yer)
    m.cik(m.h(HAVA+'return c*T;',c=k,wp=wp,cam=cam,nw=nw),'MP_BASE_COLOR')
    m.cik(m.h(ISK+HAVA+SAF(acik=1)+'float3 e=((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x;return e;',c=k,wp=wp,cam=cam,nw=nw,mp=ISM),'MP_EMISSIVE_COLOR')
    m.cik(m.h(SIL+YIP+'return saturate(lerp(Metal,.88,.6*kop*(1.-saturate(is_*1.3))));',M1,lp=lp,Yaricap=YR,Metal=m.sp('Metal',0.),**yg()),'MP_METALLIC');m.cik(m.h(SIL+'float3 M=DM.SampleGrad(DMSampler,uv,gx,gy).rgb;'+YIP+'float p=saturate(Puruz+(M.r-.5)*.55+M.b*.22+Eski*.10);p=lerp(p,.40,kop);return lerp(p,.93,saturate(is_*1.2));',M1,lp=lp,Yaricap=YR,DM=tm(),**yg(),Puruz=m.sp('Puruz',.46)),'MP_ROUGHNESS')
    n=m.h(SIL+KIR+'float2 q=DN.SampleGrad(DNSampler,uv,gx,gy).rg*2.-1.;q*=Kabartma;float3 N=normalize(nl);float3 r=N+T3*q.x+B3*q.y;r+=T3*ks*kn*(-sin(kf))*.42;return normalize(r);',lp=lp,nl=nl,Yaricap=YR,Kiris=ek(KI),DN=tn(),Kabartma=m.sp('Kabartma',1.))
    w=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);mel.connect_material_expressions(n,'',w,'');m.cik(w,'MP_NORMAL');m.bit()
    ana=m.m;S8=.125
    def ornek(ad,**kw):
        i=mi(ad,'Materials',ana)
        for k,v in kw.items():
            if isinstance(v,tuple): mel.set_material_instance_vector_parameter_value(i,k,unreal.LinearColor(*(v+(1,)*(4-len(v)))))
            else: mel.set_material_instance_scalar_parameter_value(i,k,v)
        mel.update_material_instance(i);eal.save_loaded_asset(i);return i
    B=dict(Renk=(.72,.71,.68),Puruz=.44);SI=dict(Renk=(.026,.026,.028),Puruz=.5,Kir=.12)      # rampadaki birinci kademe yeni sayılır, yörüngede kalanlar eskidir
    for s,r in(('',537),):
        ornek('MI_AV_Beyaz',Yaricap=float(r),**B);ornek('MI_AV_Siyah',Yaricap=float(r),**SI);ornek('MI_AV_Krem',Renk=(.60,.52,.40),Puruz=.6,Yaricap=float(r));ornek('MI_AV_Mavi',Renk=(.68,.68,.66),Puruz=.44,Yaricap=float(r));ornek('MI_AV_Koyu',Renk=(.045,.045,.047),Puruz=.6,Metal=.2,Kabartma=.3)
        ornek('MI_AV_Gumus',Renk=(.56,.56,.57),Metal=.9,Puruz=.36,Kabartma=.35);ornek('MI_AV_Nozul',Renk=(.24,.19,.155),Metal=.9,Puruz=.42,Kabartma=.25,Kir=.9);ornek('MI_AV_Aluminyum',Renk=(.62,.62,.62),Metal=.85,Puruz=.34,Yaricap=196.)
    dik=(0.,0.,S8,1.);hc=lambda c,r,w=1,h=1:(c*S8,r*S8,w*S8,h*S8)
    ornek('MI_AV_Beyaz_K1',Buz=(1980.,2690.,1.,0.),Eski=.8,Yanik=(-60.,820.,0.,0.),Kiris=(1360.,1960.,2690.,3330.),Yer1=(.9,3000.,190.,1150.),Huc1=dik,Yer2=(-2.24,3000.,190.,1150.),Huc2=dik,Yer3=(.0,1650.,110.,110.),Huc3=hc(1,1),Yaricap=537.,**B)
    ornek('MI_AV_Siyah_K1',Eski=.8,Yanik=(-60.,820.,0.,0.),Kiris=(1360.,1960.,2690.,3330.),Yaricap=537.,**SI)
    ornek('MI_AV_Beyaz_K2',Buz=(330.,1000.,.9,0.),Eski=.9,Yanik=(-40.,460.,0.,0.),Kiris=(40.,330.,2190.,2600.),Yer1=(.9,1270.,170.,1000.),Huc1=dik,Yer2=(-2.24,1270.,170.,1000.),Huc2=dik,Yer3=(.2,700.,100.,100.),Huc3=hc(5,1),Yaricap=537.,**B)
    ornek('MI_AV_Siyah_K2',Eski=.9,Kiris=(40.,330.,2190.,2600.),Yaricap=537.,**SI)
    ornek('MI_AV_Beyaz_K3',Buz=(255.,640.,.75,0.),Eski=1.,Yanik=(-60.,430.,0.,0.),Kiris=(30.,260.,1040.,1350.),Yer1=(.7,830.,330.,165.),Huc1=hc(1,0,2,1),Yer2=(-2.44,830.,330.,165.),Huc2=hc(1,0,2,1),Yer3=(.7,560.,80.,80.),Huc3=hc(3,2),Yaricap=373.,**B)
    ornek('MI_AV_Beyaz_K4',Eski=1.,Yaricap=330.,Yer1=(.8,250.,90.,90.),Huc1=hc(4,1),Yer2=(-2.3,250.,90.,90.),Huc2=hc(7,1),**B)
    ornek('MI_AV_Aluminyum_G',Eski=.9,Renk=(.62,.62,.62),Metal=.85,Puruz=.34,Yaricap=196.,Yer1=(1.55,150.,42.,42.),Huc1=hc(6,1),Yer2=(-1.2,150.,42.,42.),Huc2=hc(2,2))
    # servis modülü: gümüş boyalı alüminyum levha (Apollo'da çıplak ve boyalı alüminyum; radyatörler ayrı parça)
    ornek('MI_AV_Servis',Renk=(.50,.505,.52),Metal=.62,Puruz=.40,Kabartma=1.1,Kir=.5,Eski=.7,Yaricap=196.,Yanik=(-560.,-430.,0.,0.),Yer1=(1.2,-260.,45.,45.),Huc1=hc(3,1),Yer2=(-1.6,-260.,45.,45.),Huc2=hc(6,1))
    ornek('MI_AV_Beyaz_T',Yaricap=100.,Yer1=(0.,900.,30.,240.),Huc1=dik,Yer2=(3.1416,900.,30.,240.),Huc2=dik,YaziRengi=(.45,.03,.02),**B)
@adim('Arac modelleri')
def _():
    M=lambda a: eal.load_asset(G+'Materials/'+a);AD=('Beyaz','Siyah','Krem','Mavi','Koyu','Gumus','Nozul','Aluminyum');Y={'AV_'+a:M('MI_AV_'+a) for a in AD};Y['EX_Cam']=eal.load_asset(EX+'Materials/M_EX_Cam');Y['EX_Folyo']=eal.load_asset(EX+'Materials/M_EX_Folyo')
    for yol in('/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_Helikopter','/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_Gemi',ED+'Meshes/SM_ED_Minibus',ED+'Meshes/SM_ED_Itfaiye'):   # eski modellerin malzemeleri aynen kullanılır
        for s in eal.load_asset(yol).get_editor_property('static_materials'): Y.setdefault(str(s.get_editor_property('imported_material_slot_name')).split('.')[0],s.get_editor_property('material_interface'))
    Y['EX_Beyaz']=eal.load_asset(EX+'Materials/M_EX_Beyaz');Y['EX_Turuncu']=eal.load_asset(EX+'Materials/M_EX_Turuncu')
    modeller(KV+'Modeller/','M_','AV_',Y)
    OZ={'Kademe1':{'Mavi':'MI_AV_Beyaz_K1','Beyaz':'MI_AV_Beyaz_K1','Siyah':'MI_AV_Siyah_K1'},'Kademe2':{'Mavi':'MI_AV_Beyaz_K2','Beyaz':'MI_AV_Beyaz_K2','Siyah':'MI_AV_Siyah_K2'},'Kademe3':{'Mavi':'MI_AV_Beyaz_K3','Beyaz':'MI_AV_Beyaz_K3'},'Adaptor':{'Beyaz':'MI_AV_Beyaz_K4'},'Gemi':{'Aluminyum':'MI_AV_Aluminyum_G'},'KacisKulesi':{'Beyaz':'MI_AV_Beyaz_T'}}
    for n,d in OZ.items():
        x=eal.load_asset(G+'Meshes/SM_AV_'+n)
        for i,s in enumerate(x.get_editor_property('static_materials')):
            k=str(s.get_editor_property('imported_material_slot_name')).split('.')[0].replace('AV_','')
            if k in d: x.set_material(i,M(d[k]))
        eal.save_loaded_asset(x)
R['bitti']=True;kaydet()
