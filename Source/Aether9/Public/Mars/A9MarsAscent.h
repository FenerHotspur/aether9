// A9MarsAscent.h - Mars kalkış aracı: önden iner, oksijenini yerde yapar, mürettebatı ITV-01'e geri götürür. Dünyadan bağımsız, sınanabilir.
// Kütleler ve itki: Polsgrove ve ark. 2017 (NTRS 20170003391): kalkışta 42,9 t; kabin 4,2 t; oksijen 25,0 t; metan 7,9 t; 300 ve 100 kN; iki kademe.
// Varsayım (kaynakta yok, burada seçildi): kuru kütlenin ve yakıtın kademelere bölünmesi, 360 sn özgül itki, 16 m² ve sürükleme katsayısı 1.
#pragma once

#include "CoreMinimal.h"
#include "A9MarsAscent.generated.h"

USTRUCT()
struct AETHER9_API FA9AscentRecord
{
	GENERATED_BODY()
	/** 0 yok, 1 yolda, 2 yerde dolduruyor, 3 hazır, 4 kullanıldı. */
	UPROPERTY() uint8 State = 0;
	UPROPERTY() float OxygenKg = 0.f;
	UPROPERTY() float Hours = 0.f;
	UPROPERTY() bool bRadio = false;
};

namespace A9Ascent
{
	constexpr double Cabin = 4200.0, Oxygen = 25000.0, Methane = 7900.0, Dry1 = 3600.0, Dry2 = 2200.0, Fuel1 = 22000.0;
	constexpr double Thrust1 = 300000.0, Thrust2 = 100000.0, Isp = 360.0;
	constexpr double Radius = 3389500.0, Mu = 4.2828e13;
	/** CO2'den oksijen: kuramsal alt sınır yaklaşık 4,9 kWh/kg (283 kJ/mol). Sistem değeri varsayımdır. */
	constexpr float KwhPerKg = 12.f, PlantKw = 25.f, TripHours = 210.f * 24.f;

	/** Bir saatlik üretim, kg. Tesis 25 kW'tan fazlasını kullanamaz. */
	AETHER9_API float MakePerHour(float Kw);
	AETHER9_API void Send(FA9AscentRecord& R);
	AETHER9_API FString Tick(FA9AscentRecord& R, float Hours, float Kw);
	/** Mürettebat inebilir mi; boş = evet. Dönüş yolu hazır olmadan inilmez. */
	AETHER9_API FString CannotLand(const FA9AscentRecord& R);

	struct FFlight
	{
		double Up = 0.0, Out = 239.0, R = Radius, Mass = 0.0, Fuel = 0.0, T = 0.0;     // m/s, m/s (yatay, ataletsel), m, kg, kg, sn
		int32 Stage = 1;
		bool bCut = false;                    // tepe noktası hedefe ulaştı, motor sustu
		double Height() const { return R - Radius; }
	};
	AETHER9_API FFlight Begin(double OxygenKg = Oxygen);
	AETHER9_API void Step(FFlight& F, double Dt, double TopKm = 250.0);
	/** Dikeyden yatış, derece (90 = dik). */
	AETHER9_API double PitchAt(double T, double Height);
	/** Motor sustuktan sonra 250 km çemberine ve ITV-01'in bir sollük yörüngesine çıkınca kalan yakıt, kg; eksi = yetmedi. */
	AETHER9_API double Left(const FFlight& F, double ParkKm = 33800.0);
	AETHER9_API bool SelfTest(FString& Out);
}
