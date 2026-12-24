# Bilim paketi (Tools/a9_lab_doku.py, a9_lab_mesh.py): doku, malzeme, model + SCI-02'nin boşaltılmış iç takımı. Rapor: Saved/A9_LAB_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_LAB_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
PE='*ResolvedView.OneOverPreExposure';G='/Game/Aether9/Moonbase/';K=P+'Kaynak_Varliklar/Lab/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
@adim('Laboratuvar malzemeleri')
def _():
    for a in('Bio','Kimya','Fizik','Robot','Depo','Mikro','Botanik','Teleskop','Kitaplik'):
        t=iceri(K+'Doku/T_LB_%s.png'%a,'Textures','T_LB_'+a)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048 if a=='Kitaplik' else 1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_LB_'+a,'Materials',two_sided=a=='Botanik');s=m.n('TextureSample',texture=t);A=m.h('return m;',M1,m=s);al=m.n('Constant',r=0)
        mel.connect_material_expressions(s,'A',A,'m')
        m.cik(m.h('return c*.92*lerp(1.,.45,saturate(1.-abs(m-.5)*6.));',c=s,m=A),'MP_BASE_COLOR');m.cik(m.h('return step(.8,m)*.30;',M1,m=A),'MP_METALLIC')
        m.cik(m.h('float l=dot(c,float3(.3,.59,.11));return clamp(.64-.20*l-.16*step(.8,m),.28,.9);',M1,c=s,m=A),'MP_ROUGHNESS')
        if a=='Kitaplik':                                    # raf aralarındaki sıcak çubuk ışık: tavandan aşağı ve öne doğru söner
            lp=m.n('LocalPosition');m.cik(m.h('float t=lp.z>121.?(170.-lp.z)/46.:(118.-lp.z)/46.;float ic=step(0.,t)*step(t,1.02)*step(-17.4,lp.x)*step(abs(lp.y),63.4);float w=ic*lerp(1.,.30,saturate(t))*lerp(.55,1.,saturate((lp.x+17.)/14.));return c*float3(1.,.78,.52)*w*Acik*1.15'+PE+'+c*step(.35,m)*step(m,.65)*Acik*3.2'+PE+';',c=s,m=A,lp=lp,Acik=m.sp('Acik',1)),'MP_EMISSIVE_COLOR');m.bit();continue
        # Kendi ışıyan yerler: ekran, gösterge lambası, kültür tüpü. Acik: birimde elektrik var mı.
        m.cik(m.h('return c*c*saturate(1.-abs(m-.5)*6.)*Acik*1.7'+PE+'+c*Guc*.31'+PE+';',c=s,m=A,Acik=m.sp('Acik',1),Guc=m.sp('Guc',0)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Laboratuvar modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for f in sorted(os.listdir(K+'Modeller')):
        n=f[:-4];x=iceri(K+'Modeller/'+f,'Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,q in enumerate(x.static_materials): x.set_material(i,eal.load_asset('/Game/Aether9/Itv/Materials/M_IV_Cam' if 'Cam' in str(q.material_slot_name) else G+'Materials/'+str(q.material_slot_name)))
        sms.remove_collisions(x);sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
@adim('SCI-02 iç takımı')
def _():
    n='SM_MB_SCI_Modul';e=eal.load_asset(G+'Meshes/'+n);eski=[(str(q.material_slot_name),q.material_interface) for q in e.static_materials]
    x=iceri(P+'Kaynak_Varliklar/Moonbase/Modeller/'+n+'.fbx','Meshes',n);M=dict(eski);R['yuva']=[]
    for i,q in enumerate(x.static_materials):
        v=M.get(str(q.material_slot_name));x.set_material(i,v) if v else R['hata'].append('yuva yok: '+str(q.material_slot_name));R['yuva'].append([str(q.material_slot_name),str(v and v.get_name())])
    b=x.get_editor_property('body_setup');b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False)
R['bitti']=True;kaydet()
