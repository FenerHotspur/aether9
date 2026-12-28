# FIRLATMA RAMPASI, 3. adım (Unreal): eski üssün 9 numaralı rampasının kopyası yeni 3 km haritada, (1020, -900). Eski rampa ve eski harita değişmez.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_rp_kur.py"      Rapor: Saved/A9_RP_Kur.json      Önce: a9_rp_arazi.py, a9_rp_mesh.py, a9_fl3_kur.py
# Her parçanın yeri ve nedeni: Documentation/YERLESIM_DEFTERI.csv
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_RP_Kur'));exec(_k[_k.index('def koy(yol'):_k.index('def kur2()')])
import json as j_,math
HAR='/Game/Florida/UcKm/Harita/L_A9_Florida_3km';V=unreal.Vector;KR=KF+'Rampa/';YR=j_.load(open(KR+'yer.json'));CX,CY=YR['merkez'];KRM='UcKm/Rampa';ESM={}
_e=open(_q+'Tools/a9_es_kur.py',encoding='utf-8').read();exec(_e[_e.index('KOP={}'):_e.index('D=dict(faz')].replace("G+'EskiSehir/Malzeme/'","G+'EskiSehir/Malzeme/'"))
L=j_.load(open(KF+'EskiSehir/yerlesim.json'));AD={m.split('.')[0].split('/')[-1]:m.split('.')[0] for g in L for m in g['mat'] if m}
RM={}
@adim('Rampanın yüzeyleri')
def _():
    B=GUR+'float2 p=wp.xy*.01;float g1=q.b(float3(p*.035,3.)),g2=q.b(float3(p*.31,7.)),g3=q.b(float3(p*2.3,11.));float uz=smoothstep(10.,120.,length(wp-cam)*.01);'
    def m_(ad,kod,pr,sp=.2):
        m=MatF('M_'+ad,KRM,used_with_instanced_static_meshes=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');c=m.h(B+kod,wp=wp,cam=cam,nw=nw);m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=pr),'MP_ROUGHNESS');m.cik(m.n('Constant',r=sp),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);RM[ad]=m.m
    # döküm levhaları 6,1 m; derzler, su lekesi, kanalın çevresinde alev isi, paletin taşı
    m_('RP_Beton','''float2 r=p-float2(1020.,-900.);float2 h=frac(r/6.1)-.5;float2 i=floor(r/6.1);float d=min(.5-abs(h.x),.5-abs(h.y))*6.1;float rn=frac(sin(dot(i,float2(127.1,311.7)))*43758.5);
float3 c=lerp(float3(.33,.315,.285),float3(.43,.41,.37),rn*.55+g2*.45)*(.80+.35*g1)*(.93+.14*g3);float der=smoothstep(.055,.015,d)*(1.-uz*.7);c*=1.-.62*der;c*=1.-.16*smoothstep(.5,.0,d)*g2;
float le=smoothstep(.56,.74,g1*.55+g2*.45);c*=lerp(1.,.70,le);float is=smoothstep(26.,8.,abs(r.y)+max(0.,-r.x-44.)*2.)*smoothstep(.25,.75,g1*.5+g2*.5+smoothstep(60.,0.,abs(r.x))*.35);c=lerp(c,float3(.060,.052,.046),is*.72);
float pal=smoothstep(3.,.5,abs(abs(r.y)-14.2)-5.)*step(r.x,40.);c=lerp(c,float3(.30,.25,.19),pal*.38*smoothstep(.35,.7,g2));float dik=1.-smoothstep(.3,.7,abs(nw.z));float ak=q.b(float3(p.x*1.3+p.y*1.3,wp.z*.002,5.));c*=lerp(1.,.55+.55*ak,dik);return max(c,0.);''',.86)
    # ateş tuğlası: 23 x 11 cm, sıra sıra; üst sıralar isli, taban erimiş ve cam gibi
    m_('RP_Tugla','''float2 r=p-float2(1020.,-900.);float yat=smoothstep(.5,.8,abs(nw.z));float2 u=lerp(float2(r.x*abs(nw.y)+r.y*abs(nw.x),wp.z*.01),r,yat);u*=float2(4.35,8.7);u.x+=.5*fmod(floor(abs(u.y)),2.);float2 f=abs(frac(u)-.5);float2 i=floor(u);float rn=frac(sin(dot(i,float2(12.98,78.23)))*43758.5);
float k=(1.-uz)*smoothstep(.40,.48,max(f.x+.0,f.y));float3 c=lerp(float3(.25,.155,.10),float3(.36,.26,.18),rn)*(.75+.5*g2);c=lerp(c,float3(.20,.18,.16),k*.75);float is=saturate(smoothstep(85.,5.,abs(r.x))*(.55+.7*g1));c=lerp(c,float3(.045,.040,.038),is*.80);c=lerp(c,float3(.30,.27,.22),smoothstep(.66,.8,g2)*(1.-is)*.4);return c;''',.72,.3)
    # ırmak taşı: paletin altında ezilmiş açık renk, kıyısında iri
    m_('RP_IrmakTasi','''float2 u=p*7.;float2 ci=floor(u),cf=frac(u);float f1=9.,f2=9.,ha=0.;[loop]for(int y=-1;y<=1;y++)[loop]for(int x=-1;x<=1;x++){float2 cc=float2(x,y);float2 hh=frac(sin(float2(dot(ci+cc,float2(127.1,311.7)),dot(ci+cc,float2(269.5,183.3))))*43758.545);float dd=length(cc+hh-cf);if(dd<f1){f2=f1;f1=dd;ha=hh.x;}else if(dd<f2)f2=dd;}
float3 ts=lerp(float3(.42,.34,.25),float3(.27,.23,.20),ha)*(.75+.5*frac(ha*7.7))*lerp(.25,1.12,smoothstep(.02,.30,f2-f1));float3 o=float3(.315,.262,.205)*(.80+.4*g2);float ez=smoothstep(4.6,1.5,abs(abs(p.y+900.)-14.2));return lerp(lerp(ts,o,ez*.45),o,uz)*(.85+.3*g1);''',.90)
    m_('RP_Asfalt','''float3 c=lerp(float3(.070,.068,.066),float3(.115,.110,.103),g2*.6+g1*.4);c*=.86+.28*frac(sin(dot(floor(p*90.),float2(12.98,78.23)))*43758.5)*(1.-uz);float ca=smoothstep(.485,.5,g2)*smoothstep(.515,.5,g2)*smoothstep(.5,.7,g1);return lerp(c,float3(.03,.03,.03),ca*.7);''',.88)
@adim('Sirenin modeli ve sesi')
def _():      # sahibin resmi: sarı boya, köşede ve cıvata dibinde pas, aşağı akan pas izi; galvaniz direk
    B=GUR+'float3 p=lp*.01;float g1=q.b(p*1.7+3.),g2=q.b(p*7.+9.),g3=q.b(p*23.);float ak=q.b(float3(p.x*9.,p.y*9.,p.z*.7));'
    def m_(ad,kod,pr,sp):
        m=MatF('M_'+ad,'Siren');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition');c=m.h(B+kod,lp=lp,nw=nw);m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=pr),'MP_ROUGHNESS');m.cik(m.n('Constant',r=sp),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);RM[ad]=m.m
    m_('SR_Sari','float3 c=lerp(float3(.52,.33,.050),float3(.62,.43,.10),g1)*(.86+.28*g2);float pa=smoothstep(.63,.70,g2*.6+g3*.4);float iz=smoothstep(.62,.80,ak)*smoothstep(.35,.75,g1)*(1.-abs(nw.z));c=lerp(c,float3(.21,.085,.030),saturate(iz*.55));return lerp(c,lerp(float3(.13,.050,.022),float3(.24,.095,.040),g3),pa);',.62,.25)
    m_('SR_Galvaniz','float2 u=float2(atan2(p.y,p.x)*3.,p.z)*7.;float k=frac(sin(dot(floor(u+g2*1.5),float2(12.98,78.23)))*43758.5);float3 c=float3(.33,.345,.355)*(.80+.30*k)*(.9+.2*g1);return lerp(c,float3(.22,.11,.055),smoothstep(.70,.85,ak)*.45);',.55,.35)
    m_('SR_Koyu','return float3(.055,.040,.032)*(.7+.6*g3);',.7,.2)
@adim('Sirenin parçaları')
def _():
    for ad in('SM_SR_Govde','SM_SR_Bas'):
        o=iceri(KF+'Siren/fbx/%s.fbx'%ad,'Siren',ad);z_=o.get_editor_property('nanite_settings');z_.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z_)
        for i,q in enumerate(o.get_editor_property('static_materials')): n=str(q.get_editor_property('imported_material_slot_name')).split('.')[0];o.set_material(i,RM.get(n) or RM['RP_Beton'])
        o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(o,False)
    w=iceri(KF+'Siren/ses/SW_SR_Dongu.wav','Siren','SW_SR_Dongu');w.set_editor_property('looping',True);eal.save_loaded_asset(w,False)
def don10(q): return unreal.Transform(V(q[0],q[1],q[2]),unreal.Quat(*q[3:7]).rotator(),V(*q[7:10]))
def zem(x,y):
    import struct
    global _H
    if '_H' not in globals(): _H=open(KF+'arazi_3km_rampa.r16','rb').read()
    return (struct.unpack_from('<H',_H,2*(int(round(y+1700))*3025+int(round(x+1150))))[0]-32768)/128.*.15
def kur():
    le.load_level(HAR)
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith('RP_'): ea.destroy_actor(a)
    K=ea.spawn_actor_from_class(unreal.A9PlantField,V(0.,0.,0.));K.set_actor_label('RP_Yapi');K.set_editor_property('is_spatially_loaded',False);R['konan']={}
    def diz(yol,mats,T,golge=True,gor=0,kat=True):
        o=eal.load_asset(kati(yol) if '/UcKm/' not in yol else yol)
        if not o: R['hata'].append('model yok '+yol);return
        if not mats: mats=[kopya(s.get_editor_property('material_interface').get_path_name().split('.')[0]) if s.get_editor_property('material_interface') else None for s in o.get_editor_property('static_materials')]
        R['konan'][yol.split('/')[-1]]=K.lay(o,mats,T,kat,golge,gor)
    # 1) eski üssün parçaları: rampanın ortası çevresinde 10 derece döner (alev kanalı tam doğuya baksın), 1,12 m yükselir (tepe 11,88 -> 13,00 m)
    M0=(32996.05,30.16);c,s=math.cos(math.radians(-10)),math.sin(math.radians(-10))
    for g in L:
        if g['n'] not in('SM_KS_Kule','SM_KS_Rampa','SM_KS_Kabin','SM_US_KuleEk','SM_US_Kollar','SM_PS_Alarm','SM_AV_Kademe1','SM_AV_Kademe2'): continue
        q=g['q'];x,y=q[0]-M0[0],q[1]-M0[1];t=don10(q);r=t.rotation.rotator();diz(g['m'].split('.')[0],[kopya(x_.split('.')[0]) if x_ else None for x_ in g['mat']],[unreal.Transform(V(CX*100.+x*c-y*s,CY*100.+x*s+y*c,q[2]+112.),unreal.Rotator(r.roll,r.pitch,r.yaw-10.),V(1.,1.,1.))])
    for ad,z in(('Kademe3',73.14),('Adaptor',88.12),('Gemi',94.93),('KacisKulesi',98.17)): diz('/Game/Aether9/Vehicles/Meshes/SM_AV_'+ad,None,[unreal.Transform(V(CX*100.,CY*100.,2980.+z*100.),unreal.Rotator(0.,0.,90.),V(1.,1.,1.))])      # A9ExpeditionController::PartZ
    # 2) yeni parçalar
    for ad in('Doseme','PaletYolu','AracYolu','TankLox','TankLh2'):
        o=iceri(KR+'SM_RP_%s.fbx'%ad,KRM,'SM_RP_'+ad);z_=o.get_editor_property('nanite_settings');z_.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z_);MT=[]
        for i,q in enumerate(o.get_editor_property('static_materials')):
            n=str(q.get_editor_property('imported_material_slot_name')).split('.')[0];m=RM.get(n) or (kopya(AD['M_'+n]) if 'M_'+n in AD else kopya('/Game/Aether9/EarthSide/Materials/M_'+n));MT.append(m)
            if not m: R['hata'].append('malzeme yok '+n)
            o.set_material(i,m)
        o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(o,False);diz(G+KRM+'/SM_RP_'+ad,MT,[unreal.Transform(V(CX*100.,CY*100.,0.),unreal.Rotator(0.,0.,0.),V(1.,1.,1.))])
    T=lambda x,y,z,yaw: unreal.Transform(V(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,yaw),V(1.,1.,1.));ED='/Game/Aether9/EarthSide/Meshes/'
    mt=lambda n:next(([kopya(x_.split('.')[0]) if x_ else None for x_ in g['mat']] for g in L if g['n']==n),None);yl=lambda n:next((g['m'].split('.')[0] for g in L if g['n']==n),ED+n)
    diz(yl('SM_DV_Paletli'),mt('SM_DV_Paletli'),[T(645.,-900.,zem(645,-900)+.16,0.)])
    diz(yl('SM_ED_SuKulesi'),mt('SM_ED_SuKulesi'),[T(YR['su'][0],YR['su'][1],zem(*YR['su']),0.)])
    diz(yl('SM_ED_Tanker'),mt('SM_ED_Tanker'),[T(800.,-1000.,zem(800,-1000),60.)]);diz(yl('SM_AV_Minibus'),mt('SM_AV_Minibus'),[T(962.,-868.,13.,8.)])
    ISIK=[(-84,-34),(-34,-84),(34,-84),(84,-34),(84,34),(34,84),(-34,84),(-84,42)];diz(yl('SM_US_Isik'),mt('SM_US_Isik'),[T(CX+x,CY+y,13.,math.degrees(math.atan2(-y,-x))) for x,y in ISIK])
    # kapı: yeni haritanın kendi modeli (a9_rp_kapi.py). Asıl modelin beton engelleri burada anayolu kapatıyordu (28 Aralık 15:49, tır takıldı)
    o0=eal.load_asset(kati(yl('SM_US_Kapi')));AM={str(q.get_editor_property('imported_material_slot_name')).split('.')[0]:m for q,m in zip(o0.get_editor_property('static_materials'),mt('SM_US_Kapi') or [q.get_editor_property('material_interface') for q in o0.get_editor_property('static_materials')])}
    o=iceri(KR+'SM_RP_Kapi.fbx',KRM,'SM_RP_Kapi');z_=o.get_editor_property('nanite_settings');z_.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z_);KM=[]
    for i,q in enumerate(o.get_editor_property('static_materials')):
        n=str(q.get_editor_property('imported_material_slot_name')).split('.')[0];m=AM.get(n) or kopya('/Game/Aether9/EarthSide/Materials/M_'+n);KM.append(m);o.set_material(i,m)
        if not m: R['hata'].append('malzeme yok '+n)
    R['kapi']=[sorted(AM),len(KM)];o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(o,False)
    diz(G+KRM+'/SM_RP_Kapi',KM,[T(YR['kapi'][0],YR['kapi'][1],zem(*YR['kapi']),-90.)])
    # çit: 12 m'lik parçalar; araç kapısında ve paletli yolunda açık
    C=[tuple(p) for p in YR['cit']];C.append(C[0]);F=[]
    for a,b in zip(C,C[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,round(d/12.));yaw=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n):
            x,y=a[0]+(b[0]-a[0])*(i+.5)/n,a[1]+(b[1]-a[1])*(i+.5)/n
            if math.hypot(x-YR['kapi'][0],y-YR['kapi'][1])<13. or (abs(y-CY)<30. and x<720.): continue
            F.append(T(x,y,zem(x,y),yaw))
    diz(yl('SM_US_Cit'),mt('SM_US_Cit'),F,False,45000)
    # gece: sekiz ışık kulesinin başı kuleye ve rokete bakar (A9TownLamps, Aim ile)
    a=ea.spawn_actor_from_class(unreal.A9TownLamps,V(0.,0.,0.));a.set_actor_label('RP_Isiklar');a.set_editor_property('is_spatially_loaded',False);a.set_editor_property('heads',[V((CX+x*.985)*100.,(CY+y*.985)*100.,4240.) for x,y in ISIK]);a.set_editor_property('aim',V(CX*100.,CY*100.+800.,7200.));a.set_editor_property('power',60000000.)
    R['isik']=len(ISIK)
    if hasattr(unreal,'A9Siren'): a=ea.spawn_actor_from_class(unreal.A9Siren,V(81500.,-77200.,zem(815,-772)*100.));a.set_actor_label('RP_Siren');a.set_editor_property('is_spatially_loaded',False)      # kapının yanı: kalkıştan önce herkesi uyarır
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
        if '/Florida/' not in p.get_path_name(): R.setdefault('dokunulmayan',[]).append(p.get_name())
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
