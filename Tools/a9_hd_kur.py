# Oyuncunun elleri: iskeletli eldivenler ve malzemeleri -> /Game/Aether9/Hands. Tekrar çalıştırılabilir. Rapor: Saved/A9_HD_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_hd_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_HD_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Hands/';K=P+'Kaynak_Varliklar/Eller/'
@adim('Eldiven malzemeleri')
def _():
    tx=lambda n: eal.load_asset('/Game/Aether9/Station/Textures/'+n) if eal.does_asset_exist('/Game/Aether9/Station/Textures/'+n) else None
    KN,CN=tx('T_IS_Kumas_N'),tx('T_IS_Kaucuk_N')
    if not KN or not CN: R['hata'].append('kumas/kaucuk normali yok')
    def yap(ad,kumas,uc,halka,kol,pk,pu):
        m=Mat(ad,'Materials',two_sided=False);m.m.set_editor_property('used_with_skeletal_mesh',True) if hasattr(m,'m') else None
        uv=m.n('TextureCoordinate');v=m.n('VertexColor')
        c=m.h(GUR+'''float l=q.n(float3(uv*1.7,3.))*.6+q.n(float3(uv*7.,9.))*.4;float3 c=%s*(.86+.26*l);c=lerp(c,%s*(.90+.2*l),v.r);c=lerp(c,%s*(.92+.14*l),v.g);c=lerp(c,%s*(.88+.22*l),step(.75,v.b));c*=1.-.94*step(.3,v.b)*step(v.b,.7);return c;'''%(kumas,uc,halka,kol),uv=uv,v=v)
        m.cik(c,'MP_BASE_COLOR');m.cik(m.h('return v.g*.75;',M1,v=v),'MP_METALLIC')
        m.cik(m.h(GUR+'float l=q.n(float3(uv*5.,2.));return lerp(lerp(%s,%s,v.r),.38,v.g)+.10*(l-.5);'%(pk,pu),M1,uv=uv,v=v),'MP_ROUGHNESS')
        if KN and CN: m.cik(m.h('''float3 a=KN.Sample(KNSampler,uv*1.5).rgb,b=CN.Sample(CNSampler,uv*1.2).rgb;float2 p=lerp(a.rg,b.rg,saturate(v.r));if(max(p.x,p.y)<=1.01&&a.b>=0.)p=p*2.-1.;p*=lerp(.75,.45,v.r)*(1.-v.g);return normalize(float3(p,1.));''',uv=uv,v=v,KN=m.tp('Kumas',KN,nrm=True),CN=m.tp('Kaucuk',CN,nrm=True)),'MP_NORMAL')
        m.bit()
        for y in (G+'Materials/'+ad,):
            x=eal.load_asset(y)
            if x: x.set_editor_property('used_with_skeletal_mesh',True);unreal.MaterialEditingLibrary.recompile_material(x);eal.save_loaded_asset(x)
    # iç basınç eldiveni: koyu neopren, kauçuk avuç; Ay eldiveni: beyaz kumaş, mavi silikon uçlar. Kilit halkası sağda kırmızı eloksal.
    yap('M_HD_Ic','float3(.060,.052,.046)','float3(.030,.028,.027)','float3(.30,.035,.028)','float3(.42,.40,.36)','.72','.58')
    yap('M_HD_Dis','float3(.50,.485,.45)','float3(.045,.12,.25)','float3(.30,.035,.028)','float3(.47,.455,.42)','.86','.52')
@adim('Eldiven modelleri')
def _():
    at=unreal.AssetToolsHelpers.get_asset_tools()
    for tur in('Ic','Dis'):
        for yan in('Sag','Sol'):
            n='SK_HD_%s_%s'%(tur,yan);u=unreal.FbxImportUI()
            for k,v in dict(import_mesh=True,import_as_skeletal=True,import_materials=False,import_textures=False,import_animations=False,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH).items(): u.set_editor_property(k,v)
            d=u.get_editor_property('skeletal_mesh_import_data');d.set_editor_property('vertex_color_import_option',unreal.VertexColorImportOption.REPLACE);d.set_editor_property('convert_scene',True);d.set_editor_property('import_uniform_scale',1.0)
            t=unreal.AssetImportTask()
            for k,v in dict(filename=K+n+'.fbx',destination_path=G+'Meshes',destination_name=n,automated=True,replace_existing=True,save=True,options=u,factory=unreal.FbxFactory()).items(): t.set_editor_property(k,v)
            at.import_asset_tasks([t]);x=eal.load_asset(G+'Meshes/'+n)
            if not x: R['hata'].append('el '+n);continue
            mt=eal.load_asset(G+'Materials/M_HD_'+tur);L=x.get_editor_property('materials')
            x.set_editor_property('materials',[unreal.SkeletalMaterial(material_interface=mt,material_slot_name=m_.get_editor_property('material_slot_name')) for m_ in L]);eal.save_loaded_asset(x);s=x.get_editor_property('skeleton');R.setdefault('iskelet',[]).append(str(s and s.get_path_name()));s and eal.save_loaded_asset(s,False);b=x.get_bounds();o,e=b.origin,b.box_extent
            R.setdefault('el',[]).append([n,type(x).__name__,len(L),[round(v,2) for v in(o.x,o.y,o.z,e.x,e.y,e.z)]])
eal.save_directory(G,False,True);R['dosya']=[str(a) for a in eal.list_assets(G)];kaydet();unreal.log('A9 HD KUR BITTI')
