# Mars kokpiti: dokular, malzemeler, modeller -> /Game/Aether9/Mars/Kokpit. Rapor: Saved/A9_MC_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_MC_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
K=P+'Kaynak_Varliklar/MarsKokpit/';KL='Kokpit'
@adim('Dokular')
def _():
    for n,s,b in(('T_MC_Atlas',True,2048),('T_MC_Isik',False,2048)):
        t=iceri(K+'Doku/%s.png'%n,KL,n)
        for a,v in dict(srgb=s,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=b,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(a,v)
        eal.save_loaded_asset(t);T[n]=t
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_yansima.py',encoding='utf-8').read())   # odaların lamba ve oda yansıması
@adim('Malzemeler')
def _():
    for ad,lm in(('M_MC_Kokpit',1),('M_MC_Parca',0)):
        m=Mat(ad,KL,two_sided=True);uv=m.n('TextureCoordinate');a=m.n('TextureSample',texture=T['T_MC_Atlas']);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS');o=ortak(m)
        c=m.h(GUR+'float n=q.b(lp*.16),d=q.n(lp*1.7);float3 k=c*(.86+.22*n+.08*d);return k;',c=a,lp=lp)
        m.cik(c,'MP_BASE_COLOR');m.cik(m.h('return al<.5?.38:0.;',M1,al=(a,'A')),'MP_METALLIC');m.cik(m.h(GUR+'float r=al<.5?.2+al*.8:(al-.5)*2.;return saturate(r+(q.n(lp*.9)-.5)*.10);',M1,al=(a,'A'),lp=lp),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.4),'MP_SPECULAR')
        x=dict(c=c,uv=uv,Isik=m.sp('Isik',.6),Gok=m.sp('Gok',12.),nw=vn,Gun=o['Gun'],Toz=o['Toz'])
        if lm: t=m.n('TextureSample',texture=T['T_MC_Isik'],sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);t.set_editor_property('coordinates',m.n('TextureCoordinate',coordinate_index=1)) if 0 else mel.connect_material_expressions(m.n('TextureCoordinate',coordinate_index=1),'',t,'UVs');x['L']=t;ic='float3 g=L*L*1.2;'
        else: ic='float3 g=float3(.05,.038,.028)*(.55+.45*nw.z);'
        # iç aydınlatma: pişmiş gök ışığı (güneş alçaldıkça söner) + panel lambalarının yazıda ve kadranda bıraktığı kehribar
        m.cik(m.h(ic+'float gun=smoothstep(-.12,.28,normalize(Gun).z)*lerp(1.,.55,Toz);float l=dot(c,float3(.3,.59,.11));float yz=smoothstep(.22,.55,l)*step(uv.y,.80)*step(uv.x,.985);if(uv.x>.75&&uv.y<.125)yz=.35*smoothstep(.02,.4,l);if(uv.x>.75&&uv.y>.125&&uv.y<.158)yz=0.;return (c*g*Gok*gun+c*float3(1.,.62,.30)*yz*.42*Isik+c*float3(1.,.80,.58)*.13*Isik)'+PE+';',**x),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_MC_Ekran',KL,two_sided=True);uv=m.n('TextureCoordinate');m.cik(m.h('return float3(.010,.012,.011);',uv=uv),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.34),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR')
    m.cik(m.h('float3 c=S.SampleLevel(SSampler,uv,0.).rgb;float2 px=1./float2(1024.,512.);float3 b=0.;for(int i=0;i<8;i++){float a=i*.785;b+=S.SampleLevel(SSampler,uv+float2(cos(a),sin(a))*px*3.2,0.).rgb;}c=c*1.15+b/8.*.45;float t=uv.y<.33?1.:0.;c*=1.-.16*t*(.5+.5*sin(uv.y*512.*3.14159));return (c*1.05+float3(.006,.010,.008)*(1.-t))'+PE+';',uv=uv,S=m.n('TextureObjectParameter',parameter_name='Goruntu',texture=eal.load_asset('/Engine/EngineResources/Black'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)),'MP_EMISSIVE_COLOR');m.bit()
    # cam: kenarda pas rengi toz, ince çizikler (güneşe bakınca parlar), orta temiz kalır
    m=Mat('M_MC_Cam',KL,shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);uv=m.n('TextureCoordinate');o=ortak(m,uv=uv)
    CZ='float2 e=min(uv,1.-uv);float kn=1.-smoothstep(0.,.16,min(e.x,e.y)+.05*q.b(float3(uv*9.,1.))-.02);float al=saturate(1.-uv.y*1.6);float toz=(kn*.55+al*al*.25)*q.b(float3(uv*14.,3.));float cz=0.;for(int i=0;i<16;i++){float f=i;float2 a=frac(sin(float2(f*12.9+wp0.x,f*78.2+wp0.y))*43758.5);float g=frac(a.x*91.7)*6.283;float2 d=float2(cos(g),sin(g));float2 p=uv-a;float s=abs(dot(p,float2(-d.y,d.x)));float l=abs(dot(p,d));cz+=(1.-smoothstep(.0006,.0018,s))*(1.-smoothstep(.02,.16,l))*.5;}float gs=pow(saturate(dot(normalize(wp-cam),normalize(Gun))),6.);'
    y=dict(o,wp0=m.n('Constant2Vector',r=3.1,g=7.7))
    m.cik(m.h(GUR+GOK+CZ+'float3 s=normalize(Gun);float3 r=sk.g(normalize(float3(-.4,.2,.5)),s,Toz);return lerp(r*.9,float3(.62,.40,.25),saturate(toz*2.))*(1.+gs*2.5)'+PE+';',**y),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+CZ+'return saturate(.012+toz*(.38+gs)+cz*(.10+.6*gs));',M1,**{k:v for k,v in y.items() if k in('uv','wp','cam','Gun','wp0')}),'MP_OPACITY');m.bit()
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
