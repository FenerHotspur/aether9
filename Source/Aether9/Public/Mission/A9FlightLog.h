// A9FlightLog.h
// Uçuş günlüğü: her inişin sonucu ayrı bir kayıt yuvasında (Aether9_FlightLog) tutulur, menüdeki FLIGHT RECORDS okur.
// Var olan Aether9_Legacy kaydına dokunmaz. Test pilotu uçuşları oyuncunun kayıtlarına karışmasın diye ayrı yuvaya yazılır.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "A9FlightLog.generated.h"

USTRUCT()
struct FA9FlightLogEntry
{
	GENERATED_BODY()

	UPROPERTY() FDateTime When = FDateTime(0);
	/** EA9LandingVerdict / EA9LandingReason sayısal değerleri. */
	UPROPERTY() uint8 Verdict = 0;
	UPROPERTY() uint8 Reason = 0;
	UPROPERTY() float VerticalSpeed = 0.f;     // m/s, aşağı eksi
	UPROPERTY() float HorizontalSpeed = 0.f;   // m/s
	UPROPERTY() float TiltDeg = 0.f;
	UPROPERTY() float FuelFraction = 0.f;
	UPROPERTY() bool bAssisted = true;
};

UCLASS()
class AETHER9_API UA9FlightLogSave : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() int32 Version = 1;
	/** En yeni sonda; en fazla 50 kayıt. */
	UPROPERTY() TArray<FA9FlightLogEntry> Entries;
};

namespace A9FlightLog
{
	/** Sonucu günlüğe ekler ve diske yazar. */
	AETHER9_API void Add(const FA9FlightLogEntry& Entry);
	/** Tüm kayıtlar (en yeni sonda). -A9TestKayit ile test yuvası okunur. */
	AETHER9_API TArray<FA9FlightLogEntry> Load();
}
