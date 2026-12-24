# Kalkış sabahı: yalnız malzemeler (gök kubbesi, Dünya tarafı, araç kaplaması, duman). Modellere ve dokulara dokunmaz. Sonra a9_yz_kur.py çalışmalıdır (kule ve zemin dokuları).
# Geri alma: git'teki önceki a9_er/ex/av_kur.py ile bu betik. Rapor: Saved/A9_KS_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_V={}
def _oku(n): return open(_p+'Tools/'+n,encoding='utf-8').read()
# 1. Parametre koleksiyonu + gök kubbesi
_e=_oku('a9_er_kur.py');exec(_e.split("@adim('Dokular')")[0]);exec('def tx('+_e.split('\ndef tx(')[1].split('\n# ------------------------------------------------ okyanus')[0]);_V['kubbe']=dict(R)
# 2. Dünya tarafı malzemeleri + buz
_e=_oku('a9_ex_kur.py');exec(_e.split('def modeller(')[0]);dunya('M_ED_Buz','return float3(.80,.86,.92)*(.7+.4*q.n(lp*.2));',0.,'.45')
x=eal.load_asset(G+'Materials/M_ED_Buz');x.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(x);eal.save_loaded_asset(x)
# 3. Duman kartı
G=EX;_d='    # '+_e.split('# hacimli alev')[1].split('    # göktaşı')[0]
@adim('Duman')
def _(): exec('def f():\n'+_d+'\nf()',globals())
@adim('Goz')
def _():
    m=Mat('M_EX_Goz','Materials',material_domain=unreal.MaterialDomain.MD_POST_PROCESS);st=m.n('SceneTexture');st.set_editor_property('scene_texture_id',unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    # Titreyen göz: iki hayalet görüntü ve aralarında iz; kenarda artar. Kara: renk solar, tünel daralır, kapanır.
    m.cik(m.h('''float2 vp=GetViewportUV(Parameters);float2 d=vp-float2(.5,.5);float r=length(d*float2(1.35,1.));float j=frac(52.9829189*frac(dot(Parameters.SvPosition.xy,float2(.06711056,.00583715))));
float2 y=normalize(float2(Yon-.5,.85))*float2(.5625,1.);float a=Bulan*(.0052+.0070*r)+Kara*.010;float3 t=0;float w=0;
for(int i=0;i<9;i++){float q=(i+j-.5)/8.*2.-1.;float k=.35+.65*smoothstep(.45,1.,abs(q));float2 u=vp+y*a*q+d*a*q*.9;t+=k*SceneTextureLookup(ViewportUVToSceneTextureUV(clamp(u,.001,.999),14),14,false).rgb;w+=k;}t/=w;
float l=dot(t,float3(.30,.55,.15));t=lerp(t,l.xxx*float3(.96,.98,1.),saturate(Kara*1.5));float R=lerp(1.15,-.35,Kara);return t*lerp(1.,1.-smoothstep(R,R+.42,r),saturate(Kara*4.))*(1.-smoothstep(.90,1.,Kara));''',Renk=(st,'Color'),Bulan=m.sp('Bulan',0),Kara=m.sp('Kara',0),Yon=m.sp('Yon',.5)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Kalkis sesleri')
def _():
    for f in('SW_EX_Takirti','SW_EX_Hava','SW_EX_Buhar','SW_EX_Metal_1','SW_EX_Metal_2','SW_EX_Metal_3','SW_EX_Yaylanma','SW_EX_Izgara_1','SW_EX_Izgara_2','SW_EX_Izgara_3','SW_EX_Izgara_4','SW_EX_Asansor','SW_EX_Kafes','SW_EX_Yagmur','SW_EX_Yildirim'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/%s.wav'%f,destination_path=EX+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t])
        if not eal.does_asset_exist(EX+'Audio/'+f): R['hata'].append('ses '+f)
_V['dunya']=dict(R)
# 4. Araç kaplaması
_e=_oku('a9_av_kur.py');G='/Game/Aether9/Vehicles/';KV=P+'Kaynak_Varliklar/Vehicles/'
exec('SIL='+_e.split('\nSIL=')[1].split('@adim(')[0]);exec("@adim('Arac malzemesi')"+_e.split("@adim('Arac malzemesi')")[1].split('@adim(')[0])
@adim('Servis modulu')
def _():
    x=eal.load_asset('/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_ServisModulu');m=eal.load_asset('/Game/Aether9/Vehicles/Materials/MI_AV_Servis');n=0
    for i,s in enumerate(x.get_editor_property('static_materials')):
        if str(s.get_editor_property('imported_material_slot_name')).split('.')[0]=='SM_Body': x.set_material(i,m);n+=1
    eal.save_loaded_asset(x)
    if n!=1: R['hata'].append('servis govdesi yuvasi %d'%n)
_V['arac']=dict(R)
json.dump(_V,open(P+'Saved/A9_KS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str);unreal.SystemLibrary.quit_editor()
