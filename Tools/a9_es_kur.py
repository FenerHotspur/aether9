# ESKİ ŞEHİR, 2. adım (Unreal): /Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir. Binalar, araçlar ve ray oyundan ölçülen yerlerinde; zemin gerçek arazi, çarpışma modellerin kendi şekli.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_es_kur.py"      Rapor: Saved/A9_ES_Kur.json      Önce: Tools/a9_es_hazir.py
# KORUMA: yalnız /Game/Florida/EskiSehir (ve ortak kopyalar için /Game/Florida/Modeller) yazılır. Eski harita, Florida haritası, Ay ve Mars açılmaz, değişmez. /Game/Florida/Maps klasörüne ASLA kurulmaz: a9_fl_kur.py orayı boşaltır.
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_ES_Kur'));exec(_k[_k.index('def koy(yol'):_k.index('def kur2()')])
import json as j_,re,math
HAR='/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir';KE=KF+'EskiSehir/';V=unreal.Vector
L=j_.load(open(KE+'yerlesim.json'));ME=None
# hangi katman hangi paketten (boy: dokunun kenarı, metre)
ES=dict(Cim=('CityPark/Textures/Ground/T_Ground02',2.3),Kuru=('CityPark/Textures/Ground/T_Ground05',3.4),Toprak=('CityPark/Textures/Ground/T_Ground03',2.6),Kum=('Downtown_West',2.6),Yaprak=('CityPark/Textures/Ground/T_Ground01',1.9),Cakil=('Toprak',1.1))      # dokulara bakıldı (28 Aralık): 02 biçilmiş çim, 05 kuru ot, 03 çakıllı sıkışmış toprak, 01 dökülmüş yaprak ve kabuk
def es_doku(ad,i):
    k=ES[ad][0]
    if k in ES: return es_doku(k,i)
    if k=='Downtown_West': return zemin_dokusu('Kum',i)
    y='/Game/Florida/EskiSehir/Zemin/T_ES_%s_%s'%(ad,'CN'[i]);o=eal.load_asset(y) if eal.does_asset_exist(y) else eal.duplicate_asset('/Game/%s_%s'%(k,'DN'[i]),y)
    if not o: R['hata'].append('doku yok '+k);return None
    o.set_editor_property('max_texture_size',2048);o.set_editor_property('virtual_texture_streaming',False);eal.save_loaded_asset(o,False);return o
@adim('Eski şehrin zemini')
def _():
    global ME
    def maske(ad):
        t=iceri(KE+ad+'.png','EskiSehir/Zemin',ad)
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=4096,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);return t
    M1,M2=maske('T_ES_Zemin1'),maske('T_ES_Zemin2');m=MatF('M_ES_Zemin','EskiSehir/Zemin');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');W=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS;LC=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    uv=m.h('return (wp.xy*.01-float2(-700.,-1316.))/2016.;',unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);g={}
    for a,t in(('m1',M1),('m2',M2)): s=m.n('TextureSample',texture=t,sampler_type=LC);mel.connect_material_expressions(uv,'',s,'UVs');g[a]=(s,'RGBA')
    def orn_(tex,boy,don):
        ty=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if tex.get_editor_property('srgb') else unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if tex.get_editor_property('compression_settings')==unreal.TextureCompressionSettings.TC_NORMALMAP else LC
        s=m.n('TextureSample',texture=tex,sampler_source=W,sampler_type=ty);c_,s_=math.cos(don),math.sin(don);u=m.h('return float2(wp.x*%.4f-wp.y*%.4f,wp.x*%.4f+wp.y*%.4f)/%.1f;'%(c_,s_,s_,c_,boy*100.),unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',s,'UVs');return (s,'RGBA')
    r_={k:orn_(es_doku(k,0),v[1],.3+i*.7) for i,(k,v) in enumerate(ES.items())}
    # ağırlıklar: kenarlar dokunun kendi parlaklığıyla kırılır, boya gibi geçmez.  m1: R aşınma G nem B kum A biçilmiş   m2: R uzun ot G yaprak B çakıl A yağ
    c=m.h(GUR+"""float2 p=wp.xy*.01;float uz=smoothstep(8.,90.,length(wp-cam)*.01);
#define L(x) dot(x.rgb,float3(.3,.59,.11))
float g1=q.b(float3(p*.018,3.)),g2=q.b(float3(p*.11,7.)),g3=q.b(float3(p*.9,2.));float k=lerp(1.,.35,uz);
float3 cim=lerp(L(a).xxx,a.rgb,.85)*float3(1.05,1.10,.80)*(.80+.40*g2),kur=lerp(L(b).xxx,b.rgb,.8)*float3(1.08,1.02,.82)*(.78+.44*g1);
float3 o=lerp(kur,cim,saturate(m1.a*1.15+(g2-.5)*.6)*(1.-.45*smoothstep(.55,.85,g1)));
o=lerp(o,kur*.94,smoothstep(.10,.42,m1.r+(g3-.5)*.2)*.8);
float ya=smoothstep(.42,.70,m2.g+(L(e)-.09)*3.*k);o=lerp(o,e.rgb*float3(1.10,1.,.86),ya);
float t=smoothstep(.38,.62,m1.r+(L(d)-.16)*2.2*k+(g3-.5)*.25*k);o=lerp(o,lerp(L(d).xxx,d.rgb,.9)*float3(1.16,.97,.78)*(.80+.36*g2),t);
float ku=smoothstep(.45,.75,m1.b+(g3-.5)*.35);o=lerp(o,f.rgb*float3(1.10,1.02,.88)*(.9+.2*g2),ku*.8);
float ck=smoothstep(.38,.62,m2.b+(L(h)-.16)*2.*k);float3 cak_=float3(.150,.143,.135)*(.8+.4*g2);
if(ck>.01&&uz<.98){float2 u=p*21.;float2 ci=floor(u),cf=frac(u);float f1=9.,f2=9.,ha=0.;[loop]for(int y=-1;y<=1;y++)[loop]for(int x=-1;x<=1;x++){float2 cc=float2(x,y);float2 hh=frac(sin(float2(dot(ci+cc,float2(127.1,311.7)),dot(ci+cc,float2(269.5,183.3))))*43758.545);float dd=length(cc+hh-cf);if(dd<f1){f2=f1;f1=dd;ha=hh.x;}else if(dd<f2)f2=dd;}
float3 ts=lerp(float3(.21,.20,.19),float3(.11,.10,.095),ha)*(.75+.5*frac(ha*7.7))*lerp(.18,1.15,smoothstep(.02,.30,f2-f1))*(1.12-.35*f1);cak_=lerp(ts,cak_,uz);}
o=lerp(o,cak_,ck);
float ne=smoothstep(.18,.80,m1.g+(g3-.5)*.12)*(1.-ck);o*=lerp(1.,float3(.50,.47,.44),ne);o=lerp(o,float3(.030,.026,.024),smoothstep(.12,.85,m2.a+(g3-.5)*.5)*.42);return max(o,0.);""",wp=wp,cam=cam,a=r_['Cim'],b=r_['Kuru'],d=r_['Toprak'],e=r_['Yaprak'],f=r_['Kum'],h=r_['Cakil'],**g)
    # teker izi ve patika gerçekten çukur görünür: maskenin eğimi ışığı kırar
    ek=[]
    for dx,dy in((1,0),(0,1)):
        u=m.h('return uv+float2(%d.,%d.)/4096.;'%(dx,dy),unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv);s=m.n('TextureSample',texture=M1,sampler_type=LC);mel.connect_material_expressions(u,'',s,'UVs');ek.append((s,'RGBA'))
    n_={k:orn_(es_doku(k,1),ES[k][1],.3+list(ES).index(k)*.7) for k in('Cim','Toprak','Cakil')};co=lambda k:m.h('return %s;'%('k.xyz*2.-1.' if es_doku(k,1).get_editor_property('compression_settings')!=unreal.TextureCompressionSettings.TC_NORMALMAP else 'k.xyz'),k=n_[k])
    no=m.h("""float uz=saturate(1.-length(wp-cam)/5500.);float2 n=lerp(lerp(a.xy,d.xy,saturate(m1.r*1.4)),h.xy*1.2,m2.b)*uz;float2 e=float2(x.r+x.g*.5-m1.r-m1.g*.5,y.r+y.g*.5-m1.r-m1.g*.5);return normalize(float3(n*.95+clamp(e*1.4,-.35,.35),1.));""",wp=wp,cam=cam,a=co('Cim'),d=co('Toprak'),h=co('Cakil'),x=ek[0],y=ek[1],**g)
    m.cik(no,'MP_NORMAL');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return lerp(.93,.40,saturate(m1.g*1.3-.45));',unreal.CustomMaterialOutputType.CMOT_FLOAT1,**g),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);ME=m.m
exec(compile(open(P+'Tools/a9_es_yuzey.py',encoding='utf-8').read(),'a9_es_yuzey','exec'),globals())
# oyuncunun bineceği araçlar: eski oyundaki sırası (A9ExpeditionWalk.cpp, Rides)
ARAC=j_.load(open(KE+'arac_sira.json')) if os.path.exists(KE+'arac_sira.json') else {}
KOP={}
def kopya(y):      # eski malzemenin kendi klasörümüzdeki eşi: tek fark, "dizi" kullanımına açık olması. Kapalı olan asıl malzemenin yerine oyun motorun boş malzemesini koyuyordu (28 Aralık, es1 ve es2: binalar simsiyah)
    if y in KOP: return KOP[y]
    h=G+'EskiSehir/Malzeme/'+y.split('/')[-1];m=eal.load_asset(h) if eal.does_asset_exist(h) else eal.duplicate_asset(y,h);KOP[y]=m
    if not m: R['hata'].append('malzeme kopya yok '+y);return None
    eal.save_loaded_asset(m,False)      # yalnız işareti değişen kaydediliyordu: M_ED_Projektor diskte hiç yoktu (28 Aralık 14:11)
    if isinstance(m,unreal.MaterialInstanceConstant):
        a=m.get_editor_property('parent')
        if a and '/Florida/' not in a.get_path_name(): mel.set_material_instance_parent(m,kopya(a.get_path_name().split('.')[0]));mel.update_material_instance(m);eal.save_loaded_asset(m,False)
    elif not m.get_editor_property('used_with_instanced_static_meshes'): m.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(m);eal.save_loaded_asset(m,False)
    R['kopya']=R.get('kopya',0)+1;return m
D=dict(faz=0,bek=0.);SIZ=re.compile(r'(Cit|Tel|Kablo|Yazi|Levha|Cizgi|Yol|Boya|Leke|Cam$|Perde|Bayrak)')
def kur1():
    if eal.does_asset_exist(HAR): unreal.EditorLoadingAndSavingUtils.new_blank_map(False);eal.delete_directory(HAR.rsplit('/',1)[0])
    R['harita']=bool(le.new_level(HAR,True));cmd('a9.FlArazi %sarazi_es.r16 2017 -70000 -131600 15 %s Arazi 100'%(KE,ME.get_path_name()))
def donus(q): return unreal.Transform(V(q[0],q[1],q[2]),unreal.Quat(*q[3:7]).rotator(),V(*q[7:10]))
def kur2():
    s=ea.spawn_actor_from_class(unreal.DirectionalLight,V(0,0,20000),unreal.Rotator(0.,-62.,-172.));c=s.light_component;c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_intensity(GUNES);c.set_light_color(unreal.LinearColor(1.,.94,.83,1.));s.set_actor_label('Gunes')
    for k,v in dict(dynamic_shadow_distance_movable_light=11000.,dynamic_shadow_cascades=3,cascade_distribution_exponent=3.,contact_shadow_length=.035).items(): c.set_editor_property(k,v)
    hv=ea.spawn_actor_from_class(unreal.A9Sky,V(0.,0.,0.));hv.set_actor_label('Gok_ve_Hava');hv.set_editor_property('is_spatially_loaded',False);K_=[eal.load_asset(str(q).split('.')[0]) for d_ in('/Game/Florida/Hava','/Game/Florida/Ses') for q in eal.list_assets(d_,recursive=True)];hv.set_editor_property('keep',[k for k in K_ if k])
    for a in ea.get_all_level_actors():
        if isinstance(a,unreal.LandscapeStreamingProxy): a.set_editor_property('is_spatially_loaded',False)
    kat=ea.spawn_actor_from_class(unreal.A9PlantField,V(0.,0.,0.));kat.set_actor_label('ES_Yapi');kat.set_editor_property('is_spatially_loaded',False);B={}
    for g in L:
        if g['n'] in ARAC: continue
        B.setdefault((g['m'],tuple(g['mat']),g['g']),[]).append(g)
    say=0;R['konan']={};R['modelsiz']=[]
    for (m,mt,go),G_ in B.items():
        y=kati(m.split('.')[0]);o=eal.load_asset(y)
        if not o: R['modelsiz'].append(m);continue
        mt=mt or [q_.get_editor_property('material_interface').get_path_name() for q_ in o.get_editor_property('static_materials') if q_.get_editor_property('material_interface')];k=G_[0]['kutu'];boy=max(k[3]-k[0],k[4]-k[1],k[5]-k[2]);mats=[ESM.get(x.split('.')[-1]) or kopya(x.split('.')[0]) if x else None for x in mt]
        n=kat.lay(o,mats,[donus(g['q']) for g in G_],True,bool(go) and boy>25.,0 if boy>600. else int(max(9000.,boy*90.)));say+=n;R['konan'][G_[0]['n']]=R['konan'].get(G_[0]['n'],0)+n
    R['parca']=say
    for g in L:
        if g['n'] not in ARAC: continue
        t=donus(g['q']);a=ea.spawn_actor_from_class(unreal.A9MotorPool08 if ARAC[g['n']]==3 else unreal.A9Car,t.translation+V(0.,0.,190. if ARAC[g['n']] in(1,2,8) else 120.),t.rotation.rotator());a.set_editor_property('ride',ARAC[g['n']]);a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_%s_%d'%(g['n'],say));say+=1;R['arac']=R.get('arac',0)+1
    # Motor Pool 08: dökümde yoktu; garajın kapısının önündeki betonda, burnu dışarıda bekler (Documentation/YERLESIM_DEFTERI.csv)
    a=ea.spawn_actor_from_class(unreal.A9MotorPool08,V(7900.,4960.,125.),unreal.Rotator(0.,0.,90.));a.set_editor_property('ride',3);a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_MotorPool08')
    if hasattr(unreal,'A9HeavyTruck'): a=ea.spawn_actor_from_class(unreal.A9HeavyTruck,V(9760.,4700.,125.),unreal.Rotator(0.,0.,90.));a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_AgirCekici')
    if hasattr(unreal,'A9Lowboy'): a=ea.spawn_actor_from_class(unreal.A9Lowboy,V(9760.,3800.-602.5,90.),unreal.Rotator(0.,0.,90.));a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_AlcakDorse')
    import struct;ham=open(KE+'arazi_es.r16','rb').read();yer=lambda x,y:(struct.unpack_from('<H',ham,2*(int(round(y+1316))*2017+int(round(x+700))))[0]-32768)/128.*15.      # o noktanın gerçek yüksekliği, cm: vinç 28 Aralık'ta tepenin 9 metre altına doğmuştu
    if hasattr(unreal,'A9Crane'):      # yükleme alanı: garajın arkasındaki düz saha (yükseklik farkı 10 cm)
        a=ea.spawn_actor_from_class(unreal.A9Crane,V(10200.,8400.-295.,yer(102.,81.)+130.),unreal.Rotator(0.,0.,90.));a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_Vinc')
        a=ea.spawn_actor_from_class(unreal.A9Cargo,V(11000.,8045.,yer(110.,80.45)+265.),unreal.Rotator(0.,0.,90.));a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Yuk_F1')
    try: exec(compile(open(P+'Tools/a9_espri_kur.py',encoding='utf-8').read(),'a9_espri_kur','exec'),globals());espri_koy(yer)
    except Exception: R['hata'].append('espri '+traceback.format_exc()[-700:])
    # sokak lambaları: direğin camı neredeyse ışık oradadır (a9_kb_sokak.py lamba, a9_kb_kose.py kobra, SM_DV_Lamba)
    BAS=[(47.25-5.7,-354.5-x,7.2) for x in(2,42.4,64,96,124)]+[(47.25+5.7,-354.5-x,7.2) for x in(16,49,80,110)]+[(47.25+5.53,-354.5-x,7.6) for x in(95.5,123.4)]
    for g in L:
        if g['n']=='SM_DV_Lamba': q_=donus(g['q']).transform_location(V(240.,0.,745.));BAS.append((q_.x/100.,q_.y/100.,q_.z/100.))
    a=ea.spawn_actor_from_class(unreal.A9TownLamps,V(0.,0.,0.));a.set_editor_property('heads',[V(x*100.,y_*100.,z*100.) for x,y_,z in BAS]);a.set_actor_label('ES_Lambalar');a.set_editor_property('is_spatially_loaded',False);R['lamba']=len(BAS)
    # kasabanın kaldırımı: asfaltı ve çimi atılmış hâli (Tools/blender/a9_es_yol.py), sokak artık toprak
    o=iceri(KE+'SM_ES_Kaldirim.fbx','EskiSehir/Modeller','SM_ES_Kaldirim');y0=eal.load_asset(ESK+'Meshes/SM_KB_Yol')
    if o:
        for i in range(len(o.get_editor_property('static_materials'))): o.set_material(i,next((kopya(x.get_editor_property('material_interface').get_path_name().split('.')[0]) for x in y0.get_editor_property('static_materials') if 'Bina' in str(x.get_editor_property('material_slot_name'))),None))
        z_=o.get_editor_property('nanite_settings');z_.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z_);o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(o,False)
        a=koy(G+'EskiSehir/Modeller/SM_ES_Kaldirim',47.25,-354.5,0.,-90.,ad='ES_Kaldirim');a.set_editor_property('is_spatially_loaded',False);bb=a.get_actor_bounds(False);R['kaldirim']=[round(v) for v in(bb[0].x,bb[0].y,bb[1].x,bb[1].y)]
    # kasabanın sesi: her ses onu çıkaran şeyin yerinde (Tools/a9_es_ses.py, A9TownVoice)
    SW={}
    for f in sorted(os.listdir(KE+'ses')):
        w=iceri(KE+'ses/'+f,'EskiSehir/Ses',f[:-4]);SW[f[6:-4]]=w
        if w: eal.save_loaded_asset(w,False)
        else: R['hata'].append('ses yok '+f)
    ip=('Ip_1','Ip_2','Ip_3');sac=('Sac_1','Sac_2','Sac_3');SES=[]
    for tur,d_,x,y_,z,sv,uz in(('Surekli',('Trafo',),68,62,2.5,.55,30),('Surekli',('Trafo',),579.6,-321.2,3,.75,60),('Gece',('Neon',),35.9,-446.7,7.5,.45,22),('Gece',('Neon',),55.9,-450.8,5,.5,22),('Ruzgar',ip,88.5,-87,9,.6,55),('Ruzgar',ip,38.4,-51.3,6.5,.6,50),
        ('Surekli',('Klima',),31.4,-443,1.2,.4,16),('Surekli',('Klima',),58.5,-150,3,.4,18),('Surekli',('Fan',),75,-104,17.5,.5,45),('Sicak',sac,170,105,14,.6,70),('Sicak',sac,68.2,-402.5,3.6,.45,25),('Sicak',sac,494,-300,12,.7,90),('Saat',('Can',),31,-526.5,13,1.,420)):
        v=unreal.A9Voice();[v.set_editor_property(k,q) for k,q in dict(kind=tur,waves=[SW[k] for k in d_ if SW.get(k)],at=V(x*100.,y_*100.,z*100.),level=sv,range=uz*100.).items()];SES.append(v)
    a=ea.spawn_actor_from_class(unreal.A9TownVoice,V(0.,0.,0.));a.set_editor_property('voices',SES);a.set_actor_label('ES_Sesler');a.set_editor_property('is_spatially_loaded',False);R['ses']=len(a.get_editor_property('voices'))
    b=j_.load(open(KE+'baslangic.json'));ps=ea.spawn_actor_from_class(unreal.PlayerStart,V(b[0]*100.,b[1]*100.,b[2]*100.+130.),unreal.Rotator(0.,0.,b[3]));ps.set_actor_label('Baslangic')
    ws=ue.get_editor_world().get_world_settings();ws.set_editor_property('default_game_mode',unreal.A9FloridaMode);ws.set_editor_property('force_no_precomputed_lighting',True);ws.set_editor_property('kill_z',-100000.)
