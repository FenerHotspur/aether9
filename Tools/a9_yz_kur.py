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
    [yuzey_doku(n,1024) for n in('kule_celigi','yanik_beton','eski_beton','galvaniz')];S=open(P+'Tools/a9_ex_kur.py',encoding='utf-8').read()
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
    dunya2('M_ED_Zemin',a+'float3 eb=Y2.'+SG+'p/4.2,ddx(p)/4.2,ddy(p)/4.2).rgb*lerp(.75,1.25,Y2.'+SG+'p.yx/17.+.2,ddx(p.yx)/17.,ddy(p.yx)/17.).g*2.);c=lerp(c,eb*(1.-.45*dz)*lerp(.45,1.,smoothstep(8.,62.,length(p*float2(.55,1.2))+18.*(n1-.5))),bt*.85);float ye=bt*(1.-smoothstep(9.,30.,length(p*float2(.55,1.2))+16.*(n1-.5)+5.*(n2-.5)));float3 yb=Y.'+SG+'p/2.6,ddx(p)/2.6,ddy(p)/2.6).rgb;float3 yc=Y.'+SG+'p.yx/7.3+.37,ddx(p.yx)/7.3,ddy(p.yx)/7.3).rgb;c=lerp(c,yb*(.55+2.2*yc.g)*.80,ye*.92);return c;',T['yanik_betonC'],0.,'.55+.35*q.n(lp*.01)',T['eski_betonC'])
    dunya2('M_ED_Kule',EK.replace('uv','uk')+'float3 t=Y.'+SG+'uk/170.,gx/170.,gy/170.).rgb;float k=q.b(lp*.0035);return t*float3(.95,.62,.55)*(.60+.7*k);',T['kule_celigiC'],.1,'.62')
    dunya2('M_ED_KuleKorkuluk',EK.replace('uv','uk')+'float3 t=Y.'+SG+'uk/90.,gx/90.,gy/90.).rgb;return t*(.75+.4*q.n(lp*.02));',T['galvanizC'],.55,'.45',two=True)
    # Yürüyüş parçaları (Tools/a9_ks_mesh.py)
    [yuzey_doku(n,1024) for n in('kapitone','boyali_panel','kokpit_boya','fircali_aluminyum','buzlu_metal')];BM=unreal.BlendMode
    KP=lambda b,k,x='':EK.replace('uv','uk')+'float3 t=Y.'+SG+'uk/%s,gx/%s,gy/%s).rgb;%sreturn %s;'%(b,b,b,x,k)
    dunya2('M_ED_BuzBoru',KP('100.','t*float3(1.35,1.42,1.5)'),T['buzlu_metalC'],0.,'.55')
    dunya2('M_ED_Etiket','return Y.Sample(View.MaterialTextureBilinearClampedSampler,uv).rgb*.85;',T['etiketler'],0.,'.45')
    # oda içi: gök ve projektör girmez; tavan panellerinin dolgusu sabittir
    def oda(ad,kod,dk,metal,puruz,ek='',two=True):
        m=Mat_(ad,'Materials',two_sided=two);lp=m.n('LocalPosition');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate')
        k=m.h(GUR_+kod,lp=lp,nw=nw,uv=uv,Y=m.n('TextureObject',texture=dk,sampler_type=SLC));m.cik(k,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.n('Constant',r=puruz),'MP_ROUGHNESS')
        m.cik(m.h('float3 e=c*float3(.20,.205,.215)*(.8+.25*nw.z);%sreturn e*Nit.x;'%ek,c=k,nw=nw,uv=uv,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    oda('M_ED_Kapitone',KP('100.','t*.95'),T['kapitoneC'],0.,.8);oda('M_ED_Panel',KP('120.','t'),T['boyali_panelC'],0.,.5);oda('M_ED_Doseme',KP('100.','t*.62'),T['kokpit_boyaC'],0.,.6);oda('M_ED_Aluminyum',KP('80.','t*1.15'),T['fircali_aluminyumC'],.85,.36)
    oda('M_ED_LambaBeyaz','return float3(.8,.8,.8);',T['kapitoneC'],0.,.4,'e+=float3(.92,.97,1.)*1.9;');oda('M_ED_Korukk','return float3(.30,.28,.25)*(.7+.4*q.n(lp*.1));',T['kapitoneC'],0.,.85)
    oda('M_ED_Kabin','return float3(.02,.02,.02);',T['kapitoneC'],0.,.6,'float2 d=uv-.5;float r=length(d)*2.;float g=step(.92,frac(uv.x*7.))*step(frac(uv.y*5.+floor(uv.x*7.)*.37),.35);e+=float3(1.,.62,.30)*(.34*(1.-r*r*.7)+.9*g*(1.-r));')
    # ızgara ve tel örgü: uzakta kapanır, titremez
    for ad,mk,rk in(('M_ED_Izgara','float2 g=abs(frac(lp.xy/float2(3.,10.))-.5)*2.;float2 w=fwidth(lp.xy/float2(3.,10.));float a=max(step(.68,g.x),step(.84,g.y));return lerp(a,1.,step(.55,max(w.x,w.y)));','t*lerp(1.,.42,smoothstep(.2,.6,max(fwidth(lp.x/3.),fwidth(lp.y/10.))))'),('M_ED_Tel','float2 q=float2(lp.x+lp.y,lp.z);float2 u=float2(q.x+q.y,q.x-q.y)/5.;float2 g=abs(frac(u)-.5)*2.;float2 w=fwidth(u);return lerp(step(.87,max(g.x,g.y)),step(.5,frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584))))+.25)*0.+.0,step(.6,max(w.x,w.y)));','t*.6')):
        m=Mat_(ad,'Materials',two_sided=True,blend_mode=BM.BLEND_MASKED);lp=m.n('LocalPosition');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS')
        k=m.h(KP('90.',rk),lp=lp,nw=nw,Y=m.n('TextureObject',texture=T['galvanizC'],sampler_type=SLC));m.cik(k,'MP_BASE_COLOR');m.cik(m.n('Constant',r=.5),'MP_METALLIC');m.cik(m.n('Constant',r=.5),'MP_ROUGHNESS');m.cik(m.h(mk,M1,lp=lp),'MP_OPACITY_MASK')
        m.cik(m.h(H['ISK']+HAVA_+H['SAF'](acik=1)+'return ((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x;',c=k,wp=wp,cam=cam,nw=nw,mp=H['ISM']),'MP_EMISSIVE_COLOR');m.bit()
    # tavan teli yataydır: aynı örgü, xy düzleminde
    m=Mat_('M_ED_TelTavan','Materials',two_sided=True,blend_mode=BM.BLEND_MASKED);lp=m.n('LocalPosition');m.cik(m.n('Constant3Vector',constant=unreal.LinearColor(.12,.12,.12,1)),'MP_BASE_COLOR');m.cik(m.h('float2 g=abs(frac(lp.xy/9.)-.5)*2.;return step(.93,max(g.x,g.y));',M1,lp=lp),'MP_OPACITY_MASK');m.bit()
    # izler: beyaz zeminli resim, altındaki yüzeyi çarpar
    m=Mat_('M_ED_Iz','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=BM.BLEND_MODULATE);uv=m.n('TextureCoordinate')
    m.cik(m.h('float3 t=Y.Sample(View.MaterialTextureBilinearClampedSampler,uv).rgb;return lerp(t,1.,smoothstep(.90,.985,min(t.r,min(t.g,t.b))));',uv=uv,Y=m.n('TextureObject',texture=T['kule_izleri'],sampler_type=SLC)),'MP_EMISSIVE_COLOR');m.bit()
    exec('def modeller('+S.split('def modeller(')[1].split('@adim(')[0],H);H['modeller'](P+'Kaynak_Varliklar/EarthSide/Yuruyus/','M_','ED_')
    R['mesh']=H['R']['mesh']
    R['hata']+=H['R']['hata'] if H['R'] is not R else []
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
