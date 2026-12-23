// A9FarSide.h
// DARK HORIZON seferinin kuralları (dünyadan bağımsız): Dünya'nın Ay'ın arkasında kalması, röle bağlantısı, sismik kaynak bulma, dönüş yükü.
// Yer: gerçek Güney Kutbu-Aitken havzası, Apollo havzasının güney kıyısı (42.6 G, 153.9 B). Sefer, gömülü yapı ve bulgular Aether9'un kurgusudur; hiçbir gerçek ölçüm iddiası yoktur.
#pragma once

#include "CoreMinimal.h"
#include "A9FarSide.generated.h"

/** Seferin kaydı: sefer kaydının içinde saklanır (ayrı kayıt sistemi yoktur). */
USTRUCT()
struct AETHER9_API FA9FarSideRecord
{
	GENERATED_BODY()
	/** Röle uydusu bırakıldı. */
	UPROPERTY() bool bRelay = false;
	/** Yüzey anteni kuruldu; açısı (derece). */
	UPROPERTY() bool bAntenna = false;
	UPROPERTY() float AntennaAz = 0.f;
	UPROPERTY() float AntennaEl = 20.f;
	/** Kurulan bilim donanımı: bit başına A9FarSide::EKit. */
	UPROPERTY() int32 Kits = 0;
	/** Sismometreler: X, Y (dünya cm), Z = ölçülen uzaklık (m). */
	UPROPERTY() TArray<FVector> Seismos;
	/** Kaynak yerinde görüldü. */
	UPROPERTY() bool bSource = false;
	/** Toplananlar: bit başına Cargo() sırası. */
	UPROPERTY() int32 Collected = 0;
	/** Eve götürmek için seçilenler. */
	UPROPERTY() int32 Loaded = 0;
	UPROPERTY() bool bPacked = false;
	/** Yer'e gönderilen ve bekleyen veri, MB. */
	UPROPERTY() float SentMb = 0.f;
	UPROPERTY() float WaitingMb = 0.f;
};

struct FA9FarCargo
{
	const TCHAR* Name;
	const TCHAR* What;
	float Kg;
	int32 Science;
};

namespace A9FarSide
{
	enum EKit : int32 { Power = 1, Shelter = 2, Telescope1 = 4, Telescope2 = 8, Telescope3 = 16, Storage = 32, Drill = 64 };
	constexpr double MoonRadiusKm = 1737.4;
	constexpr double SiteLat = -42.56, SiteLon = 206.11;
	constexpr float CapacityKg = 45.f;
	constexpr int32 SeismoCount = 3;
	/** İki sismometre arası en az bu kadar olmalı, m. */
	constexpr double SeismoSpacing = 110.0;

	/** Uydunun Dünya'yı görmesi: 1 tam, 0 Ay'ın arkasında. Unit = Ay merkezinden gemiye, EarthDir = Ay'dan Dünya'ya birim yön. */
	AETHER9_API double EarthSignal(const FVector& ShipKm, const FVector& EarthDir);
	/** Rölenin yüzeyden görünen yönü; hale yörüngesi yüzünden yavaşça gezer. Az: kuzeyden doğuya. */
	AETHER9_API void RelayLook(double Hours, double& OutAzDeg, double& OutElDeg);
	/** Anten açısına göre bağlantı, 0..1. */
	AETHER9_API double LinkQuality(double AzDeg, double ElDeg, double Hours);
	/** Bağlantı hızı, MB/dk. */
	AETHER9_API double DataRate(double Quality);

	/** Sismometrenin P ve S dalgası farkından bulduğu uzaklık, m (tohumlu ölçüm hatasıyla). */
	AETHER9_API double MeasuredRange(const FVector2D& AtM, const FVector2D& SourceM, int32 Index);
	/** P-S gecikmesi, s. */
	AETHER9_API double Delay(double RangeM);
	/** Üç uzaklıktan yer (en küçük kareler). false = ölçümler yetersiz ya da aynı hizada. */
	AETHER9_API bool Locate(const TArray<FVector>& Seismos, FVector2D& OutM, double& OutErrorM);

	AETHER9_API const TArray<FA9FarCargo>& Cargo();
	AETHER9_API float LoadKg(int32 Bits);
	AETHER9_API int32 Science(int32 Bits);
	/** 0..100: götürülen bilim, gönderilen veri, kurulan donanım, bulunan kaynak. */
	AETHER9_API int32 Score(const FA9FarSideRecord& R);
	AETHER9_API bool SelfTest(FString& OutText);
}
