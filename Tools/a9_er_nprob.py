# Hafif Niagara sablonlarinin modullerini metin olarak doker (salt okunur). Cikti: Saved/A9_ER_NiagaraProb.txt
import unreal,os,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());T=unreal.A9EditorPropertyTools;L=[]
try:
    for n in ('DirectionalBurstLightweight','FountainLightweight','MinimalLightweight'):
        a=unreal.load_asset('/Niagara/DefaultAssets/Templates/Systems/'+n);L.append('##### '+n)
        L+=['  '+x for x in T.describe_object(a,True)]
        for o in T.get_sub_objects(a):
            c=o.get_class().get_name()
            if any(k in c for k in('Script','Graph','Node','Pin','EdGraph','Thumbnail')): continue
            L.append('== %s [%s]'%(o.get_path_name().split(':')[-1],c));L+=['     '+x for x in T.describe_object(o,'Module' not in c)]
except Exception: L.append(traceback.format_exc())
open(P+'Saved/A9_ER_NiagaraProb.txt','w',encoding='utf-8').write('\n'.join(L))
