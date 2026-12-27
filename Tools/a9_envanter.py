# Bütün varlıkların envanteri (sahibin isteği, 27 Aralık 2026 14:09). Yalnız okur; hiçbir varlığı açıp kaydetmez.
#   UnrealEditor-Cmd.exe <proje>.uproject -run=pythonscript -script="...a9_envanter.py ad"  ->  <çıktı>/<ad>.jsonl + <ad>_resim/ (dosyanın içinde saklı küçük resimler) + <ad>_ozet.json
import unreal,json,os,sys,re,traceback
AD=sys.argv[1];CIK=(sys.argv[2] if len(sys.argv)>2 else 'C:/Users/Fener/Documents/Projelerim/Oyunlarim/Aether9/Saved/Envanter')+'/';os.makedirs(CIK+AD+'_resim',exist_ok=True)
OZ=dict(hata=[],bitti=False);K=('Triangles','Vertices','LODs','UVChannels','Materials','CollisionPrims','CollisionComplexity','NaniteEnabled','ApproxSize','Dimensions','Format','LODGroup','HasAlphaChannel','MaxTextureSize','Duration','NumChannels','SampleRate','Bones','MorphTargets','NumFrames','Number of Frames','SequenceLength','Skeleton','Parent','ParentClass','NativeParentClass','BlendMode','ShadingModel','MaterialDomain','AssetImportData','NumTriangles')
try:
    ar=unreal.AssetRegistryHelpers.get_asset_registry();ar.search_all_assets(True);kok=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir());pl=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_plugins_dir())
    yol=lambda p: kok+p[6:] if p.startswith('/Game/') else None
    H=[a for a in ar.get_all_assets(True) if str(a.package_name).startswith('/Game/') or str(a.package_name).split('/')[1] in('FSR','FSR3','FSR4')]
    ops=unreal.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True,include_searchable_names=False,include_soft_management_references=False,include_hard_management_references=False);say={};res=0
    with open(CIK+AD+'.jsonl','w',encoding='utf-8') as f:
        for a in H:
            p=str(a.package_name);d=dict(p=p,a=str(a.asset_name),c=str(a.asset_class_path.asset_name));t={}
            for k in K:
                try:
                    v=a.get_tag_value(k)
                    if v not in(None,''): t[k]=str(v)[:300]
                except Exception: pass
            d['t']=t;y=yol(p)
            if y:
                for u in('.uasset','.umap'):
                    if os.path.exists(y+u):
                        d['b']=sum(os.path.getsize(y+e) for e in(u,'.uexp','.ubulk','.uptnl') if os.path.exists(y+e));d['m']=int(os.path.getmtime(y+u))
                        try:
                            b=open(y+u,'rb').read()
                            i=b.rfind(b'\x89PNG\r\n\x1a\n');j=b.rfind(b'\xff\xd8\xff')
                            if i>=0 and b.find(b'IEND',i)>0: q=b[i:b.find(b'IEND',i)+8];e='.png'
                            elif j>=0 and len(b)-j<400000 and b.rfind(b'\xff\xd9')>j: q=b[j:b.rfind(b'\xff\xd9')+2];e='.jpg'
                            else: q=None
                            if q and 300<len(q)<600000 and str(d['c']) not in('SoundWave',): n=re.sub(r'[^\w]','_',p[6:])[-150:]+e;open(CIK+AD+'_resim/'+n,'wb').write(q);d['r']=n;res+=1
                        except Exception as ex: OZ['hata'].append([p,str(ex)[:120]])
            de=[str(x) for x in(ar.get_dependencies(a.package_name,ops) or [])];rf=[str(x) for x in(ar.get_referencers(a.package_name,ops) or [])]
            d['d']=[x for x in de if not x.startswith('/Script/')];d['s']=[x[8:] for x in de if x.startswith('/Script/')];d['f']=rf[:60];d['fn']=len(rf);d['x']=[x for x in d['d'] if x.startswith('/Game/') and yol(x) and not(os.path.exists(yol(x)+'.uasset') or os.path.exists(yol(x)+'.umap'))]
            f.write(json.dumps(d,ensure_ascii=False)+'\n');say[d['c']]=say.get(d['c'],0)+1
    kl={}
    for r,_,F in os.walk(kok):
        q=os.path.relpath(r,kok).replace('\\','/').split('/')
        for x in F:
            try: b=os.path.getsize(os.path.join(r,x))
            except OSError: continue
            for n in(1,2): k='/'.join(q[:n]);kl.setdefault(k,[0,0]);kl[k][0]+=1;kl[k][1]+=b
            if not x.endswith(('.uasset','.umap','.uexp','.ubulk')): OZ.setdefault('ham',[]).append([os.path.relpath(os.path.join(r,x),kok).replace('\\','/'),b])
    OZ.update(sinif=say,toplam=len(H),resim=res,klasor=kl,surum=unreal.SystemLibrary.get_engine_version(),bitti=True)
except Exception: OZ['hata'].append(traceback.format_exc()[-1500:])
json.dump(OZ,open(CIK+AD+'_ozet.json','w',encoding='utf-8'),ensure_ascii=False)
