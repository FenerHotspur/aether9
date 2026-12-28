# MOTOR POOL 08, Unreal'a kurulum: /Game/Florida/Kamyonet (modeller, malzemeler, dokular) ve Content/Data/A9_MP08.json (menteşeler).   -ExecCmds="py C:/.../Tools/a9_mp08_kur.py"   Rapor: Saved/A9_MP08.json
# Yalnız /Game/Florida/Kamyonet yazılır. Harita açılmaz. Eski kamyonet (SM_DV_Kamyonet) olduğu gibi kalır.
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_MP08'))
import json as j_,shutil
exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
KT=KF+'Kamyonet/';KU='Kamyonet';MM={}
@adim('Malzemeler')
def _():
    TC=unreal.TextureCompressionSettings
    def dk(ad,sr,b):
        t=iceri(KT+'doku/%s.png'%ad,KU+'/Doku',ad)
        for k,v in dict(srgb=sr,compression_settings=TC.TC_BC7,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);return t
    KAD,YZ=dk('T_MP_Kadran',True,2048),dk('T_MP_Yazi',False,2048);J=j_.load(open(KT+'fbx/A9_MP08.json'))
    for n in J['_']['mal']:
        a=n[3:]
        if a in('Cam','FarCam','GostergeCam','SuCam','Kadran'): continue
        try: MM[n]=arac_mal(a,KU+'/Malzeme',yazi=YZ if a=='Etiket' else None)
        except Exception: R['hata'].append(a+' '+traceback.format_exc()[-500:])
    for s in 'LR': MM['Kapi_'+s]=arac_mal('Boya_'+s,KU+'/Malzeme',yazi=YZ)
    for a,k in(('Cam',dict(toz=.10)),('FarCam',dict(ton=(.8,.8,.76),dolu=.10,toz=.12)),('GostergeCam',dict(toz=.03,dolu=.0)),('SuCam',dict(ton=(.7,.8,.8),dolu=.10,toz=.10))): MM['MP_'+a]=arac_cam(a,KU+'/Malzeme',**k)
    m=MatF('M_AR_Kadran',KU+'/Malzeme');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');vc=m.n('VertexColor');s=m.n('TextureSample',texture=KAD);yk=m.n('ScalarParameter',parameter_name='Yanik',default_value=0.,use_custom_primitive_data=True,primitive_data_index=1);c=m.h('return s.rgb;',s=(s,'RGBA'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.6),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');isikla(m,c,wp,cam,nw,yan='am*=lerp(.30,1.,vc.g);yan_+=c*float3(1.05,.95,.62)*yk1*.9;',vc=vc,yk1=yk);m.bit();eal.save_loaded_asset(m.m,False);MM['MP_Kadran']=m.m;R['mal']=len(MM)
