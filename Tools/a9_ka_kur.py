# Kokpit kaplaması, yaşlandırılmış: M_A9_Apollo_Boya'nın aynı parametreli yeni eşi (M_A9_Apollo_Yasli) + modelden hesaplanan aşınma haritası.
# Harita (Tools/isik/asinma.py): R el değmesi, G kuytu, B dışbükey kenar. Örneklerin yalnız EBEVEYNİ değişir; değerler, model, UV, yazı, harita dosyası aynı.
# Rapor: Saved/A9_KA_Kur.json   Geri al: bu betiği A9_KA_GERI=1 ile çalıştır (Tools/a9_ka_geri.py).
import unreal,json,os,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[],'ornek':[]};mel=unreal.MaterialEditingLibrary;eal=unreal.EditorAssetLibrary;at=unreal.AssetToolsHelpers.get_asset_tools()
D='/Game/_Project/Cockpit/Apollo/';ST=unreal.MaterialSamplerType;MP=unreal.MaterialProperty;LC=unreal.LinearColor
AD=['MI_A9_Apollo_Panel','MI_A9_Apollo_Panel_DSKY','MI_A9_Apollo_Alu','MI_A9_Apollo_Siyah','MI_A9_Apollo_Koyu']
try:
    if globals().get('GERI') or os.environ.get('A9_KA_GERI'):
        e=eal.load_asset(D+'M_A9_Apollo_Boya')
        for n in AD: i=eal.load_asset(D+n);mel.set_material_instance_parent(i,e);mel.update_material_instance(i);R['ornek'].append([n,'eski',eal.save_loaded_asset(i)])
    else:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/07_Dokular/Apollo/T_A9_Kokpit_Asinma.png',destination_path=D[:-1],automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);W=eal.load_asset(D+'T_A9_Kokpit_Asinma')
        for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,filter=unreal.TextureFilter.TF_BILINEAR).items(): W.set_editor_property(k,v)
        eal.save_loaded_asset(W);T={n:eal.load_asset(D+n) for n in('T_A9_Apollo_Boya_N','T_A9_Apollo_Boya_M')}
        y=D+'M_A9_Apollo_Yasli';m=eal.load_asset(y) if eal.does_asset_exist(y) else at.create_asset('M_A9_Apollo_Yasli',D[:-1],unreal.Material,unreal.MaterialFactoryNew());mel.delete_all_material_expressions(m);Y=[0]
        def e(c,**k):
            Y[0]+=130;x=mel.create_material_expression(m,getattr(unreal,'MaterialExpression'+c),-1100,Y[0])
            for a,b in k.items(): x.set_editor_property(a,b)
            return x
        S=lambda n,v:e('ScalarParameter',parameter_name=n,default_value=v);V=lambda n,*c:e('VectorParameter',parameter_name=n,default_value=LC(*c,1))
        X=lambda n,t,s:e('TextureObjectParameter',parameter_name=n,texture=t,sampler_type=s)
        g=dict(uv=e('TextureCoordinate'),lp=e('LocalPosition'),DetailTiling=S('DetailTiling',5.),MaskTiling=S('MaskTiling',.5),WearAmount=S('WearAmount',.40),MottleAmount=S('MottleAmount',.12),PaintColor=V('PaintColor',.38,.375,.355),BareMetal=V('BareMetal',.40,.40,.385),RoughBase=S('RoughBase',.62),RoughGrain=S('RoughGrain',.10),RoughMottle=S('RoughMottle',.10),HandlingPolish=S('HandlingPolish',.20),ScuffRough=S('ScuffRough',.12),BareRough=S('BareRough',.45),BaseMetallic=S('BaseMetallic',0.),BareMetallic=S('BareMetallic',.85),NormalStrength=S('NormalStrength',1.),Yas=S('Yas',1.),
            MaskTex=X('MaskTex',T['T_A9_Apollo_Boya_M'],ST.SAMPLERTYPE_MASKS),MicroTex=X('MicroTex',T['T_A9_Apollo_Boya_M'],ST.SAMPLERTYPE_MASKS),NormalTex=X('NormalTex',T['T_A9_Apollo_Boya_N'],ST.SAMPLERTYPE_NORMAL),Asinma=X('Asinma',W,ST.SAMPLERTYPE_LINEAR_COLOR))
        c=mel.create_material_expression(m,unreal.MaterialExpressionCustom,-300,0);L=[]
        for k in g: q=unreal.CustomInput();q.set_editor_property('input_name',k);L.append(q)
        c.set_editor_property('inputs',L);c.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3);EK=[]
        for n,o in(('Puruz','CMOT_FLOAT1'),('Metal','CMOT_FLOAT1'),('Yuzey','CMOT_FLOAT3')): q=unreal.CustomOutput();q.set_editor_property('output_name',n);q.set_editor_property('output_type',getattr(unreal.CustomMaterialOutputType,o));EK.append(q)
        c.set_editor_property('additional_outputs',EK)
        c.set_editor_property('code','''struct QQ{float h(float3 p){p=frac(p*.3183099+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(float3 x){float3 i=floor(x),f=frac(x);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);}};QQ q;
float2 ud=uv*DetailTiling,um=uv*MaskTiling;float4 M=MaskTex.Sample(MaskTexSampler,um);float4 U=MicroTex.Sample(MicroTexSampler,ud*.37);float3 N=NormalTex.Sample(NormalTexSampler,ud).rgb;float2 nx=N.rg*2.-1.;N=float3(nx,sqrt(saturate(1.-dot(nx,nx))));
float wo=saturate((M.b-1.+WearAmount)*8.)*saturate(WearAmount*20.);
// aşınma haritası: 100x94x98 voksel, 10x10 dilim
float3 v=clamp((lp-float3(-90.,-112.,340.))/2.4,0.,float3(98.99,92.99,96.99));float z=floor(v.z),f=v.z-z;float2 b0=float2(fmod(z,10.)*100.,floor(z/10.)*94.),b1=float2(fmod(z+1.,10.)*100.,floor((z+1.)/10.)*94.);
float3 w=lerp(Asinma.SampleLevel(AsinmaSampler,(b0+v.xy+.5)/1024.,0.).rgb,Asinma.SampleLevel(AsinmaSampler,(b1+v.xy+.5)/1024.,0.).rgb,f)*Yas;
float bo=1.-BaseMetallic;                                   // 1 boyalı yüzey, 0 çıplak metal
float n1=q.n(lp*.55),n2=q.n(lp*1.9+3.),n3=q.n(lp*6.3+9.),ge=q.n(lp*.055)*.6+q.n(lp*.17+5.)*.4;
float3 c=PaintColor.rgb*(1.+(M.r-.5)*MottleAmount);
c*=lerp(1.,.90+.18*q.h(floor(lp/float3(37.,29.,33.))+.5),bo*.6*Yas);                                  // parçalar aynı gün boyanmamış
c=lerp(c,c*float3(1.,.945,.80),Yas*bo*saturate(ge*.75+saturate((lp.z-505.)/45.)*.35-.12)*.75);        // sararma, tavanda çok
float kir=saturate(w.g*1.15-.10)*(.45+.75*(n1*.6+n2*.4));c=lerp(c,c*float3(.40,.345,.28),saturate(kir)*.78);   // kuytuda toz ve yağ
float el=smoothstep(.10,.55,w.r)*(.35+.9*n1);c=lerp(c,c*float3(.58,.50,.41),saturate(el)*(1.-smoothstep(.72,.95,w.r)*.5)*.62);   // el çevresinde yağlı gölge
float kc=n1*.42+n2*.36+n3*.22;float pu=max(w.b*.50,smoothstep(.60,1.,w.r)*.27)+kc*.70;float cz=step(.10,dot(PaintColor.rgb,1./3.));float as=smoothstep(.752,.764,pu)*bo*cz;float me=smoothstep(.782,.796,pu)*bo*cz;   // pul: önce açık astar, sonra metal; siyah etiketlerde yok
float3 e1=float3(lp.x*.28+lp.y*.31+lp.z*.12,(lp.y-lp.x)*5.,lp.z*5.5+lp.y*1.4),e2=float3(lp.z*.33+lp.x*.1,(lp.x+lp.y*.8)*5.5-lp.z*1.7,lp.y*4.+31.);float iz=max(smoothstep(.83,.90,q.n(e1)),smoothstep(.85,.91,q.n(e2)))*smoothstep(.25,.8,w.r+w.b*.3)*smoothstep(.45,.65,n1)*bo;   // tırnak, eldiven bileziği, klips çiziği
c=lerp(c,float3(.52,.51,.465)*(.85+.25*n3),as);c=lerp(c,c*1.55+.03,iz*.35*(1.-as));me=max(me,wo);c=lerp(c,BareMetal.rgb*(.85+.25*n3),me);
c=lerp(c,c*float3(.70,.66,.60),(1.-bo)*saturate(w.g*.8+el*.35)*(.5+.6*n1));                          // çıplak metal: kuytuda donuk, elde parlak
float r=RoughBase+(U.r-.5)*RoughGrain+(M.r-.5)*RoughMottle-M.g*HandlingPolish+M.a*ScuffRough;r+=kir*.14-smoothstep(.35,.95,w.r)*lerp(.14,.24,bo)*(.5+.6*n1);r=lerp(r,.80,as*(1.-me));
Puruz=clamp(lerp(r,BareRough,me),.12,.96);Metal=lerp(BaseMetallic,BareMetallic,me);Yuzey=normalize(lerp(float3(0.,0.,1.),N,NormalStrength));
return saturate(c);''')
        for k,x in g.items():
            if not mel.connect_material_expressions(x,'',c,k): R['hata'].append('baglanti '+k)
        for o,p in(('return',MP.MP_BASE_COLOR),('Puruz',MP.MP_ROUGHNESS),('Metal',MP.MP_METALLIC),('Yuzey',MP.MP_NORMAL)):
            if not mel.connect_material_property(c,o,p) and not (o=='return' and mel.connect_material_property(c,'',p)): R['hata'].append('cikis '+o)
        mel.connect_material_property(S('Specular',.45),'',MP.MP_SPECULAR);mel.recompile_material(m);R['kayit']=eal.save_loaded_asset(m)
        YAS={'MI_A9_Apollo_Koyu':.8,'MI_A9_Apollo_Siyah':.55}
        if not R['hata']:
            for n in AD:
                i=eal.load_asset(D+n);mel.set_material_instance_parent(i,m);mel.set_material_instance_scalar_parameter_value(i,'Yas',YAS.get(n,1.));mel.update_material_instance(i);R['ornek'].append([n,'yeni',eal.save_loaded_asset(i)])
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_KA_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
