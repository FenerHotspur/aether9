# PCG DENEMESİ (sahibin isteği, 27 Aralık 2026 20:54 ve 20:58): Unreal'ın Procedural Content Generation eklentisi ağacı, çalıyı, otu, çakılı, kabuğu, kuru dalı ve sokak lambasını KURALLA dizer.
# -A9FLAsil: sahibin onayı (27 Aralık 22:17, "güvenli bir şekilde ana haritaya ekle") ile asıl Florida haritasına ekler: PCG dizer, sonuç AA9PlantField aktörlerine geçer, PCG'nin kendisi haritada kalmaz.
# Bayraksız yalnız deneme kopyasında çalışır: /Game/Florida/Deneme/Harita/L_A9_FL_Pcg (a9_fl_kur.py -A9FLDeneme kurar). Asıl haritaya, Ay'a ve Mars'a dokunmaz.  Rapor: Saved/A9_PCG_Kur.json
#   UnrealEditor.exe Aether9.uproject -EnablePlugins=PCG -ExecCmds="py C:/.../Tools/a9_pcg_kur.py"
import unreal,traceback,os,json
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_PCG_Kur'))
ASIL='-A9FLAsil' in unreal.SystemLibrary.get_command_line();HAR='/Game/Florida/Maps/L_A9_Florida' if ASIL else '/Game/Florida/Deneme/Harita/L_A9_FL_Pcg';R['asil']=ASIL;KP=KF+'Pcg/';DG='/Game/Florida/Deneme/Pcg'
exec(compile(open(P+'Tools/a9_pcg_bitki.py',encoding='utf-8').read(),'a9_pcg_bitki','exec'),globals())
def en(sinif,*adlar):      # sayılan türün adı sürümden sürüme değişir: bulunmazsa seçenekler rapora yazılır
    for a in adlar:
        if hasattr(sinif,a): return getattr(sinif,a)
    raise RuntimeError('%s icinde %s yok: %s'%(sinif.__name__,adlar,[x for x in dir(sinif) if x.isupper()]))
def pin(n,g): return [str(p.get_editor_property('properties').get_editor_property('label')) for p in n.get_editor_property('input_pins' if g else 'output_pins')]
class Cizge:
    def __init__(s,ad):
        y=DG+'/'+ad
        if eal.does_asset_exist(y): eal.delete_asset(y)
        s.g=at.create_asset(ad,DG,unreal.PCGGraph,unreal.PCGGraphFactory());s.x=0;s.ad=ad
    def n(s,sinif,y=0,**oz):
        r=s.g.add_node_of_type(sinif);n,a=(r if isinstance(r,tuple) else (r,r.get_settings()));s.x+=260
        try: n.set_node_position(s.x,y)
        except Exception: pass
        for k,v in oz.items(): a.set_editor_property(k,v)
        R.setdefault('pinler',{})[sinif.__name__]=[pin(n,1),pin(n,0)];return n
    def bag(s,a,b,gir=None,cik=None):
        c=cik or pin(a,0)[0];g=gir or pin(b,1)[0]
        if g not in pin(b,1): raise RuntimeError('%s: giris %s yok %s'%(s.ad,g,pin(b,1)))
        s.g.add_edge(a,c,b,g);return b
KAN=dict(R=('RED',),G=('GREEN',),B=('BLUE',),A=('ALPHA',));V=unreal.Vector
def doku_yukle():
    global HD;HD={}
    for ad,b in(('T_FL_Habitat',1024),('T_FL_Habitat2',4096)):
        t=iceri(KP+ad+'.png','Deneme/Pcg',ad)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);HD[ad]=t
MER=(30850.,-49200.);YARI=100850.      # haritanın ortası ve yarısı, cm
def ornek(ag,sig,sm_,uz,golge):      # dikilecek model: ağırlık, görüş uzaklığı, gölge
    d=unreal.PCGSoftISMComponentDescriptor()
    for k,v in dict(static_mesh=sm_,component_class=unreal.HierarchicalInstancedStaticMeshComponent.static_class(),instance_start_cull_distance=int(uz*82),instance_end_cull_distance=int(uz*100),cast_shadow=golge,cast_dynamic_shadow=golge,receives_decals=False,can_ever_affect_navigation=False,world_position_offset_disable_distance=int(min(uz*50,7000)),mobility=unreal.ComponentMobility.STATIC).items():
        try: d.set_editor_property(k,v)
        except Exception as e: R.setdefault('tanim_uyari',{})[k]=str(e)[:120]
    e=unreal.PCGMeshSelectorWeightedEntry();e.set_editor_property('descriptor',d);e.set_editor_property('weight',ag);return e
