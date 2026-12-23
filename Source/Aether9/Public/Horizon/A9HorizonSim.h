// A9HorizonSim.h
// DARK HORIZON (Ay'ın uzak yüzü) ve ARES GATE (Ay'dan Mars'a) programlarının kuralları; dünyadan bağımsız.
// Şartlar anlatı listesi değildir: her biri üssün, istasyonun ve uçuşların kalıcı kaydından okunur.
#pragma once

#include "CoreMinimal.h"
#include "A9HorizonSim.generated.h"

struct FA9LunarMemoryRecord;

USTRUCT()
struct AETHER9_API FA9HorizonRecord
{
	GENERATED_BODY()
	/** On şart bir kez hep birlikte tutunca verilir; sonra geri alınmaz. */
	UPROPERTY() bool bAuthorized = false;
	/** "AUTHORIZED" brifingi oyuncuya gösterildi. */
	UPROPERTY() bool bBriefed = false;
	UPROPERTY() int32 Flown = 0;
	UPROPERTY() int32 BestScience = 0;
};

/** Bir program şartı: ad, şu anki durum, 0..1 ilerleme. */
struct FA9Requirement
{
	FString Name;
	FString Now;
	float Progress = 0.f;
	bool bMet = false;
};

/** Ares Gate basamağı. */
struct FA9AresStep
{
	const TCHAR* Name = TEXT("");
	FString Now;
	bool bDone = false;
	/** Oyunda henüz yapılamayan basamak: COMING SOON. */
	bool bFuture = false;
};

namespace A9Horizon
{
	/** Kargo kalemleri (A9Base::Items sırası). */
	constexpr int32 RelayItem = 15, ScienceItem = 16, CampItem = 17;
	constexpr float RelayHours = 8.f, ScienceHours = 12.f;
	constexpr int32 Count = 10;
	/** Ares Gate: ilk motor oksijeni deposu. */
	constexpr float LoxGoalKg = 250.f;
	/** Seferin kendisi oyunda mı. 23 Aralık 2026: yüzeyden kenetlenmeye kadar editörde test pilotuyla baştan sona uçuldu (94 puan). */
	constexpr bool bPlayable = true;
	/** bPlayable; ayrıca yalnız sınama kaydıyla (-A9TestKayit) uçulabilir. */
	AETHER9_API bool IsPlayable();

	AETHER9_API void Requirements(const FA9LunarMemoryRecord& M, TArray<FA9Requirement>& Out);
	AETHER9_API int32 Met(const FA9LunarMemoryRecord& M);
	/** Şartlar ilk kez tamamlandıysa yetki verir (true: şimdi verildi). */
	AETHER9_API bool Authorize(FA9LunarMemoryRecord& M);
	AETHER9_API void Ares(const FA9LunarMemoryRecord& M, TArray<FA9AresStep>& Out);
	/** Yalnız sınama: on şartı da tutan kayıt. Oyuncunun kaydına uygulanmaz (a9.Ufuk, -A9TestKayit). */
	AETHER9_API void FillForTest(FA9LunarMemoryRecord& M);
	/** Boş kayıt kapalı, tam kayıt açık; tek şart bile eksikse kapalı kalır. */
	AETHER9_API bool SelfTest(FString& OutText);
}
