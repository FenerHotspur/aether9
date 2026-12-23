// A9Health.h
// Astronot sağlığı ve radyasyon: kurallar (dünyadan bağımsız, kaynaklar ve sınırlar Documentation/HEALTH_AND_RADIATION.md).
// Emilen doz (mGy), doz eşdeğeri (mSv) ve Güneş fırtınasında kan yapıcı organ dozu (mGy-Eq) ayrı tutulur, toplanmaz.
#pragma once

#include "CoreMinimal.h"
#include "A9Health.generated.h"

/** Kişinin bulunduğu yer: kalkan ve çekim. */
enum class EA9Place : uint8 { Earth, LowOrbit, DeepSpace, MoonOutside, MoonLander, MoonBase, MarsSurface, Count };

USTRUCT()
struct AETHER9_API FA9Body
{
	GENERATED_BODY()
	/** Uçuş öncesine göre yüzde kayıp: kalça kemiği, bacak kas gücü, oksijen kapasitesi, kan plazması. */
	UPROPERTY() float Bone = 0.f;
	UPROPERTY() float Muscle = 0.f;
	UPROPERTY() float Fitness = 0.f;
	UPROPERTY() float Plasma = 0.f;
	/** Birikmiş uyku açığı, saat (en çok 40). */
	UPROPERTY() float SleepDebt = 0.f;
	/** Galaktik ışınlar ve kuşaklar: kariyer boyunca. */
	UPROPERTY() float AbsorbedMGy = 0.f;
	UPROPERTY() float EquivalentMSv = 0.f;
	/** Güneş fırtınaları: kan yapıcı organ dozu; kariyer ve son fırtına. */
	UPROPERTY() float StormMGyEq = 0.f;
	UPROPERTY() float LastStormMGyEq = 0.f;
	UPROPERTY() float SpaceDays = 0.f;
};

USTRUCT()
struct AETHER9_API FA9HealthRecord
{
	GENERATED_BODY()
	/** 0 oyuncu, 1 Mira, 2 Tomas, 3 Ines. */
	UPROPERTY() TArray<FA9Body> Crew;
	/** Günlük egzersiz, yarım saat adımı (0-5); uyku için ayrılan saat. */
	UPROPERTY() uint8 ExerciseHalfHours = 4;
	UPROPERTY() uint8 SleepHours = 8;
	/** Spor odasında bugün gerçekten yapılan, saat; DoneDay o günün sayısı (yerel tarih, J2000). Plandan fazlaysa o geçerlidir. */
	UPROPERTY() float DoneToday = 0.f;
	UPROPERTY() int32 DoneDay = 0;
	/** Süren fırtınanın kimliği ve oyuncuya haber verilen aşama. */
	UPROPERTY() int32 StormId = -1;
	UPROPERTY() uint8 StormTold = 0;
};

namespace A9Health
{
	constexpr int32 People = 4;
	// ---- NASA-STD-3001: kariyer etkin doz sınırı ve tek fırtına sınırı
	constexpr float CareerMSv = 600.f, StormLimitMSv = 250.f;

	struct FPlace { float Gravity, MGyDay, MSvDay, Shield; };     // g; mGy/gün; mSv/gün; fırtınaya karşı g/cm2
	AETHER9_API const FPlace& Place(EA9Place P);
	/** Ağustos 1972 sınıfı bir fırtınanın bu kalkan ardında kan yapıcı organlara vereceği toplam, mGy-Eq. */
	AETHER9_API float Storm1972(float ShieldGcm2);

	struct FStorm { int32 Id = -1; double Start = 0.0; float Size = 0.f; };    // Start: parlamanın görüldüğü gün (J2000); Size: 1 = Ağustos 1972
	/** Verilen günde süren ya da sıradaki fırtına. Tarihten türetilir: aynı gün her kampanyada aynıdır. */
	AETHER9_API FStorm StormAt(double Days);
	/** Parlamadan bu kadar saat sonra toplam dozun ne kadarı alınmıştır, 0..1. */
	AETHER9_API float StormShare(float Hours);
	constexpr float StormHours = 48.f;
	/** Yalnız sınama kaydı: bu günde bu büyüklükte fırtına. Boy 0 = kaldır. */
	AETHER9_API void ForceStorm(double Start, float Size);
	/** Bu fırtına bu kalkan ardında toplam ne kadar verir, mGy-Eq. */
	AETHER9_API float StormTotal(const FStorm& S, float ShieldGcm2);

	AETHER9_API void Init(FA9HealthRecord& H);
	/** Bir kişiyi bu yerde Hours saat ilerletir (egzersiz saat/gün, uykuya ayrılan saat). */
	AETHER9_API void Live(FA9Body& B, EA9Place P, float Hours, float ExerciseH, float SleepH);
	/** Radyasyon kuşaklarından bir geçiş. */
	AETHER9_API void Belts(FA9Body& B);
	/** Fırtınadan alınan doz: A'dan B'ye geçen saatler arasında. */
	AETHER9_API void Storm(FA9Body& B, const FStorm& S, float FromH, float ToH, float ShieldGcm2);
	/** İş hızı, 0,6..1: uyku açığı ve kondisyon. */
	AETHER9_API float WorkRate(const FA9Body& B);
	/** Yerçekimine dönüşte ayakta baygınlık riski yüksek mi (plazma kaybı). */
	AETHER9_API bool FaintRisk(const FA9Body& B);
	AETHER9_API const TCHAR* Advice(const FA9Body& B, float ExerciseH, float SleepH);
	AETHER9_API bool SelfTest(FString& Out);
}
