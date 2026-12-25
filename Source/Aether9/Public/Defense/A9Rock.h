// A9Rock.h
// A9-NEO-442: karanlık kaya. Gezegen savunmasının 1. (Kör Nokta) ve 2. (çarpıp saptırma) görevi, tek dosyada: bak, tart, vur, bekle.
// Yalnız kurallar. Zar yoktur: kayanın gerçek hali üç yazılı değerden biridir ve oyuncu yalnız ölçtüğünü görür. Belge: Documentation/PLANETARY_DEFENSE.md
#pragma once

#include "CoreMinimal.h"
#include "A9Rock.generated.h"

USTRUCT()
struct AETHER9_API FA9RockRecord
{
	GENERATED_BODY()
	/** 0 dosya açık, 1 sonuç okunmadı. */
	UPROPERTY() uint8 Stage = 0;
	/** Kaçıncı dosya: kayanın hangi yüzüyle karşılaşıldığını belirler. */
	UPROPERTY() int32 File = 0;
	UPROPERTY() double Day = 0.0;
	/** Bilinenler, bir sigma: yörünge km; çap ve kütle oran. */
	UPROPERTY() double Track = 9000.0, Size = 0.45, Mass = 0.80;
	UPROPERTY() double ScoutDay = -1.0;           // kâşifin varış günü; -1 gönderilmedi
	UPROPERTY() bool bMapped = false, bWeighed = false;
	/** Son resimler zemini gösterdi. */
	UPROPERTY() bool bSeen = false;
	UPROPERTY() uint8 Craft = 1, Aim = 0;
	UPROPERTY() double LaunchDay = -1.0;
	UPROPERTY() uint8 Next = 0, Struck = 0;       // sıradaki araç, isabet sayısı
	UPROPERTY() bool bTurnAway = false;
	UPROPERTY() double Drift = 0.0;               // geçiş günündeki gerçek kayma, km
	UPROPERTY() double Beta = 0.0;                // ölçülen geri tepme; 0 bilinmiyor
	UPROPERTY() int32 Cleared = 0, Returned = 0;
	UPROPERTY() TArray<FString> Report;
};

namespace A9Rock
{
	constexpr double PassDay = 426.0;             // 14 ay
	constexpr double HoleHalf = 60.0;             // km: yılları sonra geri getiren şerit
	constexpr double SecondAt = 470.0, SecondHalf = 35.0;
	constexpr double ScoutTrip = 110.0, CraftTrip = 140.0, Behind = 40.0;
	constexpr double CraftKg = 580.0, CraftMs = 6300.0;

	struct AETHER9_API FTruth { double DiameterM, Density, Beta, MissKm; bool bLoose; };
	AETHER9_API const FTruth& Truth(const FA9RockRecord& R);
	/** Güneş'le arasındaki açı: ilk aylarda 25 derecenin altında, yerden görülmez. */
	AETHER9_API double SunAngle(double Day);

	AETHER9_API void AskGround(FA9RockRecord& R);
	AETHER9_API void AskHeat(FA9RockRecord& R);
	AETHER9_API void SendScout(FA9RockRecord& R);
	AETHER9_API void Map(FA9RockRecord& R);
	AETHER9_API void Weigh(FA9RockRecord& R);
	AETHER9_API void Launch(FA9RockRecord& R);
	AETHER9_API void Wait(FA9RockRecord& R, double Days);
	/** Sıradaki isabetin günü; araç kalmadıysa -1. */
	AETHER9_API double NextHit(const FA9RockRecord& R);
	/** Bugün bilinenle, Day gününde N aracın iteceği yol, km: en az, en çok. */
	AETHER9_API FVector2D Expect(const FA9RockRecord& R, double Day, int32 N);
	AETHER9_API double Chance(const FA9RockRecord& R);
	AETHER9_API bool SelfTest(FString& Out);
}
