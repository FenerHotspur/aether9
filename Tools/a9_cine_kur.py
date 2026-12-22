# Sinematik varlik hatti: Zarya-1 seti (malzeme + model) ve Level Sequence'ler. Rapor: Saved/A9_Cine_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_cine_kur.py
import unreal,math
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_Cine_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Cinematics/';K=P+'Kaynak_Varliklar/Cinematics/'
UL=unreal.MaterialShadingModel.MSM_UNLIT;PE='*ResolvedView.OneOverPreExposure'
def lit(ad,kod,metal,puruz,em=None,sc=(),two=False):
    m=Mat(ad,'Materials',two_sided=two);uv=m.n('TextureCoordinate');wp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition')
    S={k:m.sp(k,v) for k,v in sc}
    m.cik(m.h(kod,uv=uv,lp=wp),'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.n('Constant',r=puruz),'MP_ROUGHNESS')
    if em: m.cik(m.h('return ('+em+')'+PE+';',uv=uv,lp=wp,**S),'MP_EMISSIVE_COLOR')
    m.bit()
GUR='struct N{float h(float3 p){p=frac(p*.3183099+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1.),f.x),f.y),f.z);}};N q;'
@adim('1957 malzemeleri')
def _():
    lit('M_ZR_Boya',GUR+'float a=q.n(lp*.35)*.6+q.n(lp*1.9)*.4;float c=smoothstep(.70,.78,q.n(lp*.9)*.5+q.n(lp*4.)*.5);return lerp(float3(.105,.150,.120)*(.75+.5*a),float3(.33,.31,.27),c*.8);',.15,.55)
    lit('M_ZR_Metal',GUR+'return float3(.42,.41,.38)*(.55+.6*q.n(lp*1.3));',.85,.42)
    lit('M_ZR_Kabuk',GUR+'float2 k=abs(frac(uv)-.5)*2.;float d=smoothstep(.80,1.,max(k.x,k.y));return float3(.36,.34,.27)*(1.-.75*d)*(.7+.45*q.n(lp*.6));',0.,.9,two=True)
    lit('M_ZR_Pirinc',GUR+'return float3(.52,.36,.13)*(.45+.7*q.n(lp*1.1));',.9,.45)
    lit('M_ZR_Kabartma','return float3(.86,.68,.36);',.9,.30)
    lit('M_ZR_Conta','return float3(.022,.022,.022);',0.,.7)
    # kadran: isaretler + ibre (shader), zayif arka aydinlatma tuplerle gelir
    DK='float2 p=uv*2.-1.;float r=length(p);float a=atan2(p.x,p.y);float t=a/(2.*3.14159265);float bg=1.-smoothstep(.96,1.,r);float al=step(abs(a),2.36);float i1=smoothstep(.35,.42,abs(frac(t*40.)-.5))*step(.80,r)*step(r,.90)*al;float i2=smoothstep(.42,.46,abs(frac(t*8.)-.5))*step(.68,r)*step(r,.90)*al;float w=%s;float2 d=float2(sin(w),cos(w));float bo=dot(p,d);float en=abs(dot(p,float2(d.y,-d.x)));float ib=step(-.14,bo)*step(bo,.78)*(1.-smoothstep(.018,.034,en));float go=1.-smoothstep(.085,.10,r);'
    for n,w in(('1','-2.1+1.5*Isinma+.05*sin(Saat*9.)'),('2','-1.7+2.4*smoothstep(0.,9.,Saat)+.03*sin(Saat*13.)'),('3','-2.0+3.1*Sinyal*Isinma')):
        q=DK%w
        m=Mat('M_ZR_Kadran'+n,'Materials',two_sided=True);uv=m.n('TextureCoordinate');I=m.sp('Isinma',0);S=m.sp('Saat',0);B=m.sp('Sinyal',0)
        m.cik(m.h(q+'return lerp(float3(.016,.017,.018),float3(.72,.68,.55),saturate(max(i1,i2)))*(1.-go)+go*.09+ib*float3(.8,.32,.08);',uv=uv,Isinma=I,Saat=S,Sinyal=B),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.5),'MP_ROUGHNESS')
        m.cik(m.h(q+'return (saturate(max(i1,i2))*float3(.30,.26,.15)+ib*(1.-go)*float3(.75,.28,.07))*(.05+.55*Isinma)*bg'+PE+';',uv=uv,Isinma=I,Saat=S,Sinyal=B),'MP_EMISSIVE_COLOR');m.bit()
    lit('M_ZR_Kure',GUR+'float n=q.n(lp*.55)*.6+q.n(lp*1.6)*.3+q.n(lp*4.)*.1;return lerp(float3(.03,.09,.14),float3(.28,.24,.13),smoothstep(.50,.54,n));',0.,.35,em='float3(.01,.012,.012)*Isinma',sc=(('Isinma',0),))
    m=Mat('M_ZR_Tup','Materials',shading_model=UL);uv=m.n('TextureCoordinate');I=m.sp('Isinma',0);m.cik(m.h('float fr=saturate(dot(n,v));float k=Isinma*Isinma;return (float3(.020,.018,.015)+float3(1.,.34,.07)*k*(.30+2.6*pow(fr,5.))+float3(.55,.60,.65)*.05*pow(1.-fr,3.))'+PE+';',n=m.n('VertexNormalWS'),v=m.n('CameraVectorWS'),Isinma=I),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_ZR_Lamba','Materials',shading_model=UL);B=m.sp('Sinyal',0);I=m.sp('Isinma',0);m.cik(m.h('return float3(1.,.10,.04)*(.05+3.2*Sinyal*Isinma)*(.4+.6*saturate(dot(n,v)))'+PE+';',n=m.n('VertexNormalWS'),v=m.n('CameraVectorWS'),Sinyal=B,Isinma=I),'MP_EMISSIVE_COLOR');m.bit()
    # lombar: gece Dunyasi, hava kusagi, gun dogumu (0..1)
    m=Mat('M_ZR_Pencere','Materials',shading_model=UL);uv=m.n('TextureCoordinate');g=m.sp('Gun',0)
    m.cik(m.h(GUR+r'''float2 p=uv*2.-1.;float R=2.9;float2 c=float2(.35,-3.05);float d=length(p-c)-R;float2 sd=normalize(float2(-.30,1.));float2 sp=c+sd*(R-.16+.30*Gun);
float s=length(p-sp);float al=saturate(dot(normalize(p-c),sd));float pk=pow(al,18.);
float3 col=0.;if(d<0.){float n=q.n(float3(p*5.,1.))*.5+q.n(float3(p*13.,4.))*.35+q.n(float3(p*31.,9.))*.15;float ct=step(.965,q.h(floor(float3(p*46.,2.))))*smoothstep(.45,.62,n);col=float3(.006,.010,.018)*(.4+n)+float3(1.,.55,.2)*ct*.10*(1.-Gun)+float3(.10,.16,.25)*exp(d*9.)*(.15+Gun*al*2.2)+smoothstep(.5,.75,n)*float3(.20,.13,.09)*Gun*pk*exp(d*4.)*2.5;}
else{float a1=exp(-d*26.),a2=exp(-d*9.);col=a1*(float3(.10,.24,.55)*(.12+Gun*(.35+al*al*1.6))+float3(1.4,.55,.16)*pk*Gun)+a2*float3(.05,.12,.32)*Gun*(.2+al);col+=step(.992,q.h(floor(float3(p*70.,7.))))*.35*(1.-.8*Gun)*(1.-a2);
 float vis=smoothstep(.0,.05,d);col+=(1.-smoothstep(.055,.075,s))*float3(14.,12.,9.5)*vis*step(.35,Gun);}
col+=float3(1.,.62,.30)*(.030/(s*s+.022))*smoothstep(.30,.75,Gun)*.75;
return col*(1.-smoothstep(.97,1.,length(p)))'''+PE+';',uv=uv,Gun=g),'MP_EMISSIVE_COLOR');m.bit()
@adim('Zarya-1 modeli')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);x=iceri(K+'Modeller/SM_ZR_Kabin.fbx','Meshes','SM_ZR_Kabin')
    ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);adl=[]
    for i,s in enumerate(x.get_editor_property('static_materials')):
        n=str(s.get_editor_property('imported_material_slot_name')).split('.')[0];mm=eal.load_asset(G+'Materials/M_'+n);adl.append(n)
        if mm: x.set_material(i,mm)
        else: R['hata'].append('yuva '+n)
    b=sms.get_lod_build_settings(x,0);b.set_editor_property('generate_lightmap_u_vs',False);b.set_editor_property('recompute_normals',False);sms.set_lod_build_settings(x,0,b)
    eal.save_loaded_asset(x);R['mesh'].append({'ad':'SM_ZR_Kabin','ucgen':x.get_num_triangles(0),'yuva':adl})
