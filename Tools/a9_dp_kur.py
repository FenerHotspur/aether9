# BAHÇE PAKETİ (Fab, sahibin kütüphanesi: Project Nature tropik bitkiler, DropZone palmiyeler, Edith Finch bahçe eşyası, Downtown West çiçek/yaprak/yangın musluğu; yalnız Unreal'da kullanılır, GitHub'a gitmez).
# DP_Kopya.bat depodan kopyalar, tablo Tools/a9_dp_tablo.json; malzeme City Park'takiyle aynı ışık düzenidir.  Rapor: Saved/A9_DP_Kur.json
import unreal,re
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[];R['doku']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_DP_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
TAB=json.load(open(P+'Tools/a9_dp_tablo.json'));YAP=re.compile('tropical|Leaves|Foliage|Grass');AGAC=re.compile('Coconut|Windmill')
PAR={'MI_Coconut_Leaves':1.5,'MI_Coconut_Leaves_Yellow':1.2,'MI_Windmill_Palm_Leaves':1.5,'MI_Windmill_Palm_Leaves_2':1.5}
@adim('Bahçe malzemeleri')
def _():
    yap={}
    for ad,(yol,mats) in TAB.items():
        for mi,(renk,op) in mats.items():
            if mi in yap: continue
            yap[mi]=1;t=eal.load_asset(renk);o=eal.load_asset(op) if op else None
            if not t or (op and not o): R['hata'].append('doku yok %s %s'%(renk,op));continue
            for x,b in((t,1024),(o,1024)):
                if x: x.set_editor_property('max_texture_size',b);x.set_editor_property('virtual_texture_streaming',False);eal.save_loaded_asset(x)
            R['doku'].append([mi,renk.split('/')[-1],t.blueprint_get_size_x(),str(t.get_editor_property('compression_settings')),str(t.get_editor_property('compression_no_alpha')),str(o.get_editor_property('srgb')) if o else ''])
            yaprak=bool(YAP.search(mi));agac=bool(AGAC.search(mi));kes='o.b' if 'AORO' in op else 'o.r' if op else 's.a'
            m=Mat('M_DP_'+mi,'Materials',two_sided=yaprak or agac or 'Havuz' in ad,used_with_instanced_static_meshes=True,**(dict(blend_mode=unreal.BlendMode.BLEND_MASKED) if yaprak else {}));s=m.n('TextureSample',texture=t);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS')
            if yaprak:
                g=dict(s=(s,'RGBA'))
                if o:
                    q=m.n('TextureSample',texture=o,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if o.get_editor_property('srgb') else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS if 'MASKS' in str(o.get_editor_property('compression_settings')) else unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE if 'GRAYSCALE' in str(o.get_editor_property('compression_settings')) else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);g['o']=(q,'RGB')
                tm=m.n('Time');lp=m.n('LocalPosition');yer='Leaves_Pile' in mi
                m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.8),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.08),'MP_SPECULAR');m.cik(m.h('return s.rgb*.55;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return %s*1.15;'%kes,M1,**g),'MP_OPACITY_MASK')
                m.cik(m.h(HAVA+'float3 c=s.rgb*%s;c=lerp(c,dot(c,float3(.33,.45,.22))*float3(.92,1.10,.50),%s);am=lerp(float3(.46,.54,.50),float3(.030,.040,.070),Safak.x);float ic=%s;float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.22+.60*pow(saturate(dot(V,S)*.5+.5),3.);float3 e=c*am*(.34+.60*ic)+c*float3(1.36,1.16,.72)*g*(.35+.65*ic)*(1.-Safak.x);return (e*T+pus*(1.-T)*.92)*Nit.x;'%(PAR.get(mi,1.0 if 'tropical' in mi else 1.35),'.45' if 'tropical' in mi else '0.','1.' if yer else 'saturate(length(lp.xy)/260.)' if agac else 'saturate(.25+.75*lp.z/60.)'),s=(s,'RGBA'),wp=wp,cam=cam,nw=nw,lp=lp,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
                if not yer: m.cik(m.h('float h=saturate(lp.z/%s);float e=.55+.45*sin(t*.23+p.x*.0004+p.y*.0003);float a=sin(t*.9+p.x*.002+p.y*.0016)*.6+sin(t*2.3+p.y*.006)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.16;return float3(a+ti,a*.6-ti,-abs(a)*.08)*h*h*%s*e;'%(('2000.','24.') if agac else ('200.','4.')),t=tm,p=wp,lp=lp),'MP_WORLD_POSITION_OFFSET')
                m.bit();continue
            hw=m.n('LocalPosition');met=mi.startswith(('Lawn','MetalR'))
            m.cik(m.h('return s.rgb;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.35 if met else 0.),'MP_METALLIC');m.cik(m.n('Constant',r=.45 if 'Pool' in mi or 'Hydrant' in mi or 'Ceramic' in mi else .72),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR')
            # yere değen kenar karanlık ve tozlu kalır (temas gölgesi), üst yüz göğü alır
            sway='' if not agac else 'x'
            m.cik(m.h(HAVA+'am=lerp(float3(.40,.43,.44),float3(.030,.040,.070),Safak.x)*(.55+.45*nw.z);float k=%s;float3 c=lerp(s.rgb*float3(.62,.55,.46),s.rgb,k);return (c*(am+float3(.13,.12,.06)*(1.-Safak.x))*(.45+.55*k)*T+pus*(1.-T)*.92)*Nit.x;'%('1.' if agac else 'smoothstep(-1.,16.,lp.z)'),s=(s,'RGBA'),wp=wp,cam=cam,nw=nw,lp=hw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR')
            if agac:
                tm=m.n('Time');m.cik(m.h('float h=saturate(lp.z/2000.);float e=.55+.45*sin(t*.23+p.x*.0004+p.y*.0003);float a=sin(t*.9+p.x*.002+p.y*.0016)*.6+sin(t*2.3+p.y*.006)*.25;return float3(a,a*.6,-abs(a)*.08)*h*h*24.*e;',t=tm,p=wp,lp=hw),'MP_WORLD_POSITION_OFFSET')
            m.bit()
@adim('Bahçe modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for ad,(yol,mats) in TAB.items():
        hedef=G+'Meshes/'+ad
        if eal.does_asset_exist(hedef): x=eal.load_asset(hedef)
        else: x=eal.duplicate_asset(yol,hedef)
        if not x: R['hata'].append('model yok '+yol);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);kul=[]
        for i,q in enumerate(x.static_materials):
            k=q.material_interface.get_name() if q.material_interface else str(q.material_slot_name);k=k.replace('M_DP_','');m=eal.load_asset(G+'Materials/M_DP_'+k);kul.append(k)
            if m: x.set_material(i,m)
            else: R['hata'].append('malzeme yok %s / %s'%(ad,k))
        buyuk=ad in('SM_DP_Hindistan','SM_DP_Degirmen')      # Nanite kapalı: 121.545 ve 61.928 üçgenlik ağaçlar hafifletilir
        if (buyuk and x.get_num_triangles(0)>45000) or (sms.get_lod_count(x)<2 and x.get_num_triangles(0)>600):
            try: sms.set_lods(x,unreal.EditorScriptingMeshReductionOptions(False,[unreal.EditorScriptingMeshReductionSettings(.22 if ad=='SM_DP_Hindistan' else .35,1.),unreal.EditorScriptingMeshReductionSettings(.10,.35),unreal.EditorScriptingMeshReductionSettings(.04,.12)] if buyuk else [unreal.EditorScriptingMeshReductionSettings(1.,1.),unreal.EditorScriptingMeshReductionSettings(.5,.35),unreal.EditorScriptingMeshReductionSettings(.2,.12)]))
            except Exception as e: R['hata'].append('LOD %s %s'%(ad,str(e)[:90]))
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();f=lambda v:[round(v.x),round(v.y),round(v.z)];R['mesh'].append([ad,x.get_num_triangles(0),sms.get_lod_count(x),kul,f(b.min),f(b.max)])
R['bitti']=True;kaydet()
