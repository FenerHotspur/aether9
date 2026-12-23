// A9CrewFile.h
// Mürettebat atamasının kalıcı kısmı. FA9CareerFile'ın içindedir (uçuş günlüğü kaydı); ayrı kayıt sistemi yoktur. Alanlar yalnız eklenir.
#pragma once

#include "CoreMinimal.h"
#include "A9CrewFile.generated.h"

USTRUCT()
struct AETHER9_API FA9CrewFile
{
	GENERATED_BODY()
	/** Altı görev yeri: A9Crew::People() sırası, boşsa -1. Bir kişi en çok iki görevi üstlenir. */
	UPROPERTY() TArray<int32> Prime;
	UPROPERTY() TArray<int32> Backup;
	/** Oyuncunun imzaladığı gün; ekip değişince silinir. */
	UPROPERTY() FDateTime Signed = FDateTime(0);
};
