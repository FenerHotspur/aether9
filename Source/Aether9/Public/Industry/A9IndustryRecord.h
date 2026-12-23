// A9IndustryRecord.h
// Ay sanayisinin kalıcı kaydı: üs kaydının (FA9BaseRecord) içindedir, ayrı kayıt sistemi yoktur. Alanlar yalnız eklenir.
#pragma once

#include "CoreMinimal.h"
#include "A9IndustryRecord.generated.h"

/** Yörünge taramasının işaretlediği bir yer. */
USTRUCT()
struct AETHER9_API FA9GeoSite
{
	GENERATED_BODY()
	UPROPERTY() FVector At = FVector::ZeroVector;   // sıfır = araziye daha yerleştirilmedi
	UPROPERTY() uint8 Type = 0;                     // A9Geo::Types sırası
	UPROPERTY() int32 Steps = 0;                    // A9Geo::EStep bitleri
};

USTRUCT()
struct AETHER9_API FA9IndustryRecord
{
	GENERATED_BODY()
	/** Yörünge taraması: -1 başlamadı, sonra geçen saat. */
	UPROPERTY() float Survey = -1.f;
	UPROPERTY() TArray<FA9GeoSite> Sites;
	UPROPERTY() int32 Tubes = 5;
	/** Oyuncunun seçtiği hedef; -1 yok. */
	UPROPERTY() int32 Track = -1;
	/** Laboratuvarda çalışan inceleme: yer, geçen saat. */
	UPROPERTY() int32 LabSite = -1;
	UPROPERTY() float LabHours = 0.f;
	/** Biten jeoloji görevleri, bit başına bir. */
	UPROPERTY() int32 Missions = 0;
};
