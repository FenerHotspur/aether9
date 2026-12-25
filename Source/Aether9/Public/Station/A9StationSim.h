// A9StationSim.h
// Meridian yörünge istasyonunun kuralları (dünyadan bağımsız): yakıt deposu ve aktarma, kasalar, servis, genişleme.
// Yakıt: yalnız depolanabilir sıvı çifti (gemi motorunun kullandığı). Üçüncü kademenin sıvı hidrojeni burada yoktur ve verilmez.
// İstasyon Aether9'un kurgusudur; 1960'larda böyle bir yakıt istasyonu uçmadı.
#pragma once

#include "CoreMinimal.h"
#include "A9StationSim.generated.h"

/** Kasa türleri. 0 boş göz. */
enum class EA9Crate : uint8 { None, Filters, Pumps, Food, MoonBase, Drill, Count };

USTRUCT()
struct AETHER9_API FA9StationRecord
{
	GENERATED_BODY()
	UPROPERTY() bool bOpen = false;
	UPROPERTY() float TankKg = 21000.f;
	UPROPERTY() int32 Parts = 3;
	UPROPERTY() int32 Visits = 0;
	/** Eksiksiz teslim edilen ikmal (gemideki üç kasanın hepsi rafta). */
	UPROPERTY() int32 Deliveries = 0;
	UPROPERTY() int32 Level = 0;
	UPROPERTY() float PumpedKg = 0.f;
	/** 30 raf gözü: EA9Crate. */
	UPROPERTY() TArray<uint8> Rack;
	/** Düğümde bekleyen, gemiden gelen kasalar. */
	UPROPERTY() TArray<uint8> Arrived;
	/** Ay üssüne giden kasa (gemiye yüklenen); ayrılınca üssün kaydına geçer. */
	UPROPERTY() int32 ShipLoad = 0;
	/** CASCADE-09: 0 olmadı, 1 istasyon sağlam, 2 depo vuruldu. */
	UPROPERTY() uint8 Cascade = 0;
	UPROPERTY() TArray<FString> Log;
};

namespace A9Station
{
	constexpr int32 Slots = 30;
	constexpr double OrbitM = 400000.0;
	constexpr int32 ShipRoom = 2;            // gemide Ay üssü kasası için yer
	AETHER9_API void Init(FA9StationRecord& S);
	AETHER9_API float TankMax(const FA9StationRecord& S);
	/** kg/s */
	AETHER9_API float PumpRate(const FA9StationRecord& S);
	/** Bir adım aktarır; depodan gemiye geçen kg. Kütle korunur. */
	AETHER9_API float Pump(FA9StationRecord& S, float& ShipKg, float ShipMax, float GoalKg, float Dt);
	/** İki dairesel yörünge arası Hohmann aktarması, m/s. */
	AETHER9_API double TransferDv(double FromAltM, double ToAltM);
	/** Yanma için gereken yakıt, kg. */
	AETHER9_API double BurnKg(double MassKg, double Dv, double Isp);
	AETHER9_API const TCHAR* CrateName(uint8 Kind);
	AETHER9_API bool IsMoonCrate(uint8 Kind);
	AETHER9_API int32 Count(const FA9StationRecord& S, bool bMoon);
	/** Yanaşma: üç ikmal kasası iner, uğramalar arasında tanker depoyu besler. */
	AETHER9_API void Arrive(FA9StationRecord& S);
	/** Kasayı rafa koyar. Son kasaysa teslimat tamamlanır, istasyon büyüyebilir (true). */
	AETHER9_API bool Stow(FA9StationRecord& S, int32 Slot, uint8 Kind);
	AETHER9_API uint8 Take(FA9StationRecord& S, int32 Slot);
	AETHER9_API int32 FreeSlot(const FA9StationRecord& S);
	AETHER9_API FString NextStep(const FA9StationRecord& S, float ShipKg, float ShipMax);
	AETHER9_API void Note(FA9StationRecord& S, const FString& T);
	AETHER9_API bool SelfTest(FString& OutText);
}