# ------------------------------------------------ sekanslar. Birim cm; +X burun / panel, +Y sag, +Z yukari. Cerceve: aracin dis govde merkezi ya da Zarya gozu
# kesme: (sure, yatay fov, [(t, konum, bakilan nokta, yatis)...])
SEK={
 'Orbit':[(7.5,38,[(0,(-3600,-1250,520),(350,0,40),-3),(7.5,(-2950,-760,330),(350,0,40),-1)])],
 'Ignition':[(2.4,46,[(0,(-560,-760,-560),(0,0,-240),4),(2.4,(-600,-700,-590),(0,0,-240),2)]),(3.0,42,[(0,(-2300,-820,-420),(500,60,-40),0),(3.0,(-2450,-700,-330),(500,60,-40),0)])],
 'Surface':[(5.0,50,[(0,(-1350,820,900),(500,-60,-420),-4),(5.0,(-1650,620,640),(500,-60,-300),-1)])],
 'SoftLanding':[(3.2,44,[(0,(620,760,-170),(300,300,-300),0),(3.2,(650,725,-178),(300,300,-300),0)]),(5.6,40,[(0,(2300,-1750,-120),(0,0,-20),0),(5.6,(2480,-1580,-60),(0,0,10),0)])],
 'HardLanding':[(4.0,46,[(0,(1500,1250,-130),(0,0,-80),7),(4.0,(1540,1200,-120),(0,0,-80),6)])],
 'Zarya':[(2.9,46,[(0,(-16,0,-20),(74,-1,-30),0),(2.9,(-20,6,8),(72,12,12),0)]),(3.1,56,[(0,(-14,20,2),(62,-47,38),-3),(3.1,(-2,10,8),(62,-50,41),-1)]),(2.55,42,[(0,(2,-30,0),(73,-34,-8),0),(2.55,(8,-28,-2),(73,-35,-9),0)])]}
