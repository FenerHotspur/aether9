# Aether9_UE5_Asset_Pack: dokular, beş ana malzeme + T1-T5 örnekleri, modeller (LOD0-3, soket, UCX), üç veri tablosu -> /Game/Aether9/Production.
# Tekrar çalıştırılabilir. Rapor: Saved/A9_PK_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
import csv
G='/Game/Aether9/Production/'
def kaydet(): json.dump(R,open(P+'Saved/A9_PK_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
K=P+'Kaynak_Varliklar/Paket/';KL='Materials';BLG=K+'Belge/'
URT=json.load(open(BLG+'uretilen.json'));MAN={r['UE5_MeshName']:r for r in csv.DictReader(open(BLG+'Aether9_Asset_Manifest.csv',encoding='utf-8-sig'))}
@adim('Dokular')
def _():
    for n,s,c,b,w in(('Atlas',True,TC.TC_BC7,2048,0),('Yipranma_ORM',False,TC.TC_MASKS,1024,1),('Yipranma_N',False,TC.TC_NORMALMAP,1024,1),('Yaprak',True,TC.TC_BC7,1024,0),('Ekran',True,TC.TC_BC7,1024,0)):
        t=iceri(K+'Doku/T_A9_PK_%s.png'%n,'Textures','T_A9_PK_'+n);a=unreal.TextureAddress.TA_WRAP if w else unreal.TextureAddress.TA_CLAMP
        for q,v in dict(srgb=s,compression_settings=c,max_texture_size=b,address_x=a,address_y=a).items(): t.set_editor_property(q,v)
        eal.save_loaded_asset(t);T[n]=t
exec(open(P+'Tools/a9_yuzey_kur.py',encoding='utf-8').read())
# Isık: her örneğin altı yönlü pişmiş rengi özel ilkel verisinde (0-17), 18: lamba gücü 0-1, 19: durum (0 kapalı 1 çalışıyor 2 dikkat 3 arıza), 20: çalışma evresi, 21-23: odanın başlangıç noktası, 24: yansıma gücü
ISIK='''float3 n=normalize(nw);float3 n2=n*n;float3 g=n2.x*(n.x>0.?px:nx)+n2.y*(n.y>0.?py:ny)+n2.z*(n.z>0.?pz:nz);g=lerp(dot(g,float3(.3,.59,.11))*float3(.34,.032,.016),g,guc);'''   # güç yoksa pilli kırmızı acil lamba: oda hiç kapkara kalmaz
def cpd(m,i,v): e=m.vp('CPD%d'%i,v);e.set_editor_property('use_custom_primitive_data',True);e.set_editor_property('primitive_data_index',i);return e
def cps(m,i,v): e=m.sp('CPDs%d'%i,v);e.set_editor_property('use_custom_primitive_data',True);e.set_editor_property('primitive_data_index',i);return e
def isik(m): return dict(px=cpd(m,0,(.35,.33,.30)),nx=cpd(m,3,(.35,.33,.30)),py=cpd(m,6,(.35,.33,.30)),ny=cpd(m,9,(.35,.33,.30)),pz=cpd(m,12,(.55,.52,.46)),nz=cpd(m,15,(.12,.11,.10)),guc=cps(m,18,1.),nw=m.n('PixelNormalWS'))
@adim('Ana malzemeler')
def _():
    yuzey_doku('fircali_aluminyum');yuzey_doku('eski_boya')
    PN=iceri(P+'Kaynak_Varliklar/Atolye/Doku/T_A9_WR_Yansima.png','Room','T_A9_WR_Yansima')
    for q,v in dict(srgb=False,compression_settings=TC.TC_BC7,max_texture_size=2048,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): PN.set_editor_property(q,v)
    eal.save_loaded_asset(PN);T['Yansima']=PN;MSK=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS;NRM=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
    for ad,boru in(('M_A9_Trim_Metal',0),('M_A9_Pipe_ColorCoded',1)):
        m=Mat(ad,KL,tangent_space_normal=False);a=m.n('TextureSample',texture=T['Atlas']);lp=m.n('LocalPosition');vn=m.n('VertexNormalWS');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');ao=m.h('return float3(a.x,1.-a.y,0.);',a=m.n('TextureCoordinate',coordinate_index=1))
        # aşınma: R kir, G çizik/pürüz, B boya kalkması; büyük ve küçük ölçek. UV1: u kapanma, v 0 = pahlı kenar
        w=ornek(m,T['Yipranma_ORM'],'90.',lp,vn,lin=MSK);w2=ornek(m,T['Yipranma_ORM'],'26.',lp,vn,lin=MSK,kay='11.');nm=ornek(m,T['Yipranma_N'],'90.',lp,vn,lin=NRM);nm2=ornek(m,T['Yipranma_N'],'26.',lp,vn,lin=NRM,kay='11.')
        # sahibin yüzeyleri: BOYA -> eski boya, CELIK/FIRCA/ALU -> fırçalı alüminyum. sec: x boya, y metal
        ac=ornek(m,T['fircali_aluminyumC'],'96.',lp,vn,lin=False);an=ornek(m,T['fircali_aluminyumN'],'96.',lp,vn,lin=True);bc=ornek(m,T['eski_boyaC'],'104.',lp,vn,lin=False,kay='37.');bn=ornek(m,T['eski_boyaN'],'104.',lp,vn,lin=True,kay='37.')
        sec=m.h('float2 i=floor(u*32.);return float3(i.x==0.&&i.y==0.?1.:0.,i.y==0.&&i.x>2.5&&i.x<5.5?1.:0.,0.);',u=m.n('TextureCoordinate'))
        yn=m.h('return se.x>.5?b:se.y>.5?a:float4(.5,.5,1.,1.);',unreal.CustomMaterialOutputType.CMOT_FLOAT4,se=sec,a=an,b=bn)
        n2=normal(m,vn,a=(nm,.45),b=(nm2,.30),e=(yn,.8));m.cik(n2,'MP_NORMAL')
        As=m.sp('Asinma',.55);Kir=m.sp('Kir',.5);Tn=m.vp('CagRengi',(1.,1.,1.))
        k=m.h('float kn=(1.-ao.y)*smoothstep(.40,.62,w2.g+(w.g-.5)*.9)*(.35+Asinma);float ch=saturate((w.b-(1.-Asinma*.55))*6.)+saturate((w2.b-(1.-Asinma*.40))*6.)*.7;float kr=saturate((.80-ao.x)*1.7)*(.45+w.g)*Kir*1.5+(1.-saturate(w.r*1.12))*Kir*1.6;return float3(saturate(max(kn,ch)),saturate(kr),w2.g);',ao=ao,w=w,w2=w2,Asinma=As,Kir=Kir)      # x çıplak metal, y kir, z ince pürüz
        c=m.h('float met=al<.5?1.:0.;float3 r=s.x>.5?b.rgb*float3(.72,.715,.70):s.y>.5?c*d.rgb*1.75:c;r*=lerp(1.,Tn,1.-met);r*=.94+.12*k.z;r=lerp(r,float3(.40,.39,.37),k.x*(1.-met));return lerp(r,float3(.085,.068,.048),k.y*.72);',c=a,al=(a,'A'),k=k,Tn=Tn,s=sec,b=bc,d=ac)
        me=m.h('float met=al<.5?1.:0.;return max(met,k.x)*(1.-k.y*.8)*.95;',M1,al=(a,'A'),k=k);ro=m.h('float r=al<.5?.2+al*.8:(al-.5)*2.;r=s.x>.5?b.a:s.y>.5?(r+d.a)*.5:r;r=lerp(r,.38,k.x*.8);return clamp(r+(k.z-.5)*.45+k.y*.35,.12,1.);',M1,al=(a,'A'),k=k,s=sec,b=bc,d=ac)
        m.cik(c,'MP_BASE_COLOR');m.cik(me,'MP_METALLIC');m.cik(ro,'MP_ROUGHNESS');m.cik(m.n('Constant',r=.42),'MP_SPECULAR');m.cik(m.h('return ao.x;',M1,ao=ao),'MP_AMBIENT_OCCLUSION')
        x=isik(m);x['nw']=n2;om=m.h('return wp-cam;',wp=wp,cam=cam)
        yp=m.h('return wp-org;',wp=wp,org=cpd(m,21,(0.,0.,0.)))
        m.cik(m.h(RR+ISIK+'float3 v=normalize(om);float3 rf=reflect(v,n);float nv=saturate(abs(dot(v,n)));float2 e=rr.ab(ro,nv);float3 f0=lerp(.04,c,me);float so=saturate(ao.x*1.25);float3 yn=rr.s(P,PSampler,yp,rf,ro)*lerp(float3(.16,.018,.010),1.,guc)*yg;float3 gd=g*1.6*lerp(.30,1.,ao.x);return (c*gd*(1.-me*.92*yg)+yn*(f0*e.x+e.y)*so)'+PE+';',c=c,ao=ao,me=me,ro=ro,om=om,yp=yp,yg=cps(m,24,0.),P=m.n('TextureObject',texture=PN,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),**x),'MP_EMISSIVE_COLOR');m.bit()
    # ekran ve durum lambaları: renk tek başına bilgi taşımaz; arıza yanıp söner, dikkat sabit yanar
    m=Mat('M_A9_Screen_LED',KL);uv=m.n('TextureCoordinate');a=m.n('TextureSample',texture=T['Ekran']);d=cps(m,19,1.);e=cps(m,20,0.);z=m.n('Time')
    m.cik(m.n('Constant3Vector',constant=unreal.LinearColor(.012,.014,.013,1)),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.22),'MP_ROUGHNESS')
    m.cik(m.h('float lam=step(.5,uv.y);float3 r=d<.5?float3(.10,.10,.10):d<1.5?float3(.18,.85,.30):d<2.5?float3(1.,.52,.08):float3(1.,.07,.04);float y=d<.5?.25:d<2.5?1.:step(.5,frac(z*1.6));float3 ek=c*(.85+.15*sin((uv.y*512.+z*22.)*1.7))*(d<.5?.0:1.);if(d>2.5)ek*=float3(1.,.35,.25)*(.4+.6*frac(z*.8));return lerp(ek*1.7,r*y*2.2,lam)'+PE+';',c=a,uv=uv,d=d,z=z,e=e),'MP_EMISSIVE_COLOR');m.bit()
    # cam: kenarda buğu; Nem 0-1 damlaları büyütür
    m=Mat('M_A9_Glass_Condensation',KL,shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);lp=m.n('LocalPosition');x=isik(m);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');Nem=m.sp('Nem',.45)
    DM='float fr=pow(1.-saturate(abs(dot(normalize(cam-wp),normalize(nw)))),4.);float dm=smoothstep(.70-.25*Nem,.80-.2*Nem,q.n(lp*1.9))*smoothstep(.25,.65,q.b(lp*.12))*Nem;'
    m.cik(m.h(GUR+ISIK+DM+'return g*(.05+fr*.55+dm*.5)'+PE+';',lp=lp,wp=wp,cam=cam,Nem=Nem,**x),'MP_EMISSIVE_COLOR');m.cik(m.h(GUR+DM+'return saturate(.05+fr*.4+dm*.35);',M1,lp=lp,wp=wp,cam=cam,Nem=Nem,nw=x['nw']),'MP_OPACITY');m.bit()
    # yaprak: örneklenmiş ağ; örnek verisi 0 sağlık (0 solgun 1 canlı), 1 sallanma, 2 evre
    m=Mat('M_A9_Foliage_Atlas',KL,blend_mode=unreal.BlendMode.BLEND_MASKED,two_sided=True);a=m.n('TextureSample',texture=T['Yaprak'])
    pi=lambda i,v:m.n('PerInstanceCustomData',data_index=i,const_default_value=v);s=pi(0,1.);sl=pi(1,0.);ev=pi(2,0.);lp=m.n('LocalPosition');z=m.n('Time');wp=m.n('WorldPosition')
    c=m.h('return lerp(c*float3(1.25,.95,.45)*.75,c,saturate(sg));',c=a,sg=s);m.cik(c,'MP_BASE_COLOR');m.cik((a),'MP_OPACITY_MASK','A');m.cik(m.n('Constant',r=.62),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR')
    m.cik(m.h(ISIK+'return c*(g*1.0+saturate(pz)*.12)'+PE+';',c=c,**isik(m)),'MP_EMISSIVE_COLOR')
    m.cik(m.h('float h=saturate(lp.z/40.);h*=h;float t=z*5.+ev*6.28;return float3(sin(t),cos(t*.83),-abs(sin(t))*.25)*h*sl*5.;',lp=lp,z=z,ev=ev,sl=sl),'MP_WORLD_POSITION_OFFSET');mel.set_material_usage(m.m,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);m.bit()
    # çağ örnekleri: eski makine daha çok kullanılmıştır, boyanın tonu dönemle değişir
    for i,(ad,t,s1,s2) in enumerate((('T1',(1.,.97,.90),.70,.60),('T2',(1.,.93,.80),.62,.52),('T3',(.92,.96,1.),.50,.45),('T4',(.96,.98,1.),.38,.34),('T5',(1.,1.,1.),.28,.26))):
        for b in('Trim_Metal','Pipe_ColorCoded'): mi('MI_A9_%s_%s'%(b,ad),KL,eal.load_asset(G+KL+'/M_A9_'+b),{'Asinma':s1,'Kir':s2},{'CagRengi':t})
SME=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
@adim('Modeller')
def _():
    R['mesh']=[]
    for q in('SK_A9_BT_AgriMonitor','SK_A9_BT_AgriMonitor_Skeleton','SK_A9_BT_AgriMonitor_PhysicsAsset'):
        if eal.does_asset_exist(G+'Meshes/'+q): eal.delete_asset(G+'Meshes/'+q)              # yanlış klasöre düşen kopya (24 Aralık)
    for f in sorted(os.listdir(K+'Modeller')):
        if f.startswith('SK_'): continue                                                       # iskeletliler a9_bt_kur.py'de
        n=f[:-4];kl='Crops' if '_Crop_' in n and 'Atlas' not in n else 'Meshes';x=iceri(K+'Modeller/'+f,kl,n)
        if not x: R['hata'].append('mesh '+n);continue
        for i,s in enumerate(x.static_materials):
            b=str(s.material_slot_name).split('.')[0];y=G+KL+'/'+(b.replace('M_','MI_',1)+'_T1' if b in('M_A9_Trim_Metal','M_A9_Pipe_ColorCoded') else b)
            x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,b))
        r=MAN.get(n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',bool(r and r['NaniteEligible']=='Yes'));x.set_editor_property('nanite_settings',z)
        if x.get_num_triangles(0)>150:
            o=unreal.StaticMeshReductionOptions();o.set_editor_property('auto_compute_lod_screen_size',False);L=[]
            for p_,e in((1.,1.),(.5,.42),(.25,.2),(.1,.08)): q=unreal.StaticMeshReductionSettings();q.set_editor_property('percent_triangles',p_);q.set_editor_property('screen_size',e);L.append(q)
            o.set_editor_property('reduction_settings',L);SME.set_lods(x,o)
        for q in list(x.get_sockets_by_tag('A9')) if hasattr(x,'get_sockets_by_tag') else []: x.remove_socket(q)
        for ad,(yer,yaw,ol,tur,eg) in URT.get(n,{}).get('soket',{}).items():
            q=x.find_socket(ad) or unreal.new_object(unreal.StaticMeshSocket,x)
            for a,v in dict(socket_name=ad,relative_location=unreal.Vector(*yer),relative_rotation=unreal.Rotator(roll=0,pitch=eg,yaw=yaw),relative_scale=unreal.Vector(ol,ol,ol),tag='A9').items(): q.set_editor_property(a,v)
            if not x.find_socket(ad): x.add_socket(q)
        kutu=URT.get(n,{}).get('kutu',[])
        try:                                                              # çarpışma: üretim listesindeki kutular (UCX adları tanınmadı)
            if kutu and SME.get_simple_collision_count(x)==0:
                bs=x.get_editor_property('body_setup');ag=bs.get_editor_property('agg_geom');L=[]
                for c_,b_ in kutu: q=unreal.KBoxElem();q.set_editor_property('center',unreal.Vector(*c_));q.set_editor_property('x',b_[0]);q.set_editor_property('y',b_[1]);q.set_editor_property('z',b_[2]);L.append(q)
                ag.set_editor_property('box_elems',L);bs.set_editor_property('agg_geom',ag);x.set_editor_property('body_setup',bs)
        except Exception as e_:
            R.setdefault('carpisma',str(e_)[:200]);SME.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX)
        eal.save_loaded_asset(x,False);b=x.get_bounding_box()
        R['mesh'].append([n,[x.get_num_triangles(i) for i in range(x.get_num_lods())],len(x.static_materials),SME.get_simple_collision_count(x),len(kutu),len(URT.get(n,{}).get('soket',{})),bool(z.get_editor_property('enabled')),[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
        if r:
            L=[x.get_num_triangles(i) for i in range(x.get_num_lods())]
            for i,v in enumerate(L):
                if i<4 and v>int(r['LOD%d_Tris'%i]): R['hata'].append('butce %s LOD%d %d > %s'%(n,i,v,r['LOD%d_Tris'%i]))
@adim('Veri tablolari')
def _():
    C={'T1':'T1_1960s','T2':'T2_1970s80s','T3':'T3_1990s00s','T4':'T4_Modern','T5':'T5_Future'};R['tablo']={}
    for ad,sr in(('Crops',unreal.A9CropData),('Recipes',unreal.A9RecipeData),('Machines',unreal.A9MachineData)):
        n='DT_A9_'+ad;y=G+'Data/'+n;f=unreal.DataTableFactory();f.set_editor_property('struct',sr.static_struct());t=eal.load_asset(y) if eal.does_asset_exist(y) else at.create_asset(n,G+'Data',unreal.DataTable,f)
        s=[r for r in csv.reader(open(BLG+n+'.csv',encoding='utf-8-sig')) if r];i=s[0].index('UnlockEra');s[0][0]='---'
        for r in s[1:]: r[i]=C.get(r[i],r[i])
        import io;b=io.StringIO();csv.writer(b,quoting=csv.QUOTE_ALL,lineterminator='\n').writerows(s)
        ok=unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(t,b.getvalue());k=len(unreal.DataTableFunctionLibrary.get_data_table_row_names(t));R['tablo'][n]=[ok,k,len(s)-1]
        if k!=len(s)-1: R['hata'].append('tablo %s %d/%d'%(n,k,len(s)-1))
        eal.save_loaded_asset(t,False)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
