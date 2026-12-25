# Soyuz 11 kabini: dokular, malzemeler, modeller -> /Game/Aether9/Historic/Soyuz. Rapor: Saved/A9_SZ_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_SZ_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Historic/';K=P+'Kaynak_Varliklar/Historic/Soyuz/';KL='Soyuz'
@adim('Dokular')
def _():
    for n,s in(('T_SZ_Atlas',True),('T_SZ_Isik',False),('T_SZ_Kumas',False),('T_SZ_Bozkir',True),('T_SZ_Orsk',True)):
        t=iceri(K+'Doku/%s.png'%n,KL,n)
        for a,v in dict(srgb=s,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(a,v)
        eal.save_loaded_asset(t);T[n]=t
    for n in('T_SZ_Kumas','T_SZ_Bozkir','T_SZ_Orsk'): T[n].set_editor_property('address_x',unreal.TextureAddress.TA_WRAP);T[n].set_editor_property('address_y',unreal.TextureAddress.TA_WRAP if n=='T_SZ_Kumas' else unreal.TextureAddress.TA_CLAMP);eal.save_loaded_asset(T[n])
YANSI_BOY=70.;YANSI_ADIM=(400.,130.);YANSI_GUC=.8
exec(open(_p+'Tools/a9_yansima.py',encoding='utf-8').read())
def lin(n,m,renk=False): return m.n('TextureObjectParameter',parameter_name=n,texture=T[n],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if renk else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
@adim('Malzemeler')
def _():
    for ad,lm in(('M_SZ_Kabin',1),('M_SZ_Parca',0)):
        m=Mat(ad,KL,two_sided=True);uv=m.n('TextureCoordinate');a=m.n('TextureSample',texture=T['T_SZ_Atlas']);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS')
        # kumaş dokuması ve boyanın kiri: yalnız palet renginde (yazılar temiz kalır)
        c=m.h(GUR+'float p=step(.965,uv.y)*step(.75,uv.x);float n=q.b(lp*.16),d=q.n(lp*1.7);float kum=step(.92,al);float3 w=pow(abs(nw),4.);w/=w.x+w.y+w.z+1e-4;float3 k=lp/34.;float dk=Texture2DSample(Km,KmSampler,k.yz).r*w.x+Texture2DSample(Km,KmSampler,k.xz).r*w.y+Texture2DSample(Km,KmSampler,k.xy).r*w.z;return c*lerp(1.,(.80+.30*n+.08*d)*lerp(1.,pow(saturate(dk*2.),1.6),kum),p);',c=a,uv=uv,al=(a,'A'),lp=lp,nw=vn,Km=lin('T_SZ_Kumas',m))
        m.cik(c,'MP_BASE_COLOR');m.cik(m.h('return al<.5?.38:0.;',M1,al=(a,'A')),'MP_METALLIC');m.cik(m.h(GUR+'float r=al<.5?.2+al*.8:(al-.5)*2.;return saturate(r+(q.n(lp*.9)-.5)*.10);',M1,al=(a,'A'),lp=lp),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.4),'MP_SPECULAR')
        x=dict(c=c,Isik=m.sp('Isik',1.),Guc=m.sp('Guc',12.),nw=vn,Dis=m.vp('Dis',(0,0,0)),Yan=m.sp('Yan',0.))
        if lm: t=m.n('TextureSample',texture=T['T_SZ_Isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);mel.connect_material_expressions(m.n('TextureCoordinate',coordinate_index=1),'',t,'UVs');x['L']=t;ic='float3 g=L*L*1.2;'
        else: ic='float3 g=float3(.26,.22,.17)*(.60-.45*nw.x+.10*nw.z);'
        m.cik(m.h(ic+'return c*(g*Isik+Dis*(.35+.65*abs(nw.y)))*Guc'+PE+';',**x),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_SZ_Lamba',KL,two_sided=True);uv=m.n('TextureCoordinate');a=m.n('TextureSample',texture=T['T_SZ_Atlas'])
    m.cik(m.h('return c*.5;',c=a),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.35),'MP_ROUGHNESS');m.cik(m.h('return c*(Renk*Yan*14.+float3(.26,.22,.17)*.5*Isik*12.)'+PE+';',c=a,Renk=m.vp('Renk',(1,.55,.18)),Yan=m.sp('Yan',0.),Isik=m.sp('Isik',1.)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_SZ_Cam',KL,shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);uv=m.n('TextureCoordinate')
    m.cik(m.h(GUR+'float2 p=uv*2.-1.;float r=length(p);return (float3(.50,.40,.28)*smoothstep(.72,1.,r)*.5+Dis*q.b(float3(uv*9.,2.))*.6)*3.'+PE+';',uv=uv,Dis=m.vp('Dis',(0,0,0))),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+'float r=length(uv*2.-1.);return saturate(.03+.22*smoothstep(.7,1.,r)+.05*q.b(float3(uv*11.,5.))+Is*.75);',M1,uv=uv,Is=m.sp('Is',0.)),'MP_OPACITY');m.bit()
    # pencerenin dışı: uzay ve Dünya, plazma, gündüz göğü. Durum 0-1-2 arası sürekli.
    m=Mat('M_SZ_Dis',KL,shading_model=UL,two_sided=True);uv=m.n('TextureCoordinate')
    m.cik(m.h(GUR+'''float2 p=uv*2.-1.;float t=Saat;float se=sin(Egim),ce=cos(Egim);float2 pe=float2(p.x*ce-p.y*se,p.x*se+p.y*ce);p=lerp(p,pe,step(1e-4,abs(Egim)));float ufuk=p.y+.18*p.x+.10;float3 yer=lerp(float3(.05,.12,.24),float3(.62,.66,.70),smoothstep(.44,.66,q.b(float3(p*3.+float2(t*.010,0.),1.))*.6+q.b(float3(p*9.+float2(t*.03,0.),4.))*.4));
float3 uz=ufuk<0.?yer*saturate(.15+Gun):float3(0.,0.,0.);uz+=float3(.16,.38,.85)*exp(-abs(ufuk)*(ufuk>0.?26.:9.))*Gun*.8;uz+=step(.9965,q.h(floor(float3(p*90.,1.))))*step(.02,ufuk)*.35;
float f=q.b(float3(p.x*2.2+t*1.7,p.y*.7-t*5.5,t*.9));float g=q.b(float3(p.x*7.-t*3.,p.y*1.6-t*13.,t*2.));float3 pl=lerp(float3(1.,.30,.07),float3(1.,.78,.52),f*g*1.6)*(.5+1.3*f*g);
float bl=smoothstep(.45,.70,q.b(float3(p*2.4+float2(t*.05,t*.12),7.)));float3 go=lerp(lerp(float3(.55,.70,.92),float3(.20,.38,.72),saturate(p.y*.5+.5)),float3(.92,.90,.86),bl*.8);
float3 v=-normalize(cv);float3 bz=Bz.SampleLevel(BzSampler,float2(atan2(v.y,v.x)/6.2832+.835,.5-asin(clamp(v.z,-1.,1.))/2.69),0.).rgb;go=lerp(go,bz*1.1,Yer);
float3 c=lerp(uz,go,Gok);return (lerp(c,pl*1.6,Plazma))*14.'''+PE+';',uv=uv,Saat=m.sp('Saat',0.),Gun=m.sp('Gun',1.),Plazma=m.sp('Plazma',0.),Gok=m.sp('Gok',0.),Egim=m.sp('Egim',0.),Yer=m.sp('Yer',0.),cv=m.n('CameraVectorWS'),Bz=lin('T_SZ_Bozkir',m,True)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Modeller')
def _():
    R['mesh']=[]
    for f in sorted(os.listdir(K+'Modeller')):
        n=f[:-4];x=iceri(K+'Modeller/'+f,KL,n)
        if not x: R['hata'].append('mesh '+n);continue
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,s in enumerate(x.static_materials):
            y=G+KL+'/'+str(s.material_slot_name).split('.')[0];x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,y))
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
