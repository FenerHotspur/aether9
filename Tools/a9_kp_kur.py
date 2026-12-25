# Ortak dış kaplama malzemeleri: boyalı panel ve kırışık folyo. UV gerekmez, yerel ölçü (cm) kullanır. Rapor: Saved/A9_KP_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_kp_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_KP_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Moonbase/';KK=P+'Kaynak_Varliklar/Kaplama/Dokular/';D={}
@adim('Kaplama dokulari')
def _():
    T=unreal.TextureCompressionSettings
    for ad in('T_KP_Folyo_N','T_KP_Folyo_M','T_KP_Panel_N','T_KP_Panel_M','T_KP_Kumas_N','T_KP_Kumas_M'):
        nr=ad.endswith('_N');x=iceri(KK+ad+'.png','Textures',ad)
        for k,v in dict(srgb=False,compression_settings=T.TC_NORMALMAP if nr else T.TC_MASKS,max_texture_size=2048 if nr else 1024,never_stream=False).items(): x.set_editor_property(k,v)
        if nr: x.set_editor_property('flip_green_channel',False)
        eal.save_loaded_asset(x);D[ad]=x;R.setdefault('doku',[]).append([ad,x.blueprint_get_size_x()])
# baskın eksen izdüşümü: duvarda v aşağı akar (kir de aşağı iner), çatıda düz serilir. Türevler elle verilir.
YER='float3 na=abs(nl);float3 dx=ddx(lp),dy=ddy(lp);float3 Tt=float3(1.,0.,0.),Bt=float3(0.,0.,-1.);if(na.z>max(na.x,na.y))Bt=float3(0.,1.,0.);else if(na.x>na.y)Tt=float3(0.,1.,0.);float2 uv=float2(dot(Tt,lp),dot(Bt,lp))/Olcek;float2 gx=float2(dot(Tt,dx),dot(Bt,dx))/Olcek;float2 gy=float2(dot(Tt,dy),dot(Bt,dy))/Olcek;'
TOZ='float tz=Toz*saturate(smoothstep(TozBoy,0.,lp.z)*(.35+.9*q.n(lp*.07))+.55*smoothstep(.6,.98,nl.z)*(.3+.9*q.n(lp*.045)));'
TX=unreal.MaterialVectorCoordTransformSource;TD=unreal.MaterialVectorCoordTransform
def kaplama(ad,on,renk,olcek,metal,kod,puruz,kabart):
    m=Mat(ad,'Materials',tangent_space_normal=False);lp=m.n('LocalPosition');nw=m.n('VertexNormalWS')
    nl=m.n('Transform',transform_source_type=TX.TRANSFORMSOURCE_WORLD,transform_type=TD.TRANSFORM_LOCAL);mel.connect_material_expressions(nw,'',nl,'')
    O=m.sp('Olcek',olcek);RN=m.vp('Renk',renk);TZ=m.sp('Toz',0.);TB=m.sp('TozBoy',110.);KR=m.sp('Kir',.5);tm=lambda: m.tp('Maske',D['T_KP_%s_M'%on],msk=True)
    o=dict(lp=lp,nl=nl,Olcek=O)
    n=m.h(YER+GUR+TOZ+'float2 k=DN.SampleGrad(DNSampler,uv,gx,gy).rg*2.-1.;k*=Kabartma*(1.-.75*tz);return normalize(normalize(nl)+Tt*k.x+Bt*k.y);',DN=m.tp('Yuzey',D['T_KP_%s_N'%on],nrm=True),Kabartma=m.sp('Kabartma',kabart),Toz=TZ,TozBoy=TB,**o)
    w=m.n('Transform',transform_source_type=TX.TRANSFORMSOURCE_LOCAL,transform_type=TD.TRANSFORM_WORLD);mel.connect_material_expressions(n,'',w,'');m.cik(w,'MP_NORMAL')
    c=m.h(YER+GUR+TOZ+'float3 M=DM.SampleGrad(DMSampler,uv,gx,gy).rgb;float3 c=Renk;'+kod+'return lerp(c,float3(.155,.149,.140)*TozRenk*(.8+.4*q.n(lp*.5)),tz);',DM=tm(),Renk=RN,TozRenk=m.sp('TozRenk',1.),Toz=TZ,TozBoy=TB,Kir=KR,**o)
    m.cik(c,'MP_BASE_COLOR');m.cik(m.h(GUR+TOZ+'return Metal*(1.-tz);',M1,lp=lp,nl=nl,Metal=m.sp('Metal',metal),Toz=TZ,TozBoy=TB),'MP_METALLIC')
    m.cik(m.h(YER+GUR+TOZ+'float3 M=DM.SampleGrad(DMSampler,uv,gx,gy).rgb;return lerp(saturate('+puruz+'),.95,tz);',M1,DM=tm(),Toz=TZ,TozBoy=TB,Puruz=m.sp('Puruz',.46),**o),'MP_ROUGHNESS')
    # güneşli zeminden yansıyan ışık: metal yüzey siyah gökyüzünde kararmasın. Zemin=0 iken yoktur.
    m.cik(m.h('float3 r=reflect(-normalize(v),normalize(n));float a=saturate(.10-r.z*1.3);float b=saturate(.45-.55*n.z);return c*float3(1.,.97,.92)*Zemin*lerp(b,a,Metal)'+PE+';',c=c,v=m.n('CameraVectorWS'),n=w,Zemin=m.sp('Zemin',.0),Metal=m.sp('Metal',metal)),'MP_EMISSIVE_COLOR');m.bit();return m.m
