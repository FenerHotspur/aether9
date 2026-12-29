# Florida arazisinin otu: modeller (ot_kur) ve zemin malzemesine eklenen ot düğümleri (ot_ek). a9_fl_cim.py ve a9_fl3_kur.py çağırır.
import json
def ot_kur():
    exec(compile(open(P+'Tools/a9_pcg_bitki.py',encoding='utf-8').read(),'a9_pcg_bitki','exec'),globals())
    globals()['KLB']='Bitki';globals()['DB']='/Game/Florida/Bitki/'
    kod='float3 c=s.rgb;float l=dot(c,float3(.3,.59,.11));float r=frac(ra*5.13);c*=1.9;l*=1.9;return lerp(c,l*float3(1.30,1.10,.55),r*r*%g)*(.82+.36*ra);'
    # yeni adla gelir: var olan modelin üstüne yeniden alınan fbx köşe rengini atıyordu ve otlar bembeyaz kalıyordu (28 Aralık 07:10, oyunda görüldü)
    y=sert('FlYulaf',None,puruz=.80,boy=100.,salla=12.,kod=kod%.35,yan='am*=lerp(.42,1.,smoothstep(0.,26.,lp.z));am+=ga.xyz*.30;')
    for i in range(4): model_d('SM_FL_Yulaf%d'%i,KF+'Pcg/SM_FL_Yulaf%d.fbx'%i,y,((1.,1.),(.45,.16),(.20,.07)),fbx=True,zorla=True)
    egrelti_kur()
    c=sert('FlCim',None,puruz=.80,boy=60.,salla=6.,kod=kod%.60,yan='am*=lerp(.60,1.,smoothstep(0.,4.,lp.z));am+=ga.xyz*.35;')
    G_={}
    for k,f in(('SM_FL_Cim','SM_ES_Cimen'),('SM_FL_KirOt','SM_ES_UzunOt')): G_[k]=model_d(k,KF+'EskiSehir/'+f+'.fbx',c,((1.,1.),(.45,.10)),fbx=True,zorla=True)
    R['ot_model']=[str(k) for k,v in G_.items() if v];globals()['OTM']=G_
YAP=[(38,66,76,100),(112,128,70,101),(-2,26,-6,24),(-28,4,-126,-96),(30,190,165,228),(5,106,478,506),(88,104,404,430),(548,578,60,98),(560,640,410,470),(240,270,312,340),(-56,-26,425,452),(-639,-574,-1318,-1294),(713,777,-823,-789),(732,758,-851,-822),(-907,-866,-1041,-1019),(-566,-554,-804,-796),(-570,-563,-1306,-1300),(-484,-472,-903,-893),(-324,-312,-1057,-1047),(-397,-385,-1175,-1165)]      # KASABA_YERLESIM.md parselleri, m; sonra rıhtım, teslim betonu, BAY 3, Walt'ın garajı, Earl'ün evi, liman kulübesi, üç komşu ev (otlar betonun içinden çıkıyordu, gr1 ve ba2)
def ot_ek(m,wp,w,k=None):      # k: ham zemin maskesi; yolun içi orada 0,95'tir. Gürültülü ağırlık (w) yolun ortasında da ot bırakıyordu (29 Aralık 01:52, oyunda görüldü)
    e=json.load(open(KF+'ev_yer.json'));F1_=unreal.CustomMaterialOutputType.CMOT_FLOAT1
    yok='float2 p=wp.xy*.01;float a=smoothstep(24.,27.,length(p-float2(%g,%g)));'%(e['x'],e['y'])+''.join('{float2 d=max(float2(%d.,%d.)-p,p-float2(%d.,%d.));a*=smoothstep(1.,3.,max(d.x,d.y));}'%(x0,y0,x1,y1) for x0,x1,y0,y1 in YAP)+'{float2 d=abs(p-float2(1020.,-900.));a*=smoothstep(100.5,103.,max(max(d.x,d.y),(d.x+d.y)*.7212));a*=1.-step(p.x,1181.)*step(1010.,p.x)*step(d.y,12.5);}'+''+('a*=1.-smoothstep(.40,.70,k.b);' if k else '')+'a*=1.-smoothstep(.10,.38,w.w);a*=smoothstep(-.35,.15,wp.z*.01);'
    cim=m.h(GUR+yok+'float g=q.b(float3(p*.05,3.));return saturate(a*(w.z*1.05+w.y*.60*smoothstep(.30,.60,g)+w.x*.12));',F1_,wp=wp,w=w,**({'k':k} if k else {}))
    kir=m.h(GUR+yok+'float g=q.b(float3(p*.035,17.));float h=q.b(float3(p*.21,31.));return saturate(a*smoothstep(.36,.66,g*.7+h*.4)*(w.y*1.0+w.x*.75+w.z*.22));',F1_,wp=wp,w=w,**({'k':k} if k else {}))
    o=m.n('LandscapeGrassOutput')
    T=[unreal.A9PlantField.sow(o,cim,'/Game/Florida/UcKm/Zemin/GT_FL_Cim',[OTM['SM_FL_Cim']],[17.],2800.,unreal.Vector2D(.75,1.35)),unreal.A9PlantField.sow(o,kir,'/Game/Florida/UcKm/Zemin/GT_FL_Kir',[OTM['SM_FL_KirOt'],eal.load_asset('/Game/Florida/Bitki/SM_FL_Yulaf3')],[4.2,.30],6500.,unreal.Vector2D(.65,1.30))]
    R['ot_turu']=[t.get_path_name() if t else None for t in T]
    for t in T: eal.save_loaded_asset(t,False)
    m.iz.append('ot 4')      # Sow'un yaptığı ize girmez: Sow ya da GT değişince bu sayı artar, yoksa malzeme "değişmemiş" sayılır ve KAYDEDİLMEZ (28 Aralık 13:15)
