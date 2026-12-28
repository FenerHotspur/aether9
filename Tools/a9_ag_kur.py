# AĞIR KURTARMA görevinin sahası (Unreal): zincir, gergi, takoz, kelepçe, buhar -> /Game/Florida/AgirKurtarma; rıhtım betonu ve teslim yeri -> 3 km haritası (AG_ etiketi). Önce: Tools/blender/a9_ag.py cik, a9_ak_ses.py
#   py Tools/a9_kos.py a9_ag_kur.py      Rapor: Saved/A9_AG_Kur.json      Yalnız /Game/Florida yazılır; yerler YERLESIM_DEFTERI.csv
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_r=open(_q+'Tools/a9_rp_kur.py',encoding='utf-8').read()
exec(_r[:_r.index('RM={}')].replace("'A9_RP_Kur'","'A9_AG_Kur'"));exec(_r[_r.index('def zem(x,y):'):_r.index('def kur():')])
exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
import glob as g2
KU='AgirKurtarma';KG=KF+'AgirKurtarma/gorev/';JG=j_.load(open(KG+'A9_AG.json'));GM={};SR_=(-606.,-1306.);ST_=(745.,-806.);ARM.update(AgGergi=((.40,.050,.022),.44,0.,1.,.8,1.,1))
@adim('Görevin malzemeleri')
def _():
    for n in JG['_']['mal']:
        if n in('AK_BetonR','AK_BetonT','AK_Buhar','AK_Damla'): continue
        a={'CK_':'Ck','MP_':'','AK_':'Ag'}[n[:3]]+n[3:].replace('GergiBoya','Gergi');y_=G+KU+'/Malzeme/M_AK_'+a;GM[n]=eal.load_asset(y_) if eal.does_asset_exist(y_) else arac_mal(a,KU+'/Malzeme',on='M_AK_')
    B=GUR+'float g1=q.b(float3(p*.05,3.)),g2=q.b(float3(p*.34,7.)),g3=q.b(float3(p*2.3,11.));float uz=smoothstep(10.,120.,length(wp-cam)*.01);float2 h=frac(p/6.1)-.5;float2 i=floor(p/6.1);float d=min(.5-abs(h.x),.5-abs(h.y))*6.1;float rn=frac(sin(dot(i,float2(127.1,311.7)))*43758.5);'
    # eski beton: yansıtma 0,20-0,30 (ISIK_KITABI.md); derz, su lekesi, tekerin izi, yağın damladığı yer, boya
    def m_(ad,mer,kod):
        m=MatF('M_AK_'+ad,KU+'/Malzeme',used_with_instanced_static_meshes=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
        c=m.h('float2 p=wp.xy*.01-float2(%g,%g);'%mer+B+'''float3 c=lerp(float3(.205,.193,.170),float3(.300,.286,.255),rn*.45+g2*.55)*(.84+.32*g1)*(.92+.16*g3);c*=1.-.60*smoothstep(.055,.014,d)*(1.-uz*.7);c*=1.-.15*smoothstep(.6,.0,d)*g2;c*=lerp(1.,.74,smoothstep(.55,.75,g1*.55+g2*.45));
'''+kod+'return max(c,0.);',wp=wp,cam=cam);m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.86),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);GM['AK_'+ad]=m.m
    # rıhtım: dorsenin iki teker izi (y -6,5), vincin ayak basmaları, denizden gelen tuz
    m_('BetonR',SR_,'''float iz=smoothstep(.34,.12,abs(abs(p.y+6.5)-1.02))+.7*smoothstep(.34,.12,abs(abs(p.y)-1.05))*step(-22.,p.x);c=lerp(c,float3(.075,.070,.062),saturate(iz)*(.18+.42*g2)*smoothstep(33.,20.,abs(p.x)));
float yag=smoothstep(1.5,.2,length((p-float2(-12.6,-6.4))*float2(.7,1.))+.6*g2)+.6*smoothstep(.9,.1,length(p-float2(5.8,.5))+.5*g2);c=lerp(c,float3(.030,.028,.026),saturate(yag)*.72);c=lerp(c,float3(.42,.41,.385),.20*smoothstep(.55,.8,g1)*smoothstep(4.,11.,p.y*-1.));
''')
    # teslim yeri: beyaz çizgi dorsenin durduğu dikdörtgendir (19 x 3,6 m); çok basılan yerde silinmiş
    m_('BetonT',ST_,'''float2 k=abs(p)-float2(9.5,1.8);float ci=smoothstep(.066,.050,abs(max(k.x,k.y)));float2 k2=abs(p-float2(0.,7.4))-float2(9.5,1.8);ci=max(ci,smoothstep(.066,.050,abs(max(k2.x,k2.y))));float asn=smoothstep(.30,.62,g2*.7+g3*.45-.18*smoothstep(.6,.1,abs(abs(p.y)-1.0)));
float iz=smoothstep(.36,.12,abs(abs(p.y)-1.02));c=lerp(c,float3(.080,.075,.066),saturate(iz)*(.16+.40*g2)*smoothstep(32.,16.,abs(p.x)));c=lerp(c,float3(.56,.55,.51)*(.86+.2*g3),ci*(.35+.65*asn));float yag=smoothstep(1.2,.1,length((p-float2(13.4,.4))*float2(.7,1.))+.6*g2);c=lerp(c,float3(.032,.030,.028),yag*.7);
''')
    # buhar: yumuşak kenarlı, göğün ve güneşin rengini alan yarı saydam yaprak
    m=MatF('M_AK_Buhar',KU+'/Malzeme',blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);uv=m.n('TextureCoordinate');pg=lambda ad,i,v:m.n('ScalarParameter',parameter_name=ad,default_value=v,use_custom_primitive_data=True,primitive_data_index=i);op,to=pg('Dolu',1,0.),pg('Tohum',2,0.);tm=m.n('Time');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    m.cik(m.h('return (float3(ga.x,ga.y,ga.z)*.95+ir.xyz*max(iy.z,0.)*.55)*float3(.90,.92,.94)*17000.;',tm=tm),'MP_EMISSIVE_COLOR')
    m.cik(m.h(GUR+'float2 c=uv-.5;float r=length(c)*2.;float3 a=float3(uv*2.6+to*7.3,tm*.35+to*3.1);float n=q.b(a)*.65+q.b(a*2.7+3.1)*.35;float e=smoothstep(1.,.12,r+(.5-n)*.95);return saturate(e*(.35+.95*n)*op*.60)*smoothstep(25.,120.,length(wp-cam));',AF1,uv=uv,op=op,to=to,tm=tm,wp=wp,cam=cam),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False);GM['AK_Buhar']=m.m
    # ıslak iz: zemini karartır, alçak açıdan göğü yansıtır; kenarı düzensizdir, büyüklük örnekten gelir
    m=MatF('M_AK_Damla',KU+'/Malzeme',blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,used_with_instanced_static_meshes=True);uv=m.n('TextureCoordinate');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS')
    m.cik(m.h('float3 e=normalize(cam-wp);float f=.02+.98*pow(1.-saturate(e.z),5.);return float3(ga.x,ga.y,ga.z)*f*.9*17000.;',wp=wp,cam=cam),'MP_EMISSIVE_COLOR')
    m.cik(m.h(GUR+'float2 c=uv-.5;float r=length(c)*2.;float3 a=float3(wp.xy*.045,1.7);float n=q.b(a)*.6+q.b(a*2.9+4.)*.4;float e=smoothstep(.92,.70,r+(.5-n)*.75);return e*.62*smoothstep(9000.,5000.,length(wp-cam));',AF1,uv=uv,wp=wp,cam=cam),'MP_OPACITY');m.bit();eal.save_loaded_asset(m.m,False);GM['AK_Damla']=m.m
