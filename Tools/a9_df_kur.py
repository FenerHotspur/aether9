# CEP DEFTERLERİ (Unreal): açık defter modelleri, sayfa ve kapak malzemeleri, üç dilde el yazısı -> /Game/Florida/Defter.   Rapor: Saved/A9_DF_Kur.json
#   py Tools/a9_kos.py a9_df_kur.py      Kaynak: Kaynak_Varliklar/Florida/Defter/cikti (Tools/defter/doku.py, model.py). Oyunda: UA9Notebook
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_DF_Kur'))
import sys,os
_b=open(_q+'Tools/a9_fl_bina.py',encoding='utf-8').read();exec(_b[_b.index('def model('):_b.index('def dis_mal(')])      # model(): FBX'i alır, Nanite kapalı
sys.path.insert(0,P+'Tools/defter');from kisiler import KISI,PILOT
KISI=dict(KISI,Pilot=PILOT)
KD=KF+'Defter/cikti/';FD='Defter';S=unreal.MaterialSamplerType;TC=unreal.TextureCompressionSettings;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4;MD={}
def dk(n): return unreal.load_asset(G+FD+'/'+n)
@adim('Defter dokuları')
def _():
    for ad in KISI:
        for y in('Kap','Sayfa','Yazi_EN','Yazi_DA','Yazi_TR'):
            n='T_DF_%s_%s'%(ad,y);t=iceri(KD+n+'.png',FD,n)
            for k,v in dict(srgb='Yazi' not in y,compression_settings=TC.TC_BC7,max_texture_size=2048,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): t.set_editor_property(k,v)
            eal.save_loaded_asset(t,False)
