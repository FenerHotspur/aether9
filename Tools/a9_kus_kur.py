# RIHTIMIN KUŞLARI ve mavnanın bağlama kazıkları (Unreal) -> /Game/Florida/Kuslar ve 3 km haritası (KS_ etiketi). Önce: Tools/blender/a9_kus.py cik, a9_kus_ses.py; a9_ag_kur.py koşmuş olmalı (rıhtım betonu)
#   py Tools/a9_kos.py a9_kus_kur.py      Rapor: Saved/A9_KS_Kur.json      Yalnız /Game/Florida yazılır; yerler YERLESIM_DEFTERI.csv
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_r=open(_q+'Tools/a9_rp_kur.py',encoding='utf-8').read()
exec(_r[:_r.index('RM={}')].replace("'A9_RP_Kur'","'A9_KS_Kur'"));exec(_r[_r.index('def zem(x,y):'):_r.index('def kur():')])
exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
import glob as g2
KU='Kuslar';KG=KF+'Kuslar/';GM={}
RENK=dict(PelikanGovde='.14,.12,.105',PelikanKarin='.075,.06,.05',PelikanEnse='.10,.045,.025',PelikanBas='.58,.52,.36',PelikanGaga='.27,.24,.19',PelikanKese='.10,.085,.07',PelikanKanat='.20,.18,.16',PelikanTelek='.040,.036,.034',PelikanAlt='.16,.145,.13',PelikanAyak='.03,.03,.03',MartiAyak='.085,.020,.020',Goz='.010,.010,.010',MartiBeyaz='.62,.62,.60',MartiBas='.030,.028,.028',MartiGaga='.16,.02,.015',MartiSirt='.16,.17,.185',MartiKara='.02,.02,.02')
def cirp(m,lp,vc,fa,gu,mar):
    # çırpış: kanat omuzdan döner, uç yarım evre geriden gelir (vc.x omuzdan uca pay); süzülürken hafif yukarı V
    o=m.h('float w=vc.x;if(w<.002) return float3(0.,0.,0.);float a=gu*(.62*sin(fa)+.10)+.09;float b=gu*.55*sin(fa-1.15)*w;float d=(a+b)*smoothstep(0.,.12,w);float y=abs(lp.y),z=lp.z,s=sign(lp.y);float2 r=float2(y*cos(d)-z*sin(d),y*sin(d)+z*cos(d));return float3(-gu*%s*w*max(0.,-sin(fa-.6)),(r.x-y)*s,r.y-z);'%('4.' if mar else '9.'),lp=lp,vc=vc,fa=fa,gu=gu)
    tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);unreal.MaterialEditingLibrary.connect_material_expressions(o,'',tr,'');m.cik(tr,'MP_WORLD_POSITION_OFFSET');
@adim('Kuşların malzemeleri')
def _():
    for ad,rk in RENK.items():
        m=MatF('M_KS_'+ad,KU+'/Malzeme',two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition');vc=m.n('VertexColor');pg=lambda a,i:m.n('ScalarParameter',parameter_name=a,default_value=0.,use_custom_primitive_data=True,primitive_data_index=i);fa,gu=pg('Faz',0),pg('Guc',1)
        tuy=ad not in('PelikanGaga','PelikanKese','PelikanAyak','MartiAyak','Goz','MartiGaga');mar=ad.startswith('Marti')
        # tüy: gövde boyunca bindirmeli sıralar; her tüyün ucu açık, dibi koyu
        c=m.h(GUR+'float3 c=float3(%s);%sreturn max(c*vc.y,0.);'%(rk,('float u=lp.x*%s,v=lp.y*%s+lp.z*%s;float s=floor(u);float2 h=float2(frac(u),frac(v+.5*fmod(abs(s),2.)))-float2(0.,.5);float uc=smoothstep(.55,1.,h.x+1.2*h.y*h.y);float n=q.b(lp*%s);c*=(.80+.34*uc)*(.84+.32*n);'%(('.55','.70','.70','.9') if mar else('.24','.30','.30','.35'))) if tuy else 'float n=q.b(lp*.6);c*=.85+.3*n;'),lp=lp,vc=vc)
        m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.12 if ad=='Goz' else .5 if not tuy else .78),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.5 if ad=='Goz' else .25),'MP_SPECULAR');isikla(m,c,wp,cam,nw)
        cirp(m,lp,vc,fa,gu,mar);m.bit();eal.save_loaded_asset(m.m,False);GM['KS_'+ad]=m.m
