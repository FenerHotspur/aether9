# Kokpit makinelerinin sesleri: Kaynak_Varliklar/08_Ses/Makine -> /Game/_Project/Audio/A9/Makine. Rapor: Saved/A9_SS_Kur.json
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());S=P+'Kaynak_Varliklar/08_Ses/Makine/';D='/Game/_Project/Audio/A9/Makine';R={'ses':[],'hata':[]}
at=unreal.AssetToolsHelpers.get_asset_tools();eal=unreal.EditorAssetLibrary
try:
    for f in sorted(os.listdir(S)):
        if not f.endswith('.wav'): continue
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(D+'/'+f[:-4])
        if not x: R['hata'].append(f);continue
        x.set_editor_property('looping','Role' not in f and 'Kesici' not in f and 'GucGitti' not in f);eal.save_loaded_asset(x);R['ses'].append([f[:-4],round(x.get_editor_property('duration'),2)])
    # motorla gelen uzamsal ses eklentileri: hangisi kurulu?
    E=unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_plugins_dir());R['eklenti']=[]
    for r,d,fs in os.walk(E):
        if r[len(E):].count(os.sep)+r[len(E):].count('/')>4: d[:]=[];continue
        for f in fs:
            if f.endswith('.uplugin') and any(k in f.lower() for k in('spatial','steamaudio','resonance','atmos','soundscape','synthesis')): R['eklenti'].append(r[len(E):]+'/'+f)
    for f in R['eklenti']:
        if 'Spatialization' in f:
            K=os.path.dirname(E+f);O=P+'Saved/A9_Eklenti/';os.makedirs(O,exist_ok=True)
            for r,d,fs in os.walk(K):
                for g in fs:
                    if g.endswith(('.h','.cpp','.uplugin','.cs')) and 'Intermediate' not in r: open(O+g+'.txt','wb').write(open(r+'/'+g,'rb').read());R.setdefault('kaynak',[]).append(g)
except Exception: R['hata'].append(traceback.format_exc())
# Konuşma için yalnız okunan denetim: Windows sürümü, kurulu sesler, tanıyıcılar, mikrofonlar
try:
    import winreg as W
    def alt(kok,yol):
        try: k=W.OpenKey(kok,yol)
        except OSError: return []
        o=[];i=0
        while True:
            try: o.append(W.EnumKey(k,i));i+=1
            except OSError: return o
    def deger(kok,yol,ad):
        try: return W.QueryValueEx(W.OpenKey(kok,yol),ad)[0]
        except OSError: return None
    M=W.HKEY_LOCAL_MACHINE;C={}
    n=r'SOFTWARE\Microsoft\Windows NT\CurrentVersion';C['windows']=[deger(M,n,x) for x in('ProductName','DisplayVersion','CurrentBuild')]
    for ad,y in(('ses',r'SOFTWARE\Microsoft\Speech\Voices\Tokens'),('ses_onecore',r'SOFTWARE\Microsoft\Speech_OneCore\Voices\Tokens'),('taniyici',r'SOFTWARE\Microsoft\Speech\Recognizers\Tokens'),('taniyici_onecore',r'SOFTWARE\Microsoft\Speech_OneCore\Recognizers\Tokens')):
        C[ad]=[[t,deger(M,y+'\\'+t,'')] + [deger(M,y+'\\'+t+r'\Attributes','Language')] for t in alt(M,y)]
    y=r'SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\Capture'
    C['mikrofon']=[[deger(M,y+'\\'+t+r'\Properties','{a45c254e-df1c-4efd-8020-67d146a850e0},2'),deger(M,y+'\\'+t+r'\Properties','{b3f8fa53-0004-438e-9003-51a46e139bfc},6'),deger(M,y+'\\'+t,'DeviceState')] for t in alt(M,y)]
    C['mikrofon_izni']=deger(W.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\microphone','Value')
    R['konusma']=C
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_SS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