def dik(c,son,mod,uz,golge,y):
    n=c.n(unreal.PCGStaticMeshSpawnerSettings,y);a=n.get_settings();s=a.get_editor_property('mesh_selector_parameters');s.set_editor_property('mesh_entries',[ornek(w,0,PB[k],uz,golge) for k,w in mod if PB.get(k)]);a.set_editor_property('synchronous_load',True);c.bag(son,n);return n
# tür: harita ve kanal, metrekareye aday sayısı, noktanın yarı boyu (cm), modeller, boy, gömülme (cm), görüş (m), gölge, birbirine girmesin mi, yoğunluk çarpanı
KIYI=(86000.,132000.,-150000.,51600.);KASABA=(-25000.,35000.,-32000.,32000.);HEP=(-70000.,131600.,-150000.,51600.)
TUR=dict(
 Mese=dict(m=('T_FL_Habitat','B'),kutu=HEP,ppm=.012,ex=330.,mod=(('Mese0',2),('Mese1',2),('Elm09',2),('Elm10',2),('Maple10',2),('Maple11',2)),boy=(.55,.98),z=-12.,uz=900.,golge=True,ayikla=True,egik=2.),
 Palmiye=dict(m=('T_FL_Habitat','A'),kutu=HEP,ppm=.014,ex=170.,mod=(('Palm',1),),boy=(.26,.52),z=-15.,uz=900.,golge=True,ayikla=True,egik=4.),
 Palmetto=dict(m=('T_FL_Habitat','G'),kutu=HEP,ppm=.10,ex=110.,mod=(('Palmetto1',3),('Palmetto2',3),('Cali',1),('Cali2',1)),boy=(.65,1.25),z=-8.,uz=140.,golge=True,ayikla=True,egik=6.),
 Egrelti=dict(m=('T_FL_Habitat','B'),kutu=HEP,ppm=.06,ex=60.,mod=(('Egrelti',1),),boy=(.7,1.3),z=-3.,uz=45.,golge=False,egik=8.),
 Ot=dict(m=('T_FL_Habitat','G'),kutu=HEP,ppm=.20,ex=60.,mod=(('Ot',1),),boy=(.6,1.2),z=-3.,uz=45.,golge=False,egik=8.),
 KumulOtu=dict(m=('T_FL_Habitat','R'),kutu=KIYI,ppm=.9,ex=45.,mod=(('KumOt2',2),('KumOt3',2),('KumOt4',2),('KumOt5',1)),boy=(.55,1.05),z=-5.,uz=75.,golge=False,egik=7.),
 Cicek=dict(m=('T_FL_Habitat2','A'),kutu=HEP,ppm=.40,ex=35.,mod=(('Cicek1',1),('Cicek2',1)),boy=(.7,1.25),z=-2.,uz=60.,golge=False,egik=6.),
 Kabuk=dict(m=('T_FL_Habitat2','G'),kutu=KIYI,ppm=1.3,ex=30.,mod=(('Kabuk0',1),('Kabuk1',2)),boy=(.8,1.3),z=.4,uz=32.,golge=False,egik=2.),
 KuruDal=dict(m=('T_FL_Habitat2','B'),kutu=HEP,ppm=.05,ex=60.,mod=(('Dal2',2),('Dal3',2),('Dal4',1)),boy=(.55,1.1),z=1.2,uz=40.,golge=False,egik=2.),
 Cakil=dict(m=('T_FL_Habitat2','R'),kutu=KASABA,ppm=4.,ex=20.,mod=(('Tas1',1),('Tas3',1)),boy=(.04,.15),z=-.6,uz=26.,golge=False,egik=180.))
def secici(etiket):
    s=unreal.PCGActorSelectorSettings()
    for k,v in dict(actor_filter=en(unreal.PCGActorFilter,'ALL_WORLD_ACTORS'),actor_selection=en(unreal.PCGActorSelection,'BY_TAG'),actor_selection_tag=etiket,select_multiple=True).items(): s.set_editor_property(k,v)
    return s
