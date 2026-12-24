// A9TechRecord.h
// Araştırmanın kalıcı kaydı: üs kaydının içindedir, ayrı kayıt sistemi yoktur. Alanlar yalnız eklenir.
#pragma once

#include "CoreMinimal.h"
#include "A9TechRecord.generated.h"

USTRUCT()
struct FA9TechRecord
{
	GENERATED_BODY()
	/** Boş = eski kayıt: bugüne kadar açık olan her şey açık kalır. Dolu = kariyer 1960'larda başladı. Sıra: A9Tech::All. */
	UPROPERTY() TArray<uint8> State;         // A9Tech::EState
	UPROPERTY() TArray<float> Done;          // bu aşamada geçen saat
	/** Harcanabilir bilgi. Görevler ve üssün bilimi getirir. */
	UPROPERTY() float Data = 0.f;
	UPROPERTY() float SeenScience = 0.f;
	/** Öncelik dalı; -1 = seçilmedi. */
	UPROPERTY() int32 Priority = -1;
	/** Bulunmuş keşifler (A9Tech::EFind bitleri). */
	UPROPERTY() int32 Finds = 0;
	UPROPERTY() double AskedAt = -1000.0;
	UPROPERTY() TArray<FString> Log;
	/** Görev kimliği -> ödenen en iyi derece: aynı uçuş iki kez bilgi getirmez. */
	UPROPERTY() TMap<FString, uint8> Paid;
};
