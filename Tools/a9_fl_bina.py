# KASABANIN BİNALARI (5. aşama): a9_fl_kur.py çağırır (yalnız /Game/Florida altına yazar). Liste: Kaynak_Varliklar/Florida/bina_yer.json; neden ve kaynak: Documentation/KASABA_YERLESIM.md
import json as j_,math,os
BY_=globals().get('BY_AYRI') or j_.load(open(KF+'bina_yer.json'));TC=unreal.TextureCompressionSettings;TA=unreal.TextureAddress;LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
def doku(yol,ad,kl,b,sr,tc):
    t=iceri(yol,kl,ad)
    for k,v in dict(srgb=sr,compression_settings=tc,compression_no_alpha=False,max_texture_size=b,address_x=TA.TA_CLAMP,address_y=TA.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);return t
def model(yol,ad,kl,mal,kati_=True):
    x=iceri(yol,kl,ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,mal)
    if kati_: x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    eal.save_loaded_asset(x,False);return x
def dis_mal(ad,kl,doku_,isik_,yol_):      # dış yüzey: R gök, G yer, B kir, A gece lambaları (dosyada BGRA: kir, yer, gök, lamba); alfa < .10 olan boya kendisi ışıklıdır (tabela, ampul)
    m=MatF(ad,kl,two_sided=True);s=m.n('TextureSample',texture=doku_);l2=m.n('TextureSample',texture=isik_,sampler_type=LIN);mel.connect_material_expressions(m.n('TextureCoordinate',coordinate_index=1),'',l2,'UVs');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
    c=m.h(GUR+'float yk=q.b(wp*.00031);float3 c0=s.rgb*(.90+.20*yk);return c0*lerp(float3(1.,1.,1.),%s,l3.b*%s);'%(('float3(.42,.44,.30)','.80') if yol_ else ('float3(.50,.42,.31)','.62')),s=(s,'RGBA'),wp=wp,l3=(l2,'RGB'))
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return s.a>.40&&s.a<.52?.42:.82;',F1,s=(s,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.22),'MP_SPECULAR')
    isikla(m,c,wp,cam,nw,yan='float2 pi_=l2.rg*l2.rg;am=float3(ga.x,ga.y,ga.z)*pi_.r*1.05+float3(za.x,za.y,za.z)*pi_.g*1.25;float ac_=lerp(.02,1.,ev.z);float am_=(1.-smoothstep(.10,.15,s.a));yan_=c*float3(1.,.82,.58)*la2*la2*4.*3.0*ac_+c*float3(1.5,1.32,1.06)*am_*ac_;',s=(s,'RGBA'),l2=(l2,'RGB'),la2=(l2,'A'));m.bit();eal.save_loaded_asset(m.m,False);return m.m
