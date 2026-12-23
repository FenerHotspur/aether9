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
	UPROPERTY() float TakenKg = 0.f;                // tesise taşınan toprak ve taş
};

/** İşleme tesisi ve atölye. Kütleler kg, enerji kWh. Kurallar: A9Works. */
USTRUCT()
struct AETHER9_API FA9WorksRecord
{
	GENERATED_BODY()
	UPROPERTY() int32 Dig = -1;                     // kazılan yer (Sites sırası), -1 = üssün kendi toprağı
	UPROPERTY() uint8 Process = 0;                  // A9Works::EProcess
	UPROPERTY() float FeedKg = 0.f;                 // işlenen toplam
	UPROPERTY() float SlagKg = 0.f;
	UPROPERTY() float OxygenKg = 0.f;               // bu tesiste çıkan toplam
	UPROPERTY() float Kwh = 0.f;
	UPROPERTY() float Iron = 0.f;
	UPROPERTY() float Alloy = 0.f;                  // alüminyum alaşımı
	UPROPERTY() float Nickel = 0.f;                 // göktaşından demir-nikel tanesi
	UPROPERTY() float Blocks = 0.f;                 // döşenmemiş blok
	UPROPERTY() float Used = 0.f;                   // atölyede harcanan metal
	UPROPERTY() int32 Slabs = 0;                    // döşenen yol taşı
	UPROPERTY() int32 Cast = 0;                     // yerel yedek parça
	UPROPERTY() int32 Frames = 0;                   // yerel çerçeveli güneş paneli
	UPROPERTY() bool bCutters = false;
	UPROPERTY() float Wear = 0.f;                   // 0..1
	UPROPERTY() int32 Missions = 0;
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
	UPROPERTY() FA9WorksRecord Works;
};