def adimla(dt):
    try:
        D['bek']-=min(dt,.1)
        if D['bek']>0: return
        if D['faz']==1 and sum(isinstance(a,unreal.LandscapeStreamingProxy) for a in ea.get_all_level_actors())<D.get('en',60):
            D['say']=D.get('say',0)+1;D['bek']=1.
            if D['say']>240: raise RuntimeError('arazi kurulmadi')
            return
        f=D['faz'];D['faz']+=1;R['faz']=f;kaydet()
        if f==0: kur1();D['bek']=12.
        elif f==1: kur2();D['bek']=20.
        elif f==2:
            K_=[x for x in list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())];ic=[x for x in K_ if '/Florida/EskiSehir/' in str(x.get_path_name()) or '/Florida/Modeller/' in str(x.get_path_name())];R['dokunulmayan']=[str(x.get_path_name()) for x in K_ if x not in ic][:40]
            R['kayit']=bool(unreal.EditorLoadingAndSavingUtils.save_packages(ic,True));R['kaydedilen']=len(ic);D['bek']=6.
        elif f==3: R['aktor']=len(ea.get_all_level_actors());R['bitti']=True;kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
    except Exception: R['hata'].append(traceback.format_exc()[-1500:]);kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
def tik(dt):
    if D.get('ic'): return
    D['ic']=True
    try: adimla(dt)
    finally: D['ic']=False
HH=unreal.register_slate_post_tick_callback(tik)