# cam: göğü yansıtır, dik bakınca saydam, yandan bakınca ayna gibi; üstünde ince toz
m=MatF('M_FL_Cam','Kasaba',blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');vn=m.n('VertexNormalWS')
_F='float3 v=normalize(wp-cam);float3 N=normalize(vn);N*=dot(v,N)>0.?-1.:1.;float nv=saturate(-dot(v,N));float F=.04+.96*pow(1.-nv,5.);F=2.*F/(1.+F);'
m.cik(m.h(GH.HA+_F+'float3 r=reflect(v,N);float yer=smoothstep(.0,-.06,r.z);r.z=max(r.z,.02);float3 s=lt.SampleLevel(sm,H.uv(normalize(r)),0.);s=lerp(s,s*.0+float3(za.x,za.y,za.z)*.30,yer);float o=saturate(F+.025);return (s*F+float3(ga.x,ga.y,ga.z)*.025*.7)/o*17000.;',wp=wp,cam=cam,vn=vn),'MP_EMISSIVE_COLOR');m.cik(m.h(_F+'return saturate(F+.025);',F1,wp=wp,cam=cam,vn=vn),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False);MCAM=m.m
BM={}
for ad,B in BY_.items():
    KB_=KF+B['klasor']+'/';KL_='Kasaba/'+ad
    D9=doku(KB_+B['doku']+'.png',B['doku'],KL_,4096,True,TC.TC_BC7)
    for d in B['dis']:
        I9=doku(KB_+'T_FL_%s_Isik.png'%d,'T_FL_%s_Isik'%d,KL_,2048,False,TC.TC_BC7);BM[d]=model(KB_+'SM_FL_%s.fbx'%d,'SM_FL_'+d,KL_,dis_mal('M_FL_'+d,KL_,D9,I9,d.endswith('Yol')))
    if B.get('cam'): BM[B['cam']]=model(KB_+'SM_FL_%s.fbx'%B['cam'],'SM_FL_'+B['cam'],KL_,MCAM)
    if B.get('ic'):
        k=B['ic'];E9=dict(Esya=doku(KB_+'T_%s_Esya.png'%k,'T_%s_Esya'%k,KL_,4096,True,TC.TC_BC7),Isik=doku(KB_+'T_%s_Isik.png'%k,'T_%s_Isik'%k,KL_,2048,False,TC.TC_VECTOR_DISPLACEMENTMAP))
        mi_=None
        if B.get('yansi'):      # ikinci sürüm iç: kabartı ve odanın yansıması
            E9['Kabart']=doku(KB_+'T_%s_Kabart.png'%k,'T_%s_Kabart'%k,KL_,4096,False,TC.TC_BC7)
            for y9 in('Gun','Lamba'): t9=doku(KB_+'T_%s_Yansi%s.png'%(k,y9),'T_%s_Yansi%s'%(k,y9),KL_,512,False,TC.TC_VECTOR_DISPLACEMENTMAP);t9.set_editor_property('address_x',TA.TA_WRAP);t9.set_editor_property('never_stream',True);t9.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);eal.save_loaded_asset(t9,False);E9['Yansi'+y9]=t9
            E9['Derin']=B['yansi'].get('derin',False);mi_=ic_mal2('M_%s_Esya'%k,KL_,E9,B['yansi'].get('la','l0'),'float bz=0.;float fr=0.;'+B['yansi'].get('ek',''),B['yansi']['kutu'],B['yansi']['yer'],B['yansi'].get('asin',''),B['yansi'].get('kabart',1.),B['yansi'].get('mat',0.))
            if os.path.exists(KB_+'SM_%s_Cam.fbx'%k):      # içerideki cam: odayı yansıtır, dik bakınca saydam
                m=MatF('M_%s_Cam'%k,KL_,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');vn=m.n('VertexNormalWS');yg,yl=[m.n('TextureObject',texture=E9['Yansi'+y9],sampler_type=LIN) for y9 in('Gun','Lamba')]
                _K='float3 v=normalize(wp-cam);float3 N=normalize(vn);N*=dot(v,N)>0.?-1.:1.;float nv=saturate(-dot(v,N));float F=.05+.95*pow(1.-nv,4.);'
                m.cik(m.h('// .SampleLevel(sm\n'+_K+'float3 r=reflect(v,N);float co=%.6f,si=%.6f;r=float3(r.x*co+r.y*si,r.x*si-r.y*co,r.z);float2 c=float2(.5-atan2(r.y,abs(r.x)+abs(r.y)<1e-4?1e-3:r.x)*.15915494,acos(clamp(r.z,-1.,1.))*.31830989);float3 a=yg.SampleLevel(sm,c,1.).rgb,b=yl.SampleLevel(sm,c,1.).rgb;float3 e=a*a*2.*ga.xyz*2.2+b*b*2.*1.3*lerp(.62,1.,ev.z);float o=saturate(F+.03);return (e*F*1.8+float3(.55,.68,.64)*.02)/o*17000.;'%(math.cos(math.radians(B['yaw'])),math.sin(math.radians(B['yaw']))),wp=wp,cam=cam,vn=vn,yg=yg,yl=yl),'MP_EMISSIVE_COLOR');m.cik(m.h(_K+'return saturate(F+.03);',F1,wp=wp,cam=cam,vn=vn),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False);BM[k+'_Cam']=model(KB_+'SM_%s_Cam.fbx'%k,'SM_%s_Cam'%k,KL_,m.m,False)
        mi_=mi_ or ic_mal('M_%s_Esya'%k,KL_,E9,'l0','float bz=0.;float fr=0.;');BM[k]=model(KB_+'SM_%s_Oda.fbx'%k,'SM_%s_Oda'%k,KL_,mi_);PJ_=j_.load(open(KB_+'parca.json'))
        for p in PJ_: BM[k+p['ad']]=model(KB_+'SM_%s_%s.fbx'%(k,p['ad']),'SM_%s_%s'%(k,p['ad']),KL_,mi_)
def kasaba_koy():
    R['bina']={}
    for ad,B in BY_.items():
        x,y,z,yaw=B['x'],B['y'],B['z'],B['yaw'];KB_=KF+B['klasor']+'/';KL_='Kasaba/'+ad;kabuk=None
        for d in B['dis']:
            if d==B.get('kapi',{}).get('model'): continue
            a=koy(G+KL_+'/SM_FL_'+d,x,y,z,yaw,ad='%s_%s'%(ad,d));a.set_editor_property('is_spatially_loaded',False);kabuk=kabuk or a
        if B.get('cam'): a=koy(G+KL_+'/SM_FL_'+B['cam'],x,y,z,yaw,ad=ad+'_Cam');a.static_mesh_component.set_cast_shadow(False);a.set_editor_property('is_spatially_loaded',False)
        if not B.get('ic'): continue
        if B['ic']+'_Cam' in BM: a=koy(G+KL_+'/SM_%s_Cam'%B['ic'],x,y,z,yaw,ad=ad+'_IcCam',carp=False);a.static_mesh_component.set_cast_shadow(False);a.set_editor_property('is_spatially_loaded',False)
        k=B['ic'];a=ea.spawn_actor_from_class(getattr(unreal,B.get('sinif','A9House')),unreal.Vector(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,yaw));b=a.get_editor_property('body');b.set_static_mesh(BM[k]);b.set_editor_property('cast_shadow',False);L=[]
        for p in j_.load(open(KB_+'parca.json')):
            q=unreal.A9Part();kay=p['tur'] in('Kayan','Cekmece')
            for n_,v in dict(name=p['ad'],kind=p['tur'],mesh=BM[k+p['ad']],at=unreal.Vector(p['m'][0]*100.,-p['m'][1]*100.,p['m'][2]*100.),axis=unreal.Vector(p['e'][0],-p['e'][1],p['e'][2]),amount=p['mik']*100. if kay else -p['mik'],room=p.get('oda',-1),stream=p.get('su','None')).items(): q.set_editor_property(n_,v)
            L.append(q)
        K_=B['kapi'];q=unreal.A9Part()
        for n_,v in dict(name='KapiOn',kind='Kapi',mesh=BM[K_['model']],at=unreal.Vector(K_['m'][0]*100.,-K_['m'][1]*100.,K_['m'][2]*100.),axis=unreal.Vector(0.,0.,1.),amount=K_['aci']).items(): q.set_editor_property(n_,v)
        L.append(q);a.set_editor_property('shell',kabuk);a.set_editor_property('place',B.get('yer_adi',ad));a.set_editor_property('parts',L);a.set_actor_label(ad);a.set_editor_property('is_spatially_loaded',False);R['bina'][ad]=dict(parca=len(L),modelsiz=[str(q.get_editor_property('name')) for q in L if not q.get_editor_property('mesh')])
