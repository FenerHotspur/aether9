# Sahibin altın folyosu ortak folyo malzemesine: iniş aracı, deney kutuları, dronlar, istasyon (M_EX_Folyo'yu kullanan her şey). Geri alma: a9_ex_kur.py. Rapor: Saved/A9_YZ_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
G='/Game/Aether9/Production/'
def kaydet(): json.dump(R,open(P+'Saved/A9_YZ_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec(open(P+'Tools/a9_yuzey_kur.py',encoding='utf-8').read())
@adim('Folyo')
def _():
    global G
    yuzey_doku('altin_folyo2',1024);G='/Game/Aether9/Expedition/' if eal.does_asset_exist('/Game/Aether9/Expedition/Materials/M_EX_Folyo') else G
    yol=[a for a in eal.list_assets('/Game/Aether9',True) if a.split('.')[-1]=='M_EX_Folyo'];R['yol']=yol;G=yol[0].split('Materials/')[0]
    m=Mat('M_EX_Folyo','Materials',tangent_space_normal=False);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS')
    c=ornek(m,T['altin_folyo2C'],'100.',lp,vn,lin=False);n=ornek(m,T['altin_folyo2N'],'100.',lp,vn,lin=True);m.cik(normal(m,vn,a=(n,1.1)),'MP_NORMAL')
    m.cik(m.h('return saturate(pow(c.rgb,.80)*float3(1.25,1.12,.90));',c=c),'MP_BASE_COLOR');m.cik(m.n('Constant',r=1.),'MP_METALLIC');m.cik(m.h('return clamp(c.a*.9,.16,.7);',M1,c=c),'MP_ROUGHNESS');m.cik(m.h('return n.b;',M1,n=n),'MP_AMBIENT_OCCLUSION');m.bit()
@adim('Rampa ve kule')
def _():
    global G
    for n_ in('etiketler','kule_izleri'):                               # tek sayfa resimler (döşenmez)
        x=iceri(P+'Kaynak_Varliklar/Yuzey/Asil/%s.jpg'%n_,'Textures','T_YZ_'+n_)
        for k_,v_ in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=2048).items(): x.set_editor_property(k_,v_)
        eal.save_loaded_asset(x);T[n_]=x
    [yuzey_doku(n,1024) for n in('kule_celigi','rampa_celigi','yanik_beton','eski_beton','galvaniz')];S=open(P+'Tools/a9_ex_kur.py',encoding='utf-8').read()
    zem=S.split("dunya('M_ED_Zemin',r'''")[1].split("'''")[0];pas=S.split("pas='")[1].split("'\n")[0]
    H={k:v for k,v in globals().items()};exec(S.split("@adim('Dunya malzemeleri')")[0],H);G=H['G'];SLC=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR
    Mat_,GUR_,HAVA_=H['Mat'],H['GUR'],H['HAVA']
    def dunya2(ad,kod,dk,metal,puruz,dk2=None,two=False):                     # a9_ex_kur.dunya ile aynı; ek olarak doku girişi
        m=Mat_(ad,'Materials',two_sided=two);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate')
        k=m.h(GUR_+kod,lp=lp,nw=nw,uv=uv,wp=wp,cam=cam,Y=m.n('TextureObject',texture=dk,sampler_type=SLC),Y2=m.n('TextureObject',texture=dk2 or dk,sampler_type=SLC))
        m.cik(m.h(HAVA_+'return c*T;',c=k,wp=wp,cam=cam,nw=nw),'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR_+'return '+puruz+';',M1,lp=lp),'MP_ROUGHNESS')
        m.cik(m.h(H['ISK']+HAVA_+H['SAF'](acik=1)+'float3 e=((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x; return e;',c=k,wp=wp,cam=cam,nw=nw,mp=H['ISM']),'MP_EMISSIVE_COLOR');m.bit()
    SG='SampleGrad(View.MaterialTextureBilinearWrapedSampler,'
    a,b=zem.rsplit('return c;',1)                          # yanık beton yalnız alevin vurduğu yerde (merkezden 9-30 m), kıyısı dağınık
    dunya2('M_ED_Zemin',a+'{float2 pa=float2(p.x,abs(p.y));float td=length((pa-float2(278.,350.))/float2(1.25,1.));float2 A=float2(196.,228.),D=float2(62.,96.);float sy=length(pa-A-D*saturate(dot(pa-A,D)/dot(D,D)));float tr=max(abs(p.x+360.)-21.,abs(p.y+190.)-15.);float ck=max(1.-smoothstep(50.,53.,td+3.*(n1-.5)),1.-smoothstep(0.,1.5,tr));c=lerp(c,float3(.40,.375,.32)*(.62+.62*n3)*(.8+.4*n2),ck*(1.-bt));c=lerp(c,float3(.075,.075,.072)*(.7+.5*n2),(1.-smoothstep(3.4,4.,sy))*(1.-bt));}float3 eb=Y2.'+SG+'p/4.2,ddx(p)/4.2,ddy(p)/4.2).rgb*lerp(.75,1.25,Y2.'+SG+'p.yx/17.+.2,ddx(p.yx)/17.,ddy(p.yx)/17.).g*2.);c=lerp(c,eb*(1.-.45*dz)*lerp(.45,1.,smoothstep(8.,62.,length(p*float2(.55,1.2))+18.*(n1-.5))),bt*.85);float ye=bt*(1.-smoothstep(9.,30.,length(p*float2(.55,1.2))+16.*(n1-.5)+5.*(n2-.5)));float3 yb=Y.'+SG+'p/2.6,ddx(p)/2.6,ddy(p)/2.6).rgb;float3 yc=Y.'+SG+'p.yx/7.3+.37,ddx(p.yx)/7.3,ddy(p.yx)/7.3).rgb;c=lerp(c,yb*(.55+2.2*yc.g)*.80,ye*.92);return c;',T['yanik_betonC'],0.,'.55+.35*q.n(lp*.01)',T['eski_betonC'])
    # Kule çeliği: 8 m'lik levha düzeni (Tools/a9_rampa_doku.py) + yakında sahibin pas dokusunun parlaklığı. Taban=1: dev gövde, takviye kaburgaları ve egzoz isi (yalnız SM_ED_Kule).
    for e_ in 'CN': x=T['rampa_celigi'+e_];x.set_editor_property('max_texture_size',2048);eal.save_loaded_asset(x)
    m=Mat_('M_ED_Kule','Materials',tangent_space_normal=False);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');TB=m.sp('Taban',0.);LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    KB='float3 ab_=abs(nw);bool yan=_x||_y;float rr=frac(uk.x/230.)*230.;float kab=(max(ab_.x,max(ab_.y,ab_.z))>.995&&lp.z<1700.&&yan)?Taban:0.;float kf_=saturate(1.-length(float2(gx.x,gy.x))/14.);float ic=rr<13.?kab*kf_:0.;'
    k=m.h(GUR_+EK.replace('uv','uk')+KB+'float3 c=Y.'+SG+'uk/800.,gx/800.,gy/800.).rgb;float3 o=Y2.'+SG+'uk/62.+.3,gx/62.,gy/62.).rgb;float uz=length(wp-cam);float yk=1.-smoothstep(300.,3500.,uz);const float3 LM=float3(.33,.45,.22);float2 s2=float2(lp.x+lp.y,lp.x-lp.y);c*=.70+.62*q.b(lp*.0011);c*=lerp(1.,clamp(dot(o,LM)/.17,.52,1.42),.85*yk);c=lerp(c,dot(c,LM)*float3(1.75,1.20,.98),smoothstep(.5,.9,nw.z)*.55);c*=1.-.42*smoothstep(.3,.9,-nw.z);float ak=smoothstep(.52,.86,q.n(float3(s2*.006,lp.z*.0007))*.7+q.n(float3(s2*.03,lp.z*.002))*.3);c*=lerp(1.,float3(.50,.44,.40),ak*.85);c=lerp(c,dot(c,LM)*float3(1.42,1.02,.88),.36);if(Taban>.5){float go=rr>=13.?(exp(-(rr-13.)/9.)+.6*exp(-(230.-rr)/5.))*kab*kf_:0.;c*=1.-.42*go;c=lerp(c,c*float3(1.22,1.16,1.12),ic);float ye=exp(-max(lp.z-1300.,0.)/1500.)*exp(-length(lp.xy)/2600.)*smoothstep(.25,.7,q.b(lp*.004+3.));c=lerp(c,float3(.030,.022,.018),saturate(ye*1.5)*.85);}return c*lerp(float3(1.62,1.42,1.36),1.,Safak.x);',mp=('Safak',),lp=lp,nw=nw,wp=wp,cam=cam,Taban=TB,Y=m.n('TextureObject',texture=T['rampa_celigiC'],sampler_type=SLC),Y2=m.n('TextureObject',texture=T['kule_celigiC'],sampler_type=SLC))
    nn=m.h(EK.replace('uv','uk')+KB+'float2 t=(W.'+SG+'uk/800.,gx/800.,gy/800.).rg*2.-1.)*1.2;t.x+=rr<2.5?-.8*ic:(rr>10.5&&rr<13.?.8*ic:0.);{float yk=1.-smoothstep(250.,1500.,length(wp-cam));t+=(W2.'+SG+'uk/62.+.3,gx/62.,gy/62.).rg*2.-1.)*1.5*yk;}t.y=-t.y;float3 d=_x?float3(0.,t.x,t.y):_y?float3(t.x,0.,t.y):float3(t.x,t.y,0.);return normalize(normalize(nw)+d);',lp=lp,nw=nw,wp=wp,cam=cam,Taban=TB,W=m.n('TextureObject',texture=T['rampa_celigiN'],sampler_type=LIN),W2=m.n('TextureObject',texture=T['kule_celigiN'],sampler_type=LIN))
    m.cik(nn,'MP_NORMAL');m.cik(m.h(HAVA_+'return c*T;',c=k,wp=wp,cam=cam,nw=nn),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.0),'MP_METALLIC');m.cik(m.h(EK.replace('uv','uk')+'return Y.'+SG+'uk/800.,gx/800.,gy/800.).a;',M1,lp=lp,nw=nw,Y=m.n('TextureObject',texture=T['rampa_celigiC'],sampler_type=SLC)),'MP_ROUGHNESS')
    m.cik(m.h(H['ISK']+HAVA_+H['SAF'](acik=1)+'float3 e=((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x; return e;',c=k,wp=wp,cam=cam,nw=nn,mp=H['ISM']),'MP_EMISSIVE_COLOR');m.bit()
    ta=H['mi']('MI_ED_KuleTaban','Materials',m.m);mel.set_material_instance_scalar_parameter_value(ta,'Taban',1.);mel.update_material_instance(ta);eal.save_loaded_asset(ta)
    R['taban']=0;TABAN_=ta
    x=eal.load_asset('/Game/Aether9/EarthSide/Meshes/SM_ED_Kule')
    for i_,q_ in enumerate(x.get_editor_property('static_materials')):
        if str(q_.get_editor_property('imported_material_slot_name')).split('.')[0]=='ED_Kule': x.set_material(i_,ta);R['taban']+=1
    eal.save_loaded_asset(x)
    dunya2('M_ED_KuleKorkuluk',EK.replace('uv','uk')+'float3 t=Y.'+SG+'uk/15.,gx/15.,gy/15.).rgb;float3 g2=Y.'+SG+'uk.yx/41.+.3,gx.yx/41.,gy.yx/41.).rgb;const float3 LM=float3(.3,.59,.11);float l=dot(t,LM)*.7+dot(g2,LM)*.3;float uz=length(wp-cam);float yk=1.-smoothstep(150.,900.,uz);
float3 c=float3(.300,.310,.315)*(1.+(l/.30-1.)*.26*yk);float ak=smoothstep(.45,.85,q.n(float3((lp.x+lp.y)*.09,(lp.x-lp.y)*.09,lp.z*.006)));c=lerp(c,float3(.43,.43,.41),ak*.35*q.b(lp*.02));float ps=smoothstep(.72,.92,q.n(lp*.05+7.))*smoothstep(.4,.7,q.n(lp*.4));c=lerp(c,float3(.17,.075,.032),ps*.8);return c*(.80+.35*q.n(lp*.02));',T['galvanizC'],.45,'.42+.25*q.n(lp*.15)',two=True)
    # Yürüyüş parçaları (Tools/a9_ks_mesh.py)
    [yuzey_doku(n,1024) for n in('kapitone','boyali_panel','kokpit_boya','fircali_aluminyum','buzlu_metal')];BM=unreal.BlendMode
    ED_K='/Game/Aether9/EarthSide/';KP=lambda b,k,x='':EK.replace('uv','uk')+'float3 t=Y.'+SG+'uk/%s,gx/%s,gy/%s).rgb;%sreturn %s;'%(b,b,b,x,k)
    dunya2('M_ED_BuzBoru',KP('46.','(t*float3(.92,.97,1.03)+.05)*lerp(.62,1.,smoothstep(.30,.62,q.b(lp*.035)))*lerp(.80,1.,saturate(nw.z*.5+.5))'),T['buzlu_metalC'],0.,'.55')
    dunya2('M_ED_Etiket','return Y.Sample(View.MaterialTextureBilinearClampedSampler,uv).rgb*.85;',T['etiketler'],0.,'.45')
    # oda içi: gök ve projektör girmez; tavan panellerinin dolgusu sabittir
    x=iceri(P+'Kaynak_Varliklar/EarthSide/Yuruyus/T_KS_Isik.png','Textures','T_KS_Isik')          # önceden hesaplanmış ışık (a9_ks_pisir.py): karekök, aralık 3
    for k_,v_ in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k_,v_)
    eal.save_loaded_asset(x);LMT=x
    # Yaşanmış oda: dipte ve tavanda kir, sararma, leke, dökülen boya (altı çıplak metal, kıyısı koyu), zeminde yürüme izi. z: oda tabanından cm.
    ESK='float z=lp.z-70.;float ku=q.b(lp*.012)*.6+q.n(lp*.07)*.4;float alt=exp(-max(z,0.)/20.),ust=exp(-max(242.-z,0.)/14.);bool yer=nw.z>.7&&z<8.;c*=float3(1.,.955,.85);float kr=saturate(alt*(.45+.7*ku)+ust*.30*ku*2.+smoothstep(.50,.78,ku)*.42);c*=lerp(1.,float3(.50,.41,.30),yer?0.:kr);float ak=q.n(float3(dot(lp.xy,float2(.13,.17)),z*.006,3.));c*=lerp(1.,float3(.74,.64,.50),yer?0.:smoothstep(.66,.86,ak)*.6);float so=q.b(lp*.021+9.)*.75+q.n(lp*.16)*.25+(yer?.02:alt*.10);float sk=smoothstep(.655,.675,so),se=smoothstep(.630,.655,so)*(1.-sk);c=lerp(c*(1.-.45*se),float3(.30,.295,.28)*(.7+.5*q.n(lp*.3)),sk*Soy);if(yer){float yo=q.b(lp*.03);float ci=smoothstep(.80,.90,q.n(float3(lp.x*.05+lp.y*.9,lp.y*.05,2.)))+smoothstep(.83,.92,q.n(float3(lp.x*.7-lp.y*.3,lp.x*.04,7.)));c*=lerp(.55,1.12,smoothstep(.30,.68,yo));c=lerp(c,float3(.33,.32,.29),ci*.28);}'
    def oda(ad,kod,dk,metal,puruz,ek='',two=True,nor=None,soy=0.,esk=1):
        m=Mat_(ad,'Materials',two_sided=two,tangent_space_normal=nor is None);lp=m.n('LocalPosition');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1)
        k=m.h(GUR_+kod.rsplit('return ',1)[0]+'float3 c='+kod.rsplit('return ',1)[1]+(ESK if esk else '')+'return c;',lp=lp,nw=nw,uv=uv,Soy=m.sp('Soy',soy),Y=m.n('TextureObject',texture=dk,sampler_type=SLC));m.cik(k,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR_+'return saturate(%s+.22*(q.b(lp*.02)-.5)+.10*q.n(lp*.4));'%puruz,M1,lp=lp),'MP_ROUGHNESS')
        g=None
        if nor: g=ornek(m,T[nor+'N'],'100.',lp,nw,lin=True);m.cik(normal(m,nw,a=(g,1.3)),'MP_NORMAL')
        isik=m.n('TextureObject',texture=LMT,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        gir=dict(c=k,nw=nw,uv=uv,u1=u1,L=isik,mp=('Nit',));rel=''
        if g is not None: gir['g']=g;rel='c*=lerp(.62,1.,g.b)*(1.+(g.r-.5)*.35+(g.g-.5)*.35);'
        m.cik(m.h(rel+'float3 l=L.Sample(View.MaterialTextureBilinearClampedSampler,u1).rgb;l=l*l*3.;float3 e=c*l;%sreturn e*Nit.x;'%ek,**gir),'MP_EMISSIVE_COLOR');m.bit()
    oda('M_ED_Kapitone',KP('100.','t*.95'),T['kapitoneC'],0.,.72,nor='kapitone');oda('M_ED_Panel',KP('120.','t'),T['boyali_panelC'],0.,.42,nor='boyali_panel',soy=1.);oda('M_ED_Doseme',KP('100.','t*.62'),T['kokpit_boyaC'],0.,.48,nor='kokpit_boya',soy=.8);oda('M_ED_Aluminyum',KP('80.','t*.95'),T['fircali_aluminyumC'],.8,.34,nor='fircali_aluminyum')
    oda('M_ED_LambaBeyaz','return float3(.8,.8,.8);',T['kapitoneC'],0.,.4,'e+=float3(.92,.97,1.)*1.9;',esk=0);oda('M_ED_Korukk','return float3(.30,.28,.25)*(.7+.4*q.n(lp*.1));',T['kapitoneC'],0.,.85)
    oda('M_ED_Kabin','return float3(.02,.02,.02);',T['kapitoneC'],0.,.6,'float2 d=uv-.5;float r=length(d)*2.;float gg=step(.92,frac(uv.x*7.))*step(frac(uv.y*5.+floor(uv.x*7.)*.37),.35);e+=float3(1.,.62,.30)*(.34*(1.-r*r*.7)+.9*gg*(1.-r));',esk=0)
    # ızgara ve tel örgü: uzakta kapanır, titremez
    for ad,mk,rk in(('M_ED_Izgara','float2 g=abs(frac(lp.xy/float2(3.,10.))-.5)*2.;float2 w=fwidth(lp.xy/float2(3.,10.));float a=max(step(.68,g.x),step(.84,g.y));return lerp(a,1.,step(.55,max(w.x,w.y)));','t*lerp(1.,.42,smoothstep(.2,.6,max(fwidth(lp.x/3.),fwidth(lp.y/10.))))'),('M_ED_Tel','float2 q=float2(lp.x+lp.y,lp.z);float2 u=float2(q.x+q.y,q.x-q.y)/5.;float2 g=abs(frac(u)-.5)*2.;float2 w=fwidth(u);return lerp(step(.87,max(g.x,g.y)),step(.5,frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584))))+.25)*0.+.0,step(.6,max(w.x,w.y)));','t*.6')):
        m=Mat_(ad,'Materials',two_sided=True,blend_mode=BM.BLEND_MASKED);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS')
        k=m.h(KP('46.',rk),lp=lp,nw=nw,Y=m.n('TextureObject',texture=T['galvanizC'],sampler_type=SLC));m.cik(k,'MP_BASE_COLOR');m.cik(m.n('Constant',r=.5),'MP_METALLIC');m.cik(m.n('Constant',r=.5),'MP_ROUGHNESS');m.cik(m.h(mk,M1,lp=lp),'MP_OPACITY_MASK')
        m.cik(m.h(H['ISK']+HAVA_+H['SAF'](acik=1)+'return ((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,nw=nw,mp=H['ISM']),'MP_EMISSIVE_COLOR');m.bit()
    # tavan teli yataydır: aynı örgü, xy düzleminde
    m=Mat_('M_ED_TelTavan','Materials',two_sided=True,blend_mode=BM.BLEND_MASKED);lp=m.n('LocalPosition');m.cik(m.n('Constant3Vector',constant=unreal.LinearColor(.12,.12,.12,1)),'MP_BASE_COLOR');m.cik(m.h('float2 g=abs(frac(lp.xy/9.)-.5)*2.;return step(.93,max(g.x,g.y));',M1,lp=lp),'MP_OPACITY_MASK');m.bit()
    yuzey_doku('eski_boya',1024);AKT='float ak=q.n(float3(dot(lp.xy,float2(.11,.13)),lp.z*.005,3.));float ku=q.b(lp*.01);'
    dunya2('M_ED_OdaDis',KP('140.','t*float3(1.,.96,.88)*lerp(1.,.55,smoothstep(.55,.82,ak)*.7)*(.72+.45*ku)',AKT),T['eski_boyaC'],0.,'.6')
    for ad_,rk_,me_ in(('M_ED_Gri','lerp(.30,t,.55)*(.66+.45*ku)*lerp(1.,.55,smoothstep(.6,.85,ak)*.6)',.45),):
        dunya2('M_ED_GriYakin',KP('19.',rk_,AKT),T['galvanizC'],me_,'.5')
    # izler: beyaz zeminli resim, altındaki yüzeyi çarpar
    m=Mat_('M_ED_Iz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=BM.BLEND_MODULATE);uv=m.n('TextureCoordinate')
    m.cik(m.h('float3 t=Y.Sample(View.MaterialTextureBilinearClampedSampler,uv).rgb;t=lerp(t,1.,smoothstep(.90,.985,min(t.r,min(t.g,t.b))));return lerp(1.,t,.62);',uv=uv,Y=m.n('TextureObject',texture=T['kule_izleri'],sampler_type=SLC)),'MP_EMISSIVE_COLOR');m.bit()
    exec('def modeller('+S.split('def modeller(')[1].split('@adim(')[0],H);H['modeller'](P+'Kaynak_Varliklar/EarthSide/Yuruyus/','M_','ED_')
    R['mesh']=H['R']['mesh']
    x=eal.load_asset(ED_K+'Meshes/SM_KS_Kule')
    for i_,q_ in enumerate(x.get_editor_property('static_materials')):
        if str(q_.get_editor_property('imported_material_slot_name')).split('.')[0]=='ED_Kule': x.set_material(i_,TABAN_)
    eal.save_loaded_asset(x)
    for ad_ in('SM_KS_Kol','SM_KS_Rampa','SM_KS_Kabin'):               # yakından görülen parçalar: eskimiş boya ve galvaniz
        x=eal.load_asset(ED_K+'Meshes/'+ad_)
        for i,q_ in enumerate(x.get_editor_property('static_materials')):
            k_=str(q_.get_editor_property('imported_material_slot_name')).split('.')[0];yn={'ED_Beyaz':'M_ED_OdaDis','ED_Gri':'M_ED_GriYakin'}.get(k_)
            if yn: x.set_material(i,eal.load_asset(ED_K+'Materials/'+yn))
        eal.save_loaded_asset(x)
    R['hata']+=H['R']['hata'] if H['R'] is not R else []
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
