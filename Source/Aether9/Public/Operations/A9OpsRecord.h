// A9OpsRecord.h
// Görev merkezinin kalıcı kaydı: Ay üssü kaydının (FA9BaseRecord) içindedir, ayrı kayıt sistemi yoktur.
#pragma once

#include "CoreMinimal.h"
#include "A9OpsRecord.generated.h"

/** Uçuş defterindeki bir satır. */
USTRUCT()
struct AETHER9_API FA9NavPlan
{
	GENERATED_BODY()
	UPROPERTY() uint8 Mission = 0;
	UPROPERTY() uint8 Mode = 0;              // 0 Explorer, 1 Flight Dynamics
	UPROPERTY() uint8 Grade = 0;
	UPROPERTY() float X0 = 0.f;
	UPROPERTY() float X1 = 0.f;
	UPROPERTY() float X2 = 0.f;
	UPROPERTY() float Days = 0.f;
	UPROPERTY() float Dv = 0.f;
	UPROPERTY() float Prop = 0.f;
	UPROPERTY() float AtHours = 0.f;         // üs saati
};

USTRUCT()
struct AETHER9_API FA9OpsRecord
{
	GENERATED_BODY()
	UPROPERTY() FVector At = FVector::ZeroVector;
	UPROPERTY() float Yaw = 0.f;
	/** Odanın fiziksel aşaması (0 = daha kurulmadı). */
	UPROPERTY() int32 Stage = 0;
	UPROPERTY() uint8 Mode = 0;
	/** Görev başına en iyi not: Explorer ve Flight Dynamics. */
	UPROPERTY() TArray<uint8> Best;
	UPROPERTY() TArray<uint8> BestFd;
	/** Defter: en yeni sonda, en çok 60. */
	UPROPERTY() TArray<FA9NavPlan> Log;
	/** Öğrenilen kavramlar, bit başına bir. */
	UPROPERTY() int32 Ideas = 0;
	UPROPERTY() int32 Tries = 0;
	/** Oyuncunun Ay rotası: kargo uçuşları bununla gider. 0 = standart 74 saat. */
	UPROPERTY() float CargoDays = 0.f;
};
