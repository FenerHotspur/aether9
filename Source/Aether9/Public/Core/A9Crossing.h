// A9Crossing.h : iki haritayı tek oyun yapan geçiş (sahibin isteği, 27 Aralık 2026 22:56: "birleştir oyunları").
// Oyun yeni Dünya haritasında, oyuncunun evinde yaşanır; uzay görevleri ana haritadadır. Harita değişince görev isteği burada bekler, öteki harita açılınca yerine getirilir.
#pragma once

#include "CoreMinimal.h"
#include "Templates/SubclassOf.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "A9Crossing.generated.h"

class UA9MenuSubsystem;
class APawn;
class UWorld;

/** Bir şehirden ötekine yoldan geçenin kendisiyle götürdüğü şey. */
struct FA9Ride
{
	bool bOn = false; int32 Kind = 0, Which = 0, End = 0;      // 0 yaya, 1 araba, 2 iki teker
	TSubclassOf<APawn> Class; double Pace = 0.0, Side = 0.0, Hour = 9.0, Left = 0.0; int32 Year = 1969, Month = 7, Day = 14;
};

UCLASS()
class AETHER9_API UA9Crossing : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	static UA9Crossing* Get(const UWorld* World);
	/** Yeni Dünya haritası pakette var mı ve açık mı (a9.YeniDunya). */
	static bool Ready();
	/** Yeni şehrin haritası: 2 x 2 km ya da a9.UcKm 1 ile 3 x 3 km. */
	static const TCHAR* EarthMap();
	/** Yeni haritada, evde (kayıt varsa kalınan yerde) açar. Pin: "ev", "kasaba" ya da boş (kayıtlı yer). */
	bool ToEarth(const FString& InPin);
	/** Ana haritayı açar; oyun hazır olunca Then çalışır. */
	bool ToMain(TFunction<void(UA9MenuSubsystem&)> InThen);
	/** Yoldan geçiş: ekran kararmaz, araç ve saat yolda kalır. */
	bool ByRoad(const TCHAR* Map, const FA9Ride& InRide);
	FA9Ride Ride;
	/** Yoldayken belleğe alınan harita: açılana kadar çöp toplayıcıdan korunur. */
	UPROPERTY(Transient) TObjectPtr<UWorld> Coming;
	bool HasThen() const { return static_cast<bool>(Then); }
	void RunThen(UA9MenuSubsystem& Menu);
	FString TakePin() { FString P = Pin; Pin.Reset(); return P; }

private:
	bool Open(const TCHAR* Map, bool bBlack = true);
	TFunction<void(UA9MenuSubsystem&)> Then;
	FString Pin;
};
