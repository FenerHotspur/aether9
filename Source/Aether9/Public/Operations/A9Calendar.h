// A9Calendar.h
// Görev takvimi: olaylar üssün gerçek durumundan ve gökyüzünden hesaplanır, hiçbiri elle yazılmış tarih değildir.
#pragma once

#include "CoreMinimal.h"
#include "Operations/A9SpaceTime.h"

struct FA9BaseRecord;

namespace A9Calendar
{
	// Üssün yeri: arazi modelinin dayandığı bölge (Apollo 15 çevresi; FA9MoonSite::Coordinates ile aynı). Mars: Jezero kraterinin batı deltası.
	constexpr double BaseLon = 3.6, BaseLat = 26.1, JezeroLon = 77.45, JezeroLat = 18.44;

	enum class EKind : uint8 { Cargo, Build, Test, Sun, Radio, Window, Season };
	struct FEvent { double Day = 0.0, Length = 0.0; EKind Kind = EKind::Sun; FString Text; };
	AETHER9_API const TCHAR* KindName(EKind K);

	/** Yaklaşan olaylar, zamana göre sıralı. bSky: yavaş değişen gök olaylarını da arar (pahalı, seyrek çağrılır). */
	AETHER9_API TArray<FEvent> Collect(const FA9BaseRecord& B, bool bSky);
	/** Mars'a gidiş fırsatları, sıradaki Count tane. */
	AETHER9_API TArray<A9Orbit::FMarsTrip> Windows(double From, int32 Count);
	/** "12 MAR 2029 04:30" */
	AETHER9_API FString Stamp(double Days);
	/** "IN 3 D 04 H" ya da "NOW" */
	AETHER9_API FString Until(double Days);
	AETHER9_API FString Clock(double Hours24);
}
