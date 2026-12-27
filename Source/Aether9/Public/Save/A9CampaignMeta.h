// A9CampaignMeta.h
// Kariyerin künyesi: yuva ekranında görünen ad, bölüm, yer, süre, üs özeti ve küçük resim. İlerlemenin kendisi burada değildir.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "A9CampaignMeta.generated.h"

UCLASS()
class AETHER9_API UA9CampaignMeta : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() FString Name;
	UPROPERTY() FDateTime Created = FDateTime(0);
	UPROPERTY() FDateTime Saved = FDateTime(0);
	UPROPERTY() double PlaySeconds = 0.0;
	UPROPERTY() FString Chapter;
	UPROPERTY() FString Place;
	UPROPERTY() FString Craft;
	UPROPERTY() FString Base;
	/** Kariyer basamakları. */
	UPROPERTY() int32 Done = 0;
	UPROPERTY() int32 Total = 0;
	UPROPERTY() FString Game;
	/** Evden mektuplar: okunanlar, bit başına bir (A9Letters sırası). */
	UPROPERTY() int32 LettersRead = 0;
	/** MAY yakıt şirketinin defteri (A9ExpeditionCompany.cpp): ilk sayı biçim numarası. */
	UPROPERTY() TArray<double> Company;
	/** 320 px JPEG. */
	UPROPERTY() TArray<uint8> Picture;

	static FString GameVersion();
	FString PlayText() const;
};
