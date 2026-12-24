# Kokpit oyuncakları (sıfır yerçekimi göstergeleri): köşe renkli tek malzeme, altı küçük model, zil sesi. Rapor: Saved/A9_OY_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read().split('# ------------------------------------------------ gokyuzu kubbesi')[0]
exec(_s.replace("@adim('Dokular')\n",'').replace("@adim('Parametre koleksiyonu')\n",''))
def kaydet(): json.dump(R,open(P+'Saved/A9_OY_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Immersion/';K=P+'Kaynak_Varliklar/Immersion/Oyuncak/'
@adim('Oyuncak malzemesi')
def _():
    m=Mat('M_IM_Oyuncak','Materials',two_sided=True);v=m.n('VertexColor');lp=m.n('LocalPosition')
    N='struct Q{static float h(float3 p){p=frac(p*.3183+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}static float n(float3 x){float3 i=floor(x),f=frac(x);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);}};Q q;'
    m.cik(m.h(N+'float w=smoothstep(.70,.78,q.n(lp*1.7)*.6+q.n(lp*7.)*.4);return lerp(c,c*float3(.55,.48,.40)+.02,w*.8)*(.88+.18*q.n(lp*4.));',c=v,lp=lp),'MP_BASE_COLOR')
    m.cik(v,'MP_METALLIC','A');m.cik(m.h(N+'return .36+.22*q.n(lp*3.);',unreal.CustomMaterialOutputType.CMOT_FLOAT1,lp=lp),'MP_ROUGHNESS')
    m.cik(m.h('return c*.012*ResolvedView.OneOverPreExposure;',c=v),'MP_EMISSIVE_COLOR');m.bit()
@adim('Oyuncak modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);mm=eal.load_asset(G+'Materials/M_IM_Oyuncak')
    for f in sorted(os.listdir(K)):
        if not f.endswith('.fbx'): continue
        ad=f[:-4];x=iceri(K+f,'Meshes',ad);ns=x.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',ns)
        for i in range(len(x.get_editor_property('static_materials'))): x.set_material(i,mm)
        b=sms.get_lod_build_settings(x,0);b.set_editor_property('generate_lightmap_u_vs',False);b.set_editor_property('recompute_normals',False);sms.set_lod_build_settings(x,0,b)
        eal.save_loaded_asset(x);bb=x.get_bounding_box();R['mesh'].append({'ad':ad,'ucgen':x.get_num_triangles(0),'renk':sms.has_vertex_colors(x),'min':[round(v,2) for v in(bb.min.x,bb.min.y,bb.min.z)],'max':[round(v,2) for v in(bb.max.x,bb.max.y,bb.max.z)]})
@adim('Zil sesi')
def _():
    x=iceri(K+'SW_IM_Zil.wav','Audio','SW_IM_Zil');eal.save_loaded_asset(x)
R['bitti']=True;kaydet()
