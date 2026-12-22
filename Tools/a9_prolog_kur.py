# Açılış filmi varlık hattı: malzemeler, setler, sesler ve beş Level Sequence. Rapor: Saved/A9_Prolog_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_prolog_kur.py
import unreal,math
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_Prolog_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Cinematics/';K=P+'Kaynak_Varliklar/Cinematics/'
UL=unreal.MaterialShadingModel.MSM_UNLIT;PE='*ResolvedView.OneOverPreExposure'
GUR='struct N{float h(float3 p){p=frac(p*.3183099+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1.),f.x),f.y),f.z);}float b(float3 p){return n(p)*.5+n(p*2.03)*.27+n(p*4.1)*.15+n(p*8.3)*.08;}};N q;'
def lit(ad,kod,metal,puruz,em=None,two=False):
    m=Mat(ad,'Materials',two_sided=two);uv=m.n('TextureCoordinate');wp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition')
    m.cik(m.h(GUR+kod,uv=uv,lp=wp),'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR+'return '+puruz+';',M1,lp=wp),'MP_ROUGHNESS')
    if em: m.cik(m.h(GUR+em,uv=uv,lp=wp,Saat=m.sp('Saat',0),Guc=m.sp('Guc',0),Gerilim=m.sp('Gerilim',0)),'MP_EMISSIVE_COLOR')
    m.bit()
try: M1
except NameError: M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
@adim('Prolog malzemeleri')
def _():
    lit('M_PR_Metal','return float3(.62,.61,.58)*(.80+.25*q.n(lp*.22));',1.,'.24+.16*q.n(lp*.5)')
    lit('M_PR_Koyu','return float3(.045,.046,.048)*(.7+.6*q.n(lp*.4));',.4,'.55')
    lit('M_PR_Celik','return float3(.16,.105,.075)*(.5+.9*q.n(lp*.03));',.5,'.68')
    # roket: kirik beyaz, koyu kusaklar ve yuvarlanma deseni; kirlenme asagida artar
    lit('M_PR_Govde','float v=uv.y>1.?frac(uv.y):uv.y;float k=1.-v;float a=frac(uv.x);float b=(k>.17&&k<.215)||(k>.49&&k<.515)?1.:0.;float r=(k<.17||(k>.515&&k<.60))?step(.5,frac(a*4.)):0.;float d=max(b,r);float kir=q.n(float3(a*90.,k*14.,2.))*.5+q.n(float3(a*300.,k*30.,5.))*.5;return lerp(float3(.66,.65,.61),float3(.035,.036,.038),d)*(.72+.35*kir);',0.,'.46+.2*q.n(lp*.05)')
    lit('M_PR_Kar','float n=q.b(lp*.0032);float y=smoothstep(.46,.62,q.b(lp*.0011+9.));return lerp(float3(.60,.63,.68),float3(.10,.085,.07),y*.8)*(.65+.5*n)*.17;',0.,'.62+.3*q.n(lp*.01)')
    # meme: sicaktan renklenmis, guc verilince dudaga dogru korlasir
    lit('M_PR_Nozul','float t=uv.y>1.?frac(uv.y):uv.y;t=1.-t;float cz=.82+.18*step(.5,frac(uv.x*3.));return lerp(float3(.20,.17,.15),float3(.34,.20,.12),smoothstep(.2,.9,t))*cz*(.7+.5*q.n(lp*.3));',.9,'.42',em='float t=uv.y>1.?frac(uv.y):uv.y;t=1.-t;return float3(1.,.22,.05)*Guc*(.05+.55*pow(saturate(t),3.))'+PE+';')
    lit('M_PR_Konsol','float c=smoothstep(.72,.80,q.n(lp*.12)*.5+q.n(lp*.6)*.5);return lerp(float3(.13,.165,.145)*(.75+.4*q.n(lp*.05)),float3(.26,.25,.22),c*.6);',.1,'.52')
    lit('M_PR_Zemin','float2 g=abs(frac(lp.xy/60.)-.5);float d=smoothstep(.485,.497,max(g.x,g.y));return float3(.070,.068,.060)*(1.-.6*d)*(.7+.5*q.n(lp*.02));',0.,'.36+.2*q.n(lp*.03)')
    lit('M_PR_Siluet','return lerp(float3(.055,.056,.060),float3(.09,.075,.06),q.n(lp*.03))*(.7+.5*q.n(lp*1.2));',0.,'.85')
    lit('M_PR_Lamba','return float3(.03,.03,.03);',0.,'.4',em='float2 c=floor(float2(uv.x>1.?frac(uv.x):uv.x,uv.y)*float2(26.,2.));float2 f=frac(uv*float2(26.,2.))-.5;float r=q.h(float3(c,floor(lp.y*.004)+3.));float bl=step(.35,frac(Saat*(.25+r*.9)+r*7.));float on=step(.42,r);float d=smoothstep(.34,.22,length(f*float2(1.,1.1)));float3 k=r>.93?float3(1.,.12,.05):r>.72?float3(1.,.55,.12):float3(.95,.85,.60);k=lerp(k,float3(1.,.12,.05),Gerilim*step(.62,r));return k*d*on*(.25+.9*lerp(1.,bl,step(.6,r)))'+PE+';')
    # tup ekran: tarama cizgileri; dalga izi, sayi sutunu ya da yorunge egrisi (ekrana gore)
    lit('M_PR_Ekran','return float3(.010,.013,.011);',0.,'.22',em='float2 p=float2(uv.x,uv.y);float s=floor(lp.y*.019)*3.1+floor(lp.x*.006)*7.7;float t=frac(sin(s)*43.7);float2 c=(p-.5)*2.;float ed=1.-smoothstep(.82,1.,max(abs(c.x),abs(c.y)));float g=0.;'
      'if(t<.36){float w=.5+.22*sin(p.x*18.+Saat*(2.+t*5.))*exp(-pow(p.x-.5,2.)*6.)+.05*sin(p.x*61.-Saat*7.)*(1.+2.*Gerilim);g=exp(-abs(p.y-w)*70.);g+=.18*step(.96,frac(p.x*8.))+.12*step(.95,frac(p.y*6.));}'
      'else if(t<.72){float2 h=floor(p*float2(22.,13.));float2 f=frac(p*float2(22.,13.));float o=q.h(float3(h,s+floor(Saat*.7+h.y*.13)));g=step(.45,o)*step(.18,f.x)*step(f.x,.80)*step(.25,f.y)*step(f.y,.78)*step(.22,q.h(float3(floor(p*float2(110.,65.)),s+floor(Saat*.7))))*step(2.,h.x)*step(h.x,19.);}'
      'else{float r=length(c*float2(1.,.8));g=exp(-abs(r-.62)*46.)+exp(-abs(r-.30)*60.)*.5;float an=atan2(c.y,c.x);float sw=frac((an/6.28318)-Saat*.12);g+=exp(-(1.-sw)*9.)*.35*step(r,.62);float2 k=.62*float2(cos(Saat*.5+t*9.),sin(Saat*.5+t*9.)/.8);g+=exp(-dot(c-k,c-k)*500.)*2.;}'
      'float ln=.72+.28*sin(p.y*260.);float3 rk=t>.55&&t<.72?float3(1.,.62,.22):float3(.32,1.,.52);return rk*(g*1.05+.030)*ln*ed'+PE+';')
    # duvar: enlem-boylam izgarasi, kurgusal kiyi cizgileri, kayan yorunge izi
    lit('M_PR_Harita','return float3(.012,.018,.016);',0.,'.5',em='float2 p=uv;float2 g=frac(p*float2(12.,6.))-.5;float iz=(1.-smoothstep(.0,.03,.5-abs(g.x)))*.16+(1.-smoothstep(.0,.03,.5-abs(g.y)))*.16;float n=q.b(float3(p*float2(6.,3.4),4.));float ky=1.-smoothstep(.0,.010,abs(n-.50));float ic=smoothstep(.50,.52,n)*.07;'
      'float3 c=float3(.22,.62,.46)*(iz+ky*.55+ic);for(int i=0;i<3;i++){float f=i*.21+Saat*.006;float w=.5+.33*sin((p.x+f)*6.28318);float d=abs(p.y-w)/sqrt(1.+pow(2.07*cos((p.x+f)*6.28318),2.));c+=float3(1.,.60,.20)*exp(-d*260.)*(i==0?1.:.35);}'
      'float x=frac(Saat*.035+.1);float w0=.5+.33*sin((x+Saat*.006)*6.28318);float2 dd=(p-float2(x,w0))*float2(2.74,1.);c+=float3(1.,.85,.6)*(exp(-dot(dd,dd)*4200.)*3.+.35*exp(-pow(length(dd)-.03-.02*frac(Saat),2.)*90000.));return c*.85'+PE+';')
    # alev: eksen boyunca sok elmaslari, kenarda titreme (eklemeli)
    m=Mat('M_PR_Alev','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.cik(m.h(GUR+'float t=uv.y>1.?frac(uv.y):uv.y;t=1.-t;float f=saturate(abs(dot(normalize(n),normalize(v))));float tr=q.b(float3(uv.x*9.,t*5.-Saat*5.5,Saat*.8));float s=pow(saturate(1.-t),1.35)*(.55+.9*tr);float el=.75+.55*pow(.5+.5*cos(t*46.),5.)*exp(-t*4.);float3 c=lerp(float3(1.,.33,.08),float3(1.,.80,.52),pow(f,1.6)*exp(-t*1.9));return c*s*el*pow(f,1.15)*Guc*3.2'+PE+';',uv=m.n('TextureCoordinate'),n=m.n('VertexNormalWS'),v=m.n('CameraVectorWS'),Saat=m.sp('Saat',0),Guc=m.sp('Guc',0)),'MP_EMISSIVE_COLOR');m.bit()
    # buhar ve duman: kart basina tohum (UV1.x), yayilma gucle
    m=Mat('M_PR_Duman','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
    uv1=m.n('TextureCoordinate',coordinate_index=1)
    KD=GUR+'float sd=ek.x*37.;float y=ek.y;float2 p=float2(uv.x,1.-uv.y);p.y=1.-p.y;float2 c=(float2(uv.x,uv.y)-.5)*2.;float bs=.14+Guc*1.25;float ac=saturate((bs-y)*3.);float nz=q.b(float3(uv*2.6+float2(-Saat*.10,Saat*.16),sd+Saat*.12));float nz2=q.b(float3(uv*6.5+float2(Saat*.12,Saat*.30),sd*1.7));float a=saturate((1.-length(c))*1.7)*smoothstep(.30,.66,nz*.72+nz2*.34)*ac;'
    m.cik(m.h(KD+'float al=exp(-y*3.2);float3 r=float3(.10,.115,.135)*(.45+nz2)+Guc*float3(1.,.50,.20)*al*(.35+1.5*pow(nz,2.))*1.5;return r'+PE+';',uv=m.n('TextureCoordinate'),ek=uv1,Saat=m.sp('Saat',0),Guc=m.sp('Guc',0)),'MP_EMISSIVE_COLOR')
    m.cik(m.h(KD+'return a*.62;',M1,uv=m.n('TextureCoordinate'),ek=uv1,Saat=m.sp('Saat',0),Guc=m.sp('Guc',0)),'MP_OPACITY');m.bit()
@adim('Prolog setleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for ad in('Uydu','Roket','Rampa','Motor','Alev','AlevTek','Duman','Kontrol'):
        n='SM_PR_'+ad;x=iceri(K+'Modeller/'+n+'.fbx','Meshes',n);ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);yu=[]
        for i,s in enumerate(x.get_editor_property('static_materials')):
            k=str(s.get_editor_property('imported_material_slot_name')).split('.')[0];mm=eal.load_asset(G+'Materials/M_'+k);yu.append(k)
            if mm: x.set_material(i,mm)
            else: R['hata'].append('yuva '+k)
        b=sms.get_lod_build_settings(x,0);b.set_editor_property('generate_lightmap_u_vs',False);b.set_editor_property('recompute_normals',False);sms.set_lod_build_settings(x,0,b)
        eal.save_loaded_asset(x);bb=x.get_bounding_box();R['mesh'].append({'ad':n,'ucgen':x.get_num_triangles(0),'yuva':yu,'kutu':[round(v) for v in(bb.min.x,bb.min.y,bb.min.z,bb.max.x,bb.max.y,bb.max.z)]})
@adim('Amblem')
def _():
    x=iceri(K+'Dokular/T_A9_Amblem.png','Textures','T_A9_Amblem')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,never_stream=True).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x)
@adim('Prolog sesleri')
def _():
    D='/Game/_Project/Audio/A9/Prolog';S=P+'Kaynak_Varliklar/08_Ses/Prolog/';R['ses']=[]
    for f in sorted(os.listdir(S)):
        if not f.endswith('.wav'): continue
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(D+'/'+f[:-4]);R['ses'].append([f,round(x.get_editor_property('duration'),2) if x else None])
        if x is None: R['hata'].append('ses '+f)
# ------------------------------------------------ sekanslar (perde başına bir tane). Kamera adı: <çerçeve>_<EV*10>_<ad>
PA,EN,KB,UY=(0,0,300000),(0,0,600000),(0,0,-300000),(0,0,-600000)
def o(b,p): return tuple(b[i]+p[i] for i in range(3))
def k(ad,sure,fov,b,*ks): return (ad,sure,fov,[(t,o(b,p),o(b,h),r) for t,p,h,r in ks])
Z0=(0,0,0)
# Video gösterilen aralıklarda sekans yine doludur: klip açılamazsa bu oyun içi planlar görünür (Safak, Salon, Sira, Bekle, Omuz, Ufuk).
SEK={
 1:[k('S_100_Safak',14.4,40,UY,(0,(0,0,0),(1000,0,-150),0),(14.4,(0,-30,10),(1000,-60,-125),0)),k('S_100_Uydu',5.2,33,UY,(0,(250,-150,42),(560,-62,2),2),(5.2,(262,-186,38),(560,-190,-8),0))],
 2:[k('S_45_Salon',5.6,52,Z0,(0,(-1120,190,300),(900,0,205),0),(5.6,(-860,110,262),(900,0,225),0)),k('S_45_Sira',3.2,34,Z0,(0,(-70,-820,172),(110,200,122),0),(3.2,(-62,-770,170),(112,200,122),0)),
    k('S_70_Bekle',6.2,50,PA,(0,(-10400,900,230),(0,250,1820),0),(6.2,(-9700,850,230),(0,250,1820),0))],
 3:[k('S_59_Kadran',1.6,46,KB,(0,(-16,0,-20),(74,-1,-30),0),(1.6,(-18,3,-4),(72,6,-8),0)),k('S_59_Ibre',1.4,40,KB,(0,(2,-30,0),(73,-34,-8),0),(1.4,(7,-28,-2),(73,-35,-9),0)),
    k('S_80_Motor',3.8,40,EN,(0,(-640,-450,-330),(0,0,-150),-3),(3.8,(-560,-400,-305),(0,0,-165),0)),
    k('S_70_Kalkis',3.6,50,PA,(0,(-10400,900,230),(0,250,1840),0),(1.3,(-10350,890,230),(0,250,1860),0),(3.6,(-10250,870,230),(0,220,3000),0)),
    k('S_45_Omuz',6.6,40,Z0,(0,(-478,-108,184),(500,30,152),0),(6.6,(-430,-96,178),(500,30,158),0))],
 4:[k('C_00_Yalniz',6.0,40,Z0,(0,(2500,-900,-120),(0,0,20),-3),(6,(2350,-420,-40),(0,0,20),0)),k('K_00_Panel',4.8,50,Z0,(0,(18,30,72),(62,41,33),0),(4.8,(26,33,66),(62,41,31),0)),k('K_00_Pencere',4.2,62,Z0,(0,(46,-6,80),(300,8,86),0),(4.2,(56,-2,79),(300,10,84),0))],
 5:[k('C_00_Ay',7.8,42,Z0,(0,(1100,-3500,560),(-520,0,-60),0),(7.8,(820,-3250,430),(-430,0,-40),0)),k('W_00_Yuzey',7.6,50,Z0,(0,(-90000,125000,26000),(200000,-20000,3000),0),(7.6,(-38000,99000,20500),(252000,-46000,5500),0)),
    k('C_00_Ufuk',8.4,30,Z0,(0,(-300,900,300),(-300-3746,900+9272,300+80),0),(8.4,(-300,900,330),(-300-3746,900+9272,330+330),0))]}
def bak(p,h,r):
    d=[h[i]-p[i] for i in range(3)];return math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),r
