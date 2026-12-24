# Üretim katının kabuğu, lambaları ve ışık haritası -> /Game/Aether9/Production/Room. Önce a9_pk_kur.py çalışmış olmalı. Rapor: Saved/A9_WR_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
G='/Game/Aether9/Production/';K=P+'Kaynak_Varliklar/Atolye/';KL='Room'
def kaydet(): json.dump(R,open(P+'Saved/A9_WR_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
@adim('Isik haritasi')
def _():
    t=iceri(K+'Doku/T_A9_WR_Isik.png',KL,'T_A9_WR_Isik')
    for a,v in dict(srgb=False,compression_settings=TC.TC_BC7,max_texture_size=1024,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(a,v)
    eal.save_loaded_asset(t);T['Isik']=t;T['Atlas']=eal.load_asset(G+'Textures/T_A9_PK_Atlas');T['Y']=eal.load_asset(G+'Textures/T_A9_PK_Yipranma_ORM')
@adim('Malzemeler')
def _():
    m=Mat('M_A9_WR_Kabuk',KL);a=m.n('TextureSample',texture=T['Atlas']);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS');u1=m.n('TextureCoordinate',coordinate_index=1);guc=m.sp('Guc',1.)
    l=m.n('TextureSample',texture=T['Isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);mel.connect_material_expressions(u1,'',l,'UVs')
    W=m.n('TextureObjectParameter',parameter_name='Yipranma',texture=T['Y'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    w=m.h('float3 b=abs(normalize(nw));b=pow(b,4.);b/=dot(b,1.);return W.Sample(WSampler,lp.yz/140.).rgb*b.x+W.Sample(WSampler,lp.xz/140.).rgb*b.y+W.Sample(WSampler,lp.xy/140.).rgb*b.z;',lp=lp,nw=vn,W=W)
    c=m.h('float met=al<.5?1.:0.;float k=saturate((w.b-.80)*6.)*(1.-met)*.55;return lerp(c,float3(.36,.35,.33),k)*(1.-.12*w.r);',c=a,al=(a,'A'),w=w)
    m.cik(c,'MP_BASE_COLOR');m.cik(m.h('return al<.5?.85:0.;',M1,al=(a,'A')),'MP_METALLIC');m.cik(m.h('float r=al<.5?.2+al*.8:(al-.5)*2.;return saturate(r+(w.g-.5)*.25);',M1,al=(a,'A'),w=w),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.42),'MP_SPECULAR')
    m.cik(m.h('return c*l*l*2.3*lerp(.05,1.,guc)'+PE+';',c=c,l=l,guc=guc),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_A9_WR_Lamba',KL,shading_model=UL);m.cik(m.h('return float3(1.,.90,.78)*lerp(.02,2.6,guc)'+PE+';',guc=m.sp('Guc',1.)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Modeller')
def _():
    R['mesh']=[]
    for n in('SM_A9_WR_Kabuk','SM_A9_WR_Lamba'):
        x=iceri(K+'Modeller/%s.fbx'%n,KL,n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,s in enumerate(x.static_materials):
            y=G+KL+'/'+str(s.material_slot_name).split('.')[0];x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,y))
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(x,0),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
