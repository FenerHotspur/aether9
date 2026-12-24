// A9MarsSite.h
// Mars'taki robot sahası: insan yokken çalışan kazıcı, taşıyıcı, tesis, drone ve bakım aracı. Dünyadan bağımsız kurallar; üs saatiyle ilerler.
// Kaynak ve sadeleştirmeler: Documentation/REALISM_REGISTER.md "Mars robot site".
#pragma once

#include "CoreMinimal.h"
#include "Mars/A9MarsAscent.h"
#include "A9MarsSite.generated.h"

USTRUCT()
struct FA9MarsMachine
{
	GENERATED_BODY()
	UPROPERTY() uint8 State = 0;             // A9MarsSite::EState
	UPROPERTY() float Charge = 1.f;          // 0..1
	UPROPERTY() float Wear = 0.f;            // 0..1; 1 = bozulur
	UPROPERTY() float Left = 0.f;            // bu işten kalan saat
	UPROPERTY() float Load = 0.f;            // ton
	UPROPERTY() float Hours = 0.f;           // toplam çalışma
	UPROPERTY() bool bStopped = false;       // oyuncu durdurdu
};

USTRUCT()
struct FA9MarsSiteRecord
{
	GENERATED_BODY()
	UPROPERTY() bool bActive = false;
	UPROPERTY() double Hours = 0.0;
	UPROPERTY() TArray<FA9MarsMachine> Machines;
	UPROPERTY() float BatteryKwh = 150.f;
	UPROPERTY() float PanelDust = 0.05f;     // 0..1 kayıp
	UPROPERTY() float Tau = 0.5f;            // havadaki tozun optik derinliği
	UPROPERTY() bool bStorm = false;
	UPROPERTY() bool bFront = false;         // cephe ufukta
	/** Yığınlar, ton: çukurun yanında, tesisin önünde; işlenen; kazılan. */
	UPROPERTY() float PitT = 0.f;
	UPROPERTY() float HopperT = 0.f;
	UPROPERTY() float DoneT = 0.f;
	UPROPERTY() float DugT = 0.f;
	UPROPERTY() float WaterKg = 0.f;
	UPROPERTY() float Parts = 6.f;
	/** Dünya'dan yola çıkan parça: kalan saat, -1 yok. */
	UPROPERTY() float Supply = -1.f;
	UPROPERTY() float Science = 0.f;
	UPROPERTY() int32 Flights = 0;
	UPROPERTY() int32 Repairs = 0;
	UPROPERTY() int32 Storms = 0;
	/** Mürettebatın dönüş aracı: önden gelir, oksijenini burada yapar (A9Ascent). */
	UPROPERTY() FA9AscentRecord Ascent;
	/** Kaydedilmez, her adımda araştırmadan gelir: daha gönderilmemiş makineler (bit), birlikte çalışmanın hızı. */
	int32 Away = 0;
	float Together = 1.f;
};

namespace A9MarsSite
{
	enum EMachine : int32 { Digger, Hauler, Plant, Drone, Mender, Count };
	enum EState : uint8 { Idle, Working, Charging, Sheltering, Broken, Mended, Stopped };
	constexpr float ReactorKw = 40.f, ArrayKw = 12.f, BatteryMax = 300.f, PlantKw = 25.f, PlantTph = 0.25f, DigTph = 0.9f, WaterShare = 0.02f, HaulT = 1.5f, SupplyHours = 5040.f;

	AETHER9_API const TCHAR* Name(int32 K);
	AETHER9_API const TCHAR* StateText(uint8 S);
	AETHER9_API void Init(FA9MarsSiteRecord& R);
	/** Fırtına takvimi saatten hesaplanır, kura yoktur. Dönüş: optik derinlik. */
	AETHER9_API float TauAt(double Hours);
	/** Yaklaşan toz cephesinin uzaklığı, km; -1: ufukta yok. Yön: derece. */
	AETHER9_API double FrontKm(double Hours, double* Heading = nullptr);
	/** Cephenin ufuktan görünen yüksekliği, radyan (8 km yüksek, gezegenin eğriliği düşülür). */
	AETHER9_API double FrontHeight(double Km);
	AETHER9_API float PowerMade(const FA9MarsSiteRecord& R);
	AETHER9_API void Tick(FA9MarsSiteRecord& R, float Hours, TArray<FString>& Out);
	AETHER9_API bool SelfTest(FString& Out);
}
