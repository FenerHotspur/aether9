# Cape Halcyon, 9 numaralı fırlatma alanı: malzemeler ve modeller (Tools/a9_hal_mesh.py). a9_yz_kur.py'den sonra çalışır. Rapor: Saved/A9_HAL_Kur.json
import unreal,textwrap
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_Y=open(_p+'Tools/a9_yz_kur.py',encoding='utf-8').read();exec(_Y.split("@adim('Folyo')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_HAL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
@adim('Cape Halcyon')
def _():
    global G
    V=[a.split('.')[0] for a in eal.list_assets('/Game/Aether9',True)]
    for n in('eski_beton','eski_boya','boyali_panel','galvaniz','kule_celigi'):
      for e_ in 'CN': T[n+e_]=eal.load_asset([a for a in V if a.endswith('/T_YZ_%s_%s'%(n,e_))][0])
    kod=_Y.split("'galvaniz')];",1)[1].split("    a,b=zem.rsplit(")[0];g=globals();exec('def _hz():\n    global G,S,dunya2,SG,H\n    '+kod,g);_hz()
    x=iceri(P+'Kaynak_Varliklar/EarthSide/Halcyon/T_US_Tabela.png','Textures','T_US_Tabela')
    for k_,v_ in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k_,v_)
    eal.save_loaded_asset(x)
    KP=lambda b,k,q='':EK.replace('uv','uk')+'float3 t=Y.'+SG+'uk/%s,gx/%s,gy/%s).rgb;%sreturn %s;'%(b,b,b,q,k)
    # ak: yağmurun sürüklediği dikey pas; ku: geniş kir; tp: üst yüzeyde toz, ap: alt yüzeyde gölge
    AK='float2 s2=float2(lp.x+lp.y,lp.x-lp.y);float ak=q.n(float3(s2*.012,lp.z*.0011))*.65+q.n(float3(s2*.05,lp.z*.003))*.35;float ku=q.b(lp*.004);float ap=1.-.38*smoothstep(.2,.95,-nw.z);'
    PAS='lerp(1.,float3(.62,.36,.20),smoothstep(%s,.86,ak)*%s)'
    dunya2('M_ED_Celik',KP('19.','lerp(.30,t,.32)*(.62+.5*ku)*ap*'+PAS%('.55','.75'),AK),T['galvanizC'],.35,'.42+.2*q.n(lp*.1)',nor=(T['galvanizN'],19.,.5))
    dunya2('M_ED_Beton',KP('260.','t*(.70+.55*ku)*ap*lerp(1.,.62,smoothstep(.56,.84,ak)*.8)',AK),T['eski_betonC'],0.,'.85',nor=(T['eski_betonN'],260.,1.4))
    dunya2('M_ED_Tank',KP('110.','lerp(float3(.66,.65,.61),t,.45)*(.80+.34*ku)*ap*lerp(1.,float3(.66,.44,.28),(smoothstep(.60,.88,ak)*.62+smoothstep(.66,.74,q.b(lp*.02+5.))*.35)*saturate(1.25-abs(nw.z)))',AK),T['eski_boyaC'],0.,'.34+.2*q.n(lp*.06)',nor=(T['eski_boyaN'],110.,1.1))
    dunya2('M_ED_SariBoya',KP('80.','lerp(float3(.56,.36,.045),t*float3(1.1,.72,.12),.35)*(.72+.45*ku)*ap*'+PAS%('.60','.8'),AK),T['eski_boyaC'],0.,'.36+.2*q.n(lp*.08)',nor=(T['eski_boyaN'],80.,1.1))
    dunya2('M_ED_Yesil',KP('80.','lerp(float3(.125,.185,.145),t*float3(.36,.50,.40),.4)*(.72+.5*ku)*ap*'+PAS%('.62','.7'),AK),T['eski_boyaC'],0.,'.36+.2*q.n(lp*.08)',nor=(T['eski_boyaN'],80.,1.1))
    dunya2('M_ED_Ahsap','float k=q.n(float3(lp.xy*.55,lp.z*.012));return float3(.155,.110,.075)*(.55+.8*k);',T['eski_betonC'],0.,'.9')
    dunya2('M_ED_Tabela','return Y.Sample(View.MaterialTextureBilinearClampedSampler,uv).rgb*.86*(.86+.22*q.n(lp*.004));',x,0.,'.5')
    exec('def modeller('+S.split('def modeller(')[1].split('@adim(')[0],H);H['modeller'](P+'Kaynak_Varliklar/EarthSide/Halcyon/','M_','ED_');R['mesh']=H['R']['mesh'];R['hata']+=H['R']['hata'] if H['R'] is not R else []
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
