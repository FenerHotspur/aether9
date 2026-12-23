// A9CraftWear.h
// Arızaların nedeni: aracın zayıf parçası kullanıldıkça ısınır ya da aşınır, önce belirti verir, sonra bozulur.
// Kura yalnız "bu araçta hangi parça zayıf" sorusundadır; arızanın anını yük, sıcaklık ve pilotun davranışı belirler.
// Sıcaklık, yük ve ömür değerleri oyun modelidir. Tek ölçülmüş değer: Apollo 11'de buluşma radarı arayüzü bilgisayar
// zamanının yaklaşık %13'ünü çaldı (Eyles 2004, nasa.gov/history/alsj/a11/a11Eyles.html). Bkz. REALISM_REGISTER.md.
// Unreal'dan bağımsızdır; dışarıda da sınanır.
#pragma once

#include <cmath>
#include <cstdint>

namespace A9Wear
{
	enum : uint8_t { RadarSet = 1, Injector = 2, RadarLink = 4, Pump = 8 };
	enum class ERadar : uint8_t { Fine, Noisy, Cut };

	constexpr float RadarTau = 45.f, RadarSelfC = 25.f, RadarWeakC = 88.f, RadarNoisyC = 110.f, RadarCutC = 120.f, RadarBackC = 100.f;
	constexpr float LoadP63 = 0.80f, LoadP64 = 0.84f, LoadRadar = 0.02f, LoadMonitor = 0.03f, LoadStolen = 0.13f, AlarmSeconds = 6.f;
	constexpr float InjectorLife = 14.f, InjectorWeakLife = 5.f, PumpSeconds = 45.f;

	struct FLander
	{
		uint8_t Weak = 0;
		float RadarC = 45.f, Rough = 0.f, OverTime = 0.f, PumpTime = 0.f, Tilted = 0.f;
		ERadar Radar = ERadar::Fine;
	};

	/** Anten gövdeye bağlıdır: gövdenin ısısının bir bölümü ona geçer. Açık radar kendini de ısıtır; koruma kesince soğur ve kendiliğinden döner. */
	inline ERadar StepRadar(FLander& L, float Dt, bool bOn, float HullC)
	{
		const float To = 20.f + 0.25f * HullC + (bOn && L.Radar != ERadar::Cut ? ((L.Weak & RadarSet) ? RadarWeakC : RadarSelfC) : 0.f);
		L.RadarC += (To - L.RadarC) * (1.f - std::exp(-Dt / RadarTau));
		if (L.RadarC >= RadarCutC) { L.Radar = ERadar::Cut; }                                        // koruma keser
		else if (L.Radar == ERadar::Cut) { if (L.RadarC <= RadarBackC) { L.Radar = ERadar::Fine; } }
		else { L.Radar = L.RadarC >= RadarNoisyC ? ERadar::Noisy : ERadar::Fine; }
		return L.Radar;
	}
	/** Bilgisayarın bir turluk işi; 1'i aşarsa iş yetişmez. */
	inline float ComputerLoad(const FLander& L, int Program, bool bRadarUsed, bool bMonitor)
	{
		return (Program == 64 ? LoadP64 : LoadP63) + (bRadarUsed ? LoadRadar : 0.f) + (bMonitor ? LoadMonitor : 0.f) + ((L.Weak & RadarLink) ? LoadStolen : 0.f);
	}
	/** true: 1202. Yük azalınca sayaç geri iner; sürerse alarm yinelenir. */
	inline bool StepComputer(FLander& L, float Dt, float Load)
	{
		L.OverTime = Load > 1.f ? L.OverTime + Dt : std::fmax(0.f, L.OverTime - Dt);
		if (L.OverTime < AlarmSeconds) { return false; }
		L.OverTime = 0.f;
		return true;
	}
	/** Gaz kolunun sert ve sık oynatılması püskürtücüyü yıpratır. Dönüş: ömrün kullanılan oranı. */
	inline float StepInjector(FLander& L, float Dt, float RatePerSec, float HardRate)
	{
		if (RatePerSec > HardRate) { L.Rough += Dt * std::fmin(RatePerSec / HardRate, 4.f); }
		return L.Rough / ((L.Weak & Injector) ? InjectorWeakLife : InjectorLife);
	}
	/** Alçakta yana yatık araçta huzme uzaktaki tepelere bakar: 2 sn sürerse kilit bozulur, doğrulunca döner. */
	inline bool StepTilt(FLander& L, float Dt, float TiltDeg, float AltitudeM, float LowM)
	{
		L.Tilted = AltitudeM > 0.f && AltitudeM < LowM && TiltDeg > 22.f ? L.Tilted + Dt : 0.f;
		return L.Tilted > 2.f;
	}

	/** Yolculuk: kabin fanının yatağı. Aynı uçuş yinelenince aynı araçtır. */
	struct FTrip { float FanHours = 8.f, DriftHours = 14.f, DriftX = 17.f, DriftY = -12.f; };
	inline float Share(uint32_t Craft, uint32_t Part)
	{
		uint32_t H = (Craft + 1u) * 2654435761u ^ (Part + 7u) * 2246822519u;
		H ^= H >> 15; H *= 3266489917u; H ^= H >> 13;
		return static_cast<float>(H % 10007u) / 10006.f;
	}
	inline FTrip Trip(uint32_t Craft)
	{
		FTrip T;
		T.FanHours = 5.f + 7.f * Share(Craft, 1);                   // yatağın bu araçtaki ömrü
		T.DriftHours = 14.f + 4.f * Share(Craft, 2);                // cayro sapması anteni huzmeden çıkarır
		const float A = 6.2831853f * Share(Craft, 3);
		T.DriftX = 20.8f * std::cos(A); T.DriftY = 20.8f * std::sin(A);
		return T;
	}
}