@adim('Aracın altı')
def _():      # her aracın altındaki koyuluk (A9Car::Under): çarpan karışım, ışık kaynağına bakmaz; gündüz de gece de aracı yere oturtur
    m=MatF('M_FL_AracAlti','Araclar',blend_mode=unreal.BlendMode.BLEND_MODULATE,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,use_translucency_vertex_fog=False,translucency_pass=unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    m.cik(m.h('float2 p=lp.xy/50.*(go.xy+.8);float2 q=abs(p)-(go.xy-.30);float d=length(max(q,0.))+min(max(q.x,q.y),0.)-.30;float a=.72*pow(smoothstep(.62,-.75,d),1.35);float w=0.;for(int i=0;i<2;i++){float2 e=(float2(p.x-(i?te.y:te.x),abs(p.y)-te.z))/float2(.30,.17);w=max(w,exp(-dot(e,e)));}return lerp(float3(1.,1.,1.),float3(.02,.022,.026),1.-(1.-a)*(1.-.80*w));',lp=m.n('LocalPosition'),go=m.n('VectorParameter',parameter_name='Govde',default_value=unreal.LinearColor(2.4,.95,0.,0.)),te=m.n('VectorParameter',parameter_name='Teker',default_value=unreal.LinearColor(1.5,-1.4,.75,0.))),'MP_EMISSIVE_COLOR');m.bit();eal.save_loaded_asset(m.m,False)
@adim('Minibüs')
def _():      # sahip, 28 Aralık 03:40: "oyunun başından beri dış kaplaması berbat". Kaplama dosyası doğru, eski malzeme başka bir resme bağlanmıştı. Kendi klasörümüzde, doğru resimle ve ortak gökle yeniden giydirilir; eski varlık durur.
    KT2=P+'Kaynak_Varliklar/Paket/Tunel/';t=iceri(KT2+'T_TN_Van.png','Araclar','T_FL_Minibus')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=2048).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);AF1_=unreal.CustomMaterialOutputType.CMOT_FLOAT1
    m=MatF('M_FL_Minibus','Araclar',two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');vn=m.n('VertexNormalWS');s_=m.n('TextureSample',texture=t);lp=m.n('LocalPosition')
    c=m.h('return s.rgb*lerp(.35,.92,s.a);',s=(s_,'RGBA'));m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return lerp(.07,.38,s.a);',AF1_,s=(s_,'RGBA')),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.45),'MP_SPECULAR')
    isikla(m,c,wp,cam,nw,yan='''float al=lerp(.34,1.,smoothstep(8.,95.,lp.z));am*=al;float3 V=normalize(wp-cam);float3 r3=reflect(V,nw);float F=.045+.955*pow(1.-saturate(dot(-V,nw)),5.);float3 r4=normalize(float3(r3.xy,max(r3.z,.02)));float3 gk=lt.SampleLevel(sm,H.uv(r4),0.);gk=lerp(float3(za.x,za.y,za.z)*.55,gk,smoothstep(-.12,.10,r3.z));yan_=gk*F*lerp(1.4,.75,s.a)*al;''',s=(s_,'RGBA'),lp=lp);m.bit();eal.save_loaded_asset(m.m,False)
    b=MatF('M_FL_Bos','Araclar',blend_mode=unreal.BlendMode.BLEND_MASKED);b.cik(b.n('Constant',r=0.),'MP_OPACITY_MASK');b.bit();eal.save_loaded_asset(b.m,False)      # eski boyanmış yer gölgesi: yerine A9Car::Under
    o=iceri(KT2+'SM_TN_Van.fbx','Araclar','SM_FL_Minibus');z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
    for i,q in enumerate(o.get_editor_property('static_materials')): o.set_material(i,b.m if 'Golge' in str(q.get_editor_property('material_slot_name')) else m.m)
    k=o.get_bounding_box();R['minibus']=[round(v) for v in(k.min.x,k.min.y,k.min.z,k.max.x,k.max.y,k.max.z)]+[str(q.get_editor_property('material_slot_name')) for q in o.get_editor_property('static_materials')];eal.save_loaded_asset(o,False)
@adim('Modeller')
def _():
    J=j_.load(open(KT+'fbx/A9_MP08.json'));sm_=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['model']={}
    for ad in J:
        if ad=='_': continue
        o=iceri(KT+'fbx/SM_MP_%s.fbx'%ad,KU,'SM_MP_'+ad)
        if not o: R['hata'].append('model yok '+ad);continue
        z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
        for i,q in enumerate(o.get_editor_property('static_materials')):
            n=str(q.get_editor_property('material_slot_name'));x=MM.get(ad) if ad in('Kapi_L','Kapi_R') and n=='MP_Boya' else MM.get(n)
            if x: o.set_material(i,x)
            else: R['hata'].append('malzeme yok %s %s'%(ad,n))
        L={'Govde':((1.,1.),(.45,.42),(.16,.17),(.05,.06)),'Kabin':((1.,1.),(.40,.30),(.10,.12)),'Motor':((1.,1.),(.35,.30),(.08,.12)),'Alt':((1.,1.),(.35,.30),(.08,.12)),'Teker':((1.,1.),(.40,.13),(.12,.055),(.03,.02))}.get(ad,((1.,1.),(.45,.14),(.15,.05)) if J[ad]['ucgen']>1500 else None)
        if L:
            try: sm_.set_lods(o,unreal.EditorScriptingMeshReductionOptions(False,[unreal.EditorScriptingMeshReductionSettings(*q) for q in L]))
            except Exception as e: R['hata'].append('LOD %s %s'%(ad,str(e)[:90]))
        sm_.remove_collisions(o);eal.save_loaded_asset(o,False);b=o.get_bounding_box();R['model'][ad]=[J[ad]['ucgen'],[sm_.get_number_verts(o,i) for i in range(sm_.get_lod_count(o))],[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]]
    shutil.copyfile(KT+'fbx/A9_MP08.json',P+'Content/Data/A9_MP08.json')
@adim('Sesler')
def _():
    import glob as g2
    for f in g2.glob(KT+'ses/SW_MP_*.wav'):
        w=iceri(f,KU+'/Ses',os.path.basename(f)[:-4])
        if os.path.basename(f)[6:-4] in('Motor_0','Motor_1','Motor_2','Motor_3','Yol','YolG_0','YolG_1','YolG_2','YolH_0','YolH_1','YolH_2','Ruzgar','Disli','CamKolu'): w.set_editor_property('looping',True)
        eal.save_loaded_asset(w,False);R['ses']=R.get('ses',0)+1
    for f in g2.glob(KF+'Araclar/ses/SW_FL_*.wav'):
        w=iceri(f,'Araclar/Ses',os.path.basename(f)[:-4]);w.set_editor_property('looping',f[-6:] in('_B.wav','_Y.wav') or 'Toprak' in f);eal.save_loaded_asset(w,False);R['ses']+=1
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