@adim('Defter malzemeleri')
def _():
    for tur in('Kap','Sayfa'):
        m=MatF('M_DF_'+tur,FD,two_sided=True);wp,cam,cv=m.n('WorldPosition'),m.n('CameraPositionWS'),m.n('CameraVectorWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor');nw=m.n('PixelNormalWS');ko=m.n('ScalarParameter',parameter_name='Kapali',default_value=0.)
        tx=m.n('TextureObjectParameter',parameter_name='Resim',texture=dk('T_DF_Eddie_'+tur),sampler_type=S.SAMPLERTYPE_COLOR)
        if tur=='Sayfa':
            # R yazı, G üstünü çizme. Satır, dokunun yüksekliğinden bulunur; yeni satır soldan sağa yazılır
            ya=m.n('TextureObjectParameter',parameter_name='Yazi',texture=dk('T_DF_Eddie_Yazi_EN'),sampler_type=S.SAMPLERTYPE_LINEAR_COLOR);q=[m.n('ScalarParameter',parameter_name=a,default_value=v) for a,v in(('Ust',.115),('Ara',.074),('Sol',.535),('Yazilan',6.),('Cizilen',0.),('CizYeni',-1.),('CizPay',1.))];kl=m.n('VectorParameter',parameter_name='Kalem',default_value=unreal.LinearColor(.036,.034,.038,1.))
            x=m.h('''float4 a=t.Sample(tSampler,uv);float2 e=float2(1./2048.,0.);float3 w=y.Sample(ySampler,uv).rgb;float i=floor((uv.y-ust+ara*.72)/ara);
float s=uv.x<.5?0.:(i<floor(yazilan)?1.:(i==floor(yazilan)?1.-smoothstep(-.012,.012,uv.x-lerp(sol,.99,frac(yazilan))):0.));float c=i<0.||i>15.||uv.x<.5?0.:fmod(floor(cizilen/exp2(i)),2.);if(i==cyeni)c*=1.-smoothstep(-.012,.012,uv.x-lerp(sol,.99,cpay));
float k=saturate(max(max(w.r*s,w.g*c),uv.x<.5?w.b:0.)*1.35);return float4(lerp(a.rgb,kl.rgb,saturate(k)),k);''',F4,t=tx,y=ya,uv=uv,ust=q[0],ara=q[1],sol=q[2],yazilan=q[3],cizilen=q[4],cyeni=q[5],cpay=q[6],kl=kl)
            c=m.h('return x.rgb*lerp(.42,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return .90-.34*saturate(x.a);',F1,x=x),'MP_ROUGHNESS')
            nm=m.h('float2 e=float2(1.2/2048.,0.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e.xy).rgb,L),d=dot(t.Sample(tSampler,uv+e.yx).rgb,L);return normalize(float3((a-b)*1.7,(a-d)*1.7,1.));',t=tx,uv=uv)
        else:
            x=m.h('return t.Sample(tSampler,uv);',F4,t=tx,uv=uv);c=m.h('return x.rgb*lerp(.30,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return x.a;',F1,x=x),'MP_ROUGHNESS')
            nm=m.h('float2 e=float2(1.2/2048.,0.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e.xy).rgb,L),d=dot(t.Sample(tSampler,uv+e.yx).rgb,L);return normalize(float3((a-b)*2.6,(a-d)*2.6,1.));',t=tx,uv=uv)
        m.cik(nm,'MP_NORMAL');m.cik(m.n('Constant',r=.28),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
        # çatı altında gökten gelen ışık azalır; gece kâğıt, göz alışınca seçilecek kadar okunur
        isikla(m,c,wp,cam,nw,yan='float gu=dot(am,float3(.3,.59,.11));yan_=-c*am*.55*ko+c*max(0.,.030-gu)*float3(.80,.90,1.10);',gol='0.',ko=ko);m.bit();eal.save_loaded_asset(m.m,False);MD[tur]=m.m
@adim('Çevrilen yaprak')
def _():      # yaprak dikişten başlayıp sabit eğrilikle bükülür: Aci dipteki açı, Bukum uca kadar eklenen açı. Eksenleri oyun verir (UA9Notebook)
    m=MatF('M_DF_Yaprak',FD,two_sided=True,tangent_space_normal=False);wp,cam,cv=m.n('WorldPosition'),m.n('CameraPositionWS'),m.n('CameraVectorWS');uv=m.n('TextureCoordinate');s=lambda a,v:m.n('ScalarParameter',parameter_name=a,default_value=v);v=lambda a,q:m.n('VectorParameter',parameter_name=a,default_value=unreal.LinearColor(*q));A,B,En,ko=s('Aci',0.),s('Bukum',0.),s('En',10.),s('Kapali',0.);ex,ez=v('EksenX',(1.,0.,0.,0.)),v('EksenZ',(0.,0.,1.,0.))
    m.cik(m.h('float t=uv.x;float b=abs(b_)<.002?.002:b_;float x=en/b*(sin(a+b*t)-sin(a)),z=en/b*(cos(a)-cos(a+b*t));return ex.xyz*(x-t*en)+ez.xyz*z;',uv=uv,a=A,b_=B,en=En,ex=ex,ez=ez),'MP_WORLD_POSITION_OFFSET')
    n=m.h('float f=a+b_*uv.x;float3 n=normalize(ez.xyz*cos(f)-ex.xyz*sin(f));return n*(dot(n,cv)<0.?-1.:1.);',uv=uv,a=A,b_=B,ex=ex,ez=ez,cv=cv);m.cik(n,'MP_NORMAL')
    tx=m.n('TextureObjectParameter',parameter_name='Resim',texture=dk('T_DF_Eddie_Sayfa'),sampler_type=S.SAMPLERTYPE_COLOR)
    c=m.h('float f=a+b_*uv.x;float on=dot(ez.xyz*cos(f)-ex.xyz*sin(f),cv)>0.?1.:0.;float u=te>.5?.435-.43*uv.x:.565+.43*uv.x;float3 c=t.Sample(tSampler,float2(u,uv.y)).rgb;return c*lerp(.45,1.,smoothstep(0.,.16,uv.x));',t=tx,uv=uv,a=A,b_=B,ex=ex,ez=ez,cv=cv,te=s('Temiz',0.))      # Temiz 1: sol sayfa (yanık, leke her yaprakta yinelenmesin)
    m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.28),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    # ince kâğıt: arkasından gelen ışık biraz geçer
    isikla(m,c,wp,cam,n,yan='yan_=-c*am*.55*ko+c*c*float3(ga.x,ga.y,ga.z)*.16*(1.-ko);',gol='0.',ko=ko);m.bit();eal.save_loaded_asset(m.m,False);MD['Yaprak']=m.m
