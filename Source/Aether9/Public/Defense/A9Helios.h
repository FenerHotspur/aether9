// A9Helios.h
// HELIOS-9 (sahibin 25 Aralık 2026 tarihli görevi): Güneş'e yaklaşan insansız sondanın kuralları. Sahne ve arayüz yoktur. Belge: Documentation/HELIOS_9.md
#pragma once

#include "CoreMinimal.h"

namespace A9Helios
{
	constexpr double SunMu = 1.32712e20, SunRadius = 6.957e8, Au = 1.496e11;      // m3/s2, m, m

	/** Güneş'e göre hız, m/s (elips: en yakın ve en uzak nokta, m). */
	AETHER9_API double SpeedAt(double R, double Near, double Far);
	/** Dünya'dakine göre ışınım katı ve Güneş'in görünen yarıçapı, derece. */
	AETHER9_API double Flux(double R);
	AETHER9_API double SunHalfAngle(double R);
	/** Kalkanın ön yüzünün denge sıcaklığı, C. Soğurma / yayma oranı ile. */
	AETHER9_API double FaceTemp(double R, double Ratio = 0.6);
	/** Kalkanın gölgesi: L m geride, eksenden Out m uzaktaki parçayı ışığa çıkaran açı hatası, derece. Güneş yakında geniş göründüğü için gölge daralır. */
	AETHER9_API double Tolerance(double R, double ShieldRadius, double Out, double L);

	/** Kalkanı doğrultan denetim: tekerlekler ışınım basıncının dönmesini yutar, doluncaya kadar; sonra yakıtla boşaltılır. */
	struct AETHER9_API FPointing
	{
		double Error = 0.0, Rate = 0.0;       // derece, derece/s
		double Stored = 0.0, Fuel = 6.0;      // Nms, kg
		bool bAuto = true;
		/** Dt en çok 1 s. */
		void Step(double Dt, double R);
		/** Tekerlekleri iticilerle boşaltır; harcanan yakıt, kg. */
		double Dump();
		static constexpr double Capacity = 4.0;
	};
	/** Veriyi indirme süresi, saat. */
	AETHER9_API double DownlinkHours(double Gigabits, double Kbps);
	AETHER9_API bool SelfTest(FString& Out);
}
