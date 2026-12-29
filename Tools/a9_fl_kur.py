# YENİ EARTH BASE haritasını kurar: /Game/Florida/Maps/L_A9_Florida (World Partition). Eski haritalara dokunmaz.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_fl_kur.py"      (-ExecutePythonScript KULLANMA: betik bitince düzenleyiciyi kapatır, adımlar yarıda kalır)      Rapor: Saved/A9_FL_Kur.json
import unreal,traceback
# KORUMA (sahibin kuralı, 27 Aralık 2026 14:25): Ay ve Mars salt okunur. Bu betik yalnız /Game/Florida altına yazar; eski kurucuları çalıştırmaz, eski haritayı açmaz.
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read()
exec(_e[:_e.index('# ------------------------------------------------ dokular')].replace('A9_Kur_Izler','A9_FL_Izler').replace('A9_ER_Kur','A9_FL_Kur').replace("G='/Game/Aether9/EarthReturn/'","G='/Game/Florida/'"))
exec(_e[_e.index("E=unreal;M3="):_e.index("def mi(ad,kl,ebeveyn")]);TOHUM=False;ZORLA=set()
_m=open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read();exec([l for l in _m.split('\n') if l.startswith('GUR=')][0])      # gürültü işlevi: yalnız metin
_x=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read();exec([l for l in _x.split('\n') if l.startswith('HAVA=')][0])
MPC=unreal.load_asset('/Game/Aether9/EarthReturn/Data/MPC_EarthReturn')                                                   # yalnız okunur
DENEME='-A9FLDeneme' in unreal.SystemLibrary.get_command_line();HAR='/Game/Florida/Deneme/Harita/L_A9_FL_Pcg' if DENEME else '/Game/Florida/Maps/L_A9_Florida';KF=P+'Kaynak_Varliklar/Florida/';ESK='/Game/Aether9/EarthSide/';ea=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);le=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);ue=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
cmd=lambda c: unreal.SystemLibrary.execute_console_command(ue.get_editor_world(),c)
GUNES=75000.                                                                       # eski dünyanın güneşi (A9_Demo_Kokpit.umap dosyasından okundu)
ASAMA=int(open(KF+'asama.txt').read()) if os.path.exists(KF+'asama.txt') else 2      # hangi üretim aşamasına kadar kurulacak (Documentation/ASAMALAR.md)
YOLLU=ASAMA>=3;EVLI=ASAMA>=4;KASABALI=ASAMA>=5;AH='arazi_kasaba.r16' if KASABALI else 'arazi_ev.r16' if EVLI else 'arazi_yollu.r16' if YOLLU else 'arazi.r16'
DEPO=dict(Kum=('Downtown_West/Textures/Ground_Landscape/T_sand_albedo','Downtown_West/Textures/Ground_Landscape/T_sand_normal'),Yaprak=('RuralAustralia/Landscape/Textures/T_Ground_Leaves_01_CA','RuralAustralia/Landscape/Textures/T_Ground_Leaves_01_NA'),KuruOt=('RuralAustralia/Landscape/Textures/T_Ground_Grass_01_CA','RuralAustralia/Landscape/Textures/T_Ground_Grass_01_NA'),Cim=('Downtown_West/Textures/Ground_Landscape/T_ground_tile_grass_alive_a_albedo','Downtown_West/Textures/Ground_Landscape/T_ground_tile_grass_alive_a_normal'))
ZEMIN=tuple(DEPO)
if YOLLU: DEPO.update({k:tuple('Downtown_West/Textures/Asphalt/T_asphalt_%s_%s'%(v,e) for e in('albedo','normal')) for k,v in(('Asfalt','base'),('Catlak','damaged'))})
def zemin_dokusu(ad,i):      # deponun dokusu değişmez: 2048'lik kopyası /Game/Florida/Zemin içinde durur (GitHub'a gitmez)
    y='/Game/Florida/Zemin/T_FL_%s_%s'%(ad,'CN'[i])
    if not eal.does_asset_exist(y):
        if not eal.duplicate_asset('/Game/'+DEPO[ad][i],y): raise RuntimeError('depo dokusu yok '+DEPO[ad][i])
        o=eal.load_asset(y);o.set_editor_property('max_texture_size',2048);o.set_editor_property('virtual_texture_streaming',False);eal.save_loaded_asset(o,False)
    o=eal.load_asset(y);R.setdefault('zemin_doku',{})[ad+'CN'[i]]='%s srgb %s'%(o.get_editor_property('compression_settings'),o.get_editor_property('srgb'));return o
@adim('Gök ve hava')
def _():
    exec(compile(open(P+'Tools/a9_fl_gok.py',encoding='utf-8').read(),'a9_fl_gok','exec'),globals())
