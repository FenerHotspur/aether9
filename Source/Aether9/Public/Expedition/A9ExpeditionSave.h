// A9ExpeditionSave.h
// Tam sefer (Expedition) kaydı: aşama, sarf malzemesi, kararlar, bilim. İki yuvaya sırayla yazılır (A/B); yarım kalan bir yazma
// önceki sağlam kaydı bozamaz. Okurken sağlama toplamı tutan en yeni yuva seçilir.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Horizon/A9FarSide.h"
#include "A9ExpeditionSave.generated.h"

UENUM()
enum class EA9ExPhase : uint8
{
	Preflight, Countdown, Ascent, EarthOrbit, TransLunarBurn, Outbound, OrbitInsertion, LunarOrbit,
	Landing,        // var olan 15 km yörünge + iniş (hikâye döngüsü)
	Surface, LunarAscent, Docking, HomeBurn, Inbound,
	EarthReturn,    // var olan Dünya'ya dönüş
	Complete, Failed,
	Station         // Dünya yörüngesinde Meridian istasyonuna uğrama (EarthOrbit ile TransLunarBurn arası)
};

USTRUCT()
struct AETHER9_API FA9ExpeditionRecord
{
	GENERATED_BODY()

	/** Devam edilecek aşamanın başı. */
	UPROPERTY() EA9ExPhase Phase = EA9ExPhase::Preflight;
	UPROPERTY() double MissionTime = 0.0;       // s, kalkıştan
	UPROPERTY() float CruiseProp = 0.f;         // kg, komuta gemisi
	/** Komuta gemisinin deposu, kg: istasyona tırmanış harcar, istasyon doldurur. 0 = dolu. */
	UPROPERTY() float ShipTank = 0.f;
	UPROPERTY() bool bStation = false;          // istasyona uğrandı
	UPROPERTY() float Battery = 1.f;
	UPROPERTY() float Oxygen = 1.f;
	UPROPERTY() double MoonAngle = 0.0;
	UPROPERTY() float EntryAngle = 0.f;
	UPROPERTY() float PeakG = 0.f;
	UPROPERTY() float CorrectionDv = 0.f;       // m/s, oyuncunun düzeltme yanmaları
	UPROPERTY() float PeriluneError = 0.f;      // km
	UPROPERTY() float OrbitErrorKm = 0.f;       // Ay yörüngesinin 110 km'den sapması
	// iniş
	UPROPERTY() bool bLanded = false;
	UPROPERTY() FVector LandingLocation = FVector::ZeroVector;
	UPROPERTY() FRotator LandingRotation = FRotator::ZeroRotator;
	UPROPERTY() float LandingVS = 0.f;
	UPROPERTY() float LandingHS = 0.f;
	UPROPERTY() float LandingTilt = 0.f;
	UPROPERTY() float LandingFuel = 0.f;
	// yüzey
	UPROPERTY() int32 Samples = 0;              // bit başına bir örnek
	UPROPERTY() int32 Experiments = 0;          // 1 istasyon, 2 sismometre, 4 flama, 8 gövde denetimi
	UPROPERTY() float EvaSeconds = 0.f;
	UPROPERTY() float EvaDistance = 0.f;        // m
	UPROPERTY() float DockingSpeed = 0.f;
	UPROPERTY() int32 FaultsHandled = 0;
	UPROPERTY() int32 Retries = 0;
	UPROPERTY() bool bAssisted = true;
	/** Dark Horizon: uzak yüzdeki iş. */
	UPROPERTY() FA9FarSideRecord FarSide;

	int32 SampleCount() const { return static_cast<int32>(FMath::CountBits64(static_cast<uint32>(Samples))); }
	int32 Science() const;
	static const TCHAR* PhaseTitle(EA9ExPhase P);
	/** "4d 06h 12m" */
	FString TimeText() const;
};

UCLASS()
class AETHER9_API UA9ExpeditionSave : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() int32 Version = 1;
	UPROPERTY() int32 Sequence = 0;
	UPROPERTY() uint32 Check = 0;
	UPROPERTY() FA9ExpeditionRecord Record;
	uint32 ComputeCheck() const;
};

namespace A9ExpeditionSave
{
	AETHER9_API bool Write(const FA9ExpeditionRecord& Record);
	AETHER9_API bool Read(FA9ExpeditionRecord& Out);
	AETHER9_API bool Exists();
	AETHER9_API void Clear();
	/** Öz sınama: yaz, oku, en yeni yuvayı boz, öncekine düş. Oyuncunun yuvalarına dokunmaz. */
	AETHER9_API bool SelfTest(FString& OutText);
}
