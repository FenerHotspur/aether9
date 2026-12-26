# CANLI ÇİMEN (Tools/a9_ot_mesh.py): oyuncunun çevresindeki yapraklar. Rengi altındaki çimenlikle (M_EV_Cim) aynı gürültüden gelir, uzakta boyu sıfıra iner: sınır görünmez.  Rapor: Saved/A9_OT_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_OT_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
@adim('Cimen malzemesi')
def _():
    m=Mat('M_OT_Cim','Materials',two_sided=True,tangent_space_normal=False,used_with_instanced_static_meshes=True);uv=m.n('TextureCoordinate');u1=m.n('TextureCoordinate',coordinate_index=1);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time');D=[m.n('PerInstanceCustomData',data_index=i) for i in range(2)]
    c=m.h(GUR+'float h=1.-uv.y;float3 z=float3(.183,.184,.034)*(.72+.52*q.b(wp*.0040));float kr=smoothstep(.50,.72,q.b(wp*.0015+9.));z=lerp(z,dot(z,float3(.4,.4,.4))*float3(1.30,1.12,.62),kr*.5);float3 y=z*lerp(float3(.70,.95,.75),float3(1.25,1.18,.95),uv.x)*lerp(.42,1.42,h);y=lerp(y,float3(.40,.33,.16)*lerp(.6,1.1,h),step(.86,uv.x)*.8);if(uv.x>1.5)y=uv.x>2.5?float3(.80,.52,.05):float3(.78,.76,.70);return y;',uv=uv,wp=wp)
    m.cik(c,'MP_BASE_COLOR');m.cik(m.n('Constant',r=.75),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR');m.cik(m.h('return float3(0.,0.,1.);'),'MP_NORMAL')
    # arkadan gelen güneş yaprağın içinden geçer
    m.cik(m.h('float3 nw=float3(0.,0.,1.);'+HAVA+'am=lerp(float3(.52,.53,.49),float3(.030,.040,.070),Safak.x);float3 S=normalize(SunDir.xyz);float ge=pow(saturate(dot(normalize(wp-cam),S)),3.)*.9+.10;return c*(am+float3(1.75,1.60,.60)*ge*(1.-uv.y)*(1.-Safak.x))*Nit.x;',c=c,wp=wp,cam=cam,uv=uv,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float h=1.-uv.y,ev=1.-u1.y,yu=u1.x*100.*sc;float d=length(p.xy-cam.xy);float s=saturate((980.-d)/260.);if(uv.x>1.5&&tn<.55)s=0.;float a=sin(t*1.9+p.x*.006+p.y*.004)*.55+sin(t*5.3+p.y*.03+ev*6.3)*.22+.25;return float3(a*1.5*h*h*s*sc,a*.8*h*h*s*sc,-(yu+1.)*(1.-s));',M3,uv=uv,u1=u1,p=wp,cam=cam,t=tm,sc=D[0],tn=D[1]),'MP_WORLD_POSITION_OFFSET');m.bit()
@adim('Cimen modeli')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);n='SM_OT_Cim';x=iceri(P+'Kaynak_Varliklar/Paket/Ot/'+n+'.fbx','Meshes',n)
    if G+'Meshes/'+n in AYNI and all(q.material_interface for q in x.static_materials): return
    z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ma=eal.load_asset(G+'Materials/M_OT_Cim')
    for i in range(len(x.static_materials)): x.set_material(i,ma)
    sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh']=[n,x.get_num_triangles(0),str(b.min),str(b.max),x.get_num_uv_channels(0) if hasattr(x,'get_num_uv_channels') else -1]
R['bitti']=True;kaydet()
