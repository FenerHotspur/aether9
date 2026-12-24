# Sahibin eşyaları (osiloskop, dozimetre, kartuş, telsiz, tablet, numune tüpü). Rapor: Saved/A9_AL_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_AL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
PE='*ResolvedView.OneOverPreExposure';G='/Game/Aether9/Moonbase/';K=P+'Kaynak_Varliklar/Alet/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;AD=('Osiloskop','Dozimetre','Kartus','Telsiz','Tablet','Tup','Bilgisayar','Yasam','Kapi','Dolap','Yemek','Bitki','Medikal','Sandik','Yatak','Masa','Tutamak','Oda','Kure','Ikmal','UsKapi','Sigorta','ArizaKutu','Olcer','Tup9','Tripod','Aletler','Panel','Kubbe')
@adim('Esya malzemeleri')
def _():
    for a in AD:
        t=iceri(K+'Doku/T_AL_%s.png'%a,'Textures','T_AL_'+a)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_AL_'+a,'Materials',two_sided=False);s=m.n('TextureSample',texture=t);n=m.n('VertexNormalWS')
        c=m.h('return c*.92;',c=s) if a!='Bilgisayar' else m.h('''float2 p=uv*1024.;[unroll]for(int k=0;k<2;k++){float2 o=k?float2(340.,173.):float2(150.,174.);float2 d=p-o;float r=length(d);if(r<72.){float t=T*(k?.62:.55);float s,c;sincos(t,s,c);p=o+float2(d.x*c-d.y*s,d.x*s+d.y*c);}}
float3 r=B.SampleGrad(BSampler,p/1024.,ddx(uv),ddy(uv)).rgb*.92;float2 g=(uv*1024.-float2(74.,403.))/float2(200./12.,57./3.);if(all(g>0.)&&g.x<12.&&g.y<3.){float2 h=floor(g);float n=frac(sin(dot(h,float2(12.9,78.2))+floor(T*(.35+.5*frac(h.x*.37+h.y*.61)))*3.7)*43758.5);r*=lerp(.30,1.25,step(.42,n));}return r;''',uv=m.n('TextureCoordinate'),T=m.n('Time'),B=m.n('TextureObjectParameter',parameter_name='Renk',texture=t));m.cik(c,'MP_BASE_COLOR');m.cik(s,'MP_METALLIC','A')
        m.cik(m.h('float l=dot(c,float3(.3,.59,.11));return clamp(.62-.22*l-.18*a,.25,.9);',M1,c=s,a=m.h('return 0.;',M1)),'MP_ROUGHNESS')
        # Seyir odasının pişmiş ışığı bu eşyalara kabaca üstten gelir; başka yerde Guc sıfırdır, yalnız gerçek ışıklar aydınlatır.
        m.cik(m.h('float e=u1.x*u1.x*4.;float w=saturate(1.-u1.y);e=pow(max(e,1e-4),.62)*.90+.07;float3 b=e*float3(1.+.12*w,1.-.02*w,1.-.35*w);return c*lerp((1.05+.55*n.z)*float3(1.,.965,.91),b,Pis)*Guc*Olcek'+PE+('+c*c*Yanik*(1.-smoothstep(.92,1.04,length((uv*1024.-float2(262.,342.))/float2(236.,296.))))*(uv.x<.54)*9.'+PE if a=='Tripod' else '')+';',**(dict(uv=m.n('TextureCoordinate'),Yanik=m.sp('Yanik',0)) if a=='Tripod' else {}),c=c,n=n,u1=m.n('TextureCoordinate',coordinate_index=1),Pis=m.sp('Pis',0),Guc=m.sp('Guc',0),Olcek=m.sp('Olcek',.31)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Uyari lambasi')
def _():
    t=iceri(K+'Doku/T_AL_Uyari.png','Textures','T_AL_Uyari')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_AL_Uyari','Materials',two_sided=False);H=m.sp('Hangi',0);uv=m.n('TextureCoordinate')
    ku=m.h('float2 u=uv;if(all(u<.25))u+=float2(fmod(H+.01,4.)-.01,floor((H+.01)/4.))*.25;return u;',unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv,H=H)
    s=m.n('TextureSample',texture=t,mip_value_mode=unreal.TextureMipValueMode.TMVM_NONE);mel.connect_material_expressions(ku,'',s,'UVs')
    me=m.h('float2 q=uv*4.;if(any(q>1.))return 0.;float2 a=smoothstep(.20,.23,q)*(1.-smoothstep(.77,.80,q));return a.x*a.y;',M1,uv=uv)
    m.cik(m.h('return c*lerp(1.,.16,L);',c=s,L=me),'MP_BASE_COLOR');m.cik(s,'MP_METALLIC','A');m.cik(m.h('return lerp(.55,.22,L);',M1,L=me),'MP_ROUGHNESS')
    m.cik(m.h('return (c*c*L*Yanik*Parlak+c*lerp(1.,.16,L)*Guc*.31)'+PE+';',c=s,L=me,Guc=m.sp('Guc',0),Yanik=m.sp('Yanik',0),Parlak=m.sp('Parlak',2.6)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Etiketler')
def _():
    t=iceri(K+'Doku/T_AL_Isaret.png','Textures','T_AL_Isaret')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_AL_Isaret','Materials',two_sided=False,blend_mode=unreal.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.45);s=m.n('TextureSample',texture=t)
    m.cik(m.h('return c*.92;',c=s),'MP_BASE_COLOR');m.cik(s,'MP_OPACITY_MASK','A');m.cik(m.h('return .62;',M1),'MP_ROUGHNESS')
    m.cik(m.h('return c*1.0*Guc*Olcek'+PE+';',c=s,Guc=m.sp('Guc',0),Olcek=m.sp('Olcek',.31)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Esya modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for a in tuple(x for x in AD if x not in('Yatak','Masa','Tutamak','Aletler'))+tuple('Is_'+x for x in('Yama','Cikis','Duman','Basinc','Ok','Oklar','Bol1','Bol2','Bol3','Bol4'))+('Ibre','Cark','ArizaKapak','Uyari','SigortA','SigortB','OlcerIbre','OlcerDugme','ProbK','ProbS','Sigort','Tork','Tornavida'):
        n='SM_AL_'+a;x=iceri(K+'Modeller/'+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);[x.set_material(i,eal.load_asset('/Game/Aether9/Itv/Materials/M_IV_Isik' if 'Isik' in str(q.material_slot_name) else G+'Materials/'+(str(q.material_slot_name) if a=='Oda' else 'M_AL_'+{'Cark':'Kapi','ArizaKapak':'ArizaKutu','SigortA':'ArizaKutu','SigortB':'ArizaKutu','OlcerIbre':'Olcer','OlcerDugme':'Olcer','ProbK':'Olcer','ProbS':'Olcer','Sigort':'Aletler','Tork':'Aletler','Tornavida':'Aletler','Ibre':'Panel'}.get(a,'Isaret' if a[:3]=='Is_' else a)))) for i,q in enumerate(x.static_materials)]
        sms.remove_collisions(x);sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);a=='Kubbe' and x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
