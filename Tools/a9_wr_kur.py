# Üretim katının kabuğu, lambaları ve ışık haritası -> /Game/Aether9/Production/Room. Önce a9_pk_kur.py çalışmış olmalı. Rapor: Saved/A9_WR_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
G='/Game/Aether9/Production/';K=P+'Kaynak_Varliklar/Atolye/';KL='Room'
def kaydet(): json.dump(R,open(P+'Saved/A9_WR_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec(open(P+'Tools/a9_yuzey_kur.py',encoding='utf-8').read())
SLC=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;MSK=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS;NRM=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
def gucp(m): e=m.sp('CPDs18',1.);e.set_editor_property('use_custom_primitive_data',True);e.set_editor_property('primitive_data_index',18);return e   # odanın elektriği: parça başına, oyundan gelir
@adim('Dokular')
def _():
    t=iceri(K+'Doku/T_A9_WR_Isik.png',KL,'T_A9_WR_Isik');W=unreal.TextureAddress
    for a,v in dict(srgb=False,compression_settings=TC.TC_BC7,max_texture_size=2048,address_x=W.TA_CLAMP,address_y=W.TA_CLAMP).items(): t.set_editor_property(a,v)
    eal.save_loaded_asset(t);T['Isik']=t;T['Atlas']=eal.load_asset(G+'Textures/T_A9_PK_Atlas');T['Y']=eal.load_asset(G+'Textures/T_A9_PK_Yipranma_ORM');T['YN']=eal.load_asset(G+'Textures/T_A9_PK_Yipranma_N');T['Yansima']=eal.load_asset(G+'Room/T_A9_WR_Yansima')
    [yuzey_doku(n) for n in('boyali_panel','percinli_aluminyum','zemin_sac')];yuzey_doku('kumas',1024)
    t=iceri(K+'Doku/T_A9_KG_Sayfa.png',KL,'T_A9_KG_Sayfa')
    for a,v in dict(srgb=True,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=W.TA_CLAMP,address_y=W.TA_CLAMP).items(): t.set_editor_property(a,v)
    eal.save_loaded_asset(t);T['KG']=t
@adim('Malzemeler')
def _():
    m=Mat('M_A9_WR_Kabuk',KL,tangent_space_normal=False);a=m.n('TextureSample',texture=T['Atlas']);u0=m.n('TextureCoordinate');lp=m.n('LocalPosition');vn=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);ao=m.h('return float3(a.x,1.-a.y,0.);',a=m.n('TextureCoordinate',coordinate_index=2));guc=gucp(m)
    l=m.n('TextureSample',texture=T['Isik'],sampler_type=SLC);mel.connect_material_expressions(u1,'',l,'UVs')
    F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4
    w=ornek(m,T['Y'],'140.',lp,vn,lin=MSK);w2=ornek(m,T['Y'],'31.',lp,vn,lin=MSK,kay='7.');wb=ornek(m,T['Y'],'520.',lp,vn,lin=MSK,kay='60.');nm=ornek(m,T['YN'],'31.',lp,vn,lin=NRM,kay='7.')
    # yüzey seçimi atlas paletinden: BOYA -> boyalı panel, GRI -> perçinli alüminyum (yalnız duvar ve sandık), gerisi atlas. Zemin levhası ayrı.
    s=m.h('float2 i=floor(u*32.);float by=i.x==0.&&i.y==0.?1.:0.,gr=i.x==1.&&i.y==0.?1.:0.;float ze=nw.z>.8&&lp.z<2.5?1.:0.;return float4(by,gr*(1.-ze),ze*gr,i.x==5.&&i.y==1.?1.:0.);',F4,u=u0,nw=vn,lp=lp)
    KAY='float2(59.33,-3.)'
    pc=ornek(m,T['boyali_panelC'],'118.667',lp,vn,lin=False,kay=KAY);pn=ornek(m,T['boyali_panelN'],'118.667',lp,vn,lin=True,kay=KAY);rc=ornek(m,T['percinli_aluminyumC'],'118.667',lp,vn,lin=False,kay=KAY);rn=ornek(m,T['percinli_aluminyumN'],'118.667',lp,vn,lin=True,kay=KAY)
    fc=ornek(m,T['zemin_sacC'],'118.667',lp,vn,lin=False,kay=KAY);fn=ornek(m,T['zemin_sacN'],'118.667',lp,vn,lin=True,kay=KAY);kc=ornek(m,T['kumasC'],'62.',lp,vn,lin=False)
    yn=m.h('float4 d=float4(.5,.5,1.,1.);return se.x>.5?p:se.y>.5?r:se.z>.5?f:d;',F4,se=s,p=pn,r=rn,f=fn)
    n2=normal(m,vn,a=(yn,.85),b=(nm,.30));m.cik(n2,'MP_NORMAL')
    # k: x çıplak metal, y kir, z ince pürüz. Kir köşede, zeminde ve ek yerlerinden aşağı akar
    k=m.h('float kn=(1.-ao.y)*smoothstep(.40,.60,w2.g+(w.g-.5)*.9)*.85;float ch=saturate((w.b-.84)*6.)*.5;float du=1.-abs(nw.z);float al=exp(-max(lp.z,0.)/13.)*du*(.35+w.g*1.1);float ks=saturate((.86-ao.x)*1.5)*(.30+w.g);float2 q=abs(nw.x)>.5?float2(lp.y,lp.z):float2(lp.x,lp.z);float ak=smoothstep(.55,.72,YT.SampleLevel(YTSampler,float2(q.x/64.,q.y/1400.),1.5).g+(wb.g-.5)*.8);float d1=saturate((122.-lp.z)/80.)*step(lp.z,122.),d2=saturate((lp.z-150.)/95.)*step(lp.z,244.);float str=ak*du*((lp.z<122.?1.-d1:0.)*.55+d2*.45);float ze=s.z*(saturate((wb.g-.46)*3.2)*.42+saturate((w.g-.56)*4.)*.18);return float3(saturate(max(kn,ch)),saturate(al+ks+str+ze+yn.b*0.+(1.-yn.b)*.55),w2.g);',ao=ao,w=w,w2=w2,wb=wb,nw=vn,lp=lp,s=s,yn=yn,YT=m.n('TextureObject',texture=T['Y'],sampler_type=MSK))
    c=m.h('float met=al<.5?1.:0.;float3 r=s.x>.5?p.rgb*float3(.80,.80,.78):s.y>.5?q.rgb*.62:s.z>.5?fz.rgb*1.35:s.w>.5?c*kum.rgb*1.7:c;r*=.93+.14*k.z;r=lerp(r,float3(.40,.39,.37),k.x*(1.-met)*(1.-s.z));return lerp(r,float3(.075,.060,.042),k.y*.70);',c=a,al=(a,'A'),p=pc,q=rc,fz=fc,kum=kc,s=s,k=k)
    me=m.h('float met=al<.5?1.:0.;met=max(met,max(s.y*.85,s.z*.75));return max(met,k.x*(1.-s.z))*(1.-k.y*.8)*.95;',M1,al=(a,'A'),s=s,k=k)
    ro=m.h('float r=al<.5?.2+al*.8:(al-.5)*2.;r=s.x>.5?p.a:s.y>.5?q.a:s.z>.5?fz.a:r;float yol=s.z*saturate(1.-abs(abs(lp.y)-128.)/70.);r=lerp(r,.30,yol*.75*(1.-saturate((wb.g-.5)*2.5)));r=lerp(r,.38,k.x*.7);return clamp(r+(k.z-.5)*.40+k.y*.28,.12,1.);',M1,al=(a,'A'),p=pc,q=rc,fz=fc,s=s,k=k,lp=lp,wb=wb)
    m.cik(c,'MP_BASE_COLOR');m.cik(me,'MP_METALLIC');m.cik(ro,'MP_ROUGHNESS');m.cik(m.n('Constant',r=.42),'MP_SPECULAR');om=m.h('return wp-cam;',wp=wp,cam=cam)
    # ışık: pişmiş harita; kabartma en yakın lamba sırasına göre açılıp koyulaşır. Üstüne odanın kendi yansıması
    m.cik(m.h(RR+'float3 L=l*l*4.27;float3 ld=normalize(float3(0.,(lp.y>0.?74.:-74.)-lp.y,300.-lp.z));float kb=clamp(1.+(dot(n,ld)-dot(normalize(vn),ld))*1.5,.35,1.9);float3 v=normalize(om);float nv=saturate(abs(dot(v,n)));float2 e=rr.ab(ro,nv);float3 f0=lerp(.04,c,me);float so=saturate(dot(L,.33)*2.2+.12);float3 yn=rr.s(P,PSampler,lp,reflect(v,n),ro);float3 sn=c*L*kb*(1.-me*.85)+yn*(f0*e.x+e.y)*so;return lerp(dot(sn,float3(.3,.59,.11))*float3(.34,.032,.016),sn,guc)'+PE+';',c=c,l=l,guc=guc,n=n2,vn=vn,lp=lp,me=me,ro=ro,om=om,P=m.n('TextureObject',texture=T['Yansima'],sampler_type=SLC)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_A9_WR_Lamba',KL,shading_model=UL);m.cik(m.h('float3 r=u.x<.2?float3(.035,.034,.032):u.x<.4?float3(1.,.78,.52)*2.6:u.x<.6?float3(1.,.91,.80)*2.6:float3(.80,.93,1.)*2.6;float3 ac=u.x>.2&&u.x<.4?float3(1.5,.10,.05):r*.02;return lerp(ac,r,guc)'+PE+';',u=m.n('TextureCoordinate'),guc=gucp(m)),'MP_EMISSIVE_COLOR');m.bit()
    # kâğıt ve etiket: ışığı köşelerde (UV1 = R,G  UV2.x = B); kir: altındaki yüzeyi karartır (çarpan), ışık istemez
    m=Mat('M_A9_WR_Kagit',KL,shading_model=UL,blend_mode=unreal.BlendMode.BLEND_MASKED,two_sided=True);a=m.n('TextureSample',texture=T['KG']);m.cik(a,'MP_OPACITY_MASK','A')
    m.cik(m.h('float3 sn=c*float3(q.x,1.-q.y,w.x)*1.643;return lerp(dot(sn,float3(.3,.59,.11))*float3(.34,.032,.016),sn,guc)'+PE+';',c=a,q=m.n('TextureCoordinate',coordinate_index=1),w=m.n('TextureCoordinate',coordinate_index=2),guc=gucp(m)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_A9_WR_Kir',KL,shading_model=UL,blend_mode=unreal.BlendMode.BLEND_MODULATE);a=m.n('TextureSample',texture=T['KG']);m.cik(m.h('return lerp(1.,c,al*.86);',c=a,al=(a,'A')),'MP_EMISSIVE_COLOR');m.bit()
@adim('Modeller')
def _():
    R['mesh']=[]
    for n in('SM_A9_WR_Kabuk','SM_A9_WR_Lamba','SM_A9_WR_Kagit','SM_A9_WR_Kir'):
        x=iceri(K+'Modeller/%s.fbx'%n,KL,n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,s in enumerate(x.static_materials):
            y=G+KL+'/'+str(s.material_slot_name).split('.')[0];x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,y))
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(x,0),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
