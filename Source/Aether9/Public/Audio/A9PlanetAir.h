// A9PlanetAir.h
// Sesin gezegene göre yolu (sahibin 25 Aralık 2026 ses paketi). Ay'da hava yok: dışarıdan ses gelmez, yalnız gövdeden iletilen titreşim.
// Dünya 343 m/s. Mars: Perseverance ölçümü, 240 Hz altında yaklaşık 240 m/s, üstünde yaklaşık 250 m/s (Maurice ve ark., Nature 605, 2022). Paketteki 206 m/s kullanılmadı.
#pragma once

#include "CoreMinimal.h"

namespace A9PlanetAir
{
	enum class EWorld : uint8 { Earth, Mars, Vacuum };

	inline double SoundSpeed(EWorld W, double Hz = 500.0) { return W == EWorld::Earth ? 343.0 : W == EWorld::Mars ? (Hz < 240.0 ? 240.0 : 250.0) : 0.0; }

	/** Işık görüldükten kaç saniye sonra duyulur; havasız yerde hiç: -1. */
	inline double Delay(EWorld W, double Meters, double Hz = 500.0) { const double C = SoundSpeed(W, Hz); return C > 0.0 ? FMath::Max(0.0, Meters) / C : -1.0; }

	/** Kulağa ulaşan en yüksek ses, Hz. Karbondioksit tiz sesi birkaç metrede yutar; 2400 Hz ve karekök düşüşü seçilmiş değerlerdir, ölçüm değildir. */
	inline float Ceiling(EWorld W, double Meters)
	{
		if (W == EWorld::Earth) { return 18000.f; }
		if (W == EWorld::Vacuum) { return 180.f; }
		return static_cast<float>(FMath::Max(350.0, 2400.0 * FMath::Sqrt(4.0 / FMath::Max(4.0, Meters))));
	}
}