def zemin_etiketle():      # 2 km'lik ölçülmüş arazi seçilir; 10 km'lik çevre arazisinin ortası -38 m'de boştur, ilk denemede bitkilerin %89'u oraya gömülmüştü
    n=[0,0]
    for a in ea.get_all_level_actors():
        if isinstance(a,unreal.LandscapeProxy):
            asil=a.get_actor_scale3d().x<300.;n[0 if asil else 1]+=1;t=[x for x in a.get_editor_property('tags') if str(x)!='A9ZeminAsil'];a.set_editor_property('tags',t+['A9ZeminAsil'] if asil else t)
    R['arazi_etiket']=n
    if not n[0]: raise RuntimeError('haritada arazi yok: a9_fl_kur.py yarim kalmis')
def cizge(ad,T):
    c=Cizge('PCG_FL_'+ad);seed=1969+list(TUR).index(ad)
    ar=c.n(unreal.PCGGetLandscapeSettings,actor_selector=secici('A9ZeminAsil'));sn=c.n(unreal.PCGSurfaceSamplerSettings,points_per_squared_meter=T['ppm'],point_extents=V(T['ex'],T['ex'],50.),looseness=1.,unbounded=False,seed=seed);c.bag(ar,sn)      # 1) ölçülmüş arazinin üstüne aday noktalar
    dk=c.n(unreal.PCGTextureSamplerSettings,400,texture=HD[T['m'][0]],color_channel=en(unreal.PCGTextureColorChannel,*KAN[T['m'][1]]),use_absolute_transform=True,transform=unreal.Transform(V(MER[0],MER[1],0.),unreal.Rotator(0.,0.,0.),V(YARI,YARI,1.)),synchronous_load=True,force_editor_only_cpu_sampling=True)
    or_=c.n(unreal.PCGSampleTextureSettings,density_merge_function=en(unreal.PCGDensityMergeOperation,'SET'));g=pin(or_,1);R['doku_giris']=g;tg=next(x for x in g if 'ext' in x);c.bag(sn,or_,next(x for x in g if x!=tg));c.bag(dk,or_,tg)      # 2) yaşam alanı haritası: burada bu tür ne kadar sık
    zr=c.n(unreal.PCGDensityNoiseSettings if hasattr(unreal,'PCGDensityNoiseSettings') and ZAR=='yogunluk' else unreal.PCGAttributeNoiseSettings,seed=seed+77);zar(zr.get_settings());c.bag(or_,zr)      # 3) zar: sıklık .3 ise her on adaydan üçü kalır
    sz=c.n(unreal.PCGDensityFilterSettings,lower_bound=.002,upper_bound=1.);c.bag(zr,sz);son=sz
    e=T['egik'];tr=c.n(unreal.PCGTransformPointsSettings,offset_min=V(0.,0.,T['z']),offset_max=V(0.,0.,T['z']),rotation_min=unreal.Rotator(-min(e,180.),-min(e,180.),0.),rotation_max=unreal.Rotator(min(e,180.),min(e,180.),360.),scale_min=V(T['boy'][0],T['boy'][0],T['boy'][0]),scale_max=V(T['boy'][1],T['boy'][1],T['boy'][1]),uniform_scale=True,absolute_rotation=True,absolute_scale=True,absolute_offset=True,seed=seed+5);c.bag(son,tr);son=tr      # 4) dönme, boy, eğim
    if T.get('ayikla'): ay=c.n(unreal.PCGSelfPruningSettings);c.bag(son,ay);son=ay      # 5) gövdeler iç içe geçmesin
    dik(c,son,T['mod'],T['uz'],T['golge'],0);eal.save_loaded_asset(c.g,False);return c.g
ZAR='nitelik'
def zar(a):
    for k,v in dict(mode=en(unreal.PCGAttributeNoiseMode,'ADD'),noise_min=-1.,noise_max=0.,clamp_result=True).items(): a.set_editor_property(k,v)
