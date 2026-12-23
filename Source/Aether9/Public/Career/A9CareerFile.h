// A9CareerFile.h
// Personel dosyasının kalıcı kısmı: ad, sınavlar, verilen belgeler, tulum ve özel armalar. Uçuş günlüğünün
// (UA9FlightLogSave) içindedir; ayrı kayıt sistemi yoktur. Uçuş sonuçları burada tekrar edilmez. Alanlar yalnız eklenir.
#pragma once

#include "CoreMinimal.h"
#include "Crew/A9CrewFile.h"
#include "A9CareerFile.generated.h"

/** Kazanılan bir belge, rozet, madalya ya da arma. */
USTRUCT()
struct AETHER9_API FA9CareerStamp
{
	GENERATED_BODY()
	UPROPERTY() FString Id;
	UPROPERTY() FDateTime When = FDateTime(0);
	/** Belgeler ve madalyalar oyuncu imzalayınca geçerli olur. Armalar kazanıldığı anda. */
	UPROPERTY() bool bSigned = false;
};

/** Atölyede tasarlanan arma. */
USTRUCT()
struct AETHER9_API FA9CustomPatch
{
	GENERATED_BODY()
	UPROPERTY() uint8 Shape = 0;
	UPROPERTY() uint8 Cloth = 0;
	UPROPERTY() uint8 Border = 1;
	UPROPERTY() uint8 Symbol = 0;
	UPROPERTY() uint8 Ink = 2;
	UPROPERTY() FString Motto;
};

USTRUCT()
struct AETHER9_API FA9CareerFile
{
	GENERATED_BODY()
	UPROPERTY() FString Name;
	UPROPERTY() FDateTime Entered = FDateTime(0);
	/** Geçilen yazılı sınavlar, bit başına bir. */
	UPROPERTY() int32 Papers = 0;
	UPROPERTY() int32 PaperTries = 0;
	UPROPERTY() TArray<FA9CareerStamp> Stamps;
	/** Tulum yerleri: 0 sağ göğüs, 1 sol göğüs, 2 sağ kol, 3 sol kol, 4 metal rozet. */
	UPROPERTY() TArray<FString> Worn;
	UPROPERTY() uint8 SuitColor = 0;
	UPROPERTY() TArray<FA9CustomPatch> Custom;
	/** Bilgi arşivi: okunan sayfa -> okunduğu gün açık olan paragraf sayısı. */
	UPROPERTY() TMap<FString, uint8> Codex;
	/** Mürettebat merkezi: asıl ve yedek ekip (A9Crew). */
	UPROPERTY() FA9CrewFile Crew;
	/** Başvuru formu: dolduruldu ya da atlandı; ülke ve geçmiş (0 yok, 1 test pilotu, 2 mühendis, 3 bilim insanı). */
	UPROPERTY() bool bJoined = false;
	UPROPERTY() bool bGreeted = false;
	UPROPERTY() FString Country;
	UPROPERTY() uint8 Past = 0;
};
