// A9FlightLog.h
// Uçuş günlüğü: her inişin sonucu kariyerin "Career" bölümünde (A9SaveStore) tutulur, menüdeki FLIGHT RECORDS okur.
// Var olan Aether9_Legacy kaydına dokunmaz. Test pilotu uçuşları oyuncunun kayıtlarına karışmasın diye ayrı yuvaya yazılır.

#pragma once

#include "CoreMinimal.h"
#include "Career/A9CareerFile.h"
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
	/** 0 = Ay inişi, 1 = Dünya'ya dönüş (HorizontalSpeed = tepe g, Reason = EA9ReentryFate). */
	UPROPERTY() uint8 Mission = 0;
};

UCLASS()
class AETHER9_API UA9FlightLogSave : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() int32 Version = 1;
	/** En yeni sonda; en fazla 50 kayıt. */
	UPROPERTY() TArray<FA9FlightLogEntry> Entries;
	/** Görev kimliği -> en iyi derece (1..3). Kayıt sayısı sınırından etkilenmez. */
	UPROPERTY() TMap<FString, uint8> Best;
	UPROPERTY() TArray<FString> Qualifications;
	/** Kalıcı istatistikler: sayaçlar ve rekorlar. Eski kayıtlarda boştur. */
	UPROPERTY() TMap<FString, float> Stats;
	/** MAY'ın boyası, sıkıştırılmış (A9ExpeditionPaint.cpp). Boşsa araç babadan kaldığı gibidir. */
	UPROPERTY() TArray<uint8> MayPaint;
	/** Personel dosyası: ad, belgeler, tulum (A9Career). */
	UPROPERTY() FA9CareerFile File;
};

namespace A9FlightLog
{
	/** Sonucu günlüğe ekler ve diske yazar. */
	AETHER9_API void Add(const FA9FlightLogEntry& Entry);
	/** Tüm kayıtlar (en yeni sonda). -A9TestKayit ile test yuvası okunur. */
	AETHER9_API TArray<FA9FlightLogEntry> Load();
	AETHER9_API void SetBest(const FString& MissionId, int32 Grade);
	AETHER9_API int32 GetBest(const FString& MissionId);
	/** Yeni ise ekler ve true döner. */
	AETHER9_API bool AddQualification(const FString& Id);
	AETHER9_API TArray<FString> GetQualifications();
	/** Sayaca ekler. */
	AETHER9_API void AddStat(const FString& Name, float Amount = 1.f);
	/** Rekor: bLower ise küçük olan, değilse büyük olan kalır. */
	AETHER9_API void SetRecord(const FString& Name, float Value, bool bLower);
	/** Yoksa -1. */
	AETHER9_API float GetStat(const FString& Name);
	AETHER9_API TArray<uint8> GetPaint();
	AETHER9_API void SetPaint(const TArray<uint8>& Data);
}