def lamba():
    import struct
    _h=open(KF+'arazi_kasaba.r16','rb').read();yz=lambda x,y:(struct.unpack_from('<H',_h,2*(int(round(y+1500))*2017+int(round(x+700))))[0]-32768)/128.*.15
    for i,L in enumerate(json.load(open(KP+'lamba_yol.json'))):
        n=L['n'] if not L['ad'].startswith('A1A') else L['n'][::-1];a=ea.spawn_actor_from_class(unreal.A9Route,V(0.,0.,0.));a.set_line([V(x*100.,y*100.,yz(x,y)*100.-4.) for x,y,_ in n[::3]]);a.set_actor_label('LambaYolu_%d'%i);a.set_editor_property('tags',['A9Lamba']);a.set_editor_property('is_spatially_loaded',False)
    b=PB['Lamba'].get_bounding_box();R['lamba_kutu']=[round(v) for v in(b.min.x,b.min.y,b.max.x,b.max.y)];k=max((b.max.x,0.),(-b.min.x,180.),(b.max.y,90.),(-b.min.y,-90.))[1]      # kolun baktığı yan
    c=Cizge('PCG_FL_Lamba');s=secici('A9Lamba')
    gs=c.n(unreal.PCGGetSplineSettings,actor_selector=s);sp=c.n(unreal.PCGSplineSamplerSettings);a=sp.get_settings();q=a.get_editor_property('sampler_params')
    for k_,v in dict(dimension=en(unreal.PCGSplineSamplingDimension,'ON_SPLINE'),mode=en(unreal.PCGSplineSamplingMode,'DISTANCE'),distance_increment=4000.,unbounded=True).items(): q.set_editor_property(k_,v)
    a.set_editor_property('sampler_params',q);c.bag(gs,sp);tr=c.n(unreal.PCGTransformPointsSettings,rotation_min=unreal.Rotator(0.,0.,-90.-k),rotation_max=unreal.Rotator(0.,0.,-90.-k),scale_min=V(1.,1.,1.),scale_max=V(1.,1.,1.),absolute_scale=True);c.bag(sp,tr);dik(c,tr,(('Lamba',1),),600.,True,0);eal.save_loaded_asset(c.g,False);return c.g
HAC=[]
def hacim(ad,g,k):
    a=ea.spawn_actor_from_class(unreal.PCGVolume,V((k[0]+k[1])*.5,(k[2]+k[3])*.5,1000.));h=V((k[1]-k[0])*.5,(k[3]-k[2])*.5,6000.);a.set_actor_scale3d(h*.01);_o,b=a.get_actor_bounds(False);u=a.get_actor_scale3d();a.set_actor_scale3d(V(u.x*h.x/max(b.x,1.),u.y*h.y/max(b.y,1.),u.z*h.z/max(b.z,1.)));a.set_actor_label('PCG_'+ad);a.set_editor_property('is_spatially_loaded',False)
    c=a.get_component_by_class(unreal.PCGComponent);c.set_editor_property('generation_trigger',en(unreal.PCGComponentGenerationTrigger,'GENERATE_ON_DEMAND'));c.set_editor_property('is_component_partitioned',False);c.set_graph(g);HAC.append([ad,a,c,0,None]);_o,b=a.get_actor_bounds(False);R.setdefault('hacim',{})[ad]=[round(v) for v in(_o.x,_o.y,b.x,b.y,b.z)]
