# CITY PARK (Fab, sahibin kütüphanesi; yalnız Unreal'da kullanılır, GitHub'a gitmez): Future City'nin ağaçları, çalıları, bankı ve lambası. Dosyaları CP_Kopya.bat depodan kopyalar; burada Nanite kapanır, bizim ışık düzenimizdeki malzeme takılır.  Rapor: Saved/A9_CP_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_CP_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
C='/Game/CityPark/';TT=C+'Textures/'
DK={'ElmBranch01':('Flora/Trees/T_ElmBranch01_D',1),'MapleBranch01':('Flora/Trees/T_MapleBranch01_D',1),'WeepingWillowBranch01':('Flora/Trees/T_WeepingWillowBranch_D',1),'TreeBark01':('Flora/Trees/T_TreeBark01_D',0),'TreeBark02_1':('Flora/Trees/T_TreeBark02_D',0),'Bush01':('Flora/Bushs/T_Bush01_D',2),'Bush02':('Flora/Bushs/T_Bush02_D',2),'Bush04':('Flora/Bushs/T_Bush04_D',2),'Bush05':('Flora/Bushs/T_Bush05_D',2),'Bench1_01':('Props/T_Bench01_D',0),'LampPost01':('Props/T_LampPost01_D',0),'LampPost01Glass':('Props/T_LampPost01_D',3)}
@adim('City Park malzemeleri')
def _():
    for ad,(yol,tur) in DK.items():
        t=eal.load_asset(TT+yol)
        if not t: R['hata'].append('doku yok '+yol);continue
        t.set_editor_property('max_texture_size',1024);eal.save_loaded_asset(t)
        if tur in(1,2):
            m=Mat('M_CP_'+ad,'Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=t);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time');lp=m.n('LocalPosition');nw=m.n('PixelNormalWS')
            m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.05),'MP_SPECULAR');m.cik(m.h('return s.rgb*.55;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.15;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
            # gövdeye yakın yaprak gölgede kalır, tacın dışı aydınlıktır; arkadan güneş vurunca yaprak ışığı geçirir
            m.cik(m.h(HAVA+'float3 c=s.rgb;am=lerp(float3(.46,.54,.50),float3(.030,.040,.070),Safak.x);float ic=saturate(length(lp.xy)/%s);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.22+.60*pow(saturate(dot(V,S)*.5+.5),3.);float3 e=c*am*(.34+.60*ic)+c*float3(1.36,1.16,.62)*g*(.35+.65*ic)*(1.-Safak.x);return (e*T+pus*(1.-T)*.92)*Nit.x;'%('420.' if tur==1 else '70.'),s=(s,'RGBA'),wp=wp,cam=cam,nw=nw,lp=lp,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
            m.cik(m.h('float h=saturate(lp.z/%s);float e=.55+.45*sin(t*.23+p.x*.0004+p.y*.0003);float a=sin(t*.9+p.x*.002+p.y*.0016)*.6+sin(t*2.3+p.y*.006)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.16;return float3(a+ti,a*.6-ti,-abs(a)*.08)*h*h*%s*e;'%(('1100.','15.') if tur==1 else ('220.','4.')),t=tm,p=wp,lp=lp),'MP_WORLD_POSITION_OFFSET');m.bit();continue
        m=Mat('M_CP_'+ad,'Materials',used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=t);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
        m.cik(m.h('return s.rgb*%s;'%('.95' if tur==0 else '1.'),s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.86 if tur==0 else .3),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR')
        m.cik(m.h(HAVA+'am=lerp(float3(.40,.43,.44),float3(.030,.040,.070),Safak.x)*(.55+.45*nw.z);float3 c=s.rgb*%s;return (c*(am+float3(.13,.12,.06)*(1.-Safak.x))*T+pus*(1.-T)*.92)*Nit.x;'%('.95' if tur==0 else '1.2'),s=(s,'RGBA'),wp=wp,cam=cam,nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
@adim('City Park modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for yol in('Flora/Trees/SM_Elm09','Flora/Trees/SM_Elm10','Flora/Trees/SM_Elm12','Flora/Trees/SM_Maple10','Flora/Trees/SM_Maple11','Flora/Trees/SM_WeepingWillow01','Flora/Bushs/SM_Bush1_03','Flora/Bushs/SM_Bush2_02','Flora/Bushs/SM_Bush4_03','Flora/Bushs/SM_Bush5_01','Props/SM_Bench01_1','Props/SM_LampPost01'):
        x=eal.load_asset(C+'Meshes/'+yol)
        if not x: R['hata'].append('model yok '+yol);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);ad=[]
        for i,q in enumerate(x.static_materials):
            k=(q.material_interface.get_name() if q.material_interface else str(q.material_slot_name)).replace('MI_','').replace('M_CP_','')
            m=eal.load_asset(G+'Materials/M_CP_'+k);ad.append(k)
            if m: x.set_material(i,m)
            else: R['hata'].append('malzeme yok %s / %s'%(yol,k))
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([yol,x.get_num_triangles(0),sms.get_lod_count(x),ad,str(b.min),str(b.max)])
R['bitti']=True;kaydet()
