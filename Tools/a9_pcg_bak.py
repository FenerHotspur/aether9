# PCG eklentisinin Python yüzü: sınıflar, özellikler, işlevler -> Saved/A9_PCG_API.json (yalnız okur)
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={}
try:
    R['sinif']=[n for n in dir(unreal) if n.startswith('PCG') or n.startswith('SoftISM') or 'PCG' in n]
    for n in('PCGGraph','PCGGraphInterface','PCGComponent','PCGVolume','PCGSubsystem','PCGNode','PCGSettings','PCGSurfaceSamplerSettings','PCGGetLandscapeSettings','PCGDataFromActorSettings','PCGTextureSamplerSettings','PCGSampleTextureSettings','PCGDensityFilterSettings','PCGAttributeFilteringSettings','PCGAttributeFilteringRangeSettings','PCGSelfPruningSettings','PCGTransformPointsSettings','PCGStaticMeshSpawnerSettings','PCGMeshSelectorWeighted','PCGMeshSelectorWeightedEntry','PCGSoftISMComponentDescriptor','SoftISMComponentDescriptor','PCGDifferenceSettings','PCGBoundsModifierSettings','PCGProjectionSettings','PCGNormalToDensitySettings','PCGCreatePointsSettings','PCGLoadDataTableSettings','PCGLoadDataAssetSettings','PCGExecuteBlueprintSettings','PCGBlueprintElement','PCGCreatePointsGridSettings','PCGWorldRaycastElementSettings','PCGTextureData','PCGGraphFactory','PCGPointMatchAndSetSettings','PCGDensityRemapSettings','PCGSpatialNoiseSettings','PCGPinProperties','PCGSelfPruningParameters','PCGGetTextureDataSettings','PCGUserParameterGetSettings','PCGAttributeSelectSettings','PCGBlueprintHelpers','PCGDataFunctionLibrary'):
        c=getattr(unreal,n,None)
        if c is None: R[n]=None;continue
        R[n]=dict(doc=str(c.__doc__)[:9000],uye=[x for x in dir(c) if not x.startswith('_')])
    for k in dir(unreal):
        if k.startswith('PCG') and k.endswith('Settings') and k not in R: R[k]=str(getattr(unreal,k).__doc__)[:700]
except Exception: R['hata']=traceback.format_exc()
json.dump(R,open(P+'Saved/A9_PCG_API.json','w',encoding='utf-8'),ensure_ascii=False)
