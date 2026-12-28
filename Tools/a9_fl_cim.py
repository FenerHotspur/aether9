# ARAZİNİN KENDİ OTU ve KUMUL OTU (28 Aralık 2026). 1) paketin kaktüse benzeyen kumul otu yerine kendi deniz yulafımız (aynı varlık adı: bütün haritalar kendiliğinden yenisini gösterir)
# 2) 3 km haritanın zemin malzemesine LandscapeGrassOutput: kısa çim ve bozkır otu yalnız kameranın çevresinde büyür; yolda, kumda, yapı yerinde ve suda çıkmaz. Haritanın kendisi değişmez.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_fl_cim.py"      Rapor: Saved/A9_FL_Cim.json
import unreal,json,traceback
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_u=open(_p+'Tools/a9_fl3_kur.py',encoding='utf-8').read()
_u=_u[:_u.index("exec(compile(_s,")];exec(compile(_u,'a9_fl3_on','exec'),globals())
_s=_s.replace("'A9_FL3_Kur'","'A9_FL_Cim'");KLB='Bitki'
def ot_kur():
    exec(compile(open(P+'Tools/a9_pcg_bitki.py',encoding='utf-8').read(),'a9_pcg_bitki','exec'),globals())
    globals()['KLB']='Bitki';globals()['DB']='/Game/Florida/Bitki/'
    kod='float3 c=s.rgb;float l=dot(c,float3(.3,.59,.11));float r=frac(ra*5.13);c*=1.35;l*=1.35;return lerp(c,l*float3(1.30,1.10,.55),r*r*%g)*(.82+.36*ra);'
    y=sert('FlYulaf',None,puruz=.80,boy=100.,salla=12.,kod=kod%.35,yan='am*=lerp(.42,1.,smoothstep(0.,26.,lp.z));am+=ga.xyz*.30;')
    for i in range(4): model_d('SM_FLD_KumOt%d'%(i+2),KF+'Pcg/SM_FL_Yulaf%d.fbx'%i,y,((1.,1.),(.45,.16),(.20,.07)),fbx=True,zorla=True)
    c=sert('FlCim',None,puruz=.80,boy=60.,salla=6.,kod=kod%.60,yan='am*=lerp(.60,1.,smoothstep(0.,4.,lp.z));am+=ga.xyz*.35;')
    G_={}
    for k,f in(('SM_FL_Cim','SM_ES_Cimen'),('SM_FL_KirOt','SM_ES_UzunOt')): G_[k]=model_d(k,KF+'EskiSehir/'+f+'.fbx',c,((1.,1.),(.45,.10)),fbx=True,zorla=True)
    R['ot_model']=[str(k) for k,v in G_.items() if v];globals()['OTM']=G_
YAP=[(38,66,76,100),(112,128,70,101),(-2,26,-6,24),(-28,4,-126,-96),(30,190,165,228),(5,106,478,506),(88,104,404,430),(548,578,60,98),(560,640,410,470),(240,270,312,340),(-56,-26,425,452)]      # KASABA_YERLESIM.md parselleri, m
def ot_ek(m,wp,w):
    e=json.load(open(KF+'ev_yer.json'));F1_=unreal.CustomMaterialOutputType.CMOT_FLOAT1
    yok='float2 p=wp.xy*.01;float a=smoothstep(24.,27.,length(p-float2(%g,%g)));'%(e['x'],e['y'])+''.join('{float2 d=max(float2(%d.,%d.)-p,p-float2(%d.,%d.));a*=smoothstep(1.,3.,max(d.x,d.y));}'%(x0,y0,x1,y1) for x0,x1,y0,y1 in YAP)+'a*=1.-smoothstep(.10,.38,w.w);a*=smoothstep(-.35,.15,wp.z*.01);'
    cim=m.h(GUR+yok+'float g=q.b(float3(p*.05,3.));return saturate(a*(w.z*1.05+w.y*.60*smoothstep(.30,.60,g)+w.x*.12));',F1_,wp=wp,w=w)
    kir=m.h(GUR+yok+'float g=q.b(float3(p*.035,17.));float h=q.b(float3(p*.21,31.));return saturate(a*smoothstep(.36,.66,g*.7+h*.4)*(w.y*1.0+w.x*.75+w.z*.22));',F1_,wp=wp,w=w)
    o=m.n('LandscapeGrassOutput')
    T=[unreal.A9PlantField.sow(o,cim,'/Game/Florida/UcKm/Zemin/GT_FL_Cim',[OTM['SM_FL_Cim']],[7.5],2600.,unreal.Vector2D(.75,1.35)),unreal.A9PlantField.sow(o,kir,'/Game/Florida/UcKm/Zemin/GT_FL_Kir',[OTM['SM_FL_KirOt'],eal.load_asset('/Game/Florida/Bitki/SM_FLD_KumOt5')],[2.2,.25],6500.,unreal.Vector2D(.65,1.30))]
    R['ot_turu']=[t.get_path_name() if t else None for t in T]
    for t in T: eal.save_loaded_asset(t,False)
    m.iz.append('ot 1')
_i=_s.index("@adim('Yol malzemeleri')");_b=_s.index("@adim('Zemin malzemesi')")
try:
    exec(compile(_s[:_b],'a9_fl_cim_a','exec'),globals());ot_kur();exec(compile(_s[_b:_i],'a9_fl_cim_b','exec'),globals())
except Exception: R['hata'].append(traceback.format_exc()[-1500:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