@adim('Zemin malzemesi')
def _():
    global MZ,MS
    t=iceri(KF+('T_FL_Zemin_Yollu.png' if YOLLU else 'T_FL_Zemin.png'),'Textures','T_FL_Zemin')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t)
    m=MatF('M_FL_Zemin','Materials');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');W=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS
    def orn(tex,bol,don,nor):
        ty=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if tex.get_editor_property('srgb') else (unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if tex.get_editor_property('compression_settings')==unreal.TextureCompressionSettings.TC_NORMALMAP else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        s=m.n('TextureSample',texture=tex,sampler_source=W,sampler_type=ty);c_,s_=__import__('math').cos(don),__import__('math').sin(don)
        u=m.h('return float2(wp.x*%.4f-wp.y*%.4f,wp.x*%.4f+wp.y*%.4f)/%.1f;'%(c_,s_,s_,c_,bol),unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',s,'UVs');return (s,'RGBA')
    mk=m.n('TextureSample',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);u=m.h('return (wp.xy*.01-float2(-700.,-1500.))/2017.;',unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',mk,'UVs')
    # w: yaprak, kuru ot, çim, kum ağırlığı (maske 1976 ortofotosundan; karenin dışında yükseklikten)
    w=m.h(GUR+"""float2 p=wp.xy*.01;float z=wp.z*.01;float g1=q.b(float3(p*.021,1.)),g2=q.b(float3(p*.13,4.)),g3=q.b(float3(p*1.1,9.));float2 d=max(float2(-700.,-1500.)-p,p-float2(1316.,516.));float dis=smoothstep(-6.,30.,max(d.x,d.y));
float4 m=lerp(k.bgra,float4(0.,smoothstep(.40,.60,g1),0.,smoothstep(.60,.40,g1)),dis);float n=(g2*.6+g3*.4-.5);float kum=max(smoothstep(.25,.75,m.b+n*.9),smoothstep(-.15,-.55,z+n*.7));
float of=smoothstep(.30,.70,m.g+n*.8);float isl=smoothstep(.2,.8,m.r+n*.5);float ac=smoothstep(.62,.80,g2*.55+g3*.45+g1*.12)*(1.-isl);kum=max(kum,ac*lerp(.75,.45,of));
float cim=saturate(smoothstep(.42,.66,g1+n*.4)*.85+isl);float4 w=float4(of,(1.-of)*(1.-cim),(1.-of)*cim,0.)*(1.-kum);w.w=kum;return w/max(dot(w,1.),.001);""",unreal.CustomMaterialOutputType.CMOT_FLOAT4,wp=wp,k=(mk,'RGBA'))
    if globals().get('ot_ek'): ot_ek(m,wp,w,(mk,'RGBA'))      # arazinin kendi otu: Tools/a9_fl_cim.py
    T_={k:(zemin_dokusu(k,0),zemin_dokusu(k,1)) for k in ZEMIN};OL=dict(Yaprak=(300.,.3),KuruOt=(340.,1.1),Cim=(230.,.7),Kum=(260.,.2));SR=('Yaprak','KuruOt','Cim','Kum');A={k:orn(T_[k][0],OL[k][0],OL[k][1],0) for k in SR};B={k:orn(T_[k][0],OL[k][0]*5.3,OL[k][1]+1.9,0) for k in SR};NO={k:orn(T_[k][1],OL[k][0],0.,1) for k in SR}
    c=m.h(GUR+"""float2 p=wp.xy*.01;float z=wp.z*.01;float uz=smoothstep(6.,60.,length(wp-cam)*.01);float g1=q.b(float3(p*.012,21.)),g2=q.b(float3(p*.09,24.));float3 a=lerp(a1.rgb,a2.rgb,.2+.6*uz),b=lerp(b1.rgb,b2.rgb,.2+.6*uz),c=lerp(c1.rgb,c2.rgb,.2+.6*uz),d=lerp(d1.rgb,d2.rgb,.15+.5*uz);
#define L(x) dot(x,float3(.3,.59,.11))
a=lerp(L(a).xxx,a,.28)*float3(.80,.76,.66);b=lerp(L(b).xxx,b,.55)*float3(1.02,1.02,.80);c=lerp(L(c).xxx,c,.55)*float3(.98,1.0,.72);d=lerp(L(d).xxx*1.06,d,.45)*float3(1.05,1.,.90);d*=lerp(1.,.60,smoothstep(-.55,-1.05,z));
float3 r=a*w.x+b*w.y+c*w.z+d*w.w;return max(r*(.80+.28*g1+.16*g2),0.);""",wp=wp,cam=cam,w=w,a1=A['Yaprak'],a2=B['Yaprak'],b1=A['KuruOt'],b2=B['KuruOt'],c1=A['Cim'],c2=B['Cim'],d1=A['Kum'],d2=B['Kum'])
    no=m.h("""float uz=saturate(1.-length(wp-cam)/6000.);float2 n=a.xy*w.x+b.xy*w.y+c.xy*w.z+d.xy*w.w*.8;return normalize(float3(n*uz*.9,1.));""",wp=wp,cam=cam,w=w,**{h_:(m.h('return %s;'%('k.xyz*2.-1.' if T_[k][1].get_editor_property('compression_settings')!=unreal.TextureCompressionSettings.TC_NORMALMAP else 'k.xyz'),k=NO[k])) for h_,k in zip('abcd',SR)})
    if eal.does_asset_exist(G+'Izler/RT_FL_Iz'):      # ayak ve lastik izi (A9Tracks.cpp): kum çok, ot az tutar; 29 m'de söner. r: yükseklik, ga'ya dokunmaz
        izt=m.n('TextureObject',texture=eal.load_asset(G+'Izler/RT_FL_Iz'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        izv=m.h("""float uz=length(wp-cam);if(uz>2900.)return float3(0.,0.,0.);float2 u=wp.xy/6144.;float e=1.5/6144.;float h=t.SampleLevel(tSampler,u,0.).r,hx=t.SampleLevel(tSampler,u+float2(e,0.),0.).r-t.SampleLevel(tSampler,u-float2(e,0.),0.).r,hy=t.SampleLevel(tSampler,u+float2(0.,e),0.).r-t.SampleLevel(tSampler,u-float2(0.,e),0.).r;
float g=saturate(w.w+w.y*.60+w.z*.30+w.x*.35)*(1.-smoothstep(2200.,2900.,uz));return float3(clamp(-float2(hx,hy)*1.5,-1.1,1.1)*g,(.5-h)*2.*g);""",wp=wp,cam=cam,t=izt,w=w)
        no=m.h('return normalize(float3(a.xy+z.xy,a.z));',a=no,z=izv);c=m.h('return c*(1.-.40*saturate(z.z)+.14*saturate(-z.z));',c=c,z=izv)
    m.cik(no,'MP_NORMAL');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return lerp(.93,.42,w.w*smoothstep(-.70,-1.10,wp.z*.01));',unreal.CustomMaterialOutputType.CMOT_FLOAT1,wp=wp,w=w),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.10),'MP_SPECULAR')
    if EVLI:
        tg=iceri(KF+'Bahce/T_FL_EvGolge.png','Textures','T_FL_EvGolge')
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_GRAYSCALE,never_stream=True,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): tg.set_editor_property(k,v)
        eal.save_loaded_asset(tg,False);import json as j_;EV_=j_.load(open(KF+'ev_yer.json'));go=m.n('TextureSample',texture=tg,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);u=m.h('return saturate((wp.xy*.01-float2(%.3f,%.3f))/44.);'%(EV_['x']-22.,EV_['y']-22.),unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',go,'UVs')
        isikla(m,c,wp,cam,nw,yan='am*=go.x*go.x;',go=(go,'RGB'))      # evin, çalının ve ağacın dibi: gökten gelen ışığın pişmiş payı
    else: isikla(m,c,wp,cam,nw)
    m.bit();MZ=m.m
    m=MatF('M_FL_Su','Materials',two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time')
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.12),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.35),'MP_SPECULAR')
    dal='float2 p=wp.xy*.01;float ya=saturate(1.-length(wp-cam)/60000.);float2 e=0.;float2 y[5]={float2(.9,.43),float2(-.5,.86),float2(.2,-.98),float2(-.97,-.2),float2(.7,-.71)};float l[5]={7.3,4.1,2.3,1.1,.53};float a[5]={.030,.028,.024,.018,.012};for(int i=0;i<5;i++){float k=6.283/l[i];float f=dot(p,y[i])*k-t*sqrt(9.81*k);e+=y[i]*k*l[i]*a[i]*.16*cos(f);}float3 n=normalize(float3(-e*ya,1.));'
    m.cik(m.h(dal+'return n;',wp=wp,cam=cam,t=tm),'MP_NORMAL') if False else None
    m.cik(m.h('return float3(.020,.060,.068)*exp(-length(wp-cam)/bl2.z);',wp=wp,cam=cam),'MP_BASE_COLOR')
    # su: gövdesinin rengi gelen ışığa bağlı, yüzü göğün haritasını yansıtır, güneşin ve Ay'ın yolu parlar
    m.cik(m.h(GH.YUZ.replace('nw.z','1.')+dal+'''float3 v=normalize(cam-wp);float fr=.02+.62*pow(1.-saturate(dot(n,v)),4.);float3 r=reflect(-v,n);r.z=abs(r.z)+.01;r=normalize(r);float3 gk=lt.SampleLevel(sm,H.uv(r),0.);float3 gun=ir.xyz*max(iy.z,0.);
float3 su=lerp(float3(.075,.215,.215),float3(.040,.125,.165),smoothstep(0.,40000.,wp.x-100000.))*(am+gun*.55);float rl=saturate(dot(r,normalize(iy.xyz)));float pa=pow(rl,420.)*9.+pow(rl,46.)*.16;return ((su*(1.-fr)+gk*fr+pa*ir.xyz*.75)*T+pus*(1.-T))*17000.;''',wp=wp,cam=cam,t=tm),'MP_EMISSIVE_COLOR');m.bit();MS=m.m
def cizgi_kal(m,wp,cam,t1):
    # Boya çizgisi 10 cm'dir; 60 m'de bir pikselden ince kalır, asfaltın 6 mm üstünde durduğu için uzakta kaybolup yaklaşınca belirir. İki çare, ikisi de köşe noktasında: en az 1,3 piksel genişlik; ve göze doğru, bakış çizgisi üstünde küçük bir öne alma (ekrandaki yeri değişmez).
    m.cik(m.h("""float3 v=cam-wp;float d=max(length(v),1.);float px=d*2.*View.ClipToView[0][0]*View.ViewSizeAndInvSize.z;float ge=clamp(px*.65-5.1,0.,22.);float2 yo=y;yo/=max(length(yo),.001);return float3(yo*ge,0.)+v/d*min(d*.004,60.)+float3(0.,0.,.4);""",wp=wp,cam=cam,y=t1),'MP_WORLD_POSITION_OFFSET')
@adim('Yol malzemeleri')
def _():
    global MY
    if not YOLLU: return
    MY={};W=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS
    for ad in('Asfalt','ToprakYol','Cizgi'):
        m=MatF('M_FL_'+ad,'Materials',blend_mode=unreal.BlendMode.BLEND_MASKED);wp=m.n('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS) if ad=='Cizgi' else m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');t0=m.n('TextureCoordinate',coordinate_index=0);t1=m.n('TextureCoordinate',coordinate_index=1)
        def o(tex,b,uv='wp.xy'):
            nr=tex.get_editor_property('compression_settings')==unreal.TextureCompressionSettings.TC_NORMALMAP;s=m.n('TextureSample',texture=tex,sampler_source=W,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if tex.get_editor_property('srgb') else (unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if nr else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
            u=m.h('return %s/%.1f;'%(uv,b),unreal.CustomMaterialOutputType.CMOT_FLOAT2,wp=wp);mel.connect_material_expressions(u,'',s,'UVs');return (s,'RGBA'),nr
        (kum,_a),(kn,n1)=o(zemin_dokusu('Kum',0),260.),o(zemin_dokusu('Kum',1),260.)
        if ad!='ToprakYol': (a1,_a),(a2,_a),(an,n2),(ck,_a),(cn,n3)=o(zemin_dokusu('Asfalt',0),290.),o(zemin_dokusu('Asfalt',0),1130.),o(zemin_dokusu('Asfalt',1),290.),o(zemin_dokusu('Catlak',0),410.),o(zemin_dokusu('Catlak',1),410.)
        KEN='float di=frac(52.9829189*frac(px.x*.06711056+px.y*.00583715)+float(View.StateFrameIndexMod8)*.618034);';pxl=m.h('return Parameters.SvPosition.xy;',unreal.CustomMaterialOutputType.CMOT_FLOAT2)
        ort=GUR+"""float2 p=wp.xy*.01;float g1=q.b(float3(p*.045,3.)),g2=q.b(float3(p*.35,7.)),g3=q.b(float3(p*2.6,11.));float ke=k1.x-abs(k0.x);"""
        if ad=='Asfalt':
            w=m.h(ort+"""float cat=smoothstep(.56,.70,g1*.6+g2*.4);float ser=k1.x*.5;float iz=exp(-pow((abs(abs(k0.x)-ser)-.72)/.26,2.))*step(k1.x,50.);float yag=exp(-pow((abs(k0.x)-ser)/.30,2.))*step(k1.x,50.);float ku=smoothstep(.75,-.05,ke+(g2-.5)*1.3+(g3-.5)*.5);return float4(cat,iz,yag,ku);""",unreal.CustomMaterialOutputType.CMOT_FLOAT4,wp=wp,k0=t0,k1=t1)
            c=m.h("""float uz=smoothstep(8.,60.,length(wp-cam)*.01);float3 a=lerp(a1.rgb,a2.rgb,.25+.45*uz);a=lerp(a,ck.rgb,w.x*.85);float l=dot(a,float3(.3,.59,.11));a=lerp(l.xxx,a,.5)*float3(1.03,1.,.95);a=a*1.25+.045;a*=1.+.10*w.y-.22*w.z;return lerp(a,kum.rgb*float3(1.02,.98,.90),w.w*.72);""",wp=wp,cam=cam,a1=a1,a2=a2,ck=ck,kum=kum,w=w);ma=m.h(ort+KEN+'return (ke+(g3-.5)*.34+(g2-.5)*.22+.02)/.22+.5>di?1.:0.;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,wp=wp,k0=t0,k1=t1,px=pxl)
            no=m.h("""float2 n=lerp(%s,%s,w.x)*(1.-.6*w.w)*saturate(1.-length(wp-cam)/4000.);return normalize(float3(n,1.));"""%('an.xy' if n2 else 'an.xy*2.-1.','cn.xy' if n3 else 'cn.xy*2.-1.'),wp=wp,cam=cam,an=an,cn=cn,w=w);ro=m.h('return lerp(.86,.70,w.z)+.06*w.w;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,w=w)
        elif ad=='ToprakYol':
            c=m.h(ort+"""float iz=exp(-pow((abs(k0.x)-.78)/.30,2.));float3 a=kum.rgb*float3(1.0,.93,.80)*(.82+.30*g2);return a*lerp(.90,1.10,iz);""",wp=wp,k0=t0,k1=t1,kum=kum);ma=m.h(ort+KEN+'float v=ke-.45+(g3-.5)*.7+(g2-.5)*.8-.40*exp(-pow(k0.x/.28,2.))*smoothstep(.35,.60,g2);return v/.75+.5>di?1.:0.;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,wp=wp,k0=t0,k1=t1,px=pxl)
            no=m.h('return normalize(float3((%s)*.8*saturate(1.-length(wp-cam)/4000.),1.));'%('kn.xy' if n1 else 'kn.xy*2.-1.'),wp=wp,cam=cam,kn=kn);ro=m.n('Constant',r=.93)
        else:
            # aşınma: kırıntı kırıntı, 5 cm'den küçük; bütün enini kesmez, 20 m'den sonra aranmaz
            c=m.h(ort+"""return lerp(float3(.62,.61,.56),a1.rgb*1.3+.05,smoothstep(.52,.78,g3*.6+g2*.4))*(.85+.2*g2);""",wp=wp,k0=t0,k1=t1,a1=a1);ma=m.h(ort+'float uz=saturate((length(wp-cam)-600.)/1400.);float g4=q.b(float3(p*19.,5.));return g4*.62+g3*.26+g1*.12>.70+uz?0.:1.;',unreal.CustomMaterialOutputType.CMOT_FLOAT1,wp=wp,cam=cam,k0=t0,k1=t1);no=m.h('return float3(0.,0.,1.);');ro=m.n('Constant',r=.75)
        if ad=='Cizgi': cizgi_kal(m,wp,cam,t1)
        m.cik(no,'MP_NORMAL');m.cik(ma,'MP_OPACITY_MASK');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(ro,'MP_ROUGHNESS');m.cik(m.n('Constant',r=.18),'MP_SPECULAR')
        isikla(m,c,wp,cam,nw);m.bit();MY[ad]=m.m
@adim('Yollar')
def _():
    if not YOLLU: return
    import json as j_
    for ad in j_.load(open(KF+'yol_yer.json')):
        x=iceri(KF+'Yol/%s.fbx'%ad,'Yol',ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,s_ in enumerate(x.get_editor_property('static_materials')):
            n=str(s_.get_editor_property('imported_material_slot_name')).split('.')[0];x.set_material(i,MY[dict(Asfalt='Asfalt',Toprak='ToprakYol',Cizgi='Cizgi')[n]])
        b=x.get_editor_property('body_setup');b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False)
@adim('Bitki malzemeleri')
def _():
    global MBI,MCI;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;LIF=dict(two_sided=True,shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,used_with_instanced_static_meshes=True,tangent_space_normal=False)
    # ağaç, çalı, eğrelti (kendi modellerimiz, sahibin resminden): güneşi gerçek ışıktan alır, yaprak ışığı geçirir; taçın içi gökten az ışık görür (UV1)
    m=MatF('M_FL_Bitki','Bitki',blend_mode=unreal.BlendMode.BLEND_MASKED,**LIF);s=m.n('TextureSample',texture=eal.load_asset(ESK+'Textures/T_KB_Bitki'));wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
    c=m.h('float l0=dot(s.rgb,float3(.3,.59,.11));float3 c=max(lerp(l0.xxx,s.rgb,1.12),0.);float ye=saturate((s.g-max(s.r*.94,s.b))*14.);return c*lerp(float3(1.05,1.05,1.03),float3(1.02,1.24,.80),ye)*.92;',s=(s,'RGBA'))
    yk='float kb=step(uv.x,-.5);float yk=lerp(saturate(uv.x*5./9.),1.,kb);'
    m.cik(m.h('return float3(0.,0.,1.);'),'MP_NORMAL');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.72),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.18),'MP_SPECULAR');m.cik(m.h('return s.a*1.25;',F1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h('float ye=saturate((s.g-max(s.r*.94,s.b))*14.);return c*float3(1.0,1.05,.42)*.75*ye*exp(-length(wp-cam)/bl2.z);',c=c,s=(s,'RGBA'),wp=wp,cam=cam),'MP_SUBSURFACE_COLOR')
    isikla(m,c,wp,cam,m.h('return float3(0.,0.,.75);'),yan=yk+'am*=lerp(.46,1.,yk);',uv=u1)
    m.cik(m.h('if(uv.x<-.5){float w=-uv.x-1.;float f=uv.y*6.28;float ac=sin(t*(19.+6.*uv.y)+f*9.)*saturate(.55+.9*sin(t*1.7+f));return float3(sin(t*.8+f)*90.+sin(t*2.1+f*3.)*26.,cos(t*.63+f*2.)*70.,sin(t*1.3+f*4.)*34.)+float3(0.,0.,ac*w*4.6);}float h=max(uv.x,0.);float e=(.35+.45*sin(t*.23+p.x*.0004+p.y*.0003)+.30)*gr.w*1.5;float a=sin(t*.9+uv.y*6.28+p.x*.002)*.6+sin(t*2.3+uv.y*17.+p.y*.004)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.10;return float3(a+ti,a*.6-ti,-abs(a)*.08)*min(h*h*9.,h*16.)*e;',t=tm,p=wp,uv=u1),'MP_WORLD_POSITION_OFFSET');m.bit();eal.save_loaded_asset(m.m,False);MBI=m.m
    # çim: her yaprak gerçek geometri; dibi koyu, ucu açık, biçilmiş uçta kuru iz
    m=MatF('M_FL_CimYap','Bitki',**LIF);uv=m.n('TextureCoordinate');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time')
    c=m.h(GUR+'float v=1.-uv.y;float g=q.b(float3(wp.xy*.0042,3.));float3 a=lerp(float3(.050,.105,.022),float3(.125,.215,.050),uv.x);a=lerp(a,float3(.30,.27,.11),smoothstep(.60,.85,g*.7+uv.x*.35)*.55);a=lerp(a,float3(.33,.29,.15),smoothstep(.90,1.,v)*step(.45,uv.x)*.5);return a*lerp(.42,1.12,v);',uv=uv,wp=wp)
    m.cik(m.h('return normalize(float3(0.,0.,1.));'),'MP_NORMAL');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.55),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.20),'MP_SPECULAR');m.cik(m.h('return c*float3(1.05,1.05,.35)*.8;',c=c),'MP_SUBSURFACE_COLOR')
    isikla(m,c,wp,cam,m.h('return float3(0.,0.,.97);'),yan='am*=lerp(.35,1.,1.-uv.y);',uv=uv)
    m.cik(m.h('float v=1.-uv.y;float g=sin(t*1.3+p.x*.011+p.y*.007)*.6+sin(t*3.1+p.x*.031)*.3;return float3(g,g*.5,0.)*v*v*1.6*gr.w;',t=tm,p=wp,uv=uv),'MP_WORLD_POSITION_OFFSET');m.bit();eal.save_loaded_asset(m.m,False);MCI=m.m
    if not EVLI: return
    for ad in('SM_FL_Cim0','SM_FL_Cim1'):
        x=iceri(KF+'Bahce/%s.fbx'%ad,'Bitki',ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,MCI);eal.save_loaded_asset(x,False)
def bahce_koy():
    import json as j_;E=j_.load(open(KF+'ev_yer.json'));B=j_.load(open(KF+'Bahce/bahce.json'));zy=E['z']+B['yer']
    for i,L in enumerate(B['cim']):
        a=ea.spawn_actor_from_class(unreal.A9Planting,unreal.Vector(E['x']*100.,E['y']*100.,zy*100.));a.set_editor_property('mesh',eal.load_asset(G+'Bitki/SM_FL_Cim%d'%i));a.set_editor_property('spots',[unreal.Vector4((E['x']+x)*100.,(E['y']-y)*100.,zy*100.,-dn+360+(b if b<.99 else .99)) for x,y,dn,b in L]);a.set_actor_label('Bahce_Cim%d'%i);a.set_editor_property('is_spatially_loaded',False)
    R['cim']=[len(L) for L in B['cim']]
    for i,(ad,x,y,a_,b,_n) in enumerate(B['dikim']):
        y9=G+'Bitki/SM_FL_'+ad;o=eal.load_asset(y9) if eal.does_asset_exist(y9) else eal.duplicate_asset(ESK+'Meshes/SM_KB_'+ad,y9);o.set_material(0,MBI);eal.save_loaded_asset(o,False)
        z=zy if (ad[:4]=='Mese' or ad=='Ot' or y<-.5) else E['z']+(.30 if -.6<y<0 else -.02);k=koy(y9,E['x']+x,E['y']-y,z,-a_,ad='Bahce_%s_%d'%(ad,i),carp=ad[:4]=='Mese');k.set_actor_scale3d(unreal.Vector(b,b,b));k.set_editor_property('is_spatially_loaded',False)
PE=P+'Kaynak_Varliklar/Paket/OyuncuEvi/'
@adim('Oyuncunun evi')
def _():
    if not EVLI: return
    import json as j_,glob as g_
    TC=unreal.TextureCompressionSettings;PJ=j_.load(open(PE+'parca.json'));D2={}
    for ad,b,sr in(('Esya',4096,True),('Isik',2048,False)):
        t=iceri(PE+'T_YE_%s.png'%ad,'Ev','T_YE_'+ad)
        for k,v in dict(srgb=sr,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        if ad=='Isik': t.set_editor_property('compression_settings',TC.TC_VECTOR_DISPLACEMENTMAP)      # dört ayrı ışık bir arada: BC7 karanlık odayı lekeliyordu; sıkıştırmasız 8 bit, 21 MB
        eal.save_loaded_asset(t,False);D2[ad]=t
    LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
    global ic_mal,ic_mal2
    def ic_mal(ad_,kl_,D2,la_,ek_):      # içi pişmiş oda malzemesi: ev ve kasabanın binaları ortak kullanır
        m=MatF(ad_,kl_);s=m.n('TextureSample',texture=D2['Esya']);u1=m.n('TextureCoordinate',coordinate_index=1);L=m.n('TextureSample',texture=D2['Isik'],sampler_type=LIN);mel.connect_material_expressions(u1,'',L,'UVs');vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
        vp=lambda ad,v=(0.,0.,0.,0.):m.n('VectorParameter',parameter_name=ad,default_value=unreal.LinearColor(*v));ey,en,la,ic=vp('EvYer'),vp('EvYon',(1.,0.,0.,0.)),vp('Lamba'),vp('Ic');l5=m.n('ScalarParameter',parameter_name='Lamba5',default_value=0.)
        c0,c1=[m.n('ScalarParameter',parameter_name=a_,default_value=0.,use_custom_primitive_data=True,primitive_data_index=i_) for i_,a_ in enumerate(('Bakis','Kor'))]
        m.cik(m.h('return s.a<.18?0.:s.rgb*.9;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.3),'MP_SPECULAR');m.cik(m.h('return s.a<.18?.35:clamp(s.a,.25,1.);',F1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
        # ışık haritası: rgb gün, alfa lambalar. Lambanın payı odadan odaya ayrılır (Lamba: salon, mutfak, yatak, banyo; Lamba5: giysi odası); buzdolabının içi kapağı açılınca yanar.
        # ışık haritası: R göğün payı, G doğudan, B batıdan gelen güneşin sekmesi (doğrudan güneşi gerçek ışık verir), A lambalar. Göz içeriye alışır: kazanç, yumuşak doyum.
        m.cik(m.h('''float3 d=wp-ey;float2 p=float2(d.x*en.x+d.y*en.y,d.x*en.y-d.y*en.x)*.01;float z=d.z*.01;
float la='''+la_+''';float3 k3=vk.rgb*vk.rgb;k3=k3*k3*float3(.5,.06,.06);float3 lg=ga.xyz*k3.r+(ir.xyz*float3(1.,.90,.76))*(k3.g*ev.x+k3.b*ev.y);lg*=5.5*pow(max(dot(lg,float3(.3,.59,.11)),1e-5),-.4);lg/=1.+.34*dot(lg,float3(.3,.59,.11));
float lk=lerp(.62,1.,ev.z);float3 l=max(lg+va*va*va*va*4.*la*1.30*lk*float3(1.,.93,.80),.0035);
'''+ek_+'''l+=(bz+fr)*float3(1.,.93,.80)*.55;
float3 V=normalize(wp-cam);float3 N=normalize(vg);float3 R=reflect(V,N);float nv=saturate(-dot(V,N));float met=step(.225,s.a)*step(s.a,.268);float r=saturate(s.a);float g=(1.-r)*(1.-r);
float3 cev=l*lerp(.55,1.25,saturate(R.z*.5+.5));float F=lerp(.04,.62,met);F+=(1.-F)*pow(1.-nv,5.);
float3 e=s.rgb*l*1.55*(1.-.72*met)+cev*F*g*lerp(1.,s.rgb*1.15,met)*1.35;float k=1.-smoothstep(.10,.19,s.a);e=lerp(e,s.rgb*(l*1.4+la*lerp(2.4,1.9,ev.z)),k);
e*=1.+.20*b0;e+=kr*kr*float3(1.,.17,.03)*1.2*saturate(1.-dot(s.rgb,1.)*2.2);return e*17000.;''',s=(s,'RGBA'),vg=vg,wp=wp,cam=cam,vk=L,va=(L,'A'),ey=ey,en=en,l0=(la,'R'),l1=(la,'G'),l2=(la,'B'),l3=(la,'A'),l4=l5,i0=(ic,'R'),i1=(ic,'G'),i2=(ic,'B'),b0=c0,kr=c1),'MP_EMISSIVE_COLOR');m.bit();eal.save_loaded_asset(m.m,False);return m.m
    # KABARTMALI YÜZEY: Kabart'ın alfası derinliktir (1 = yüz, 0 = 12 mm içeride). Bakış ışını taşa değene kadar yürür; 4,5 m'den sonra söner, derinliği olmayan karede hiç çalışmaz. Silüet değişmez, derinlik tamponuna yazılmaz (HIZ_KITABI.md, görüntü raporu)
    def ic_mal2(ad_,kl_,D2,la_,ek_,kut,yer_,asin='',kbr=1.,mt_=0.):      # ikinci sürüm (lokanta, 27 Aralık): kabartı dokusu, odanın kendi yansıması (kutuya göre düzeltilmiş), gerçek metal. kut: odanın kutusu (x0,y0,z0,x1,y1,z1), yer_: yansımanın çekildiği nokta; metre, odanın ekseni
        KABARTI="""float uz=length(wp-cam);if(uz>450.||guc<.01)return uv;if(t.SampleLevel(tSampler,uv,4.).a>.997)return uv;
float2 u1_=ddx(uv),u2_=ddy(uv);float3 d1=ddx(wp),d2=ddy(wp),N=normalize(vn);float3 c2=cross(d2,N),c1_=cross(N,d1);float dt=dot(d1,c2);if(abs(dt)<1e-9)return uv;float3 gU=(c2*u1_.x+c1_*u2_.x)/dt,gV=(c2*u1_.y+c1_*u2_.y)/dt;
float3 V=normalize(wp-cam);float nv=max(-dot(V,N),.24);float3 tn=(V-N*dot(V,N))/nv;float D=1.2*guc*(1.-smoothstep(260.,450.,uz));float2 du=float2(dot(tn,gU),dot(tn,gV))*D;float L=length(du);if(L>.0032)du*=.0032/L;
float mp=max(0.,log2(max(length(u1_),length(u2_))*4096.)-.5);int n=(int)lerp(18.,7.,nv);float z=0.,st=1./n,o0=0.,h0=0.;[loop]for(int i=0;i<n;i++){float h=1.-t.SampleLevel(tSampler,uv+du*z,mp).a;if(z>=h){float a1=z-h,b1=h0-o0;z=lerp(z,o0,a1/max(a1+b1,1e-4));break;}o0=z;h0=h;z+=st;}return uv+du*saturate(z);"""
        m=MatF(ad_,kl_,tangent_space_normal=False);uvh=m.n('TextureCoordinate');uv0=m.h(KABARTI,unreal.CustomMaterialOutputType.CMOT_FLOAT2,t=m.n('TextureObject',texture=D2['Kabart'],sampler_type=LIN),uv=uvh,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),vn=m.n('VertexNormalWS'),guc=m.n('ScalarParameter',parameter_name='Kabarti',default_value=1.)) if D2.get('Derin') else uvh;s=m.n('TextureSample',texture=D2['Esya']);kb=m.n('TextureSample',texture=D2['Kabart'],sampler_type=LIN)
        if D2.get('Derin'): [mel.connect_material_expressions(uv0,'',x_,'UVs') for x_ in(s,kb)]
        u1=m.n('TextureCoordinate',coordinate_index=1);Lt_=m.n('TextureObject',texture=D2['Isik'],sampler_type=LIN);L=m.h('''float w,h;t.GetDimensions(w,h);float2 S=float2(w,h),x=uv*S-.5,f=frac(x),i=floor(x);float2 f2=f*f,f3=f2*f;float2 w0=(1.-f)*(1.-f)*(1.-f)/6.,w1=(4.-6.*f2+3.*f3)/6.,w3=f3/6.,w2=1.-w0-w1-w3;float2 g0=w0+w1,g1=w2+w3,p0=(i-.5+w1/g0)/S,p1=(i+1.5+w3/g1)/S,dx=ddx(uv),dy=ddy(uv);
return (t.SampleGrad(tSampler,float2(p0.x,p0.y),dx,dy)*g0.x+t.SampleGrad(tSampler,float2(p1.x,p0.y),dx,dy)*g1.x)*g0.y+(t.SampleGrad(tSampler,float2(p0.x,p1.y),dx,dy)*g0.x+t.SampleGrad(tSampler,float2(p1.x,p1.y),dx,dy)*g1.x)*g1.y;''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,t=Lt_,uv=u1);La=m.h('return x.a;',F1,x=L);vg=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
        yg,yl=[m.n('TextureObject',texture=D2[k_],sampler_type=LIN) for k_ in('YansiGun','YansiLamba')]
        vp=lambda ad,v=(0.,0.,0.,0.):m.n('VectorParameter',parameter_name=ad,default_value=unreal.LinearColor(*v));ey,en,la,ic=vp('EvYer'),vp('EvYon',(1.,0.,0.,0.)),vp('Lamba'),vp('Ic');l5=m.n('ScalarParameter',parameter_name='Lamba5',default_value=0.)
        c0,c1=[m.n('ScalarParameter',parameter_name=a_,default_value=0.,use_custom_primitive_data=True,primitive_data_index=i_) for i_,a_ in enumerate(('Bakis','Kor'))]
        N_=m.h("""float3 N=normalize(vg);float2 k=(kb.rg*2.-1.);float3 d1=ddx(wp),d2=ddy(wp);float2 u1_=ddx(uv),u2_=ddy(uv);float3 c2=cross(d2,N),c1_=cross(N,d1);float3 T=c2*u1_.x+c1_*u2_.x,B=c2*u1_.y+c1_*u2_.y;float im=rsqrt(max(max(dot(T,T),dot(B,B)),1e-20));im*=dot(d1,c2)<0.?-1.:1.;
float uz=length(wp-cam);k*=(1.-.75*smoothstep(500.,1600.,uz))*KBR_;return normalize(N*sqrt(saturate(1.-dot(k,k)))+(T*k.x+B*k.y)*im);""".replace("KBR_","%g"%kbr),vg=vg,kb=(kb,'RGB'),wp=wp,uv=uvh,cam=cam)
        m.cik(N_,'MP_NORMAL');met='step(.225,s.a)*step(s.a,.268)'
        m.cik(m.h('return s.a<.18?0.:s.rgb*.9*(1.-.8*%s);'%met,s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return .9*%s;'%met,F1,s=(s,'RGBA')),'MP_METALLIC');m.cik(m.n('Constant',r=.4),'MP_SPECULAR');m.cik(m.h('float r=clamp(s.a*kb.b*2.,.2,1.);return s.a<.18?.35:(s.a>.30?lerp(r,1.,%g):r);'%mt_,F1,s=(s,'RGBA'),kb=(kb,'RGB')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_AMBIENT_OCCLUSION')
        m.cik(m.h("""// .SampleLevel(sm
struct YA{SamplerState q;Texture2D g;Texture2D l;float2 uv(float3 d){d=normalize(d);float ax=abs(d.x)+abs(d.y)<1e-4?1e-3:d.x;return float2(.5-atan2(d.y,ax)*.15915494,acos(clamp(d.z,-1.,1.))*.31830989);}
float3 o(Texture2D t,float2 c,float m){float a=floor(m);float3 x=t.SampleLevel(q,c,a).rgb,y=t.SampleLevel(q,c,a+1.).rgb;x=lerp(x,y,m-a);return x*x*2.;}
float3 e(float3 d,float m,float3 kg,float kl){float2 c=uv(d);return o(g,c,m)*kg+o(l,c,m)*kl;}};YA Y;Y.q=sm;Y.g=yg;Y.l=yl;
float3 d=wp-ey;float2 p=float2(d.x*en.x+d.y*en.y,d.x*en.y-d.y*en.x)*.01;float z=d.z*.01;float4 s=sb;"""+("s.rgb*=1.-.62*kg9*saturate(1.-oy);" if D2.get('Derin') else "")+asin+"""
float la="""+la_+""";float3 k3=vk.rgb*vk.rgb;k3=k3*k3*float3(.5,.06,.06);float3 l0_=ga.xyz*k3.r+(ir.xyz*float3(1.,.90,.76))*(k3.g*ev.x+k3.b*ev.y);float G=5.5*pow(max(dot(l0_,float3(.3,.59,.11)),1e-5),-.4);float3 lg=l0_*G;float hi9=max(max(lg.r,lg.g),max(lg.b,1e-5));lg=lerp(float3(1.,1.,1.)*dot(lg,float3(.3,.59,.11)),lg,lerp(1.,.52,smoothstep(.35,.85,1.-min(lg.r,min(lg.g,lg.b))/hi9)));float D9=1.+.34*dot(lg,float3(.3,.59,.11));lg/=D9;G/=D9;
float Gy=min(G,5.5*pow(max(dot(ga.xyz,float3(.3,.59,.11))*.05,1e-5),-.4));      // yansıyan pencere, köşenin karanlığına göre değil odaya göre parlar
float lk=lerp(.62,1.,ev.z)*la*1.30;float3 l=max(lg+va*va*va*va*4.*lk*float3(1.,.93,.80),.0035);
"""+ek_+"""l+=(bz+fr)*float3(1.,.93,.80)*.55;
float3 V=normalize(wp-cam),N=normalize(vg),n=normalize(nm);float3 R=reflect(V,n);R=normalize(R+N*max(0.,-dot(R,N))*1.05);float nv=saturate(-dot(V,n));float met="""+met+""";float r=saturate(s.a*kb.b*2.);r=s.a>.30?lerp(r,1.,"""+"%g"%mt_+"""):r;
#define OD(a) float3(a.x*en.x+a.y*en.y,a.x*en.y-a.y*en.x,a.z)
float3 rr=OD(R),nn=OD(n),n0=OD(N);float3 po=float3(p,z);float3 lo=float3(%s),hi=float3(%s),yr=float3(%s);float3 sd=float3(rr.x<0.?-1.:1.,rr.y<0.?-1.:1.,rr.z<0.?-1.:1.);float3 t3=(lerp(lo,hi,step(0.,rr))-po)/(sd*max(abs(rr),1e-4));float t=max(min(t3.x,min(t3.y,t3.z)),.02);float3 dr=po+rr*t-yr;
float3 kg=ga.xyz*Gy;float kl=lk;float3 ys=Y.e(dr,min(5.5*pow(r,.75),5.5),kg,kl);
float a1=dot(Y.e(nn,5.,kg,kl),1.),a0=dot(Y.e(n0,5.,kg,kl),1.);float yon=clamp((a1+.02)/(a0+.02),.55,1.8);float pr=1.+.55*dot(n-N,normalize(-V+float3(0.,0.,.6)));l*=yon*clamp(pr,.6,1.4);
float so=saturate(dot(l,float3(.3,.59,.11))*2.2+.18);float gl=1.-r;float3 f0=lerp(float3(.045,.045,.045),saturate(s.rgb*1.35),met);float3 F=f0+(max(float3(gl,gl,gl),f0)-f0)*pow(1.-nv,5.);
float3 e=s.rgb*l*1.55*(1.-.90*met)+ys*F*so*1.55;float k=1.-smoothstep(.10,.19,s.a);e=lerp(e,s.rgb*(l*1.4+la*lerp(2.4,1.9,ev.z))+ys*.05*pow(1.-nv,3.),k);
e*=1.+.20*b0;e+=kr*kr*float3(1.,.17,.03)*1.2*saturate(1.-dot(s.rgb,1.)*2.2);return e*17000.;"""%(','.join('%g'%v for v in kut[:3]),','.join('%g'%v for v in kut[3:]),','.join('%g'%v for v in yer_)),sb=(s,'RGBA'),kb=(kb,'RGB'),nm=N_,vg=vg,wp=wp,cam=cam,vk=L,va=La,ey=ey,en=en,yg=yg,yl=yl,l0=(la,'R'),l1=(la,'G'),l2=(la,'B'),l3=(la,'A'),l4=l5,i0=(ic,'R'),i1=(ic,'G'),i2=(ic,'B'),b0=c0,kr=c1,**(dict(oy=(kb,'A'),kg9=m.n('ScalarParameter',parameter_name='Kabarti',default_value=1.)) if D2.get('Derin') else {})),'MP_EMISSIVE_COLOR');m.bit();eal.save_loaded_asset(m.m,False);return m.m
    MEV=ic_mal('M_YE_Esya','Ev',D2,'p.x>-2.6?(p.y<4.55?l0:l1):(p.y<4.25?l2:(p.x>-5.15?l3:l4))','float bz=(p.x>2.69&&p.y>4.66&&p.y<5.42)?(z<1.05?i0:(z<1.57?i1*.4:0.)):0.;float fr=(p.x>2.70&&p.y>7.0&&p.y<7.77&&z>.13&&z<.74)?i2*.5:0.;')
    m=MatF('M_YE_Su','Ev',blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);wp=m.n('WorldPosition');tm=m.n('Time')
    m.cik(m.h(GUR+'float a=q.b(float3(wp.xy*.9,wp.z*.10+t*26.));return float3(.62,.72,.76)*(.16+.30*a)*lerp(1.,.22,ev.z)*17000.;',wp=wp,t=tm),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+'return .16+.34*q.b(float3(wp.xy*1.3,wp.z*.14+t*31.));',F1,wp=wp,t=tm),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False);MSU=m.m
    for f in ['SM_YE_Oda']+['SM_YE_'+p['ad'] for p in PJ]:
        x=iceri(PE+f+'.fbx','Ev',f);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,MSU if f.startswith('SM_YE_Su') else MEV)
        x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False)
    global MEVD;MEVD={}
    for ad in('FcEv','FcYol','FcKapi'):      # pişmiş dış ışık: G yerden seken, B göğün payı (dosyada BGR sırası: kir, yer, gök)
        m=MatF('M_FL_'+ad,'Ev',two_sided=True);s=m.n('TextureSample',texture=eal.load_asset(ESK+'Textures/T_KB_FcEv'));l2=m.n('TextureSample',texture=eal.load_asset(ESK+'Textures/T_KB_%s_Isik'%ad),sampler_type=LIN);mel.connect_material_expressions(m.n('TextureCoordinate',coordinate_index=1),'',l2,'UVs');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
        bo=[m.n('ScalarParameter',parameter_name='Boya%d'%i,default_value=1.,use_custom_primitive_data=True,primitive_data_index=i) for i in range(3)];ve=m.n('ScalarParameter',parameter_name='Veranda',default_value=0.,use_custom_primitive_data=True,primitive_data_index=3)
        c=m.h(GUR+'float yk=q.b(wp*.00031);float3 c0=s.rgb*(.90+.20*yk);float sv=step(uv.x,1000./4096.)*step(uv.y,1000./4096.);c0*=lerp(float3(1.,1.,1.),float3(b0,b1,b2),sv);return c0*lerp(float3(1.,1.,1.),%s,l3.b*%s);'%(('float3(.50,.42,.31)','.62') if ad!='FcYol' else ('float3(.42,.44,.30)','.90')),s=(s,'RGBA'),wp=wp,l3=(l2,'RGB'),uv=m.n('TextureCoordinate'),b0=bo[0],b1=bo[1],b2=bo[2])
        m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return s.a>.40&&s.a<.52?.42:.82;',F1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.22),'MP_SPECULAR')
        isikla(m,c,wp,cam,nw,yan='float2 pi_=l2.rg*l2.rg;am=float3(ga.x,ga.y,ga.z)*pi_.r*1.05+float3(za.x,za.y,za.z)*pi_.g*1.25;float am_=(1.-smoothstep(.10,.15,s.a));yan_=c*float3(3.0,2.2,1.25)*am_*ve;',s=(s,'RGBA'),l2=(l2,'RGB'),ve=ve);m.bit();eal.save_loaded_asset(m.m,False);MEVD[ad]=m.m
    x=iceri(KF+'Bahce/SM_FL_EvEk.fbx','Ev','SM_FL_EvEk');z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,MEVD['FcEv']);eal.save_loaded_asset(x,False)
    for f in g_.glob(P+'Kaynak_Varliklar/08_Ses/Ev/SW_??_*.wav'): w=iceri(f,'Ses',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False)
@adim('Kasabanın binaları')
def _():
    if KASABALI: exec(compile(open(P+'Tools/a9_fl_bina.py',encoding='utf-8').read(),'a9_fl_bina','exec'),globals())
def ev_koy():
    import json as j_
    E=j_.load(open(KF+'ev_yer.json'));PJ=j_.load(open(PE+'parca.json'));M=ESK+'Meshes/';BOYA=(1.,1.,1.)
    KAB=None
    for ad,kt in(('SM_KB_FcEv',True),('SM_KB_FcYol',True)):
        a=koy(kati(M+ad),E['x'],E['y'],E['z'],E['yaw'],ad='Ev_'+ad[6:]);[a.static_mesh_component.set_default_custom_primitive_data_float(i,v) for i,v in enumerate(BOYA)] if a else None
    a=koy(G+'Ev/SM_FL_EvEk',E['x'],E['y'],E['z'],E['yaw'],ad='Ev_Ek',carp=False);a.set_editor_property('is_spatially_loaded',False)      # beton temel kenarı, klimanın dış yarısı
    KAB=[x for x in ea.get_all_level_actors() if x.get_actor_label()=='Ev_FcEv'][0]
    a=ea.spawn_actor_from_class(unreal.A9House,unreal.Vector(E['x']*100.,E['y']*100.,E['z']*100.),unreal.Rotator(0.,0.,E['yaw']));b=a.get_editor_property('body');b.set_static_mesh(eal.load_asset(G+'Ev/SM_YE_Oda'));b.set_editor_property('cast_shadow',False);L=[]
    for p in PJ:
        q=unreal.A9Part();kay=p['tur'] in('Kayan','Cekmece')
        for k,v in dict(name=p['ad'],kind=p['tur'],mesh=eal.load_asset(G+'Ev/SM_YE_'+p['ad']),at=unreal.Vector(p['m'][0]*100.,-p['m'][1]*100.,p['m'][2]*100.),axis=unreal.Vector(p['e'][0],-p['e'][1],p['e'][2]),amount=p['mik']*100. if kay else -p['mik'],room=p.get('oda',-1),stream=p.get('su','None')).items(): q.set_editor_property(k,v)
        L.append(q)
    q=unreal.A9Part()
    for k,v in dict(name='KapiOn',kind='Kapi',mesh=eal.load_asset(kati(M+'SM_KB_FcKapi')),at=unreal.Vector(-189.,-114.,0.),axis=unreal.Vector(0.,0.,1.),amount=-88.).items(): q.set_editor_property(k,v)
    L.append(q);a.set_editor_property('shell',KAB);KAB.set_editor_property('is_spatially_loaded',False);a.set_editor_property('parts',L);a.set_actor_label('OyuncuEvi');a.set_editor_property('is_spatially_loaded',False);R['ev']=dict(yer=E,parca=len(L),modelsiz=[str(q.get_editor_property('name')) for q in L if not q.get_editor_property('mesh')]);return E
D=dict(faz=0,bek=0.)
def kur1():
    if eal.does_asset_exist(HAR): R['not']='harita vardi, yeniden kuruluyor';unreal.EditorLoadingAndSavingUtils.new_blank_map(False);eal.delete_directory(HAR.rsplit('/',1)[0])
    ok=le.new_level(HAR,True);R['harita']=bool(ok);w=ue.get_editor_world();R['dunya']=w.get_path_name()
    cmd('a9.FlArazi %s%s 2017 -70000 -150000 15 %s Arazi 100'%(KF,AH,MZ.get_path_name()))
    cmd('a9.FlArazi %scevre.r16 1009 %d %d 15 %s Cevre 1008'%(KF,-70000-404*1008,-150000-404*1008,MZ.get_path_name()))      # ölçülmüş çevre: 10 km, 10 m aralık; kare kenarında dikişsiz
def koy(yol,x,y,z=0.,yaw=0.,ad=None,s=1.,mal=None,carp=True):
    o=eal.load_asset(yol);a=ea.spawn_actor_from_object(o,unreal.Vector(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,yaw))
    if not a: R['hata'].append('konamadi '+yol);return None
    a.set_actor_label(ad or yol.split('/')[-1]);c=a.static_mesh_component;c.set_mobility(unreal.ComponentMobility.STATIC)
    if s!=1.: a.set_actor_scale3d(unreal.Vector(s,s,1.))
    if mal: c.set_material(0,mal)
    if not carp: c.set_collision_profile_name('NoCollision');c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)      # yalnız ilki kaydedilmiyordu: oyuncu denizin üstünde yürüyordu (27 Aralık, fl2b)
    return a
def kati(yol):      # gerçek üçgenleri çarpışma olan kopya: asıl varlığa dokunulmaz; yalnız geometri çoğalır, dokular ve malzemeler ortaktır
    ad=yol.split('/')[-1];y='/Game/Florida/Modeller/'+ad
    if not eal.does_asset_exist(y):
        if not eal.duplicate_asset(yol,y): R['hata'].append('kopya olmadi '+yol);return yol
        R.setdefault('kati',[]).append(yol)
    o=eal.load_asset(y);b=o.get_editor_property('body_setup');k_=ad.replace('SM_KB_','')
    if k_ in globals().get('MEVD',{}):
        for i in range(len(o.get_editor_property('static_materials'))): o.set_material(i,MEVD[k_])
        eal.save_loaded_asset(o,False)
    if b and b.get_editor_property('collision_trace_flag')!=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE: b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(o,False)
    return y
def kur2():
    s=ea.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,20000),unreal.Rotator(0.,-62.,-172.));c=s.light_component;c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_intensity(GUNES);c.set_light_color(unreal.LinearColor(1.,.94,.83,1.));s.set_actor_label('Gunes')
    for k,v in dict(dynamic_shadow_distance_movable_light=11000.,dynamic_shadow_cascades=3,cascade_distribution_exponent=3.,contact_shadow_length=.035).items(): c.set_editor_property(k,v)
    PL='/Engine/BasicShapes/Plane';dz_=koy(PL,308.,-492.,-1.2,ad='Deniz',s=24000.,mal=MS,carp=False);dz_.set_editor_property('is_spatially_loaded',False)      # paketli oyunda deniz görünmüyordu (27 Aralık, v43): levha 400 m idi ve karanın altında kalıyordu; şimdi 24 km
    hv=ea.spawn_actor_from_class(unreal.A9Sky,unreal.Vector(0.,0.,0.));hv.set_actor_label('Gok_ve_Hava');hv.set_editor_property('is_spatially_loaded',False);K_=[eal.load_asset(str(q).split('.')[0]) for d_ in('/Game/Florida/Hava','/Game/Florida/Ses') for q in eal.list_assets(d_,recursive=True)];hv.set_editor_property('keep',[k for k in K_ if k]);R['tutulan']=len([k for k in K_ if k])
    M=ESK+'Meshes/'
    import struct;_h=open(KF+AH,'rb').read();yz=lambda x,y:(struct.unpack_from('<H',_h,2*(int(round(y+1500))*2017+int(round(x+700))))[0]-32768)/128.*.15
    for a in ea.get_all_level_actors():      # arazi hep yüklü kalır: uzakta delik açılmaz, basılan yer hep katıdır
        if isinstance(a,unreal.LandscapeStreamingProxy): a.set_editor_property('is_spatially_loaded',False)
    if YOLLU:
        import json as j_
        for ad,(x,y,z,n) in j_.load(open(KF+'yol_yer.json')).items(): koy('/Game/Florida/Yol/'+ad,x,y,z).static_mesh_component.set_cast_shadow(False)      # yer örtüsü: kendi kenarına kara çizgi düşürmesin
       
        R['yol']=len(j_.load(open(KF+'yol_yer.json')))
    BX,BY=62.,70.
    if KASABALI: kasaba_koy()
    if EVLI: bahce_koy();EV=ev_koy();BX,BY=EV['x']-1.6,EV['y']+4.5      # ön bahçe yolu, kapının önü
    ps=ea.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(BX*100.,BY*100.,(yz(BX,BY)+1.2)*100.),unreal.Rotator(0.,0.,-90. if EVLI else 0.));ps.set_actor_label('Baslangic');R['baslangic']=[BX,BY,round(yz(BX,BY),2)]
    for r,x,y,yaw in(((3,EV['x']+5.45,EV['y']+4.2,90.),) if EVLI else ((3,70.,76.,0.),(0,70.,84.,0.),(8,70.,96.,0.))):      # kamyoneti araba yolunda. MAY kendi garajında durur (sahibin isteği, 27 Aralık 23:59; 22:19'da evin önündeydi)
        a=ea.spawn_actor_from_class(unreal.A9MotorPool08 if r==3 else unreal.A9Car,unreal.Vector(x*100.,y*100.,(yz(x,y)+(1.9 if r==8 else 1.2))*100.),unreal.Rotator(0.,0.,yaw));a.set_editor_property('ride',r);a.set_editor_property('is_spatially_loaded',False);a.set_actor_label('Arac_%d'%r)
    for ad,mt,x,y,yaw in(('Motosiklet',True,EV['x']+.6,EV['y']+6.4,90.),('Bisiklet',False,EV['x']-7.55,EV['y']-2.3,90.)) if EVLI else ():      # sahibin isteği (22:19, 22:21): motosiklet bahçe yolunun yanında, bisiklet evin batı duvarının dibinde
        a=ea.spawn_actor_from_class(unreal.A9TwoWheel,unreal.Vector(x*100.,y*100.,(yz(x,y)+.05)*100.),unreal.Rotator(0.,0.,yaw));a.set_editor_property('motor',mt);a.set_editor_property('is_spatially_loaded',False);a.set_actor_label(ad)
    ws=ue.get_editor_world().get_world_settings();ws.set_editor_property('default_game_mode',unreal.A9FloridaMode);ws.set_editor_property('force_no_precomputed_lighting',True);ws.set_editor_property('kill_z',-100000.)
def cografya():      # motorun kendi GeoReferencing eklentisi (yalnız düzenleyicide): oyundaki yer gerçekten o enlem ve boylamda mı. Geçici aktör, haritaya kaydedilmez
    try:
        g=ea.spawn_actor_from_class(unreal.GeoReferencingSystem,unreal.Vector(0.,0.,0.));yaz=lambda k,v:g.set_editor_property(k,v)
        yaz('planet_shape',unreal.PlanetShape.FLAT_PLANET);yaz('projected_crs','EPSG:26917');yaz('geographic_crs','EPSG:4326');yaz('origin_location_in_projected_crs',True)
        yaz('origin_projected_coordinates_easting',538650.);yaz('origin_projected_coordinates_northing',3141200.);yaz('origin_projected_coordinates_up',0.);g.apply_settings();R['cografya']={}
        for ad,x,y in(('ev',700.,102.6),('lokanta',57.5,89.)): c=g.engine_to_geographic(unreal.Vector(x*100.,y*100.,0.));R['cografya'][ad]=[round(c.get_editor_property('latitude'),7),round(c.get_editor_property('longitude'),7)]
        ea.destroy_actor(g)
    except Exception: R['cografya']='olmadi: '+traceback.format_exc()[-400:]
def arazi_var(): return any(isinstance(a,unreal.LandscapeStreamingProxy) for a in ea.get_all_level_actors())
def tik(dt):
    if D.get('ic'): return      # kaydetme penceresi yeni kare çalıştırır: iç içe çağrı düzenleyiciyi kilitler
    D['ic']=True
    try: adimla(dt)
    finally: D['ic']=False
def adimla(dt):
    try:
        D['bek']-=min(dt,.1)      # uzun bir karede adımlar üst üste binmesin
        if D['bek']>0: return
        if D['faz']==1 and sum(isinstance(a,unreal.LandscapeStreamingProxy) for a in ea.get_all_level_actors())<D.get('en',65):
            D['say']=D.get('say',0)+1;D['bek']=1.
            if D['say']>240: raise RuntimeError('arazi kurulmadi')
            return
        f=D['faz'];D['faz']+=1;R['faz']=f;kaydet()
        if f==0: kur1();D['bek']=12.      # (a9.FlArazi sonraki karede çalışır)
        elif f==1:
            kur2();cografya()
            for m in(MZ,MS): eal.save_loaded_asset(m,False)
            if YOLLU: [eal.save_loaded_asset(m,False) for m in MY.values()]
            D['bek']=20.
        elif f==2: 
            K_=[x for x in list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())];ic=[x for x in K_ if '/Florida/' in str(x.get_path_name())];R['dokunulmayan']=[str(x.get_path_name()) for x in K_ if x not in ic][:40]      # Florida dışındaki kirli paket KAYDEDİLMEZ
            R['kayit']=bool(unreal.EditorLoadingAndSavingUtils.save_packages(ic,True));R['kaydedilen']=len(ic);D['bek']=6.
        elif f==3: R['kirli']=[str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()][:9];R['aktor']=len(ea.get_all_level_actors());R['arazi_parca']=sum(isinstance(a,unreal.LandscapeStreamingProxy) for a in ea.get_all_level_actors());R['bitti']=True;kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
    except Exception: R['hata'].append(traceback.format_exc()[-1500:]);kaydet();unreal.unregister_slate_post_tick_callback(HH);unreal.SystemLibrary.quit_editor()
HH=unreal.register_slate_post_tick_callback(tik)
