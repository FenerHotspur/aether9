# ESKİ ŞEHİR, bina yüzeyleri (sahibin isteği, 28 Aralık 00:39: "assetleri de ışık ve doku ile pişireceğiz ... duvar, metalleri kast ediyorum"). a9_es_kur.py çağırır; ESM: eski malzeme adı -> yeni malzeme.
# Pişen: göğün ve yerin ışığı (T_KB_*_Isik, eskiden vardı), köşe karanlığı, soyulan dış köşe, üstü açık yüz (T_ES_*_Kir, a9_es_kir.py). Doku: kabartma, pürüz, metal (T_ES_*_KP), ince ayrıntı (T_ES_Ince).
# Asıl varlıklara yazılmaz: M_KB_* eski oyunda olduğu gibi kalır.
KY=KE+'Yuzey/';ESM={};LINC=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;YF=unreal.CustomMaterialOutputType.CMOT_FLOAT1;YF2=unreal.CustomMaterialOutputType.CMOT_FLOAT2
def ydoku(ad,boy,sar=True):
    t=iceri(KY+ad+'.png','EskiSehir/Yuzey',ad);a_=unreal.TextureAddress.TA_WRAP if sar else unreal.TextureAddress.TA_CLAMP
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=boy,address_x=a_,address_y=a_).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);return t
ATL=dict(CarsiA='Carsi',CarsiB='Carsi',CarsiC='Carsi',Kafe='Kose',Tugla='Kose',Sinema='Kose',Kose='Kose',Bakkal='Bina',Lokanta='Bina',Tamir='Bina',Benzin='Bina',DukA='Bina',DukB='Bina',Motel='Motel',MotelTabela='Motel',Kilise='Kamu',Okul='Kamu',Klinik='Kamu',Itfaiye='Kamu',EvA='Evler',EvB='Evler',EvC='Evler',EvD='Evler')
KPT={k:ydoku('T_ES_%s_KP'%k,4096) for k in sorted(set(ATL.values()))};INCE=ydoku('T_ES_Ince',1024)
def yuzey(ad):
    isik=ESK+'Textures/T_KB_%s_Isik'%ad;pis=eal.does_asset_exist(isik)
    if not os.path.exists(KY+'T_ES_%s_Kir.png'%ad): R['hata'].append('kir pismedi '+ad);return None
    m=MatF('M_ES_'+ad,'EskiSehir/Yuzey',two_sided=True,used_with_instanced_static_meshes=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');vn=m.n('VertexNormalWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition');u1=m.n('TextureCoordinate',coordinate_index=1)
    s=m.n('TextureSample',texture=eal.load_asset(ESK+'Textures/T_KB_'+ATL[ad]));kp=m.n('TextureSample',texture=KPT[ATL[ad]],sampler_type=LINC);kr=m.n('TextureSample',texture=ydoku('T_ES_%s_Kir'%ad,1024,False),sampler_type=LINC);mel.connect_material_expressions(u1,'',kr,'UVs')
    if pis: l2=m.n('TextureSample',texture=eal.load_asset(isik),sampler_type=LINC);mel.connect_material_expressions(u1,'',l2,'UVs');L2=(l2,'RGBA')
    else: L2=m.h('return float4(.78,.60,0.,1.);',unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    D_=[]
    for b in(1.9,.47):
        u=m.h('float3 n=abs(vn);return (n.z>.7?wp.xy:n.x>n.y?float2(wp.y,-wp.z):float2(wp.x,-wp.z))/%.1f;'%(b*100.),YF2,wp=wp,vn=vn);x=m.n('TextureSample',texture=INCE,sampler_type=LINC,sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS);mel.connect_material_expressions(u,'',x,'UVs');D_.append((x,'RGBA'))
    G_=dict(s=(s,'RGBA'),kp=(kp,'RGBA'),kr=(kr,'RGBA'),d1=D_[0],d2=D_[1])
    # maskeler: x çıplak sac/tuğla  y pas  z kir  w ıslak akıntı
    mk=m.h('''float cm=step(s.a,.20);float me=step(.20,s.a)*step(s.a,.77);float dik=1.-smoothstep(.45,.75,abs(vn.z));
float ks=kr.r*1.25+(d2.b-.5)*.9+(d1.b-.5)*.5;float so=smoothstep(.42,.60,ks)*step(.03,kr.r);so=max(so,me*smoothstep(.90,.96,d1.b*.75+d2.b*.25)*.9);
float ps=me*saturate(max(smoothstep(.22,.42,ks)*step(.03,kr.r)-so*.75,smoothstep(.82,.92,d1.b*.75+d2.b*.25)-so*.8));
float ya=saturate((60.-lp.z)/60.);float ki=saturate((1.-kr.g)*1.5*(.45+.75*d1.b))+dik*ya*ya*(.35+.9*d1.b)+saturate((22.-lp.z)/22.)*dik*.5;
float ak=dik*kr.b*smoothstep(.58,.92,d1.a)*(.35+.65*smoothstep(.35,.75,d2.a));
return float4(so,ps,saturate(ki),saturate(ak))*(1.-cm);''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,vn=vn,lp=lp,**G_)
    c=m.h('''float cm=step(s.a,.20);float me=step(.20,s.a)*step(s.a,.77);float3 c0=s.rgb*(1.+(d1.b-.5)*.16+(d2.b-.5)*.10);
c0=lerp(c0,me>.5?float3(.40,.40,.39)*(.8+.4*d2.b):c0*.35+float3(.33,.255,.19)*(.7+.5*d2.b),mk.x);
c0=lerp(c0,lerp(float3(.20,.075,.028),float3(.085,.035,.018),d2.b)*(.75+.5*d1.a),mk.y*.92);
c0*=lerp(float3(1.,1.,1.),me>.5?float3(.66,.50,.38):float3(.62,.58,.50),mk.w*.75);
c0=lerp(c0,c0*float3(.40,.36,.30)+float3(.030,.024,.016),mk.z*.72);return lerp(c0,s.rgb,cm);''',mk=(mk,'') if not isinstance(mk,tuple) else mk,**G_)
    m.cik(m.h('''float cm=step(s.a,.20);float uz=saturate(1.-length(wp-cam)/2600.);float2 n=(kp.xy*2.-1.)*1.05;n+=((d1.xy*2.-1.)*.55+(d2.xy*2.-1.)*.75*uz)*(1.-cm)*(.55+.9*mk.y+.4*mk.z);return normalize(float3(n,1.));''',wp=wp,cam=cam,mk=mk,**G_),'MP_NORMAL')
    met=m.h('return saturate(kp.a*.0+step(.20,s.a)*step(s.a,.77)*mk.x);',YF,mk=mk,**G_);pu=m.h('float cm=step(s.a,.20);float me=step(.20,s.a)*step(s.a,.77);float r=kp.z+(d2.b-.5)*.16;r=lerp(r,me>.5?.36:.92,mk.x);r=lerp(r,.88,mk.y);r=lerp(r,.95,mk.z*.7);r-=mk.w*.10;return lerp(clamp(r,.16,1.),.06+.10*d1.a,cm);',YF,mk=mk,**G_)
    m.cik(met,'MP_METALLIC');m.cik(pu,'MP_ROUGHNESS');m.cik(m.h('return step(s.a,.20)>.5?.5:lerp(.32,.12,mk.z);',YF,mk=mk,**G_),'MP_SPECULAR')
    isikla(m,c,wp,cam,nw,yan='''float cm=step(s.a,.20);float2 pi_=l2.rg*l2.rg;am=float3(ga.x,ga.y,ga.z)*pi_.r*(1.05+.35*(dot(nw,vn)-1.)+.18*nw.z)+float3(za.x,za.y,za.z)*pi_.g*1.25*(1.-.3*nw.z);am*=lerp(.30,1.,kr.g);
float3 V=normalize(v_);float3 r3=reflect(V,nw);float F=lerp(.04,.60,met)+(1.-lerp(.04,.60,met))*pow(1.-saturate(dot(-V,nw)),5.);float pz=saturate(1.-pu*1.15);float3 r4=normalize(float3(r3.xy,max(r3.z,.02)));float3 gk=lt.SampleLevel(sm,H.uv(r4),0.);gk=lerp(float3(za.x,za.y,za.z)*.5,gk,smoothstep(-.10,.06,r3.z));
yan_=gk*F*pz*pz*lerp(.25,1.,kr.g)*sqrt(saturate(pi_.r*1.2))*lerp(float3(1.,1.,1.),c,met*.8);yan_+=c*float3(3.2,2.2,1.15)*cm*smoothstep(.25,.75,ev.z);am*=1.-met*.75;''',s=(s,'RGBA'),l2=L2,kr=(kr,'RGBA'),vn=vn,met=met,pu=pu);m.bit();eal.save_loaded_asset(m.m,False);return m.m
@adim('Bina yüzeyleri')
def _():
    for ad in ATL:
        try: ESM['M_KB_'+ad]=yuzey(ad)
        except Exception: R['hata'].append('yuzey %s %s'%(ad,traceback.format_exc()[-700:]))
    R['yuzey']=sorted(k for k,v in ESM.items() if v)
