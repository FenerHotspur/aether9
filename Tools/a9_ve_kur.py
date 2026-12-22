# VisualEvolution varlik hatti: vizor dokulari, kask / cam / isaret malzemeleri ve modelleri. Tekrar calistirilabilir.
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_ve_kur.py      Rapor: Saved/A9_VE_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_VE_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/VisualEvolution/';K=P+'Kaynak_Varliklar/VisualEvolution/'
@adim('Dokular')
def _():
    TC=unreal.TextureCompressionSettings
    for ad,msk in(('T_VE_KabinYansima',False),('T_VE_VizorMaske',True)):
        x=iceri(K+'Dokular/'+ad+'.png','Textures',ad)
        s={'srgb':not msk,'compression_settings':TC.TC_MASKS if msk else TC.TC_DEFAULT,'max_texture_size':1024 if msk else 512,'address_x':unreal.TextureAddress.TA_MIRROR,'address_y':unreal.TextureAddress.TA_MIRROR}
        for k,v in s.items(): x.set_editor_property(k,v)
        eal.save_loaded_asset(x);R['doku'].append({'ad':ad,'boyut':[x.blueprint_get_size_x(),x.blueprint_get_size_y()],'azami':s['max_texture_size'],'sonuc':'OK' if all(x.get_editor_property(k)==v for k,v in s.items()) else 'SAPMA'})
def D(n): return eal.load_asset(G+'Textures/'+n)
@adim('Vizor cami')
def _():
    m=Mat('M_VE_Vizor','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE,two_sided=True)
    uv=m.n('TextureCoordinate');Y=m.tp('Kabin',D('T_VE_KabinYansima'));C=m.tp('Maske',D('T_VE_VizorMaske'),msk=True)
    c=m.h(r'''
float2 p=uv*2.-1.;float r2=dot(p,p);float edge=smoothstep(.55,1.25,length(p));
float2 q=.5+p*(.42+.16*r2)*float2(-1.,1.)+float2(-Bas.x,Bas.y)*.22;
float3 kab=Kabin.SampleLevel(KabinSampler,q,lerp(4.2,2.2,YansimaNetlik)).rgb;
float3 mk=Maske.SampleLevel(MaskeSampler,uv,0.).rgb;
float gl=dot(Parilti.rgb,float3(.3,.5,.2));
float3 isik=float3(1.,.95,.86)*Gunes+Parilti.rgb*1.4;
float3 col=kab*Yansima*(.016+.085*edge);
col+=isik*Etki*(mk.r*(.10+.25*edge)+mk.g*.010);
col+=Etki*mk.r*.004;
col+=Parilti.rgb*(.010+.075*edge*edge);
float dip=saturate((uv.y-.35)*1.5);dip=lerp(dip,1.,edge*.5);
float f=saturate(Bugu*dip*(.45+.75*mk.b));
col+=f*(float3(.045,.050,.055)+Parilti.rgb*.10);
return float4(col*ResolvedView.OneOverPreExposure,saturate(f*.42+edge*edge*.06));
''',unreal.CustomMaterialOutputType.CMOT_FLOAT4,uv=uv,Kabin=Y,Maske=C,Yansima=m.sp('Yansima',.55),YansimaNetlik=m.sp('YansimaNetlik',0),Etki=m.sp('Etki',.75),Bugu=m.sp('Bugu',0),Gunes=m.sp('Gunes',0),Parilti=m.vp('Parilti',(0,0,0)),Bas=m.vp('Bas',(0,0,0)))
    e=m.n('ComponentMask',r=True,g=True,b=True,a=False);mel.connect_material_expressions(c,'',e,'');m.cik(e,'MP_EMISSIVE_COLOR')
    a=m.n('ComponentMask',r=False,g=False,b=False,a=True);mel.connect_material_expressions(c,'',a,'');m.cik(a,'MP_OPACITY');m.bit()
def duz(ad,renk,metal,puruz,ek=''):
    # Kask ici kendi kucuk hacminde: kabinden sizan zayif dolgu isigi icin cok az oz-parlaklik
    m=Mat(ad,'Materials',two_sided=True);w=m.n('TextureCoordinate')
    k=m.h('float2 q=uv*float2(34.,34.);float d=.5+.5*sin(q.x*6.283)*sin(q.y*6.283);return %s*%s;'%('float3(%f,%f,%f)'%renk,'(.82+.18*d)' if ek=='kumas' else '1.'),uv=w)
    m.cik(k,'MP_BASE_COLOR');m.cik(m.n('Constant',r=metal),'MP_METALLIC');m.cik(m.n('Constant',r=puruz),'MP_ROUGHNESS');m.cik(m.h('return %s*.020*ResolvedView.OneOverPreExposure;'%('float3(%f,%f,%f)'%renk),x=m.n('Constant',r=0.)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Kask ve isaret malzemeleri')
def _():
    duz('M_VE_Metal',(.30,.32,.35),1.,.38);duz('M_VE_Conta',(.018,.018,.020),0.,.72);duz('M_VE_Dolgu',(.52,.50,.44),0.,.92,'kumas');duz('M_VE_Kopuk',(.022,.022,.024),0.,.96,'kumas')
    duz('M_VE_Direk',(.55,.56,.57),1.,.42);duz('M_VE_Bant',(.85,.30,.05),0.,.55)
    m=Mat('M_VE_Isik','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
    m.cik(m.h('float f=frac(t*.75);float k=smoothstep(0.,.04,f)*(1.-smoothstep(.10,.32,f));return float3(1.,.55,.16)*(.7+16.*k)*ResolvedView.OneOverPreExposure;',t=m.n('Time')),'MP_EMISSIVE_COLOR')
    # Uzaktan da secilsin: kure, uzaklikla orantili buyur (yaklasik sabit aci).
    m.cik(m.h('return n*length(wp-cam)*.0022;',n=m.n('VertexNormalWS'),wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS')),'MP_WORLD_POSITION_OFFSET');m.bit()
@adim('Modeller')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in sorted(os.listdir(K+'Modeller')):
        ad=f[:-4];x=iceri(K+'Modeller/'+f,'Meshes',ad)
        ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns);adl=[]
        for i,s in enumerate(x.get_editor_property('static_materials')):
            n=str(s.get_editor_property('imported_material_slot_name')).split('.')[0];mm=eal.load_asset(G+'Materials/M_'+n);adl.append(n)
            if mm: x.set_material(i,mm)
            else: R['hata'].append('yuva %s.%s'%(ad,n))
        b=sms.get_lod_build_settings(x,0);b.set_editor_property('generate_lightmap_u_vs',False);b.set_editor_property('recompute_normals',False);sms.set_lod_build_settings(x,0,b)
        eal.save_loaded_asset(x);bb=x.get_bounding_box();R['mesh'].append({'ad':ad,'ucgen':x.get_num_triangles(0),'yuva':adl,'min':[round(v,1) for v in(bb.min.x,bb.min.y,bb.min.z)],'max':[round(v,1) for v in(bb.max.x,bb.max.y,bb.max.z)]})
R['bitti']=True;kaydet()
