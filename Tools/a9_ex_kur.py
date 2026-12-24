# Sefer (Expedition) + Dünya tarafı varlık hattı: dokular, malzemeler, modeller, sesler. Tekrar çalıştırılabilir. Rapor: Saved/A9_EX_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_ex_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_t=open(_p+'Tools/a9_prolog_kur.py',encoding='utf-8').read().split("@adim('Prolog malzemeleri')")[0]
exec(_t)
def kaydet(): json.dump(R,open(P+'Saved/A9_EX_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
EX='/Game/Aether9/Expedition/';ED='/Game/Aether9/EarthSide/';KX=P+'Kaynak_Varliklar/Expedition/';KD_=P+'Kaynak_Varliklar/EarthSide/'
# ================================================= Dünya tarafı
G=ED
# Ortak aydınlatma: seviyede atmosfer yok. Gökyüzü dolgusu ve uzaklık pusu malzemede (MPC Nit ile pozlamaya bağlı); güneş gerçek yönlü ışıktır.
HAVA='float T=exp(-length(wp-cam)/2.2e6);float3 am=float3(.30,.40,.56)*(.42+.30*nw.z);float3 pus=float3(.50,.61,.74);'
# Kalkış sabahı (MPC Safak 1 = güneş ufkun altında): loş gök dolgusu, rampanın dört projektörü ve motor alevi, hepsi çözümsel. Saha: rampa merkezi (cm), Alev: motor çıkışı (cm), AlevGuc 0-1.
# Safak=0 ve AlevGuc=0 iken sonuç eski gündüzle birebir aynıdır. Konumlar metre; projektörler A9ExpeditionScene.cpp BuildSite ile aynıdır.
ISK='''struct IS{float h(float2 p){return frac(sin(dot(p,float2(41.3,289.1)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1.),f.x),f.y);}
float3 o(int i){return float3((i&1)?98.:-98.,(i&2)?92.:-92.,43.);}
float3 g(float3 p,float3 n,float iso,float S,float A,float3 F){float3 r=0.;if(S>.001){[unroll]for(int i=0;i<4;i++){float3 L=o(i)-p;float d2=dot(L,L)+4.;float3 l=L/sqrt(d2);float3 ax=normalize(float3(-o(i).xy,26.));r+=float3(1.,.89,.70)*(.05+smoothstep(.72,.95,dot(-l,ax)))*lerp(saturate(dot(n,l)),.42,iso)*1.15e4/d2;}r*=S;}if(A>.001){float3 L=F-p;float d2=dot(L,L);r+=A*float3(1.,.53,.20)*lerp(saturate(dot(n,L/sqrt(d2))*.8+.2),.7,iso)*7500./(d2+700.);}return r;}
// su birikintisi maskesi: yalnız üst yüzeyler; kıyısı ızgara gibi değil, leke leke
float su(float3 p,float nz){return smoothstep(.72,.95,nz)*smoothstep(.44,.60,n(p.xy*.31)*.6+n(p.xy*1.7+7.)*.4);}
// ıslak yüzeyde gök, projektör ve alev yansıması
float3 y(float3 p,float3 nr,float3 v,float3 gy,float S,float W,float A,float3 F,float t){float b=su(p,nr.z);float ge=lerp(.30,1.,b)*saturate(nr.z*.8+.35)*W;if(ge<.01)return 0.;
float2 dm=p.xy*3.;float2 hc=floor(dm);float2 fc=frac(dm)-.5;float ph=frac(t*1.3+h(hc));float hr=length(fc)-ph*.5;float2 ha=normalize(fc+1e-4)*sin(hr*40.)*exp(-abs(hr)*18.)*(1.-ph)*b;
float2 pr=(float2(n(p.xy*9.),n(p.xy*9.+31.))-.5)*lerp(.30,.035,b)+ha*.10;float3 m=normalize(nr+float3(pr,0.));float3 R=reflect(v,m);float fr=.025+.975*pow(1.-saturate(dot(-v,m)),5.);
float bk=pow(saturate(dot(normalize(R.xy+1e-4),gy.xy)*.5+.5),4.);float3 c=lerp(float3(.045,.052,.072),lerp(float3(.10,.10,.15),float3(.80,.35,.13),bk),exp(-max(R.z,0.)*9.));
float us=lerp(26.,420.,b);[unroll]for(int i=0;i<4;i++){float3 L=normalize(o(i)-p);c+=float3(1.,.89,.70)*pow(saturate(dot(R,L)),us)*lerp(1.2,26.,b)*S;}if(A>.001)c+=A*float3(1.,.55,.22)*pow(saturate(dot(R,normalize(F-p))),lerp(5.,22.,b))*7.;return c*fr*ge;}};IS isi;'''
ISM=('Nit','Safak','AlevGuc','Saha','Alev','SunDir','Yagis','Karli','Clock')
# SAF: am (dolgu ışığı) ve pus'u şafağa çevirir, isl'e ıslak yansımayı yazar; kar yağıyorsa c'yi üst yüzeylerde beyazlatır. acik=1: yağış alan yüzey.
def SAF(iso='0.',nn='nw',acik=0): return 'float3 gy=normalize(float3(SunDir.xy,.0001));float3 vw=normalize(wp-cam);float3 pm=(wp-Saha.xyz)*.01;float3 fm=(Alev.xyz-Saha.xyz)*.01;float bak=pow(saturate(dot(vw,gy)*.5+.5),4.);am=lerp(am,float3(.026,.036,.068)*(.62+.38*%s.z)+float3(.150,.060,.028)*saturate(dot(%s,gy)*.7+.3),Safak.x);pus=lerp(pus,lerp(float3(.085,.085,.145),float3(.78,.34,.13),bak)*lerp(.8,.55,Yagis.x),Safak.x);am+=isi.g(pm,%s,%s,Safak.x,AlevGuc.x,fm);float3 isl=0.;'%(nn,nn,nn,iso)+('if(Yagis.x*Safak.x>.01){float yg=Yagis.x*Safak.x;float kr=yg*Karli.x*smoothstep(.45,.80,%s.z+(isi.n(pm.xy*2.3)-.5)*.5)*smoothstep(.24,.50,isi.n(pm.xy*.83)*.35+isi.n(pm.xy*4.7+3.)*.20+isi.n(pm.xy*.11)*.45);float ys=yg*(1.-Karli.x*.85);c*=lerp(1.,.60,ys*saturate(%s.z+.35));c=lerp(c,float3(.74,.79,.86)*(.82+.25*isi.n(pm.xy*17.)),kr);isl=isi.y(pm,normalize(%s),vw,gy,Safak.x,ys*(1.-kr),AlevGuc.x,fm,Clock.x);}'%(nn,nn,nn) if acik else '')
def dunya(ad,kod,metal=0.,puruz='.6',isik='',two=False,golge=1.):
    """kod: taban renk (float3 döndüren gövde; lp yerel cm, nw normal)."""
    m=Mat(ad,'Materials',two_sided=two);lp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition')
    wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');uv=m.n('TextureCoordinate')
    k=m.h(GUR+kod,lp=lp,nw=nw,uv=uv,wp=wp,cam=cam)
    m.cik(m.h(HAVA+'return c*T;',c=k,wp=wp,cam=cam,nw=nw),'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.h(GUR+'return '+puruz+';',M1,lp=lp),'MP_ROUGHNESS')
    m.cik(m.h(ISK+HAVA+SAF(acik=1)+'float3 e=((c*am+isl)*T+pus*(1.-T)*.92)*Nit.x;%s return e;'%isik,c=k,wp=wp,cam=cam,nw=nw,mp=ISM),'MP_EMISSIVE_COLOR');m.bit()
@adim('Dunya malzemeleri')
def _():
    # panel çizgisi + akıntı: gövde rengi düz plastik görünmesin
    pan='float3 r(float3 lp,float3 c,N q){float z=lp.z;float a=atan2(lp.y,lp.x)*8.;float s=smoothstep(.985,1.,frac(z/285.))+smoothstep(.97,1.,frac(a))*.5;float k=q.n(float3(a*3.,z*.012,1.))*.55+q.n(float3(a*22.,z*.004,7.))*.45;return c*(.84+.22*k)*(1.-.22*saturate(s));}'
    B=lambda c:'struct PP{%s};PP pp;return pp.r(lp,float3(%s),q);'%(pan,c)
    dunya('M_ED_Beyaz',B('.74,.73,.70'),0,'.42+.2*q.n(lp*.02)');dunya('M_ED_Siyah',B('.022,.022,.024'),0,'.45');dunya('M_ED_Krem',B('.60,.53,.42'),0,'.5');dunya('M_ED_Mavi',B('.70,.69,.66'),0,'.42')
    dunya('M_ED_Gumus','return float3(.55,.55,.56)*(.8+.3*q.n(lp*.05));',.8,'.38');dunya('M_ED_Nozul','return float3(.23,.19,.16)*(.7+.5*q.n(lp*.03));',.85,'.45');dunya('M_ED_Koyu','return float3(.05,.05,.052)*(.7+.6*q.n(lp*.04));',.2,'.6')
    pas='float k=q.b(lp*.0035);float y=smoothstep(.52,.75,q.b(lp*.02+4.));return lerp(float3(.40,.060,.032),float3(.20,.055,.030),y*.75)*(.65+.6*k);'
    dunya('M_ED_Kule',pas,.1,'.62');dunya('M_ED_KuleKorkuluk','return float3(.42,.30,.05)*(.7+.5*q.n(lp*.02));',.1,'.6',two=True)
    dunya('M_ED_Duvar','float2 g=abs(frac(float2(lp.x+lp.y,lp.z)/980.)-.5);float d=smoothstep(.488,.498,max(g.x,g.y));float a=q.n(float3(lp.x*.0011,lp.y*.0011,lp.z*.00012))*.5+q.n(float3(lp.x*.012,lp.y*.012,lp.z*.0006))*.5;return float3(.62,.62,.60)*(1.-.25*d)*(.70+.42*a);',0,'.8')
    dunya('M_ED_Pencere','return float3(.03,.05,.06)*(.6+.8*q.n(lp*.01));',.3,'.14');dunya('M_ED_Gri','return float3(.36,.37,.37)*(.72+.45*q.n(lp*.015));',.3,'.55')
    dunya('M_ED_Turuncu','return float3(.55,.24,.03)*(.7+.45*q.n(lp*.04));',0,'.5');dunya('M_ED_Kirmizi','return float3(.42,.025,.018)*(.75+.4*q.n(lp*.04));',0,'.35');dunya('M_ED_Lastik','return float3(.022,.021,.020)*(.8+.4*q.n(lp*.2));',0,'.9')
    dunya('M_ED_Lamba','return float3(.8,.75,.6);',0,'.2',isik='e+=float3(1.,.82,.55)*(.5+1.6*Safak.x)*Nit.x;');dunya('M_ED_Projektor','return float3(.8,.8,.75);',0,'.2',isik='e+=float3(1.,.93,.80)*(1.6+7.*Safak.x)*Nit.x;')
    dunya('M_ED_Cali','return lerp(float3(.052,.075,.022),float3(.15,.15,.060),q.n(lp*.03)*uv.y+.25*uv.y);',0,'.85',two=True)
    # zemin (1 birim = 1 cm, merkez rampa): beton tabliye, çakıl taşıyıcı yolu, yollar, lagünler, çalılık
    dunya('M_ED_Zemin',r'''
float2 p=lp.xy*.01;float d=length(p);float n1=q.b(float3(p*.011,3.)),n2=q.b(float3(p*.09,7.)),n3=q.n(float3(p*1.7,1.)),n0=q.b(float3(p*.0011,5.));
float3 ot=lerp(float3(.070,.085,.030),float3(.165,.155,.080),smoothstep(.35,.68,n1*.6+n2*.4));ot=lerp(ot,float3(.33,.31,.25),smoothstep(.62,.74,n2)*.5);ot*=.72+.55*n3;
float3 su=float3(.030,.050,.058);float lag=smoothstep(.555,.575,n0+.10*(n1-.5))*smoothstep(330.,620.,d)*smoothstep(28.,60.,abs(p.y));float3 c=lerp(ot,su,lag);c=lerp(c,float3(.36,.33,.26),smoothstep(.525,.555,n0+.10*(n1-.5))*(1.-lag)*smoothstep(330.,620.,d)*.6);
// taşıyıcı yolu: iki çakıl şerit + orta refüj
float yol=step(p.x,-20.)*step(-5600.,p.x);float ay=abs(p.y);float cak=yol*(smoothstep(7.5,8.5,ay)-smoothstep(19.,20.5,ay));c=lerp(c,float3(.44,.40,.33)*(.66+.6*n3)*(.8+.4*n2),cak);
// çevre yolu
float hl=abs(d-300.);c=lerp(c,float3(.075,.075,.072)*(.7+.5*n2),1.-smoothstep(4.,4.6,hl));float ky=1.-smoothstep(4.,4.6,abs(p.x*.35-p.y+60.)*.94);c=lerp(c,float3(.075,.075,.072)*(.7+.5*n2),ky*step(300.,d)*(1.-cak));
// beton tepe: derzli, isli
float b=max(ay,abs(p.x)/1.15);float bt=1.-smoothstep(112.,114.,b);float2 g=abs(frac(p/7.6)-.5);float dz=smoothstep(.486,.497,max(g.x,g.y));float3 bet=float3(.37,.355,.32)*(.70+.35*n2+.18*n3)*(1.-.45*dz);bet*=lerp(.42,1.,smoothstep(8.,62.,length(p*float2(.55,1.2))+18.*(n1-.5)));c=lerp(c,bet,bt);
float kum=smoothstep(-95.,-55.,p.x-1000.*(3.3+.35*sin(p.y*.00055)+.12*sin(p.y*.0019)));c=lerp(c,float3(.50,.46,.37)*(.85+.25*n3),kum);
float yam=smoothstep(113.,115.,b)*(1.-smoothstep(188.,192.,b));c=lerp(c,lerp(float3(.30,.29,.25),ot,.55),yam*.8);
return c;''',0,'.55+.35*q.n(lp*.01)')
def modeller(kls,on,ek,yedek=None):
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in sorted(os.listdir(kls)):
        if not f.endswith('.fbx'): continue
        n=f[:-4];x=iceri(kls+f,'Meshes',n)
        if not x: R['hata'].append('mesh '+n);continue
        ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);yu=[]
        for i,s in enumerate(x.get_editor_property('static_materials')):
            k=str(s.get_editor_property('imported_material_slot_name')).split('.')[0];mm=eal.load_asset(G+'Materials/M_'+k) if eal.does_asset_exist(G+'Materials/M_'+k) else (yedek or {}).get(k);yu.append(k)
            if mm: x.set_material(i,mm)
            else: R['hata'].append('yuva %s %s'%(n,k))
        b=sms.get_lod_build_settings(x,0);b.set_editor_property('generate_lightmap_u_vs',False);sms.set_lod_build_settings(x,0,b)
        uc=x.get_num_triangles(0)
        if uc>3000 and 'Alev' not in n:
            o=unreal.StaticMeshReductionOptions();o.set_editor_property('auto_compute_lod_screen_size',False);L=[]
            for p_,e_ in ((1.,1.),(.35,.18),(.10,.05)): q=unreal.StaticMeshReductionSettings();q.set_editor_property('percent_triangles',p_);q.set_editor_property('screen_size',e_);L.append(q)
            o.set_editor_property('reduction_settings',L);sms.set_lods(x,o)
        sms.remove_collisions(x);eal.save_loaded_asset(x);bb=x.get_bounding_box();R['mesh'].append({'ad':n,'ucgen':uc,'lod':sms.get_lod_count(x),'yuva':yu,'kutu':[round(v) for v in(bb.min.x,bb.min.y,bb.min.z,bb.max.x,bb.max.y,bb.max.z)]})
@adim('Dunya modelleri')
def _(): modeller(KD_+'Modeller/','M_','ED_')
# ================================================= Sefer
G=EX
@adim('Sefer dokulari')
def _():
    for ad in('T_EX_Flama','T_EX_Ayakizi','T_EX_Tekerizi'):
        x=iceri(KX+'Dokular/%s.png'%ad,'Textures',ad);iz='izi' in ad
        for k,v in dict(srgb=not iz,compression_settings=unreal.TextureCompressionSettings.TC_MASKS if iz else unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=512 if iz else 1024).items(): x.set_editor_property(k,v)
        eal.save_loaded_asset(x)
@adim('Sefer malzemeleri')
def _():
    lit('M_EX_Folyo','return float3(.95,.62,.22)*(.70+.45*q.n(lp*.35)+.25*q.n(lp*1.1));',1.,'.22+.30*q.n(lp*.5)');lit('M_EX_Beyaz','return float3(.56,.55,.525)*(.85+.2*q.n(lp*.2));',0.,'.55');lit('M_EX_Alu','return float3(.62,.62,.61)*(.8+.3*q.n(lp*.3));',1.,'.40')
    lit('M_EX_Panel','float2 g=abs(frac(lp.xy/6.2)-.5);float d=smoothstep(.45,.48,max(g.x,g.y));return lerp(float3(.012,.016,.045),float3(.30,.30,.30),d);',.2,'.20')
    for i,(a,b,s) in enumerate((('.115,.108,.098','.36,.34,.31',.55),('.055,.054,.052','.10,.098,.094',.75),('.40,.39,.37','.62,.61,.58',.35),('.030,.028,.026','.16,.10,.045',.62),('.085,.088,.060','.20,.22,.12',.60))):
        lit('M_EX_Tas_%d'%(i+1),'float k=q.b(lp*.16+%d.);float m=q.n(lp*1.3+%d.);float ç=0.;return lerp(float3(%s),float3(%s),smoothstep(%f,%f,k*.7+m*.3))*(.75+.5*q.n(lp*3.1));'.replace('float ç=0.;','')%(i*7,i*3,a,b,s-.10,s+.08),0.,'.88' if i!=3 else '.35')
    m=Mat('M_EX_Flama','Materials',two_sided=True);uv=m.n('TextureCoordinate');m.cik(m.h('return T.Sample(TSampler,float2(uv.x,uv.y)).rgb*.8;',uv=uv,T=m.tp('T',eal.load_asset(EX+'Textures/T_EX_Flama'))),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.8),'MP_ROUGHNESS');m.bit()
    # ayak izi: altındaki tozu gerçek güneş yönüyle açar/koyultur (çarpma harmanı; ışık hesabı yok)
    for IZ in('Ayakizi','Tekerizi'):
     m=Mat('M_EX_'+IZ,'Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_MODULATE);uv=m.n('TextureCoordinate');m.m.set_editor_property('used_with_instanced_static_meshes',True)
     m.cik(m.h('float2 e=float2(1./256.,1./512.)*1.5;float h0=T.Sample(TSampler,uv).r;float hx=T.Sample(TSampler,uv+float2(e.x,0)).r-T.Sample(TSampler,uv-float2(e.x,0)).r;float hy=T.Sample(TSampler,uv+float2(0,e.y)).r-T.Sample(TSampler,uv-float2(0,e.y)).r;float a=T.Sample(TSampler,uv).g;float3 L=normalize(Gunes.xyz);float3 N=normalize(tx*(-hx*2.4)+ty*(-hy*2.4)+tz);float s=saturate(dot(N,L))/max(dot(tz,L),.06);s=lerp(s,.35,saturate((.5-h0)*1.6));return lerp(1.,clamp(s,.22,1.7),a).xxx;',uv=uv,T=m.tp('T',eal.load_asset(EX+'Textures/T_EX_'+IZ),msk=True),Gunes=m.vp('Gunes',(.5,.5,.4)),tx=m.n('TransformPosition') if False else m.n('VertexTangentWS'),ty=m.h('return normalize(cross(n,t));',n=m.n('VertexNormalWS'),t=m.n('VertexTangentWS')),tz=m.n('VertexNormalWS')),'MP_EMISSIVE_COLOR');m.bit()
    # roket alevi: çıkışta akkor, aşağıda türbülanslı turuncu; ekran parlaklığına bağlı (PE)
    m=Mat('M_EX_Alev','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.cik(m.h(GUR+'float t=saturate(1.-(uv.y>1.?frac(uv.y):uv.y));t=lerp(t,1.-t,Ters);float f=saturate(abs(dot(normalize(n),normalize(v))));float a=uv.x*6.28318;float3 cs=float3(cos(a),sin(a),0.);float tr=q.b(cs*2.6+float3(0,0,t*7.-Saat*6.))*.6+q.b(cs*7.+float3(0,0,t*19.-Saat*11.))*.4;float s=pow(saturate(1.-t),.85)*smoothstep(.0,.015,t+.01);float kn=smoothstep(.18+t*.42,.62+t*.2,tr*.75+f*.55);float3 c=lerp(float3(1.,.30,.05),float3(1.,.86,.62),saturate(pow(f,1.2)*1.3-t*.75));return c*s*kn*pow(f,1.7)*Guc*(1.6+2.2*exp(-t*6.))'+PE+';',uv=m.n('TextureCoordinate'),n=m.n('VertexNormalWS'),v=m.n('CameraVectorWS'),Saat=m.sp('Saat',0),Guc=m.sp('Guc',1),Ters=m.sp('Ters',0)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_EX_AlevVakum','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.cik(m.h(GUR+'float t=saturate(1.-(uv.y>1.?frac(uv.y):uv.y));t=lerp(t,1.-t,Ters);float f=saturate(abs(dot(normalize(n),normalize(v))));float a=uv.x*6.28318;float tr=.8+.4*q.n(float3(cos(a)*3.,sin(a)*3.,t*5.-Saat*9.));float3 c=lerp(Renk.rgb,1.,exp(-t*16.));return c*pow(saturate(1.-t),2.2)*pow(f,1.8)*tr*Guc*(.16+1.7*exp(-t*22.))'+PE+';',uv=m.n('TextureCoordinate'),n=m.n('VertexNormalWS'),v=m.n('CameraVectorWS'),Saat=m.sp('Saat',0),Guc=m.sp('Guc',1),Ters=m.sp('Ters',0),Renk=m.vp('Renk',(.42,.55,1.))),'MP_EMISSIVE_COLOR');m.bit()
    # hacimli alev: ışın boyunca 18 örnek, küpün yerel uzayında (metre). Mot: x motor demeti yarıçapı, y boy, z ince hava 0-1, w hidrojen 0/1. Kaynak düşüncesi: gerosen alevi yerde dar ve isli, incelen havada açılır; hidrojen uzayda neredeyse görünmez.
    m=Mat('M_EX_AlevHacim','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);m.m.set_editor_property('disable_depth_test',True)
    cl=m.n('TransformPosition',transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL);mel.connect_material_expressions(m.n('CameraPositionWS'),'',cl,'')
    m.cik(m.h(GUR+'float3 S=Boy.xyz;float3 b=lp*.01;float3 a=cl*.01;float3 d=b-a;float3 iv=1./(abs(d)<1e-6?1e-6:d);float3 t0=(-.5-a)*iv,t1=(.5-a)*iv;float3 mn=min(t0,t1),mx=max(t0,t1);float g0=max(max(mn.x,max(mn.y,mn.z)),0.),g1=min(mx.x,min(mx.y,mx.z));g1=min(g1,Dz/max(Pz,1.));if(g1<=g0||abs(1.-min(mx.x,min(mx.y,mx.z)))>.002)return 0.;float R0=Mot.x,L=Mot.y,T=Mot.z,H=Mot.w,t=Saat;float3 o=float3(a.xy*S.xy,(.5-a.z)*S.z),v=float3(d.xy*S.xy,-d.z*S.z);float uz=length(v);float A2=dot(v.xy,v.xy),B2=dot(o.xy,v.xy);float tm=clamp(A2>1e-6?-B2/A2:0.,g0,g1);float zc=max(o.z+v.z*tm,0.);float Rm=(R0*.92+zc*lerp(.040,.30,T)+T*R0*2.)*1.7+2.;float ya=max(Rm*Rm-dot(o.xy+v.xy*tm,o.xy+v.xy*tm),0.);if(ya<=0.)return 0.;float dt=sqrt(ya/max(A2,1e-4));float s0=max(g0,tm-dt*1.35),s1=min(g1,tm+dt*1.35);if(s1<=s0)return 0.;const int N=18;float ds=(s1-s0)/N;float dm=ds*uz;float j=frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584))+View.StateFrameIndexMod8*.137));float3 to=0.;float tr=1.;for(int i=0;i<N;i++){float3 p=o+v*(s0+(i+j)*ds);if(p.z<0.||p.z>S.z)continue;float4 e=0.;do{ float z=max(p.z,0.);float r=sqrt(p.x*p.x+p.y*p.y); float R=R0*.92+z*lerp(.040,.30,T)+T*R0*2.0*(1.-exp(-z/(R0*1.5)));float s=z/L;float o=r/R; if(H>.5){float iR=max(r,.01);float se=q.n(float3(p.x/iR*2.6,p.y/iR*2.6,z/(R0*9.)-t*2.2));float d=exp(-o*o*3.2)*pow(R0/R,1.55)*exp(-s*3.2)*(.72+.56*se);float ko=exp(-z/(R0*.9))*exp(-o*o*5.);  float3 c=lerp(float3(.30,.42,1.),float3(.80,.86,1.),saturate(ko*1.3+.10));{e=float4(c*(d*.24+ko*1.1)/R0,0.);break;}} float kb=lerp(.040,.30,T),ka=R0*(1.+1.7*T);float zn=log(1.+kb*z/ka)/kb*lerp(1.,.42,T);float n1=q.n(float3(p.x/R*2.1,p.y/R*2.1,zn*.53-t*9.));float n2=q.n(float3(p.x/R*5.3+7.,p.y/R*5.3,zn*1.6-t*21.));float n3=q.n(float3(p.x/R*12.+3.,p.y/R*12.,zn*3.8-t*37.)); float kr=saturate(z/(R0*3.));float d=1.-o+(n1-.5)*(.25+1.15*s)*(.4+kr)+((n2-.5)*.50+(n3-.5)*.26)*kr*lerp(1.,.75,T)-s*s*1.05; float de=smoothstep(.02,lerp(.40,.75,T),d);if(de<.004){e=float4(0.,0.,0.,0.); float ba=lerp(lerp(.42,1.,smoothstep(.15,.75,z/R0+(n2-.5)*.5)),1.,T); float he=saturate(d*1.05+(n2-.5)*.55+.30*exp(-z/(R0*7.))-.42*s)*ba; float3 c=lerp(float3(.55,.085,.012),float3(1.75,.60,.13),smoothstep(.10,.55,he));c=lerp(c,float3(2.7,1.95,1.15),smoothstep(.55,1.05,he)); float g=lerp(1.,.40*pow(R0/R,.75)+.05,T);float e=lerp(2.6,1.15,T)/R*de;return float4(c*g*e,e);break;}}while(false);float ab=1.-exp(-e.w*dm);to+=e.xyz*(e.w>1e-5?ab/e.w:dm)*tr;tr*=1.-ab;if(tr<.02)break;}return to*Guc'+PE+';',lp=m.n('LocalPosition'),cl=cl,Dz=m.n('SceneDepth'),Pz=m.n('PixelDepth'),Boy=m.vp('Boy',(20.,20.,100.)),Mot=m.vp('Mot',(5.,100.,0.,0.)),Saat=m.sp('Saat',0),Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # hacimli alev: ışın boyunca 18 örnek, küpün yerel uzayında (metre). Mot: x motor demeti yarıçapı, y boy, z ince hava 0-1; Hid 1 = hidrojen. Gerosen alevi yerde dar ve isli, incelen havada açılır; hidrojen uzayda neredeyse görünmez.
    AL='float4 al(float3 p,float R0,float L,float T,float H,float t){ float z=max(p.z,0.);float r=sqrt(p.x*p.x+p.y*p.y); float R=R0*.92+z*lerp(.040,.30,T)+T*R0*2.0*(1.-exp(-z/(R0*1.5)));float s=z/L;float o=r/R; if(H>.5){float iR=max(r,.01);float se=n(float3(p.x/iR*2.6,p.y/iR*2.6,z/(R0*9.)-t*2.2));float d=exp(-o*o*3.2)*pow(R0/R,1.55)*exp(-s*3.2)*(.72+.56*se);float ko=exp(-z/(R0*.9))*exp(-o*o*5.);  float3 c=lerp(float3(.30,.42,1.),float3(.80,.86,1.),saturate(ko*1.3+.10));return float4(c*(d*.24+ko*1.1)/R0,0.);} float kb=lerp(.040,.30,T),ka=R0*(1.+1.7*T);float zn=log(1.+kb*z/ka)/kb*lerp(1.,.42,T);float n1=n(float3(p.x/R*2.1,p.y/R*2.1,zn*.53-t*9.));float n2=n(float3(p.x/R*5.3+7.,p.y/R*5.3,zn*1.6-t*21.));float n3=n(float3(p.x/R*12.+3.,p.y/R*12.,zn*3.8-t*37.)); float kr=saturate(z/(R0*3.));float d=1.-o+(n1-.5)*(.25+1.15*s)*(.4+kr)+((n2-.5)*.50+(n3-.5)*.26)*kr*lerp(1.,.75,T)-s*s*1.05; float de=smoothstep(.02,lerp(.40,.75,T),d);if(de<.004)return float4(0.,0.,0.,0.); float ba=lerp(lerp(.42,1.,smoothstep(.15,.75,z/R0+(n2-.5)*.5)),1.,T); float he=saturate(d*1.05+(n2-.5)*.55+.30*exp(-z/(R0*7.))-.42*s)*ba; float3 c=lerp(float3(.55,.085,.012),float3(1.75,.60,.13),smoothstep(.10,.55,he));c=lerp(c,float3(2.7,1.95,1.15),smoothstep(.55,1.05,he)); float g=lerp(1.,.40*pow(R0/R,.75)+.05,T);float e=lerp(2.6,1.15,T)/R*de;return float4(c*g*e,e);}'
    m=Mat('M_EX_AlevHacim','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);m.m.set_editor_property('disable_depth_test',True)
    PT=unreal.MaterialPositionTransformSource;cl=m.n('TransformPosition',transform_source_type=PT.TRANSFORMPOSSOURCE_WORLD,transform_type=PT.TRANSFORMPOSSOURCE_LOCAL);mel.connect_material_expressions(m.n('CameraPositionWS'),'',cl,'')
    m.cik(m.h(GUR.replace('};N q;',AL+'};N q;')+'float3 S=Boy;float3 b=lp*.01;float3 a=cl*.01;float3 d=b-a;float3 iv=1./(abs(d)<1e-6?1e-6:d);float3 t0=(-.5-a)*iv,t1=(.5-a)*iv;float3 mn=min(t0,t1),mx=max(t0,t1);float g0=max(max(mn.x,max(mn.y,mn.z)),0.),g1=min(mx.x,min(mx.y,mx.z));if(abs(1.-g1)>.004)return 0.;g1=min(g1,Dz/max(Pz,1.));if(g1<=g0)return 0.;float R0=Mot.x,L=Mot.y,T=Mot.z;float3 o=float3(a.xy*S.xy,(.5-a.z)*S.z),v=float3(d.xy*S.xy,-d.z*S.z);float uz=length(v);float A2=max(dot(v.xy,v.xy),1e-6),B2=dot(o.xy,v.xy);float tm=clamp(-B2/A2,g0,g1);float zc=max(max(o.z+v.z*g0,o.z+v.z*g1),0.);float Rm=(R0*.92+min(zc,S.z)*lerp(.040,.30,T)+T*R0*2.)*1.7+2.;float2 en=o.xy+v.xy*tm;float ya=Rm*Rm-dot(en,en);if(ya<=0.)return 0.;float dt=sqrt(ya/A2);float s0=max(g0,tm-dt),s1=min(g1,tm+dt);if(s1<=s0)return 0.;const int K=18;float ds=(s1-s0)/K;float dm=ds*uz;float j=frac(52.98*frac(dot(Parameters.SvPosition.xy,float2(.0671,.00584))+View.StateFrameIndexMod8*.137));float3 to=0.;float tr=1.;for(int i=0;i<K;i++){float3 p=o+v*(s0+(i+j)*ds);if(p.z<0.||p.z>S.z)continue;float4 e=q.al(p,R0,L,T,Hid,Saat);float ab=1.-exp(-e.w*dm);to+=e.xyz*(e.w>1e-5?ab/max(e.w,1e-5):dm)*tr;tr*=1.-ab;if(tr<.02)break;}return to*Guc'+PE+';',lp=m.n('LocalPosition'),cl=cl,Dz=m.n('SceneDepth'),Pz=m.n('PixelDepth'),Boy=m.vp('Boy',(20.,20.,100.)),Mot=m.vp('Mot',(5.,100.,0.)),Hid=m.sp('Hid',0),Saat=m.sp('Saat',0),Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    # duman / buhar kartı: örnek başına tohum, saydamlık, alev ışığı (PerInstanceCustomData 0..2)
    # Resimler sahibin efekt sayfasından (Tools/a9_efekt.py): R ışık, G örtücülük, B kalınlık. PerInstanceCustomData: 0 tohum, 1 saydamlık, 2 alev ısısı, 3 kare (0 yoğun duman, 1 soğuk buhar, 2 koyu buhar, 3 ince iz).
    for ad,c_ in(('T_EX_DumanSayfa',unreal.TextureCompressionSettings.TC_MASKS),('T_EX_IsikSayfa',unreal.TextureCompressionSettings.TC_DEFAULT),('T_EX_CamSayfa',unreal.TextureCompressionSettings.TC_DEFAULT)):
        x=iceri(P+'Kaynak_Varliklar/Efekt/Doku/%s.png'%ad,'Textures',ad)
        for k_,v_ in dict(srgb='Duman' not in ad,compression_settings=c_,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k_,v_)
        eal.save_loaded_asset(x)
    m=Mat('M_EX_Duman','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);m.m.set_editor_property('used_with_instanced_static_meshes',True)
    D=[m.n('PerInstanceCustomData',data_index=i) for i in range(4)];uv=m.n('TextureCoordinate');sayfa=eal.load_asset(G+'Textures/T_EX_DumanSayfa')
    KD='float2 c=(uv-.5)*2.;float2 s0=float2(q.n(float3(uv*3.,sd*37.+Saat*.12)),q.n(float3(uv*3.+7.,Saat*.12+sd*19.)))-.5;float an=(sd-.5)*(hc<.5||(hc>1.5&&hc<2.5)?1.1:2.4);float2 k0=float2(c.x*cos(an)-c.y*sin(an),c.x*sin(an)+c.y*cos(an));k0.x*=frac(sd*7.3)>.5?1.:-1.;float2 u=clamp(k0*.5+.5+s0*.05,.012,.988);float3 ta=D.Sample(DSampler,(u+float2(fmod(hc+.1,2.)>=1.?1.:0.,hc>1.5?1.:0.))*.5).rgb;'
    gir=lambda: dict(uv=uv,sd=D[0],hc=D[3],D=m.tp('D',sayfa,msk=True),Saat=m.sp('Saat',0))
    m.cik(m.h(ISK+GUR+KD+'float3 dn=normalize(float3(c.x*.8+s0.x*.8,-c.y*.8+(ta.r-.5)*1.1,.65));float l=saturate(dot(dn,normalize(IsikYon.xyz))*.55+.5);float re=.45+.55*ta.r;float3 k=lerp(float3(.30,.33,.38),float3(.98,.95,.89),l*.45+ta.r*.6)*(.55+.5*ta.r);k=lerp(k,float3(1.7,.74,.25),saturate(sc)*(.25+.75*ta.r));if(Safak.x+AlevGuc.x>.001){float3 w=normalize(cam-wp);float3 sg=normalize(cross(float3(0.,0.,1.),w));float3 nw=normalize(sg*dn.x+cross(w,sg)*dn.y+w*dn.z);float3 am=0.,pus=0.;'+SAF('.55')+'float3 ks=re*am*1.05+float3(1.5,.62,.19)*saturate(sc)*ta.r;k=lerp(k+am*.35,ks,Safak.x);}return k*.92'+PE+';',wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),mp=ISM,sc=D[2],IsikYon=m.vp('IsikYon',(.4,.6,.5)),**gir()),'MP_EMISSIVE_COLOR')
    m.cik(m.h(GUR+KD+'return saturate(ta.g*al*1.25-(1.-al)*.22*(1.-ta.b));',M1,al=D[1],**gir()),'MP_OPACITY');m.bit()
    # alev, buhar konisi, kıvılcım kartları (toplamalı). Tur 0 alev, 1 koni, 2 kıvılcım. Alev iki evreli akışla aşağı akar.
    m=Mat('M_EX_AlevKart','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.cik(m.h(GUR+'if(Tur>.5){float2 o=Tur>1.5?float2(.5,.5):float2(.5,0.);float2 u=Tur>1.5?(uv-.5)/max(Buyu,.05)+.5:uv;if(any(u<.01)||any(u>.99))return 0.;return S.SampleLevel(SSampler,o+u*.5,0.).rgb*Guc'+PE+';}float t=uv.y;float3 c=0.;for(int i=0;i<2;i++){float f=frac(Saat*1.7+i*.5);float2 w=float2(q.n(float3(uv.x*4.,t*9.-Saat*7.,i*5.+Saat*.7)),q.n(float3(uv.x*3.+9.,t*6.-Saat*6.,i*3.)))-.5;float2 u=float2(uv.x+w.x*.30*t,saturate(t-(f-.5)*.20*t+w.y*.10*t));u.x=clamp(u.x,.01,.99);c+=lerp(S.SampleLevel(SSampler,float2(u.x*.25,u.y),0.).rgb,S.SampleLevel(SSampler,float2(.25+u.x*.25,u.y),0.).rgb,.5+.5*sin(Saat*1.3+i*2.)*.8)*(1.-abs(f*2.-1.));}float ce=exp(-pow((uv.x-.5)*7.,2.))*exp(-t*5.);return (c*(1.+1.2*exp(-t*3.))+ce*float3(1.6,1.25,.8))*smoothstep(0.,.02,t)*Guc'+PE+';',uv=m.n('TextureCoordinate'),S=m.tp('S',eal.load_asset(G+'Textures/T_EX_IsikSayfa')),Saat=m.sp('Saat',0),Guc=m.sp('Guc',0),Tur=m.sp('Tur',0),Buyu=m.sp('Buyu',1)),'MP_EMISSIVE_COLOR');m.bit()
    # Kokpit camının dış yüzü: iki yamuk pencere (kokpit_layout.py WIN). Kiragi ve Damla 0-1; Kay: G ile aşağı akan damlalar.
    m=Mat('M_EX_CamIzi','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.cik(m.h('float A=.5-lp.y*.01;float y=lp.x*1.44;float a0=lerp(24.,14.,A),a1=lerp(56.,70.,A);float u=(abs(y)-a0)/(a1-a0);if(u<0.||u>1.||A<0.||A>1.)return 0.;float2 q=float2(y<0.?1.-u:u,1.-A);float3 f=C.Sample(CSampler,float2(clamp(q.x,.004,.996)*.5,q.y)).rgb*Kiragi;float2 d=q*float2(1.25,1.);d.y-=Kay;float3 w=C.Sample(View.MaterialTextureBilinearWrapedSampler,float2(.5+frac(d.x)*.496+.002,d.y)).rgb*Damla;w+=C.Sample(View.MaterialTextureBilinearWrapedSampler,float2(.5+frac(d.x*.7+.4)*.496+.002,d.y*.7-Kay*.6)).rgb*Damla*.6;return (f*.42+w*.55)*(float3(.13,.15,.20)+AlevGuc.x*float3(.35,.18,.07))*Nit.x;',lp=m.n('LocalPosition'),C=m.tp('C',eal.load_asset(G+'Textures/T_EX_CamSayfa')),Kiragi=m.sp('Kiragi',0),Damla=m.sp('Damla',0),Kay=m.sp('Kay',0),mp=('Nit','AlevGuc')),'MP_EMISSIVE_COLOR');m.bit()
    # Yağış: kamerayı saran küre; her bakış ışını dört dik silindirle kesişir, derinlikle örtülür. Damla ve taneleri rampanın projektörü ve alev aydınlatır. Ortu: çatı altında 0.
    m=Mat('M_EX_Yagis','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);m.m.set_editor_property('disable_depth_test',True)
    m.cik(m.h(ISK+GUR+r"""float3 d=normalize(wp-cam);float yat=max(length(d.xy),.02);float az=atan2(d.y,d.x)*.1591549;float3 top=0.;float t=Clock.x;
for(int i=0;i<4;i++){float R=i==0?1.1:i==1?3.2:i==2?8.5:22.;float s=R/yat;float gor=smoothstep(s*100.-15.,s*100.+15.,Dz/max(dot(d,View.ViewForward),.05));if(gor<.01)continue;
 float3 p=d*s;float N=i==0?64.:i==1?150.:i==2?330.:620.;float x=az*N+(Karli.x>.5?.35*sin(p.z*1.1+t*.8+i):.0)+p.z*.10*N/(6.28*R);float hx=floor(x);float r1=isi.h(float2(hx,i*7.+1.));
 float hiz=Karli.x>.5?1.15+r1*.5:8.2+r1*1.6;float boy=Karli.x>.5?.55+.25*i:1.7+.5*i;float z=((p.z+(cam.z-Saha.z)*.01)+t*hiz)/boy+r1*13.;float hz=floor(z);float2 rr=float2(isi.h(float2(hx+.5,hz)),isi.h(float2(hx+3.7,hz+9.)));
 float2 u=float2(frac(x)-.2-.6*rr.x,frac(z)-.25-.5*rr.y);float g=2.*3.14159*R/N;float k;
 if(Karli.x>.5){float yc=.011+.012*rr.x;float2 q=float2(u.x*g,u.y*boy);k=smoothstep(yc,yc*.35,length(q))*.55;}
 else{float w=max(.0016,R*.00075);k=smoothstep(w,0.,abs(u.x*g))*smoothstep(.5,.0,abs(u.y)*boy/(.16+.05*i))*.30;}
 k*=step(rr.y,Karli.x>.5?.75:.60)*exp(-abs(p.z)/(R*5.));float3 pm=(cam-Saha.xyz)*.01+p;float3 is_=isi.g(pm,float3(0.,0.,1.),1.,Safak.x,AlevGuc.x,(Alev.xyz-Saha.xyz)*.01);top+=k*gor*(is_+float3(.05,.06,.085));}
return top*Yagis.x*Ortu*.92"""+PE+';',wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Dz=m.n('SceneDepth'),Ortu=m.sp('Ortu',1),mp=ISM),'MP_EMISSIVE_COLOR');m.bit()
    # göktaşı: Cizgi=0 yuvarlak parlama, Cizgi=1 havada yanan iz (baş uv.x=1). Renk: uzaydan çekilmiş karelerdeki gibi beyaz baş, yeşilimsi kuyruk
    m=Mat('M_EX_Goktasi','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True)
    m.cik(m.h('float2 c=(uv-.5)*2.;float r=length(c);float3 g=float3(1.,.90,.74)*(exp(-r*r*26.)*1.6+exp(-r*5.)*.35)*saturate((1.-r)*4.);float t=saturate(uv.x);float w=abs(c.y)/(.10+.55*t*t);float3 s=lerp(float3(.30,1.,.62),float3(1.,1.,.96),smoothstep(.80,.99,t))*exp(-w*w*4.)*pow(t,2.6)*(1.-smoothstep(.985,1.,t))*(1.-smoothstep(.8,1.,abs(c.y)));return lerp(g,s,Cizgi)*Guc'+PE+';',uv=m.n('TextureCoordinate'),Guc=m.sp('Guc',1),Cizgi=m.sp('Cizgi',0)),'MP_EMISSIVE_COLOR');m.bit()
    # Yaşayan Ay: ay aracı, eski cihazlar
    lit('M_EX_Turuncu','return float3(.52,.17,.035)*(.70+.40*q.n(lp*.12))*(.80+.25*q.n(lp*.9));',0.,'.62');lit('M_EX_Koyu','return float3(.030,.030,.032)*(.7+.6*q.n(lp*.25));',.1,'.55')
    lit('M_EX_Tel','float3 w=lp*1.6;float g=abs(frac(w.x+w.z)-.5)+abs(frac(w.y-w.z)-.5);return lerp(float3(.050,.050,.052),float3(.42,.42,.43),smoothstep(.30,.62,g));',.8,'.45')
    lit('M_EX_Cam','return float3(.05,.07,.11);',.9,'.06');lit('M_EX_Plaka','float2 g=abs(frac(float2(lp.y/34.,(lp.z+lp.x*.25)/3.2))-.5);float s=smoothstep(.30,.36,g.y)*step(q.n(float3(floor(lp.y*1.2),floor(lp.z/3.2),3.)),.62)*step(abs(lp.y),14.);return lerp(float3(.58,.57,.54),float3(.10,.10,.10),s)*(.85+.2*q.n(lp*.3));',.9,'.34')
    m=Mat('M_EX_Supurme','Materials',material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT);uv=m.n('TextureCoordinate')
    m.cik(m.n('Constant3Vector',constant=unreal.LinearColor(.27,.262,.25,1)),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.95),'MP_ROUGHNESS')
    m.cik(m.h(GUR+'float2 c=(uv-.5)*2.;float r=length(c);float a=atan2(c.y,c.x);float isin=q.n(float3(cos(a)*6.,sin(a)*6.,1.))*.6+q.n(float3(cos(a)*19.,sin(a)*19.,r*3.))*.4;return saturate(1.-smoothstep(.18,.95,r+(isin-.5)*.55))*(.35+.65*isin)*.42;',M1,uv=uv),'MP_OPACITY');m.bit()
    m=Mat('M_EX_AracTozu','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);m.m.set_editor_property('used_with_instanced_static_meshes',True);uv=m.n('TextureCoordinate');al=m.n('PerInstanceCustomData',data_index=0)
    m.cik(m.h('return float3(.44,.43,.41)'+PE+';',uv=uv),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+'float2 c=(uv-.5)*2.;float r=length(c);return saturate((1.-r)*(1.-r)*(.6+.8*q.n(float3(uv*7.,al*9.)))*al*.55);',M1,uv=uv,al=al),'MP_OPACITY');m.bit()
@adim('Sefer modelleri')
def _():
    gv=eal.load_asset('/Game/_Project/Exterior/LM/SM_A9_LM_Govde');Y={}
    for i,s in enumerate(gv.get_editor_property('static_materials')): Y[str(s.get_editor_property('imported_material_slot_name')).split('.')[0]]=s.get_editor_property('material_interface')
    modeller(KX+'Modeller/','M_','EX_',Y)
@adim('Sefer sesleri')
def _():
    R['ses']=[]
    for S,D,on in((P+'Kaynak_Varliklar/08_Ses/Expedition/',EX+'Audio','SW_EX_'),(P+'Kaynak_Varliklar/08_Ses/Telsiz/','/Game/_Project/Audio/A9/Telsiz','SW_A9_T_EX_')):
        for f in sorted(os.listdir(S)):
            if not(f.endswith('.wav') and f.startswith(on)): continue
            t=unreal.AssetImportTask()
            for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
            at.import_asset_tasks([t]);x=eal.load_asset(D+'/'+f[:-4]);R['ses'].append([f,round(x.get_editor_property('duration'),2) if x else None])
            if x is None: R['hata'].append('ses '+f)
R['bitti']=True;kaydet()
