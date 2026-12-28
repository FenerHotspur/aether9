# ELDE TUTULAN EŞYANIN MALZEMESİ, her oda için: eşya çiftliğin doku sayfasını kullanır, ışığını bulunduğu odanın yansıma küresinden alır -> M_<KOD>_El
# Kurucuların içinden çalışır (a9_cv_kur, a9_lh_kur, a9_ba_kur, a9_hg_kur): exec(...);el_mal('BA',BY_AYRI['Bay3']). Oyunda A9House::Dress adıyla bulur; yerler Content/Data/Florida/esya_<KOD>.json
def el_mal(kod,B9,ad9=None,yer9=None,dk9=None):      # ad9, yer9, dk9: kendi doku sayfası olan nesne (Ay hazırlık panosu)
    global b_
    # odanın malzemesinin kopyası; tek fark: ışık haritası yerine odanın yansıma küresinin en yumuşak basamağından, yüzün baktığı yönden okunan ışık. Eşya nereye giderse oranın yönlü ışığını alır.
    FY='Kasaba/'+B9['klasor'];Y=B9['yansi'];b_=_k[_k.index('    def ic_mal2('):_k.index("    MEV=ic_mal('M_YE_Esya'")]
    i=b_.index("L=m.h('''float w,h;");j=b_.index("La=m.h('return x.a;'")
    Y_="""float2 c=float2(.5-atan2(q.y,abs(q.x)+abs(q.y)<1e-4?1e-3:q.x)*.15915494,acos(clamp(q.z,-1.,1.))*.31830989);float3 g=t.SampleLevel(tSampler,c,5.5).rgb,l=y.SampleLevel(tSampler,c,5.5).rgb;g=g*g*2.;l=l*l*2.;
float2 d=(wp.xy-ey.xy)*.01;float2 p=float2(d.x*en.x+d.y*en.y,d.x*en.y-d.y*en.x);float ic=step(X0_,p.x)*step(p.x,X1_)*step(Y0_,p.y)*step(p.y,Y1_);float Eg=lerp(1.1+.7*saturate(q.z),dot(g,float3(.3,.59,.11))/.55,ic),El=dot(l,float3(.3,.59,.11))/.55*ic;return float4(pow(max(Eg,1e-5)*2.,.25),0.,0.,pow(max(El,1e-5)*.25,.25));"""
    for a9_,v9_ in zip(("X0_","X1_","Y0_","Y1_"),(Y["kutu"][0]-.2,Y["kutu"][3]+.2,Y["kutu"][1]-.2,Y["kutu"][4]+.2)): Y_=Y_.replace(a9_,"%g"%v9_)
    yeni="wp9=m.n('WorldPosition');vg9=m.n('VertexNormalWS');vq=lambda ad,v=(0.,0.,0.,0.):m.n('VectorParameter',parameter_name=ad,default_value=unreal.LinearColor(*v));ey9,en9=vq('EvYer'),vq('EvYon',(1.,0.,0.,0.));q9=m.h('float3 n=normalize(v);return float3(n.x*en.x+n.y*en.y,n.x*en.y-n.y*en.x,n.z);',unreal.CustomMaterialOutputType.CMOT_FLOAT3,v=vg9,en=en9);L=m.h(%r,unreal.CustomMaterialOutputType.CMOT_FLOAT4,t=m.n('TextureObject',texture=D2['YansiGun'],sampler_type=LIN),y=m.n('TextureObject',texture=D2['YansiLamba'],sampler_type=LIN),q=q9,wp=wp9,ey=ey9,en=en9);"%Y_
    b_=(b_[:i]+yeni+b_[j:]).replace('def ic_mal2(','def ic_mal_el(');exec('if 1:\n'+b_,globals())
    D2={k:unreal.load_asset((G+yer9+'/'+dk9+k if dk9 else G+'Kasaba/Ciftlik/T_CV_'+k) if k in('Esya','Kabart') else G+FY+'/T_%s_'%kod+k) for k in('Esya','Kabart','Isik','YansiGun','YansiLamba')};assert all(D2.values()),D2
    return ic_mal_el(ad9 or 'M_%s_El'%kod,yer9 or FY,D2,Y.get('la','l0'),'float bz=0.;float fr=0.;'+Y.get('ek',''),Y['kutu'],Y['yer'],Y.get('asin',''),Y.get('kabart',1.),Y.get('mat',0.))