@adim('Takılı parçalar')
def _():      # lastik, bağ, kalem, ip (Tools/defter/ek.py). G: bağın boyu, Acik'tan ötesi çözülmüştür
    n='T_DF_Ek';t=iceri(KD+n+'.png',FD,n)
    for k,v in dict(srgb=True,compression_settings=TC.TC_BC7,max_texture_size=2048).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False)
    m=MatF('M_DF_Ek',FD,two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.5);wp,cam=m.n('WorldPosition'),m.n('CameraPositionWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor');nw=m.n('PixelNormalWS');ko,ac=[m.n('ScalarParameter',parameter_name=a,default_value=v) for a,v in(('Kapali',0.),('Acik',1.1))]
    tx=m.n('TextureObject',texture=t,sampler_type=S.SAMPLERTYPE_COLOR);x=m.h('return t.Sample(tSampler,uv);',F4,t=tx,uv=uv);c=m.h('return x.rgb*lerp(.4,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return x.a;',F1,x=x),'MP_ROUGHNESS');m.cik(m.h('return g<=a?1.:0.;',F1,g=(vc,'G'),a=ac),'MP_OPACITY_MASK')
    m.cik(m.h('float2 e=float2(1./2048.,0.),f=float2(0.,1./2048.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e).rgb,L),d=dot(t.Sample(tSampler,uv+f).rgb,L);return normalize(float3((a-b)*2.4,(a-d)*2.4,1.));',t=tx,uv=uv),'MP_NORMAL')
    m.cik(m.n('Constant',r=.3),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');isikla(m,c,wp,cam,nw,yan='yan_=-c*am*.55*ko;',gol='0.',ko=ko);m.bit();eal.save_loaded_asset(m.m,False)
    for f in('Earl_Ek','Oyuncu_Ek','Oyuncu_Kalem','Walt_Ip','Kanca_Ip','Gazeteci_Ip','Eddie_Kalem','Evi_Kalem'): model(KD+'SM_DF_%s.fbx'%f,'SM_DF_'+f,FD,m.m,False);R.setdefault('ek',[]).append(f)
    # pilotun lambası: kırmızı cam. Yanik 0 sönük, 1 yanık
    m=MatF('M_DF_Lamba',FD);wp,cam,cv=m.n('WorldPosition'),m.n('CameraPositionWS'),m.n('CameraVectorWS');nw=m.n('VertexNormalWS');ya=m.n('ScalarParameter',parameter_name='Yanik',default_value=0.);c=m.h('return float3(.16,.004,.006);');m.cik(m.n('Constant',r=.08),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.6),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    isikla(m,c,wp,cam,nw,yan='float fr=saturate(dot(normalize(nw),normalize(cv)));yan_=float3(1.,.05,.02)*ya*(.35+2.2*fr*fr);',gol='0.',cv=cv,ya=ya);m.bit();eal.save_loaded_asset(m.m,False);model(KD+'SM_DF_Pilot_Isik.fbx','SM_DF_Pilot_Isik',FD,m.m,False)
@adim('Defter sesleri')
def _():
    for f in sorted(os.listdir(KF+'Defter/ses')):
        if f.endswith('.wav'): w=iceri(KF+'Defter/ses/'+f,FD,f[:-4]);w.set_editor_property('looping',False);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(f[:-4])
@adim('Defter modelleri')
def _():
    for ad,q in KISI.items():
        M={}
        for tur in('Kap','Sayfa','Yaprak'):
            n='MI_DF_%s_%s'%(ad,tur);yol=G+FD+'/'+n;mi=eal.load_asset(yol) if eal.does_asset_exist(yol) else at.create_asset(n,G+FD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());mel.set_material_instance_parent(mi,MD[tur]);mel.set_material_instance_texture_parameter_value(mi,'Resim',dk('T_DF_%s_%s'%(ad,'Kap' if tur=='Kap' else 'Sayfa')))
            if tur=='Sayfa':
                mel.set_material_instance_texture_parameter_value(mi,'Yazi',dk('T_DF_%s_Yazi_EN'%ad))
                for a,v in(('Ust',q['ust']),('Ara',q['ara']),('Sol',.5+q['sol'])): mel.set_material_instance_scalar_parameter_value(mi,a,v)
                mel.set_material_instance_vector_parameter_value(mi,'Kalem',unreal.LinearColor(*q.get('kalem',(.036,.034,.038)),1.))
            if tur=='Yaprak': mel.set_material_instance_scalar_parameter_value(mi,'Temiz',1. if ad in('Walt','Gazeteci','Earl') else 0.)
            mel.update_material_instance(mi);eal.save_loaded_asset(mi,False);M[tur]=mi
        for p in(('Sag','Sol') if ad=='Pilot' else ('Sag','Sol','Sirt','Yaprak')):
            n='SM_DF_%s_%s'%(ad,p);x=model(KD+n+'.fbx',n,FD,M['Kap'],False);L=list(x.get_editor_property('static_materials'));Y=[]
            for s in L:
                y=str(s.get_editor_property('imported_material_slot_name'));s.set_editor_property('material_interface',M['Sayfa' if 'Sayfa' in y else 'Yaprak' if p=='Yaprak' else 'Kap']);Y.append(y)
            x.set_editor_property('static_materials',L);
            if p=='Yaprak': x.set_editor_property('positive_bounds_extension',unreal.Vector(4,4,q['olcu'][0]+4));x.set_editor_property('negative_bounds_extension',unreal.Vector(2*q['olcu'][0]+4,4,q['olcu'][0]+4))
            eal.save_loaded_asset(x,False);b=x.get_bounds().box_extent;R.setdefault('model',{})[n]=[Y,round(b.x,2),round(b.y,2),round(b.z,2)]
@adim('Kâğıt harita')
def _():      # sekiz panel ve on iki iğne (Tools/defter/harita.py). Murekkep: oyunun çizdiği yazı ve kalem izi, önceden çarpılmış saydamlıkla
    for n,b in(('T_HR_Harita',4096),('T_HR_Kapak',1024),('T_HR_Igne',2048)):
        t=iceri(KD+n+'.png',FD,n)
        for k,v in dict(srgb=True,compression_settings=TC.TC_BC7,max_texture_size=b,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False)
    MH={}
    for ad,do,px,gu in(('Harita','T_HR_Harita',(4096,2048),2.0),('Arka','T_HR_Kapak',(1024,1024),2.2),('Igne','T_HR_Igne',(2048,2048),2.0)):
        m=MatF('M_HR_'+ad,FD,two_sided=False);wp,cam=m.n('WorldPosition'),m.n('CameraPositionWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor');nw=m.n('PixelNormalWS');ko=m.n('ScalarParameter',parameter_name='Kapali',default_value=0.);tx=m.n('TextureObject',texture=dk(do),sampler_type=S.SAMPLERTYPE_COLOR)
        if ad=='Harita':
            mu=m.n('TextureObjectParameter',parameter_name='Murekkep',texture=dk(do),sampler_type=S.SAMPLERTYPE_COLOR);x=m.h('float4 a=t.Sample(tSampler,uv),i=y.Sample(ySampler,uv);return float4(a.rgb*(1.-i.a)+i.rgb,a.a);',F4,t=tx,y=mu,uv=uv)
        else: x=m.h('return t.Sample(tSampler,uv);',F4,t=tx,uv=uv)
        c=m.h('return x.rgb*lerp(.45,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return %s;'%('.42' if ad=='Igne' else 'x.a'),F1,x=x),'MP_ROUGHNESS')
        m.cik(m.h('float2 e=float2(1.3/%d.,0.),f=float2(0.,1.3/%d.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e).rgb,L),d=dot(t.Sample(tSampler,uv+f).rgb,L);return normalize(float3((a-b)*%g*%s,(a-d)*%g*%s,1.));'%(px[0],px[1],gu,'smoothstep(.45,.62,a)' if ad=='Harita' else '1.',gu,'smoothstep(.45,.62,a)' if ad=='Harita' else '1.'),t=tx,uv=uv),'MP_NORMAL')      # baskı çizgisi kabartma değildir: koyu yerde yüzey düzdür
        m.cik(m.n('Constant',r=.42 if ad=='Igne' else .28),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
        isikla(m,c,wp,cam,nw,yan='float gu=dot(am,float3(.3,.59,.11));yan_=-c*am*.55*ko+c*max(0.,.030-gu)*float3(.80,.90,1.10);',gol='0.',ko=ko);m.bit();eal.save_loaded_asset(m.m,False);MH[ad]=m.m
    for n in ['SM_HR_P%d%d'%(r,c) for r in(0,1) for c in range(4)]+['SM_HR_Igne%d'%i for i in range(12)]:
        x=model(KD+n+'.fbx',n,FD,MH['Harita'],False);L=list(x.get_editor_property('static_materials'));Y=[]
        for s in L: y=str(s.get_editor_property('imported_material_slot_name'));s.set_editor_property('material_interface',MH['Igne' if 'Igne' in n else 'Arka' if 'Arka' in y else 'Harita']);Y.append(y)
        x.set_editor_property('static_materials',L);eal.save_loaded_asset(x,False);b=x.get_bounds();R.setdefault('harita',{})[n]=[Y]+[round(float(v),2) for v in(b.origin.x,b.origin.y,b.origin.z,b.box_extent.x,b.box_extent.y,b.box_extent.z)]
@adim('Cep pusulası')
def _():      # sahibin resmi 12 (Tools/defter/pusula.py). Boyanın kalktığı yer pirinçtir: parlaklığı dokunun saydamlığındadır; gök, camda ve pirinçte küçük haritadan yansır
    for n,s in(('T_PS_Pusula',True),('T_PS_Cizik',False)):
        t=iceri(KD+n+'.png',FD,n)
        for k,v in dict(srgb=s,compression_settings=TC.TC_BC7,max_texture_size=2048,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False)
    m=MatF('M_PS_Pusula',FD);wp,cam,cv=m.n('WorldPosition'),m.n('CameraPositionWS'),m.n('CameraVectorWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor');nw=m.n('PixelNormalWS');ko=m.n('ScalarParameter',parameter_name='Kapali',default_value=0.);tx=m.n('TextureObject',texture=dk('T_PS_Pusula'),sampler_type=S.SAMPLERTYPE_COLOR)
    x=m.h('return t.Sample(tSampler,uv);',F4,t=tx,uv=uv);c=m.h('return x.rgb*lerp(.34,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return x.a;',F1,x=x),'MP_ROUGHNESS');m.cik(m.h('return lerp(.85,.34,smoothstep(.30,.52,x.a));',F1,x=x),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
    m.cik(m.h('float2 e=float2(1.3/2048.,0.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e.xy).rgb,L),d=dot(t.Sample(tSampler,uv+e.yx).rgb,L);return normalize(float3((a-b)*1.8,(a-d)*1.8,1.));',t=tx,uv=uv),'MP_NORMAL')
    isikla(m,c,wp,cam,nw,yan='float gu=dot(am,float3(.3,.59,.11));yan_=-c*am*.55*ko+c*max(0.,.030-gu)*float3(.80,.90,1.10);',gol='0.',ko=ko);m.bit();eal.save_loaded_asset(m.m,False)
    g=MatF('M_PS_Cam',FD,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,shading_model=unreal.MaterialShadingModel.MSM_UNLIT);nw=g.n('VertexNormalWS');cv=g.n('CameraVectorWS');uv=g.n('TextureCoordinate');ci=g.n('TextureObject',texture=dk('T_PS_Cizik'),sampler_type=S.SAMPLERTYPE_LINEAR_COLOR);ko=g.n('ScalarParameter',parameter_name='Kapali',default_value=0.)
    g.cik(g.h(GH.HA+'float3 N=normalize(nw),V=normalize(cv),r=reflect(-V,N);float k=t.Sample(tSampler,uv).r,fr=.04+.96*pow(1.-saturate(dot(N,V)),5.),q=saturate(dot(r,normalize(iy.xyz)));r.z=max(r.z,.02);float3 s=lt.SampleLevel(sm,H.uv(normalize(r)),0.);return (s*fr*(1.-.85*ko)+ir.xyz*(pow(q,900.)*2.+pow(q,20.)*k*.12+k*.010)*(1.-ko)+float3(ga.x,ga.y,ga.z)*k*.05)*17000.;',nw=nw,cv=cv,uv=uv,t=ci,ko=ko,wp=g.n('WorldPosition')),'MP_EMISSIVE_COLOR');g.bit();eal.save_loaded_asset(g.m,False)
    for f in('Govde','Kadran','Igne','Bilezik','Kapak','Cam'): x=model(KD+'SM_PS_%s.fbx'%f,'SM_PS_'+f,FD,g.m if f=='Cam' else m.m,False);b=x.get_bounds();R.setdefault('pusula',{})[f]=[round(float(v),2) for v in(b.origin.x,b.origin.y,b.origin.z,b.box_extent.x,b.box_extent.y,b.box_extent.z)]
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