FPS=30
@adim('Prolog Level Sequence')
def _():
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);R['sekans']=[]
    for no,kes in SEK.items():
        ad='LS_A9_PR_%d'%no;y=G+'Sequences/'+ad
        if eal.does_asset_exist(y): eal.delete_asset(y)
        s=at.create_asset(ad,G+'Sequences',unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
        s.set_display_rate(unreal.FrameRate(FPS,1));top=sum(q[1] for q in kes);s.set_playback_start(0);s.set_playback_end(int(round(top*FPS)))
        cut=s.add_track(unreal.MovieSceneCameraCutTrack);t0=0.
        for i,(isim,sure,fov,ks) in enumerate(kes):
            a=eas.spawn_actor_from_class(unreal.CineCameraActor,unreal.Vector(0,0,0));a.set_actor_label(isim)
            b=s.add_possessable(a);b.set_display_name(isim);b.set_name(isim) if hasattr(b,'set_name') else None
            f0,f1=int(round(t0*FPS)),int(round((t0+sure)*FPS))
            tr=b.add_track(unreal.MovieScene3DTransformTrack);se=tr.add_section();se.set_start_frame_bounded(False);se.set_end_frame_bounded(False);ch=se.get_all_channels();onc=None
            for t,p,h,r in ks:
                pi,ya,ro=bak(p,h,r)
                if onc is not None:
                    while ya-onc>180: ya-=360
                    while ya-onc<-180: ya+=360
                onc=ya
                for c,v in zip(ch[:6],(*p,ro,pi,ya)): c.add_key(unreal.FrameNumber(int(round((t0+t)*FPS))),float(v),interpolation=unreal.MovieSceneKeyInterpolation.AUTO)
            cc=b.add_possessable(a.get_cine_camera_component()) if hasattr(b,'add_possessable') else s.add_possessable(a.get_cine_camera_component())
            ft=cc.add_track(unreal.MovieSceneFloatTrack);ft.set_property_name_and_path('CurrentFocalLength','CurrentFocalLength');fs=ft.add_section();fs.set_start_frame_bounded(False);fs.set_end_frame_bounded(False);fs.get_all_channels()[0].set_default(18./math.tan(math.radians(fov/2)))
            se2=cut.add_section();se2.set_range(f0,f1);se2.set_camera_binding_id(s.get_binding_id(b));t0+=sure;eas.destroy_actor(a)
        eal.save_loaded_asset(s);R['sekans'].append({'ad':ad,'sure':round(top,2),'kesme':len(kes),'ad_listesi':[str(b.get_name()) for b in s.get_bindings()]})
R['bitti']=True;kaydet()