def ornek(ad,ana,sc,vc={}):
    y=G+'Materials/'+ad;x=eal.load_asset(y) if eal.does_asset_exist(y) else at.create_asset(ad,G+'Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(x,ana)
    for k,v in sc.items(): mel.set_material_instance_scalar_parameter_value(x,k,float(v))
    for k,v in vc.items(): mel.set_material_instance_vector_parameter_value(x,k,unreal.LinearColor(*v,1.))
    mel.update_material_instance(x);eal.save_loaded_asset(x);R.setdefault('ornek',[]).append(ad)
@adim('Kaplama malzemeleri')
def _():
    p=kaplama('M_KP_Panel','Panel',(.335,.328,.310),240.,0.,'c*=.94+.10*(M.r-.5)*2.;c*=lerp(.30,1.,M.g);c=lerp(c,float3(.17,.145,.115),saturate(M.b*Kir*1.5));','Puruz+(M.r-.5)*.5+M.b*.25',1.)
    f=kaplama('M_KP_Folyo','Folyo',(.93,.60,.21),100.,1.,'c*=1.-.30*M.g;c=lerp(c,float3(.90,.66,.30),M.b*.5);','.17+(M.r-.5)*.35+M.g*.12+M.b*.10',1.)
    ornek('MI_KP_Panel_Us',p,dict(Toz=1.,TozBoy=120.,Zemin=.45,Kir=.8,TozRenk=.75));ornek('MI_KP_Panel_Istasyon',p,dict(Kir=.35,Puruz=.40))
    ornek('MI_KP_Folyo_Us',f,dict(Toz=.8,TozBoy=80.,Zemin=.32));ornek('MI_KP_Folyo_Istasyon',f,dict(Zemin=.0))
    ornek('MI_KP_Gumus_Us',f,dict(Toz=.8,TozBoy=80.,Zemin=.30),dict(Renk=(.80,.80,.79)))
@adim('Murettebat')
def _():
    global G
    _m=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read();exec('def modeller('+_m.split('def modeller(')[1].split("@adim(")[0],globals())
    k=kaplama('M_KP_Kumas','Kumas',(.300,.294,.280),60.,0.,'c*=.90+.20*M.g;c=lerp(c,c*float3(.62,.58,.52),saturate(M.b*Kir));','Puruz+.34+(M.r-.5)*.3',1.)
    f=eal.load_asset(G+'Materials/M_KP_Folyo');T0=G;G='/Game/Aether9/Moonbase/Crew/'
    # parça başına toz: oyun kodu Toz değerini botta yüksek, kaskta düşük verir
    ornek('MI_MR_Kumas',k,dict(Zemin=.50,Kir=.8,TozRenk=.50),dict(Renk=(.215,.207,.190)));ornek('MI_MR_Eldiven',k,dict(Zemin=.50,Kir=.7,TozRenk=.26),dict(Renk=(.032,.034,.033)));ornek('MI_MR_Seri',k,dict(Zemin=.45,Kir=.3,TozRenk=.62),dict(Renk=(.30,.085,.012)));ornek('MI_MR_Lastik',k,dict(Zemin=.45,Kir=.9,TozRenk=.36),dict(Renk=(.030,.034,.040)))
    ornek('MI_MR_Gri',k,dict(Zemin=.45,Kir=.6,TozRenk=.22),dict(Renk=(.022,.024,.023)));ornek('MI_MR_Kayis',k,dict(Zemin=.45,Kir=.6,TozRenk=.50),dict(Renk=(.125,.090,.050)))
    # eloksallı bağlantılar: düz, hafif parlak
    ornek('MI_MR_MaviAlu',k,dict(Zemin=.50,Kir=.25,Kabartma=.04,Puruz=.12,TozRenk=.40),dict(Renk=(.004,.018,.100)));ornek('MI_MR_KirmiziAlu',k,dict(Zemin=.50,Kir=.25,Kabartma=.04,Puruz=.12,TozRenk=.40),dict(Renk=(.110,.004,.005)))
    ornek('MI_MR_Beyaz',k,dict(Zemin=.50,Kir=.35,Kabartma=.10,Puruz=.40,TozRenk=.62),dict(Renk=(.315,.310,.296)))
    ex='/Game/Aether9/Expedition/Materials/M_EX_';Y={'MR_'+a:eal.load_asset(b) for a,b in(('Kumas',G+'Materials/MI_MR_Kumas'),('Eldiven',G+'Materials/MI_MR_Eldiven'),('Seri',G+'Materials/MI_MR_Seri'),('Lastik',G+'Materials/MI_MR_Lastik'),('Beyaz',G+'Materials/MI_MR_Beyaz'),('Koyu',ex+'Koyu'),('Alu',ex+'Alu'),('Turuncu',ex+'Turuncu'),
        ('Vizor','/Game/Aether9/Immersion/Materials/M_IM_AltinVizor'),('Kirmizi',G+'Materials/MI_MR_KirmiziAlu'),('Mavi',G+'Materials/MI_MR_MaviAlu'),('Gri',G+'Materials/MI_MR_Gri'),('Kayis',G+'Materials/MI_MR_Kayis'),('Ekran',ex+'Cam'),('Lamba','/Game/Aether9/Moonbase/Materials/M_MB_Isik'))}
    R['mr_eksik']=[k for k,v in Y.items() if not v];
    # eski ağın yuva sırası yeni ağa karışmasın: kaynağı duran modeller temiz alınır
    for f in sorted(os.listdir(P+'Kaynak_Varliklar/Crew/Modeller')):
        if f.endswith('.fbx') and eal.does_asset_exist(G+'Meshes/'+f[:-4]): eal.delete_asset(G+'Meshes/'+f[:-4])
    modeller(P+'Kaynak_Varliklar/Crew/Modeller/','M_','MR_',Y)
    # parçalar küçüktür: varsayılan eşikler yakında bile en kaba LOD'u seçiyordu
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in sorted(os.listdir(P+'Kaynak_Varliklar/Crew/Modeller')):
        x=eal.load_asset(G+'Meshes/'+f[:-4]);o=unreal.StaticMeshReductionOptions();o.set_editor_property('auto_compute_lod_screen_size',False);L=[]
        for p_,e_ in((1.,1.),(.45,.055),(.14,.016)): q=unreal.StaticMeshReductionSettings();q.set_editor_property('percent_triangles',p_);q.set_editor_property('screen_size',e_);L.append(q)
        o.set_editor_property('reduction_settings',L);sms.set_lods(x,o);eal.save_loaded_asset(x)
    G=T0
R['bitti']=True;kaydet()
