// A9Crossing.h : iki haritayı tek oyun yapan geçiş (sahibin isteği, 27 Aralık 2026 22:56: "birleştir oyunları").
// Oyun yeni Dünya haritasında, oyuncunun evinde yaşanır; uzay görevleri ana haritadadır. Harita değişince görev isteği burada bekler, öteki harita açılınca yerine getirilir.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "A9Crossing.generated.h"

class UA9MenuSubsystem;

UCLASS()
class AETHER9_API UA9Crossing : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	static UA9Crossing* Get(const UWorld* World);
	/** Yeni Dünya haritası pakette var mı ve açık mı (a9.YeniDunya). */
	static bool Ready();
	/** Yeni haritada, evde (kayıt varsa kalınan yerde) açar. Pin: "ev", "kasaba" ya da boş (kayıtlı yer). */
	bool ToEarth(const FString& InPin);
	/** Ana haritayı açar; oyun hazır olunca Then çalışır. */
	bool ToMain(TFunction<void(UA9MenuSubsystem&)> InThen);
	bool HasThen() const { return static_cast<bool>(Then); }
	void RunThen(UA9MenuSubsystem& Menu);
	FString TakePin() { FString P = Pin; Pin.Reset(); return P; }

private:
	bool Open(const TCHAR* Map);
	TFunction<void(UA9MenuSubsystem&)> Then;
	FString Pin;
};
