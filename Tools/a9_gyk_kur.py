# GEYİK, görevin müziği ve kamyonun mekanik sesleri (Unreal) -> /Game/Florida/Doga/Hayvan, Doga/Ses, AgirKurtarma/Ses. Önce: Tools/blender/a9_geyik.py cik, a9_geyik_ses.py, a9_ck_mekanik_ses.py, a9_ak_muzik.py
#   py Tools/a9_kos.py a9_gyk_kur.py   Rapor: Saved/A9_GYK_Kur.json   Haritaya dokunmaz, yalnız /Game/Florida.
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_r=open(_q+'Tools/a9_rp_kur.py',encoding='utf-8').read()
exec(_r[:_r.index('RM={}')].replace("'A9_RP_Kur'","'A9_GYK_Kur'"));exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
import glob as g2
KU='Doga/Hayvan';KG=KF+'Hayvanlar/Geyik/';GM={}
# Duruş (a9_geyik.py'deki poz() ile aynı): parça no uv1.x, kalça payı uv1.y, diz uv2.x, bilek uv2.y. UE V eksenini çevirir: 1-y.
DURUS='''float no=round(u1.x),wh=1.-u1.y,wk=u2.x,wb=1.-u2.y;float2 p=float2(lp.x,lp.z),q=p;struct D{float2 d(float2 p,float2 c,float a){float2 e=p-c;float s=sin(a),k=cos(a);return c+float2(e.x*k+e.y*s,-e.x*s+e.y*k);}};D r;
if(no>.5&&no<4.5){float on=step(no,2.5);float of=no<1.5?0.:no<2.5?.10:no<3.5?.52:.60;float w=6.28319*(fa+of);float2 h=on>.5?float2(16.5,61.05):float2(-33.,67.8),k=on>.5?float2(15.3,27.6):float2(-42.6,34.8),b=on>.5?float2(16.2,9.):float2(-42.9,8.55);
float hip=gu*(on>.5?.62*sin(w)+.05:.70*sin(w)-.10),kal=max(0.,cos(w)),diz=gu*kal*(on>.5?-1.55:1.25),bil=gu*.9*kal*(on>.5?1.:-1.);p=r.d(p,b,-bil*wb);p=r.d(p,k,-diz*wk);p=r.d(p,h,-hip*wh);}
else if(no>4.5&&no<5.5) p=r.d(p,float2(25.2,73.8),-bo*wh);else if(no>6.5) p=r.d(p,float2(25.2,73.8),-bo);else if(no>5.5) p=r.d(p,float2(-42.3,78.),ku*wh);
return float3(p.x-q.x,0.,p.y-q.y);'''
@adim('Geyiğin malzemesi')
def _():
    t=iceri(KG+'T_GY_Dis.png',KU,'T_GY_Dis')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);m=MatF('M_GY_Geyik',KU+'/Malzeme',two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');lp=m.n('LocalPosition');s=m.n('TextureSample',texture=t);pg=lambda a,i:m.n('ScalarParameter',parameter_name=a,default_value=0.,use_custom_primitive_data=True,primitive_data_index=i)
    fa,gu,bo,ku=pg('Faz',0),pg('Guc',1),pg('Boyun',2),pg('Kuyruk',3);u1=m.n('TextureCoordinate',coordinate_index=1);u2=m.n('TextureCoordinate',coordinate_index=2);u0=m.n('TextureCoordinate')
    # tüyün incesi yakında; karın altı gölgesi; kuyruğun altı beyazdır, kaçarken görünür
    c=m.h(GUR+'float n=q.b(lp*float3(.9,2.6,2.6));float3 c=s.rgb*.92*(.90+.20*n);float al=saturate(.5-nw.z*.5);c*=lerp(1.,.62,al*al);if(round(u1.x)==6.) c=lerp(c,float3(.62,.60,.56),smoothstep(.25,1.2,ku)*.85);return max(c,0.);',s=(s,'RGB'),lp=lp,nw=nw,u1=u1,ku=ku)
    m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return lerp(.78,.16,step(length(float2(lp.x-45.15,lp.z-100.5)),1.5));',unreal.CustomMaterialOutputType.CMOT_FLOAT1,lp=lp),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.25),'MP_SPECULAR');isikla(m,c,wp,cam,nw)
    o=m.h(DURUS,lp=lp,u1=u1,u2=u2,fa=fa,gu=gu,bo=bo,ku=ku);tr=m.n('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD);unreal.MaterialEditingLibrary.connect_material_expressions(o,'',tr,'');m.cik(tr,'MP_WORLD_POSITION_OFFSET')
    m.bit();eal.save_loaded_asset(m.m,False);GM['GY_Geyik']=m.m
@adim('Geyiğin modeli')
def _():
    o=iceri(KG+'SM_GY_Geyik.fbx',KU,'SM_GY_Geyik');z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z);o.set_material(0,GM['GY_Geyik']);sm_=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);sm_.remove_collisions(o)
    o.set_editor_property('positive_bounds_extension',V(70.,20.,40.));o.set_editor_property('negative_bounds_extension',V(70.,20.,20.));b=o.get_bounds();R['geyik']=[str(b.origin),str(b.box_extent),o.get_num_sections(0),sm_.get_num_uv_channels(o,0)];eal.save_loaded_asset(o,False)
@adim('Sesler')
def _():
    DON=('Motor_0','Motor_1','Motor_2','Motor_3','Zil','Isitici','FanHava','Disli','Difer','Emis','Pompa','FrenSur','LastikSur','Kompres','CamTitre')
    for f in sorted(g2.glob(KF+'AgirKurtarma/ses/SW_CK_*.wav')): a=os.path.basename(f)[:-4];w=iceri(f,'AgirKurtarma/Ses',a);w.set_editor_property('looping',a[6:] in DON);eal.save_loaded_asset(w,False);R['kamyon']=R.get('kamyon',0)+1
    for f in sorted(g2.glob(KF+'AgirKurtarma/gorev/ses/SW_AK_*.*')): a=os.path.basename(f).split('.')[0];w=iceri(f,'AgirKurtarma/Ses',a);w.set_editor_property('looping',a.endswith('Buhar'));eal.save_loaded_asset(w,False);R['gorev']=R.get('gorev',0)+1
    for f in sorted(g2.glob(KF+'Doga/ses/SW_*.*')): a=os.path.basename(f).split('.')[0];w=iceri(f,'Doga/Ses',a);w.set_editor_property('looping',a.endswith('Circir'));eal.save_loaded_asset(w,False);R['doga']=R.get('doga',0)+1
@adim('Servis yolu')
def _():      # kapıdan teslim yerine giden kum yol; yalnız zemin maskesi değişir, yükseklik aynı kalır
    t=eal.load_asset('/Game/Florida/UcKm/Zemin/T_FL3_Zemin');E={k:t.get_editor_property(k) for k in('srgb','compression_settings','max_texture_size','address_x','address_y','mip_gen_settings','lod_group','filter')}
    t=iceri(KF+'T_FL3_Zemin_Servis.png','UcKm/Zemin','T_FL3_Zemin')
    for k,v in E.items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);R['servis']=str(E['max_texture_size'])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
