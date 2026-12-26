# SHADOWLINE-14: arazi, gök, röle, sonda ve telsiz. Rapor: Saved/A9_SL_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
G='/Game/Aether9/Cave/';K=P+'Kaynak_Varliklar/Golge/'
def kaydet(): json.dump(R,open(P+'Saved/A9_SL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec(open(P+'Tools/a9_yuzey_kur.py',encoding='utf-8').read())
SME=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
@adim('Malzemeler')
def _():
    t=eal.load_asset(G+'Textures/T_MG_Bazalt')
    m=Mat('M_SL_Zemin','Materials',tangent_space_normal=False);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS');v=m.n('VertexColor')
    a=ornek(m,t,'900.',lp,vn);b=ornek(m,t,'170.',lp,vn,kay='13.');d=ornek(m,t,'6100.',lp,vn,kay='90.')
    nn=normal(m,vn,a=(a,.20),b=(b,.26),e=(d,.30));m.cik(nn,'MP_NORMAL')
    # Toz: her yerde aynı koyu gri (yansıtma .11 dolayı). Kırağı yalnız iki kez gölgeli çukurda, çok soluk: "tahmin".
    c=m.h(GUR+'float g=.098*(.80+.20*a.a+.16*b.a+.16*d.a);float s=q.b(lp*.9);float k=step(.905,s)*v.z*v.z;return lerp(g*float3(1.02,1.,.97),float3(.52,.60,.68),saturate(k*.55+v.z*.05));',a=a,b=b,d=d,lp=lp,v=v)
    m.cik(c,'MP_BASE_COLOR');m.cik(m.h('return .95-.5*v.z*b.a;',M1,b=b,v=v),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR')
    # R: sqrt(güneş x eğim), G: sqrt(aydınlık sırttan gelen ışık). Güneş 130.000 lüks; sırtın ışığı dipte en çok birkaç lüks. nit = renk x lüks / pi
    m.cik(m.h('float gs=v.x*v.x*saturate(1.+dot(n-normalize(vn),float3(-1.,0.,.03))*2.2);return c*(gs*130000.+v.y*v.y*Sirt*lerp(.6,1.4,saturate(n.x*.5+.5)))*.3183;',c=c,v=v,n=nn,vn=vn,Sirt=m.sp('Sirt',7.)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_SL_Gok','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True)
    # Yıldızlar, ufka oturmuş yarım Dünya, ufukta güneş. Yön: kürenin yerel konumu. Yalnız ufuk üstü görünür; gerisini arazi örter.
    m.cik(m.h('''float3 d=normalize(p);struct Q{float h(float3 p){return frac(sin(dot(p,float3(12.9898,78.233,37.719)))*43758.5453);}};Q q;
float3 g=d*210.,c=floor(g);float r=q.h(c);float s=r>.9925?saturate(1.-length(frac(g)-.5)*3.4):0.;float3 o=s*s*pow(q.h(c+7.),5.)*26.*lerp(float3(.80,.88,1.),float3(1.,.90,.76),q.h(c+3.));
float3 e=normalize(float3(-cos(.40)*cos(.075),sin(.40)*cos(.075),sin(.075)));float3 ex=normalize(cross(e,float3(0,0,1))),ey=cross(ex,e);float2 u=float2(dot(d,ex),dot(d,ey))/.0166;float l=dot(u,u);
if(l<1.&&dot(d,e)>0.){float3 n=float3(u,sqrt(1.-l));float t=saturate(dot(n,normalize(float3(.75,.12,.42)))*1.3);float w=sin(n.x*6.+2.3*sin(n.y*5.+n.x*3.))*sin(n.y*8.+1.7*sin(n.x*7.));float3 k=lerp(float3(.11,.24,.52),float3(.86,.90,.95),smoothstep(-.1,.8,w+.25*sin(n.y*17.+n.x*11.)));o=k*t*2600.;}
float3 su=float3(-cos(.0262),0.,sin(.0262));float a=dot(d,su);o+=step(cos(.00465),a)*float3(1.,.97,.92)*4.e6;return o;''',p=m.n('LocalPosition')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Kuyruklu yildiz')
def _():
    t=eal.load_asset(G+'Textures/T_MG_Bazalt');SU='float3(-.72,-.25,.65)/1.002'
    m=Mat('M_CK_Zemin','Materials',tangent_space_normal=False);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS');v=m.n('VertexColor')
    a=ornek(m,t,'1400.',lp,vn);b=ornek(m,t,'210.',lp,vn,kay='13.');d=ornek(m,t,'9000.',lp,vn,kay='90.')
    nn=normal(m,vn,a=(a,.34),b=(b,.30),e=(d,.40));m.cik(nn,'MP_NORMAL')
    # Kömür karası (yansıtma .05); dik kırık yüzlerde açık renk buz (tahmin). Güneş 3 birim uzakta: 14.400 lüks.
    c=m.h('float g=.050*(.72+.28*a.a+.20*b.a+.22*d.a);float k=v.z*smoothstep(.62,.95,d.a+.30*a.a);return lerp(g*float3(1.05,1.,.94),float3(.17,.19,.21),saturate(k));',a=a,b=b,d=d,v=v)
    m.cik(c,'MP_BASE_COLOR');m.sabit(1.,'MP_ROUGHNESS') if hasattr(m,'sabit') else m.cik(m.n('Constant',r=1.),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.1),'MP_SPECULAR')
    m.cik(m.h('float gs=v.x*v.x*saturate(1.+dot(n-normalize(vn),'+SU+')*1.5);return c*(gs*14400.+v.y*v.y*55.)*.3183;',c=c,v=v,n=nn,vn=vn),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_CK_Kaya','Materials');m.kullan('INSTANCED_STATIC_MESHES') if hasattr(m,'kullan') else m.m.set_editor_property('used_with_instanced_static_meshes',True)
    vn=m.n('VertexNormalWS');wp=m.n('WorldPosition')
    m.cik(m.n('Constant',r=.0),'MP_SPECULAR');m.cik(m.h('return .05;',M1),'MP_BASE_COLOR')
    m.cik(m.h('float3 q=floor(p*.05);float r=frac(sin(dot(q,float3(12.9,78.2,37.7)))*4375.5);return .05*float3(1.05,1.,.94)*(.85+.3*r)*(saturate(dot(normalize(vn),'+SU+'))*14400.+55.)*.3183;',vn=vn,p=wp),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_CK_Gok','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True)
    m.cik(m.h('''float3 d=normalize(p);struct Q{float h(float3 p){return frac(sin(dot(p,float3(12.9898,78.233,37.719)))*43758.5453);}};Q q;
float3 g=d*210.,c=floor(g);float r=q.h(c);float s=r>.992?saturate(1.-length(frac(g)-.5)*3.4):0.;float3 o=s*s*pow(q.h(c+7.),5.)*30.*lerp(float3(.80,.88,1.),float3(1.,.90,.76),q.h(c+3.));
float a=dot(d,normalize(float3(-.72,-.25,.65)));o+=step(cos(.00155),a)*float3(1.,.97,.92)*4.e6;return o;''',p=m.n('LocalPosition')),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_CK_Jet','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True,blend_mode=unreal.BlendMode.BLEND_ADDITIVE)
    # Düzlemin alt kenarından açılan ince toz; saniyede birkaç metre hızla akar.
    m.cik(m.h('''struct Q{float h(float2 p){return frac(sin(dot(p,float2(12.9898,78.233)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1.),f.x),f.y);}};Q q;
float y=saturate((uv.y-.5)*2.);if(uv.y<.5)return 0.;float x=(uv.x-.5)*2.;float w=.03+.42*y;float e=exp(-pow(x/w,2.)*2.2);float2 k=float2(x/w*3.,y*7.-t*.05);float n=q.n(k)*.6+q.n(k*2.3+7.)*.4;
return float3(1.,.97,.92)*Guc*e*smoothstep(0.,.04,y)*pow(1.-y,1.8)*(.35+.9*n);''',uv=m.n('TextureCoordinate'),t=m.n('Time'),Guc=m.sp('Guc',170.)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Kaya goruntusu')
def _():
    for ad,k in(('M_RK_Kara','return float3(0.,0.,0.);'),('M_RK_Cizgi','return float3(1.,1.,1.)*3200.;')):
        m=Mat(ad,'Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True);m.cik(m.h(k),'MP_EMISSIVE_COLOR');m.bit()
@adim('Modeller')
def _():
    R['mesh']=[]
    for n in('SM_SL_Arazi','SM_SL_Role','SM_SL_Sonda','SM_SL_Gok','SM_CK_Arazi','SM_CK_Arac','SM_CK_Gok','SM_RK_Gevsek','SM_RK_Sert'):
        x=iceri((K if 'SL' in n else P+'Kaynak_Varliklar/'+('Kaya/' if 'RK' in n else 'Kuyruk/'))+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);SME.remove_collisions(x)
        for i,q in enumerate(x.static_materials):
            s=str(q.material_slot_name).split('.')[0].replace('EX_Ekran','EX_Panel');y=(G+'Materials/' if s[:4] in('M_SL','M_CK') else '/Game/Aether9/Expedition/Materials/M_')+s
            x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,y))
        if n in('SM_SL_Arazi','SM_CK_Arazi'): x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),SME.has_vertex_colors(x),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
@adim('Telsiz')
def _():
    at=unreal.AssetToolsHelpers.get_asset_tools();R['ses']=[]
    for n in('SL_Start','SL_Link','SL_Key','SL_Heavy','SL_Sun','SL_Home','SL_Walk','CS_Warn','CS_Upset','CS_Five','CS_Clear','CS_Hit','CS_Wrong','CS_Back','HE_Sent','RK_Launch','RK_Strike','RK_Clear','RK_Back','CK_Go','CK_Bounce','CK_Lift','CK_DownSun','CK_DownDark','CK_Home'):
        t=unreal.AssetImportTask();f='SW_A9_T_'+n
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Telsiz/'+f+'.wav',destination_path='/Game/_Project/Audio/A9/Telsiz',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);R['ses'].append([f,eal.does_asset_exist('/Game/_Project/Audio/A9/Telsiz/'+f)])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
