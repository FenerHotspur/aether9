# EVE GİDEN YOL VE EV (Tools/a9_ev_tarla.py, a9_ev_ev.py): dokular, malzemeler, modeller.  Rapor: Saved/A9_EV_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_t=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_t[:_t.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_EV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
KV=P+'Kaynak_Varliklar/Paket/Ev/'
@adim('Ev malzemeleri')
def _():
    D={}
    for ad,b,al,wr in(('Yol',1024,True,True),('Cim',1024,True,True),('Saman',1024,True,True),('Cakil',1024,True,True),('Tarla',1024,True,True),('Esya',1024,False,False),('Bitki',2048,False,False),('Ev',2048,False,False)):
        if not os.path.exists(KV+'T_EV_%s.png'%ad): R['hata'].append('doku yok '+ad);continue
        t=iceri(KV+'T_EV_%s.png'%ad,'Textures','T_EV_'+ad);kn=unreal.TextureAddress.TA_WRAP if wr else unreal.TextureAddress.TA_CLAMP
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,compression_no_alpha=al,max_texture_size=b,address_x=kn,address_y=kn).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);D[ad]=t
    BU='float3 bp=float3(wp.xy+tt*float2(310.,140.),0.);float bk=smoothstep(.36,.56,q.b(bp*.000085)*.7+q.b(bp*.00031)*.3);'      # tarlanın üstünden geçen bulut gölgeleri
    BEN='float2 sl=float2(sin(tt*.55+wp.y*.0011),cos(tt*.43+wp.x*.0013))*14.;float3 bp=float3(wp.xy+sl,0.);float bk=smoothstep(.30,.45,q.b(bp*.0024)*.62+q.b(bp*.0098)*.38);'
    for ad,kat in(('Yol',1.),('Cim',1.),('Saman',1.),('Cakil',1.),('Tarla',1.),('Esya',1.),('Ev',1.)):
        T_=D[ad];es=ad in('Esya','Ev');m=Mat('M_EV_'+ad,'Materials',used_with_instanced_static_meshes=True,two_sided=es);s=m.n('TextureSample',texture=T_);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm=m.n('Time');nw=m.n('PixelNormalWS')
        c=m.h(GUR+'float yk=q.b(wp*.00031);return s.rgb*%s*(.86+.28*yk);'%kat,s=(s,'RGBA'),wp=wp);bk=m.h(GUR+BU+'return bk;',M1,wp=wp,tt=tm)
        m.cik(m.h('return c*lerp(float3(.62,.66,.70),float3(1.10,1.06,.96),bk);',c=c,bk=bk),'MP_BASE_COLOR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.88),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.12),'MP_SPECULAR')
        m.cik(m.h(HAVA+'am=lerp(float3(.44,.46,.45)*%s,float3(.030,.040,.070),Safak.x);return (c*(am+float3(.15,.14,.06)*(1.-Safak.x))*T+pus*(1.-T)*.92)*Nit.x;'%('(.55+.45*nw.z)' if es else '.86'),c=c,wp=wp,cam=cam,nw=nw,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.bit()
    # bitki: kök sabit, tepe ve dallar rüzgârda; arkadan güneş vurunca yaprak ışığı geçirir
    m=Mat('M_EV_Bitki','Materials',two_sided=True,blend_mode=unreal.BlendMode.BLEND_MASKED,used_with_instanced_static_meshes=True);s=m.n('TextureSample',texture=D['Bitki']);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');u1=m.n('TextureCoordinate',coordinate_index=1);tm=m.n('Time')
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=0.),'MP_SPECULAR');m.cik(m.h('return s.rgb*0.;',s=(s,'RGBA')),'MP_BASE_COLOR');m.cik(m.h('return s.a*1.25;',M1,s=(s,'RGBA')),'MP_OPACITY_MASK')
    m.cik(m.h(GUR+'float3 nw=float3(0.,0.,1.);'+HAVA+'float l0=dot(s.rgb,float3(.3,.59,.11));float3 c=max(lerp(l0.xxx,s.rgb,1.22),0.);float ye=saturate((s.g-max(s.r*.94,s.b))*14.);c*=lerp(float3(1.12,1.12,1.10),float3(1.12,1.50,.86),ye);float ci=saturate((max(s.r,max(s.g,s.b))-.30)*4.)*(1.-ye);am=lerp(float3(.50,.56,.54),float3(.030,.040,.070),Safak.x);float kb=step(uv.x,-.5);float yk=lerp(saturate(uv.x*5./9.),1.,kb);float is_=lerp(.45,1.,yk);float3 S=normalize(SunDir.xyz);float3 V=normalize(wp-cam);float g=.50+.80*pow(saturate(dot(V,S)*.5+.5),3.);float3 e=c*am*(.55+.45*yk)+c*float3(1.36,1.12,.66)*g*is_*(1.-Safak.x);e=lerp(e,c*(am*1.1+float3(1.9,1.7,1.3)*(1.-Safak.x)),saturate(max(ci*.75,kb)));return (e*T+pus*(1.-T)*.92)*Nit.x;',s=(s,'RGBA'),wp=wp,cam=cam,uv=u1,mp=('Nit','Safak','SunDir')),'MP_EMISSIVE_COLOR')
    m.cik(m.h('if(uv.x<-.5){float w=-uv.x-1.;float f=uv.y*6.28;float ac=sin(t*(19.+6.*uv.y)+f*9.)*saturate(.55+.9*sin(t*1.7+f));return float3(sin(t*.8+f)*90.+sin(t*2.1+f*3.)*26.,cos(t*.63+f*2.)*70.,sin(t*1.3+f*4.)*34.)+float3(0.,0.,ac*w*4.6);}float h=max(uv.x,0.);float e=.55+.45*sin(t*.23+p.x*.0004+p.y*.0003);float a=sin(t*.9+uv.y*6.28+p.x*.002)*.6+sin(t*2.3+uv.y*17.+p.y*.004)*.25;float ti=sin(t*7.3+p.x*.05+p.z*.07)*.10;return float3(a+ti,a*.6-ti,-abs(a)*.08)*min(h*h*9.,h*16.)*e;',t=tm,p=wp,uv=u1),'MP_WORLD_POSITION_OFFSET');m.bit()
@adim('Ev modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for f in sorted(os.listdir(KV)):
        if f[:6]!='SM_EV_' or f[-4:]!='.fbx': continue
        n=f[:-4];x=iceri(KV+f,'Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        for i,q in enumerate(x.static_materials):
            k=__import__('re').sub(r'_\d{3}$','',str(q.material_slot_name).split('.')[0]);k=k[2:] if k[:2]=='M_' else k;m=eal.load_asset(G+'Materials/M_'+k)
            if m: x.set_material(i,m)
            else: R['hata'].append('malzeme yok %s / %s'%(n,k))
        sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