def bak(p,h,r):
    d=[h[i]-p[i] for i in range(3)];return math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),r
FPS=30
@adim('Level Sequence')
def _():
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);R['sekans']=[]
    X=unreal.MovieSceneSequenceExtensions
    for ad,kes in SEK.items():
        y=G+'Sequences/LS_A9_'+ad
        if eal.does_asset_exist(y): eal.delete_asset(y)
        s=at.create_asset('LS_A9_'+ad,G+'Sequences',unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
        s.set_display_rate(unreal.FrameRate(FPS,1));top=sum(k[0] for k in kes);s.set_playback_start(0);s.set_playback_end(int(round(top*FPS)))
        cut=s.add_track(unreal.MovieSceneCameraCutTrack);t0=0.
        for i,(sure,fov,ks) in enumerate(kes):
            a=eas.spawn_actor_from_class(unreal.CineCameraActor,unreal.Vector(0,0,0));a.set_actor_label('Cam%d'%i)
            b=s.add_possessable(a);f0,f1=int(round(t0*FPS)),int(round((t0+sure)*FPS))
            tr=b.add_track(unreal.MovieScene3DTransformTrack);se=tr.add_section();se.set_start_frame_bounded(False);se.set_end_frame_bounded(False)
            ch=se.get_all_channels();onc=None
            for t,p,h,r in ks:
                pi,ya,ro=bak(p,h,r)
                if onc is not None:
                    while ya-onc>180: ya-=360
                    while ya-onc<-180: ya+=360
                onc=ya
                for c,v in zip(ch[:6],(*p,ro,pi,ya)): c.add_key(unreal.FrameNumber(int(round((t0+t)*FPS))),float(v),interpolation=unreal.MovieSceneKeyInterpolation.AUTO)
            cc=b.add_possessable(a.get_cine_camera_component()) if hasattr(b,'add_possessable') else s.add_possessable(a.get_cine_camera_component())
            # 36 mm film arkaligi: odak = 18 / tan(fov/2)
            ft=cc.add_track(unreal.MovieSceneFloatTrack);ft.set_property_name_and_path('CurrentFocalLength','CurrentFocalLength');fs=ft.add_section();fs.set_start_frame_bounded(False);fs.set_end_frame_bounded(False);fs.get_all_channels()[0].set_default(18./math.tan(math.radians(fov/2)))
            se2=cut.add_section();se2.set_range(f0,f1);se2.set_camera_binding_id(s.get_binding_id(b))
            t0+=sure;eas.destroy_actor(a)
        eal.save_loaded_asset(s);R['sekans'].append({'ad':ad,'sure':top,'kesme':len(kes),'baglanti':len(s.get_bindings())})
R['bitti']=True;kaydet()