@adim('Kuşların resimli malzemesi')
def _():
    # sahibin levhaları: konuk kuşa yan görünüş, uçana üst ve alt görünüş. Yumuşak stüdyo ışığı resmin içindedir, bu yüzden köşe karanlığı yarım uygulanır
    for ad in('Pelikan','Marti'):
        for ek in('','Ucan'):
            t=iceri(KG+'T_KS_%s%s.png'%(ad,ek),KU,'T_KS_'+ad+ek)
            for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
            eal.save_loaded_asset(t,False);m=MatF('M_KS_%s%sResim'%(ad,ek),KU+'/Malzeme',two_sided=bool(ek));wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');vc=m.n('VertexColor');s=m.n('TextureSample',texture=t)
            c=m.h('return max(s.rgb*%s*lerp(1.,vc.y,.5),0.);'%('.92' if ad=='Pelikan' else '.80'),s=(s,'RGB'),vc=vc);m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.75),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR');isikla(m,c,wp,cam,nw)
            if ek: pg=lambda a,i:m.n('ScalarParameter',parameter_name=a,default_value=0.,use_custom_primitive_data=True,primitive_data_index=i);cirp(m,m.n('LocalPosition'),vc,pg('Faz',0),pg('Guc',1),ad=='Marti')
            m.bit();eal.save_loaded_asset(m.m,False);GM['KS_%s%sResim'%(ad,ek)]=m.m
@adim('Kazığın malzemesi')
def _():
    # su çizgisinin altı koyu ve midyeli, üstü güneşte ağarmış; tepede kuşların bıraktığı beyaz
    m=MatF('M_KS_Kazik',KU+'/Malzeme',used_with_instanced_static_meshes=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
    c=m.h(GUR+'''float z=wp.z*.01;float a=q.b(float3(wp.xy*.09,z*.9)),b=q.b(wp*.21+3.7);float3 c=lerp(float3(.115,.092,.070),float3(.235,.215,.185),a)*(.78+.4*b);float su=smoothstep(1.0,.45,z+.35*(a-.5));c=lerp(c,float3(.030,.032,.026),su*.85);float mid=su*smoothstep(.55,.68,q.b(wp*.34));c=lerp(c,float3(.30,.29,.26),mid*.6);
float te=saturate(nw.z)*smoothstep(.40,.62,b*.6+a*.4)+smoothstep(.62,.74,q.b(float3(wp.xy*.30,z*.55)))*smoothstep(1.9,3.0,z)*.75;return max(lerp(c,float3(.55,.54,.50),saturate(te)*.8),0.);''',wp=wp,nw=nw)
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.85),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);GM['KS_Kazik']=m.m
@adim('Kuşların modelleri ve sesi')
def _():
    for f in sorted(g2.glob(KG+'SM_KS2_*.fbx')):
        n_=os.path.basename(f)[:-4];o=iceri(f,KU,n_);z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
        for i,q in enumerate(o.get_editor_property('static_materials')):
            n=str(q.get_editor_property('imported_material_slot_name')).split('.')[0]
            if GM.get(n): o.set_material(i,GM[n])
            else: R['hata'].append('malzeme yok %s %s'%(n_,n))
        if 'Kazik' in n_: o.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        else: unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(o);o.set_editor_property('positive_bounds_extension',V(0.,0.,70.));o.set_editor_property('negative_bounds_extension',V(0.,0.,70.))
        eal.save_loaded_asset(o,False);R['model']=R.get('model',0)+1
    for f in sorted(g2.glob(KG+'ses/SW_KS_*.wav')): w=iceri(f,KU+'/Ses',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False);R['ses']=R.get('ses',0)+1
def kur():
    le.load_level(HAR)
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith('KS_'): ea.destroy_actor(a)
    ust=max(zem(-606+x,-1306+y) for x in range(-31,32,2) for y in range(-11,12,2))+.05;R['rihtim_z']=ust
    K=ea.spawn_actor_from_class(unreal.A9PlantField,V(0.,0.,0.));K.set_actor_label('KS_Kazik');K.set_editor_property('is_spatially_loaded',False)
    # mavna boyunca dört çift kazık: betonun deniz kenarının 1,2 m önünde
    KZ=[(x+d,-1318.8-e,ust+h) for x in(-634.,-616.,-596.,-578.) for d,e,h in((0.,0.,.95),(1.1,.25,.62))];T=[unreal.Transform(V(x*100.,y*100.,z*100.),unreal.Rotator(0.,0.,37.*i),V(1.,1.,1.)) for i,(x,y,z) in enumerate(KZ)]
    R['kazik']=K.lay(eal.load_asset(G+KU+'/SM_KS2_Kazik'),[GM['KS_Kazik']],T,True,True,0)
    B=ea.spawn_actor_from_class(unreal.A9Birds,V(-606.e2,-1330.e2,ust*100.));B.set_actor_label('KS_Kuslar');B.set_editor_property('is_spatially_loaded',False)
    # kazık tepesi ikisine de uyar; betonun deniz kenarı martının
    Y=[unreal.Vector4(x*100.,y*100.,z*100.-1.,2.) for x,y,z in KZ]+[unreal.Vector4(x*100.,-1316.9*100.,ust*100.,1.) for x in(-627.,-622.5,-608.,-604.8,-603.6,-588.5,-584.,-572.)];B.set_editor_property('perches',Y);B.set_editor_property('water',V(-606.e2,-1410.e2,0.));B.set_editor_property('reach',9000.);R['konak']=len(Y)
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
        if '/Florida/' not in p.get_path_name(): R.setdefault('dokunulmayan',[]).append(p.get_name())
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
