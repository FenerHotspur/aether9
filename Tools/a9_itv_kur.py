# ITV-01 varlık hattı: dış malzemeler ve modeller. Tekrar çalıştırılabilir. Rapor: Saved/A9_ITV_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_itv_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_ITV_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Itv/';KV=P+'Kaynak_Varliklar/Itv/';IS='/Game/Aether9/Station/Materials/'
OZEL=['Dis','DisAlu','DisBeyaz','Radyator','Pencere','KumasDis','Meme','Seramik','Kalkan','Reaktor','Turuncu','Sari','Koyu','Alu']
@adim('ITV malzemeleri')
def _():
    # Ay yörüngesi: havasız, dolgu ışığı yalnız Ay'dan (alttan, gri) ve çok zayıf. Taban renk ölçülü, güneş sert kalsın.
    global HAVA
    HAVA='float T=1.;float3 am=float3(.105,.10,.092)*(.22+.55*saturate(-nw.z*.75+.25));float3 pus=float3(0.,0.,0.);'
    # Yörüngede yaşlanma: güneş sarartır, küçük göktaşları çukur açar, montaj kolları çizer. Boşlukta pas ve su izi olmaz.
    YAS='float y1=q.b(lp*.0042),y2=q.n(lp*.021),y3=q.n(lp*.11),y4=q.n(lp*.47);c=lerp(c,c*float3(.93,.81,.60),smoothstep(.42,.78,y1)*.80);c*=1.-.32*smoothstep(.50,.80,y2*.6+y3*.4);c=lerp(c,c*.50,smoothstep(.86,.90,y4)*.75);float cz=smoothstep(.86,.92,q.n(float3(lp.x*.02,lp.y*.33,lp.z*.33)));c=lerp(c,c*1.35+.02,cz*.35);'
    # panel çizgisi: gövde çevresi ve boyu (cm). Perçin sırası çizginin iki yanında; panelden panele hafif ton farkı
    PN='float a=atan2(lp.y,lp.z)*%s;float2 g=float2(lp.x/%s,a);float2 f=abs(frac(g)-.5);float s=smoothstep(.486,.494,max(f.x,f.y));float ton=q.n(float3(floor(g),4.));float leke=q.b(lp*.006)*.5+q.n(lp*.05)*.5;'
    dunya('M_IS_Dis',PN%('3.82','145.')+'float3 c=float3(.55,.535,.50)*(.86+.16*ton)*(.90+.16*leke);'+YAS+'c=lerp(c,c*float3(.62,.56,.48),smoothstep(.36,.486,max(f.x,f.y))*.40*(.5+leke));return lerp(c,float3(.09,.09,.09),s*.85);',0.,'.48+.14*q.n(lp*.03)',two=True)
    dunya('M_IS_DisBeyaz','float k=q.n(lp*.02)*.6+q.n(lp*.12)*.4;float3 c=float3(.60,.585,.545)*(.84+.20*k);'+YAS+'return c;',0.,'.44+.12*q.n(lp*.05)')
    dunya('M_IS_DisAlu','return float3(.52,.52,.53)*(.78+.30*q.n(lp*.05));',.85,'.34+.16*q.n(lp*.08)')
    dunya('M_IS_Alu','return float3(.50,.50,.50)*(.85+.2*q.n(lp*.09));',.88,'.38')
    # radyatör: siyaha yakın gri kaplama, boru yönünde ince iz
    dunya('M_IS_Radyator','float b=smoothstep(.40,.5,abs(frac(lp.x/92.+.5)-.5));return lerp(float3(.052,.050,.050),float3(.105,.100,.096),b)*(.72+.45*q.n(lp*.03))+.05*smoothstep(.86,.9,q.n(lp*.4));',0.,'.72')
    dunya('M_IS_Pencere','return float3(.010,.014,.018);',.0,'.08',isik='e+=float3(1.,.74,.42)*.035*Nit.x;')
    dunya('M_IS_KumasDis','float3 c=float3(.55,.525,.46)*(.68+.46*q.b(lp*.03));'+YAS+'return c;',0.,'.88')
    dunya('M_IS_Meme','float t=saturate(q.b(lp*.012));return lerp(float3(.20,.165,.14),float3(.30,.27,.25),t);',.75,'.42',two=True)
    dunya('M_IS_Seramik','return float3(.64,.60,.52)*(.9+.12*q.n(lp*.4));',0.,'.7')
    dunya('M_IS_Kalkan','float c=smoothstep(.47,.49,abs(frac(atan2(lp.y,lp.z)*2.546)-.5));return lerp(float3(.21,.215,.20),float3(.06,.06,.06),c)*(.85+.25*q.n(lp*.03));',.25,'.55')
    dunya('M_IS_Reaktor','return float3(.17,.165,.16)*(.75+.4*q.n(lp*.05));',.7,'.45')
    dunya('M_IS_Turuncu','return float3(.52,.16,.022)*(.85+.2*q.n(lp*.06));',0.,'.5');dunya('M_IS_Sari','return float3(.58,.36,.04)*(.85+.2*q.n(lp*.06));',0.,'.45');dunya('M_IS_Koyu','return float3(.035,.035,.037)*(.8+.4*q.n(lp*.06));',0.,'.6')
    # Hall iticisi: çıkış halkasında soluk mavi-mor parıltı; alev yoktur
    m=Mat('M_IS_Iyon','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);uv=m.n('TextureCoordinate')
    m.cik(m.h('return float3(.34,.42,1.)*(.35+.65*sin(uv.y*3.14159))*.30*Nit.x;',uv=uv,mp=('Nit',)),'MP_EMISSIVE_COLOR');m.bit()
    for a in OZEL+['Iyon']:
        x=eal.load_asset(G+'Materials/M_IS_'+a)
        x.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(x);eal.save_loaded_asset(x)
    R['malzeme']=len(OZEL)+1
@adim('ITV modelleri')
def _():
    Y={'IS_Folyo':eal.load_asset('/Game/Aether9/Moonbase/Materials/MI_KP_Folyo_Istasyon') or eal.load_asset(EX+'Materials/M_EX_Folyo'),'IS_Isik':eal.load_asset(IS+'M_IS_Isik')}
    f=Y['IS_Folyo'];b=f.get_base_material() if f else None                     # ksenon tankları örneklenmiş çizilir
    if b and not b.get_editor_property('used_with_instanced_static_meshes'): b.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(b);eal.save_loaded_asset(b);R['folyo_kullanim']=b.get_name()
    modeller(KV+'Modeller/','M_','IS_',Y)
R['bitti']=True;kaydet()
