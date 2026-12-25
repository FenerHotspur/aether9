// A9TransitRecord.h
// Ulaşım ağının kalıcı kaydı: Ay üssü kaydının (FA9BaseRecord) içindedir, ayrı kayıt sistemi yoktur. Alanlar yalnız eklenir.
#pragma once

#include "CoreMinimal.h"
#include "A9TransitRecord.generated.h"

/** Yolculuk defterinde bir satır. */
USTRUCT()
struct AETHER9_API FA9TripNote
{
	GENERATED_BODY()
	UPROPERTY() uint8 From = 0;              // A9Transit::EStop
	UPROPERTY() uint8 To = 0;
	UPROPERTY() uint8 Way = 0;               // A9TransitBook::EWay
	UPROPERTY() float Cargo = 0.f;           // kg
	UPROPERTY() float Days = 0.f;
	UPROPERTY() float FuelT = 0.f;           // ton, bütün yakıtlar
	UPROPERTY() float Price = 0.f;           // M
	UPROPERTY() double Day = 0.0;            // yola çıkış, J2000'den gün
};

USTRUCT()
struct AETHER9_API FA9TransitRecord
{
	GENERATED_BODY()
	/** Oyuncunun kendi uçtuğu parçalar, bit başına bir (A9TransitBook::Edge). */
	UPROPERTY() int32 Flown = 0;
	/** Defter: en yeni sonda, en çok 60. */
	UPROPERTY() TArray<FA9TripNote> Log;
	UPROPERTY() int32 Trips = 0;
	UPROPERTY() double Km = 0.0;
	/** Bütçe yetmediğinde kurumun karşıladığı yolculuklar. */
	UPROPERTY() int32 Helped = 0;
};
