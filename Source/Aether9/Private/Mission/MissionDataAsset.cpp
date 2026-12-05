// MissionDataAsset.cpp

#include "Mission/MissionDataAsset.h"

FPrimaryAssetId UMissionDataAsset::GetPrimaryAssetId() const
{
	// Asset Manager'da "Mission" türü olarak görünür (Project Settings > Asset Manager).
	return FPrimaryAssetId(FPrimaryAssetType(TEXT("Mission")), MissionId.IsNone() ? GetFName() : MissionId);
}
