# ESKİ ŞEHİR, 3. adım: otu, çalıyı ve ağacı Unreal'ın PCG'si dizer; nereye geleceğini Tools/a9_es_hazir.py'nin haritası söyler (T_ES_Bitki: R uzun ot, G biçilmiş çim, B duvar dibi çalısı, A ağaç).
#   UnrealEditor.exe Aether9.uproject -EnablePlugins=PCG -ExecCmds="py C:/.../Tools/a9_es_pcg.py"      Rapor: Saved/A9_ES_Pcg.json
# Florida'nın a9_pcg_kur.py'siyle aynı makine; yalnız harita, alan ve türler başkadır. Florida, Ay ve Mars haritaları açılmaz.
import unreal
_p0=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_m=open(_p0+'Tools/a9_pcg_kur.py',encoding='utf-8').read()
def deg(a,b,n=1):
    global _m
    if _m.count(a)<1: raise RuntimeError('a9_pcg_kur.py degismis: '+a[:60])
    _m=_m.replace(a,b,n)
deg("'A9_PCG_Kur')","'A9_ES_Pcg')");deg("ASIL='-A9FLAsil' in unreal.SystemLibrary.get_command_line();HAR='/Game/Florida/Maps/L_A9_Florida' if ASIL else '/Game/Florida/Deneme/Harita/L_A9_FL_Pcg'","ASIL=True;HAR='/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir'")
deg("(('T_FL_Habitat',1024),('T_FL_Habitat2',4096))","(('T_ES_Bitki',4096),)");deg("iceri(KP+ad+'.png','Deneme/Pcg',ad)","iceri(KF+'EskiSehir/'+ad+'.png','EskiSehir/Zemin',ad)")
deg("MER=(30850.,-49200.);YARI=100850.","MER=(30800.,-30800.);YARI=100800.")
i=_m.index("TUR=dict(\n");j=_m.index("golge=False,egik=180.))",i)+len("golge=False,egik=180.))")
_m=_m[:i]+"""ES_=(-30000.,40000.,-70000.,10000.);GENIS=(-70000.,131000.,-131000.,69000.);T_='T_ES_Bitki'
TUR=dict(
 Agac=dict(m=(T_,'A'),kutu=ES_,ppm=.012,ex=360.,mod=(('Mese0',3),('Mese1',3),('Elm10',1),('Maple10',1)),boy=(.50,.88),z=-12.,uz=700.,golge=True,ayikla=True,egik=2.),
 Palmiye=dict(m=(T_,'A'),kutu=ES_,ppm=.006,ex=200.,mod=(('Palm',1),),boy=(.28,.48),z=-15.,uz=700.,golge=True,ayikla=True,egik=3.),
 Cali=dict(m=(T_,'B'),kutu=ES_,ppm=.35,ex=70.,mod=(('Cali',3),('Cali2',3),('Palmetto1',1)),boy=(.45,.85),z=-6.,uz=140.,golge=True,ayikla=True,egik=4.),
 UzunOt=dict(m=(T_,'R'),kutu=ES_,ppm=1.1,ex=40.,mod=(('KumOt2',1),('KumOt3',1),('EsUzun',5)),boy=(.70,1.25),z=-4.,uz=60.,golge=False,egik=8.),
 KirOtu=dict(m=(T_,'R'),kutu=GENIS,ppm=.10,ex=70.,mod=(('EsUzun',3),('KumOt4',1)),boy=(.9,1.5),z=-4.,uz=70.,golge=False,egik=8.),
 KisaOt=dict(m=(T_,'G'),kutu=ES_,ppm=1.4,ex=30.,mod=(('EsCim',1),),boy=(.80,1.25),z=-1.,uz=28.,golge=False,egik=6.),
 Cicek=dict(m=(T_,'R'),kutu=ES_,ppm=.16,ex=35.,mod=(('Cicek1',1),('Cicek2',1)),boy=(.6,1.1),z=-2.,uz=55.,golge=False,egik=6.))"""+_m[j:]
deg("c=Cizge('PCG_FL_'+ad)","c=Cizge('PCG_ES_'+ad)");deg("dolu=ad in('Mese','Palmiye','Lamba')","dolu=ad in('Agac','Palmiye')");deg("w.set_actor_label('FL_Bitki_'+ad)","w.set_actor_label('ES_Bitki_'+ad)")
deg("[] if ad=='Lamba' else [unreal.Vector4(*q) for q in YASAK]","[unreal.Vector4(8700.,6300.,11800.,10200.)] if dolu else []")      # yükleme sahası: 28 Aralık'ta bir meşe tam vincin altına dikilmişti, vinç devrilip uçtu
;deg("'Saved/A9_FL_agac.json'","'Saved/A9_ES_agac.json'")
deg("if isinstance(a,(unreal.PCGVolume,unreal.A9Route,unreal.A9PlantField)) or","if isinstance(a,(unreal.PCGVolume,unreal.A9Route)) or (isinstance(a,unreal.A9PlantField) and a.get_actor_label().startswith('ES_Bitki')) or")
deg("        try: hacim('Lamba',lamba(),(-45000.,60000.,-45000.,35000.))\n        except Exception: R['hata'].append('Lamba '+traceback.format_exc()[-900:])\n","")
deg("eal.save_loaded_asset(MZ,False);eal.save_loaded_asset(MS,False);","");deg("'/Florida/Maps/') if ASIL","'/Florida/EskiSehir/') if ASIL")
deg("modeller_kur();R['govde']","modeller_kur();es_ot();R['govde']")
_m+="""
def es_ot():      # biçilmiş çimin ve uzun otun kendi tutamları (Tools/blender/a9_es_ot.py): bıçak bıçak, köşe renginden
    t=sert('EsOt',None,ton=(1.,1.,1.),puruz=.78,boy=60.,salla=6.,kod='float3 c=s.rgb;float l=dot(c,float3(.3,.59,.11));float r=frac(ra*5.13);c*=1.45;l*=1.45;return lerp(c,l*float3(1.35,1.10,.50),r*r*.55)*(.82+.36*ra);',yan='am*=lerp(.55,1.,smoothstep(0.,4.,lp.z));am+=ga.xyz*.35;')
    for k,f in(('EsCim','SM_ES_Cimen'),('EsUzun','SM_ES_UzunOt')): PB[k]=model_d(f,KF+'EskiSehir/'+f+'.fbx',t,((1.,1.),(.45,.10)),fbx=True)
"""
exec(compile(_m,'a9_es_pcg_ic','exec'),globals())
