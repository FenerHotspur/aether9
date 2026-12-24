// A9DroneRecord.h
#pragma once

#include "CoreMinimal.h"
#include "A9DroneRecord.generated.h"

/** Oyuncunun kaydı: uçuşlar ve incelenen yerler. */
USTRUCT()
struct FA9DroneRecord
{
	GENERATED_BODY()
	UPROPERTY() int32 Flights = 0;
	UPROPERTY() float Hours = 0.f;
	UPROPERTY() int32 Shots = 0;
	UPROPERTY() int32 Lost = 0;
	/** İncelenen noktalar, bit: Ay 0-2, Mars 8-10. */
	UPROPERTY() int32 Seen = 0;
	UPROPERTY() float Harm[8] = {};
};