D=dict(faz=0,bek=6.,t=0.,i=-1)
def sayim(a):
    t={};k9=0
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.get_editor_property('static_mesh');ad9=m.get_name() if m else '?';n9=c.get_instance_count();t[ad9]=t.get(ad9,0)+n9
        for i in range(0,n9,max(1,n9//300)): z=c.get_instance_transform(i,True);z=z[1] if isinstance(z,tuple) else z;k9+=z.translation.z<-300.
    t['gomulu_ornek']=k9;return t
GOV=dict(Mese0=420.,Mese1=420.,Elm09=420.,Elm10=420.,Maple10=420.,Maple11=420.,Palm=1500.,Lamba=900.)      # gövde kapsülünün boyu, cm: oyuncu ve araç gövdeye çarpar, yaprağa çarpmaz
_e=json.load(open(KF+'ev_yer.json'));YASAK=[(x0*100.-300.,y0*100.-300.,x1*100.+300.,y1*100.+300.) for x0,x1,y0,y1 in((38,66,76,100),(112,128,70,101),(-2,26,-6,24),(-28,4,-126,-96),(30,190,165,228),(5,106,478,506),(88,104,404,430),(548,578,60,98),(560,640,410,470),(240,270,312,340),(-56,-26,425,452))]+[((_e['x']-26)*100.,(_e['y']-26)*100.,(_e['x']+26)*100.,(_e['y']+26)*100.)]      # KASABA_YERLESIM.md'deki parseller ve ev: harita zaten boş bırakır, bu ikinci emniyet
def devral():
    R['katman']={};yer={}
    for ad,a,c,_d,_t in HAC:
        w=ea.spawn_actor_from_class(unreal.A9PlantField,V(0.,0.,0.));w.set_actor_label('FL_Bitki_'+ad);w.set_editor_property('is_spatially_loaded',False);w.set_folder_path('Bitki');dolu=ad in('Mese','Palmiye','Lamba')
        s=w.absorb(a,dolu,[] if ad=='Lamba' else [unreal.Vector4(*q) for q in YASAK]);R['katman'][ad]=[s.x,s.y]
        if dolu:
            L_=yer.setdefault(ad,[])
            for m in w.get_components_by_class(unreal.InstancedStaticMeshComponent):
                for i in range(m.get_instance_count()): z=m.get_instance_transform(i,True);z=z[1] if isinstance(z,tuple) else z;L_.append([round(z.translation.x/100.,2),round(z.translation.y/100.,2),round(z.translation.z/100.,2),round(z.scale3d.x,2)])
    json.dump(yer,open(P+'Saved/A9_FL_agac.json','w'));HAC.clear()
    for a in ea.get_all_level_actors():
        if isinstance(a,(unreal.PCGVolume,unreal.A9Route)) or a.get_class().get_name()=='PCGWorldActor': ea.destroy_actor(a)
    R['kalan_pcg']=[a.get_class().get_name() for a in ea.get_all_level_actors() if 'PCG' in a.get_class().get_name()];kaydet()
def adimla(dt):
    D['bek']-=min(dt,.1);D['t']+=dt
    if D['bek']>0: return
    f=D['faz']
    if f==0: le.load_level(HAR);D['faz']=1;D['bek']=6.;return
    if f==1:
        for a in ea.get_all_level_actors():
            if isinstance(a,(unreal.PCGVolume,unreal.A9Route,unreal.A9PlantField)) or a.get_class().get_name()=='PCGWorldActor': ea.destroy_actor(a)
        R['harita']=ue.get_editor_world().get_path_name();zemin_etiketle();modeller_kur();R['govde']={k:round(unreal.A9PlantField.fit_trunk(PB[k],h),1) for k,h in GOV.items() if PB.get(k)};[eal.save_loaded_asset(PB[k],False) for k in GOV if PB.get(k)];doku_yukle()
        for ad,T in TUR.items():
            try: hacim(ad,cizge(ad,T),T['kutu'])
            except Exception: R['hata'].append(ad+' '+traceback.format_exc()[-900:])
        try: hacim('Lamba',lamba(),(-45000.,60000.,-45000.,35000.))
        except Exception: R['hata'].append('Lamba '+traceback.format_exc()[-900:])
        kaydet();D['faz']=2;D['i']=0;D['bek']=2.;return
    if f==2:      # biri bitince öteki: bellek taşmasın
        if D['i']>=len(HAC): D['faz']=3;D['bek']=2.;return
        ad,a,c,d,_=HAC[D['i']]
        if d==0: HAC[D['i']][3]=1;HAC[D['i']][4]=D['t'];c.generate(True);D['bek']=1.;return
        sn=D['t']-HAC[D['i']][4]
        if (c.get_editor_property('generated') and not c.get_editor_property('generation_in_progress')) or sn>240: R.setdefault('dikilen',{})[ad]=dict(sayi=sayim(a),sn=round(sn,1),uretildi=bool(c.get_editor_property('generated')));kaydet();D['i']+=1;D['bek']=.5
        return
    if f==3:
        if ASIL: devral()
        eal.save_loaded_asset(MZ,False);eal.save_loaded_asset(MS,False);ic=[x for x in list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())];de=[x for x in ic if any(q in str(x.get_path_name()) for q in(('/Florida/Deneme/','/Florida/Bitki/','/Florida/Maps/') if ASIL else ('/Florida/Deneme/',)))];R['dokunulmayan']=[str(x.get_path_name()) for x in ic if x not in de][:30]      # yalnız deneme klasörü kaydedilir
        R['kayit']=bool(unreal.EditorLoadingAndSavingUtils.save_packages(de,True));R['kaydedilen']=len(de);R['bitti']=True;kaydet();D['faz']=4;D['bek']=3.;return
    unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
def tik(dt):
    if D.get('ic'): return
    D['ic']=True
    try: adimla(dt)
    except Exception: R['hata'].append(traceback.format_exc()[-1500:]);kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
    finally: D['ic']=False
HH=unreal.register_slate_post_tick_callback(tik)
