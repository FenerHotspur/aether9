// AetherEventTypes.h
// Dinamik olayların verisi. Olayın sebebi, işareti ve çözümü vardır; hiçbir olay oyuncuyu doğrudan öldürmez.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "AetherEventTypes.generated.h"

UENUM()
enum class EAetherEventCategory : uint8 { Meteor, Solar, Comms, Power, Discovery, Vehicle, Surface, Crew };

/** Dünyanın o anki hâli: yalnız okunur, sistemlerden saniyede dört kez toplanır. */
struct FAetherWorldContext
{
	bool bOnSurface = false, bDriving = false, bInAir = false, bSunny = true, bDown = false, bStorm = false, bRover = false, bQuiet = false, bLeak = false;
	float Oxygen = 1.f, Cooling = 1.f, Dust = 0.f, RoverCharge = 1.f, Crew = 0.f;
	double SecondsLeft = 9999.0, SecondsHome = 0.0, FindM = 1.0e9, DroveM = 0.0, ShadeS = 0.0;
	int32 Found = 0;
	/** Dönüş payı: 2 = gereken sürenin iki katı hava var. */
	double Margin() const { return SecondsLeft / FMath::Max(SecondsHome, 1.0); }
};

/** Bir olayın tanımı. Varsayılanlar kodda kurulur; istenirse aynı sınıftan bir veri varlığı yerini alır. */
UCLASS(BlueprintType)
class AETHER9_API UAetherEventDefinition : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditDefaultsOnly, Category = "Event") FName Id;
	UPROPERTY(EditDefaultsOnly, Category = "Event") EAetherEventCategory Category = EAetherEventCategory::Meteor;
	/** Seçilme ağırlığı; 0 = yalnız benzetim ya da zincir başlatır. */
	UPROPERTY(EditDefaultsOnly, Category = "Event") float Weight = 1.f;
	/** Aynı olayın yinelenmesi için en az süre, sn. */
	UPROPERTY(EditDefaultsOnly, Category = "Event") float Cooldown = 1500.f;
	/** Gerilime katkısı, 0..1. */
	UPROPERTY(EditDefaultsOnly, Category = "Event") float Tension = 0.4f;
	/** Bittikten sonra başka olay gelmeyecek süre, sn. */
	UPROPERTY(EditDefaultsOnly, Category = "Event") float Breath = 240.f;
	/** Bu dönüş payının altında hiç başlamaz. */
	UPROPERTY(EditDefaultsOnly, Category = "Event") float MinMargin = 1.8f;
};
