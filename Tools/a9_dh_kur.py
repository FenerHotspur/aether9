# Dark Horizon varlık hattı: kaya malzemesi, modeller, telsiz, uzak yüz arazisi (gerçek LROC NAC DTM). Tekrar çalıştırılabilir. Rapor: Saved/A9_DH_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_dh_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_DH_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/DarkHorizon/';KM=P+'Kaynak_Varliklar/DarkHorizon/Modeller/';KA=P+'Kaynak_Varliklar/DarkHorizon/Arazi/'
@adim('Kaya malzemesi')
def _():
    # Katmanlı çarpma eriyiği: koyu ve açık bantlar, ince çatlaklar, üstünde toz. Bantlar yerel Z boyunca, hafif dalgalı.
    m=Mat('M_DH_Kaya','Materials');lp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition');nw=m.n('VertexNormalWS')
    m.cik(m.h(GUR+'''float w=lp.z+9.*(q.b(float3(lp.xy*.008,2.))-.5)+3.*(q.n(lp*.05)-.5);float a=q.n(float3(w*.11,3.,1.)),b=q.n(float3(w*.47,9.,4.)),i=q.n(lp*.9);
float3 c=lerp(float3(.095,.090,.084),float3(.235,.222,.200),smoothstep(.30,.72,a*.65+b*.35));c=lerp(c,float3(.30,.285,.255),smoothstep(.70,.80,b)*.6)*.46;
float cr=smoothstep(.47,.50,q.b(lp*.022))*(1.-smoothstep(.50,.53,q.b(lp*.022)));c*=1.-.65*cr;c*=.80+.40*i;
float toz=smoothstep(.55,.92,nw.z)*(.55+.6*q.n(lp*.03));return lerp(c,float3(.150,.146,.138)*(.85+.3*i),saturate(toz));''',lp=lp,nw=nw),'MP_BASE_COLOR')
    m.cik(m.h(GUR+'return .80+.16*q.n(lp*.2);',M1,lp=lp),'MP_ROUGHNESS');m.bit()
@adim('Modeller')
def _():
    Y={k:eal.load_asset(EX+'Materials/M_'+k) for k in('EX_Alu','EX_Folyo','EX_Beyaz','EX_Panel','EX_Koyu','EX_Turuncu','EX_Cam','EX_Tel')}
    for k in('MB_Isik','MB_Toprak'): Y[k]=eal.load_asset('/Game/Aether9/Moonbase/Materials/M_'+k)
    R['eksik']=[k for k,v in Y.items() if not v];modeller(KM,'M_','DH_',Y)
    for n in('SM_DH_Kaya_1','SM_DH_Kaya_2','SM_DH_Kaya_3','SM_DH_Siginak','SM_DH_Sandik'):
        x=eal.load_asset(G+'Meshes/'+n);x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False)
@adim('Telsiz')
def _():
    R['ses']=[];S=P+'Kaynak_Varliklar/08_Ses/Telsiz/';D='/Game/_Project/Audio/A9/Telsiz'
    for f in sorted(os.listdir(S)):
        if not(f.startswith('SW_A9_T_DH_') and f.endswith('.wav')): continue
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);R['ses'].append([f,bool(eal.load_asset(D+'/'+f[:-4]))])
@adim('Arazi malzemesi')
def _():
    TC=unreal.TextureCompressionSettings;T={}
    for ad,sik in(('T_A9_Bolge_Normal',TC.TC_NORMALMAP),('T_A9_Bolge_Renk',TC.TC_MASKS)):
        yeni='T_DH'+ad[4:];t=unreal.AssetImportTask()
        for k,v in dict(filename=KA+ad+'.png',destination_path=G+'Textures',destination_name=yeni,automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(G+'Textures/'+yeni)
        for k,v in dict(srgb=False,compression_settings=sik,flip_green_channel=False,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if 'Normal' in ad else unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(k,v)
        eal.save_loaded_asset(x);T[ad]=x
    # Yakın yüzün malzemesi kopyalanır, yalnız iki bölge dokusu değişir; özgün malzemeye dokunulmaz.
    A='/Game/_Project/Art/Materials/Ay/';mm=G+'Materials/M_DH_Regolit';mi=G+'Materials/MI_DH_Regolit'
    for y in(mi,mm):
        if eal.does_asset_exist(y): eal.delete_asset(y)
    m=eal.duplicate_asset(A+'M_A9_Regolit3',mm);i=eal.duplicate_asset(A+'MI_A9_Regolit',mi);k=0
    for e in unreal.ObjectIterator(unreal.MaterialExpressionTextureSample):
        if not e.get_path_name().startswith(mm+'.'): continue
        t=e.get_editor_property('texture')
        if t and t.get_name() in T: e.set_editor_property('texture',T[t.get_name()]);k+=1
    R['doku_degisti']=k
    if k!=2: R['hata'].append('bolge dokusu %d'%k)
    mel=unreal.MaterialEditingLibrary;mel.recompile_material(m);eal.save_loaded_asset(m);i.set_editor_property('parent',m);mel.update_material_instance(i);eal.save_loaded_asset(i)
@adim('Arazi')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);mi=eal.load_asset(G+'Materials/MI_DH_Regolit');R['arazi']={}
    for f in sorted(os.listdir(KA)):
        if not f.endswith('.glb'): continue
        n=f[:-4];t=unreal.AssetImportTask()
        for k,v in dict(filename=KA+f,destination_path=G+'Arazi/'+n,automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(G+'Arazi/%s/%s/StaticMeshes/%s'%(n,n,n))
        if not x: R['hata'].append('arazi '+n);continue
        ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);sms.set_nanite_settings(x,ns,apply_changes=False);sms.remove_collisions(x)
        x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        if '_H3_' not in n:
            o=unreal.EditorScriptingMeshReductionOptions();s=[]
            for pct,scr in((1.,1.),(.45,.30),(.18,.10)): q=unreal.EditorScriptingMeshReductionSettings();q.set_editor_property('percent_triangles',pct);q.set_editor_property('screen_size',scr);s.append(q)
            o.set_editor_property('reduction_settings',s);o.set_editor_property('auto_compute_lod_screen_size',False);sms.set_lods(x,o)
        x.set_material(0,mi);eal.save_loaded_asset(x);b=x.get_bounding_box();R['arazi'][n]=[x.get_num_triangles(0),round(b.min.x/100),round(b.max.x/100),round(b.min.y/100),round(b.max.y/100),round(b.min.z/100),round(b.max.z/100)];kaydet()
R['bitti']=True;kaydet()