@adim('Araçların canlı aynası')
def _():
    m=MatF('M_AR_AynaCanli','Kamyonet/Malzeme',blend_mode=unreal.BlendMode.BLEND_MASKED,shading_model=unreal.MaterialShadingModel.MSM_UNLIT);uv=m.n('TextureCoordinate');g_=m.n('TextureObjectParameter',parameter_name='Goruntu',texture=INCE_,sampler_type=ALIN);t=m.n('TextureSample',texture=INCE_,sampler_type=ALIN);yv=m.n('ScalarParameter',parameter_name='Yuvarlak',default_value=0.)
    # resim aynadır: yatay ters okunur; kenarda gümüş kararır, camda ince toz
    m.cik(m.h('float2 u=float2(1.-uv.x,uv.y);float gw,gh;g.GetDimensions(gw,gh);float2 tx=1./float2(gw,gh);float3 c=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)c+=g.SampleLevel(gSampler,u+tx*float2(i,j)*1.2,0.).rgb/9.;float2 k=abs(uv-.5)*2.;float r=lerp(max(k.x,k.y),length(k),yv);float leke=smoothstep(.62,.86,d.b*.7+d.a*.3)*.10;c*=float3(.80,.83,.82)*(1.-.45*smoothstep(.86,1.,r));return c+(float3(ga.x,ga.y,ga.z)*.7+ir.xyz*max(iy.z,0.)*.2)*17000.*leke*.35;',uv=uv,g=g_,d=(t,'RGBA'),yv=yv),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float2 k=abs(uv-.5)*2.;return yv>.5?step(length(k),1.):1.;',AF1,uv=uv,yv=yv),'MP_OPACITY_MASK');m.bit();eal.save_loaded_asset(m.m,False)
@adim('Görevin modelleri')
def _():
    for ad in JG:
        if ad=='_': continue
        n_='SM_AK_'+ad;o=iceri(KG+n_+'.fbx',KU,n_);z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
        for i,q in enumerate(o.get_editor_property('static_materials')):
            n=str(q.get_editor_property('imported_material_slot_name')).split('.')[0]
            if GM.get(n): o.set_material(i,GM[n])
            else: R['hata'].append('malzeme yok %s %s'%(n_,n))
        if ad[:4]=='Saha': o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        else: unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(o)
        eal.save_loaded_asset(o,False)
@adim('Görevin sesleri')
def _():
    for f in g2.glob(KG+'ses/SW_AK_*.wav'): w=iceri(f,KU+'/Ses',os.path.basename(f)[:-4]);w.set_editor_property('looping',f.endswith('Buhar.wav'));eal.save_loaded_asset(w,False);R['ses']=R.get('ses',0)+1
    for f in g2.glob(KF+'Kamyonet/ses/SW_MP_Yol?_?.wav'): w=iceri(f,'Kamyonet/Ses',os.path.basename(f)[:-4]);w.set_editor_property('looping',True);eal.save_loaded_asset(w,False);R['lastik']=R.get('lastik',0)+1
def kur():
    le.load_level(HAR)
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith('AG_'): ea.destroy_actor(a)
    K=ea.spawn_actor_from_class(unreal.A9PlantField,V(0.,0.,0.));K.set_actor_label('AG_Saha');K.set_editor_property('is_spatially_loaded',False);R['konan']={}
    mt=lambda n:next(([kopya(x_.split('.')[0]) if x_ else None for x_ in g['mat']] for g in L if g['n']==n),None);yl=lambda n:next((g['m'].split('.')[0] for g in L if g['n']==n),'/Game/Aether9/EarthSide/Meshes/'+n)
    T=lambda x,y,z,yaw: unreal.Transform(V(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,yaw),V(1.,1.,1.))
    def diz(yol,mats,Tr,golge=True,gor=0,kat=True):
        o=eal.load_asset(kati(yol) if '/Florida/' not in yol else yol)
        if not o: R['hata'].append('model yok '+yol);return
        if not mats: mats=[kopya(q_.get_editor_property('material_interface').get_path_name().split('.')[0]) if q_.get_editor_property('material_interface') else None for q_ in o.get_editor_property('static_materials')]
        R['konan'][yol.split('/')[-1]]=K.lay(o,mats,Tr,kat,golge,gor)
    # beton: üstü, altındaki en yüksek zeminin 5 cm üstünde
    ust=lambda c,a,b:max(zem(c[0]+x,c[1]+y) for x in range(-int(a),int(a)+1,2) for y in range(-int(b),int(b)+1,2))+.05
    zr,zt=ust(SR_,31,11),ust(ST_,30,16);R['z']=[zr,zt];diz(G+KU+'/SM_AK_SahaR',[GM['AK_BetonR']],[T(*SR_,zr,0.)],False);diz(G+KU+'/SM_AK_SahaT',[GM['AK_BetonT']],[T(*ST_,zt,0.)],False)
    # rıhtımın eşyası: her birinin işi YERLESIM_DEFTERI.csv'de
    for n,Y in(('SM_HV_MkDuba',[(-630.,-1296.6,0),(-586.,-1296.6,0),(-586.,-1303.4,0),(-611.5,-1303.4,0)]),('SM_HV_MkPalet',[(-589.,-1315.2,8),(-586.6,-1315.4,-4)]),('SM_HV_MkVarilMavi',[(-583.2,-1315.4,20),(-582.4,-1314.7,70)]),('SM_HV_MkJen',[(-579.6,-1300.,90)])):
        diz(yl(n),mt(n),[T(x,y,zr,a) for x,y,a in Y])
    diz(yl('SM_HV_MkSandik'),mt('SM_HV_MkSandik'),[T(-589.,-1315.2,zr+.142,8)])
    for n,Y in(('SM_HV_MkDuba',[(733.,-801.6,0),(757.,-801.6,0)]),('SM_HV_MkPalet',[(770.,-819.,-6)]),('SM_HV_MkBariyer',[(720.,-796.,90)])): diz(yl(n),mt(n),[T(x,y,zt,a) for x,y,a in Y])
    I=[(-634.,-1318.,zr,60.),(-578.,-1318.,zr,120.),(717.,-821.,zt,45.),(773.,-821.,zt,135.)];diz(yl('SM_US_Isik'),mt('SM_US_Isik'),[T(x,y,z,a) for x,y,z,a in I])
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
        if '/Florida/' not in p.get_path_name(): R.setdefault('dokunulmayan',[]).append(p.get_name())
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
