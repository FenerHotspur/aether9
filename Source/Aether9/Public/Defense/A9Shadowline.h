// A9Shadowline.h
// SHADOWLINE-14, "Ebedî Gölge" (sahibin 25 Aralık 2026 tarihli görevi): karanlık kraterde kurtarma. Yalnız kurallar. Belge: Documentation/SHADOWLINE_14.md
#pragma once

#include "CoreMinimal.h"

namespace A9Shadow
{
	constexpr double G = 1.62, Sigma = 5.670e-8;

	/** Keşif aracının ısısı. Hava yoktur: araç ortama değil uzaya ışır; gövde yalıtımlı, teker motorları çıplaktır. */
	struct AETHER9_API FHeat
	{
		double BodyK = 293.0, HubK = 270.0, ChargeWh = 6000.0;
		/** Drive: sürüş gücü W, HubHeat: teker ısıtıcısı W, Sun: panele düşen güneş 0-1 (dudakta yatay gelir, panel dik tutulur). GroundK: çevre. */
		void Step(double Seconds, double DriveW, double HubHeatW, double Sun, double GroundK);
		/** Yağ koyulaştıkça motorun yuttuğu güç katı: 220 K üstünde 1, 180 K'de 3. */
		double Drag() const;
		static constexpr double Full = 6000.0;
	};
	/** Gevşek toprakta patinaj 0-1: eğim derece. 1 ise araç yerinde sayar. */
	AETHER9_API double Slip(double SlopeDeg);
	/** Yokuş aşağı duruş yolu, m; duramazsa -1. */
	AETHER9_API double StopM(double SpeedMs, double SlopeDeg);
	/** Dönüşte devrilme hızı, m/s: yarıçap, iz genişliği, ağırlık merkezi yüksekliği (m). Düşük yerçekiminde sınır düşer. */
	AETHER9_API double TipSpeed(double RadiusM, double TrackM, double HeightM);
	/** İki anten birbirini görüyor mu: aradaki zemin yükseklikleri (eşit aralıklı), anten boyları. */
	AETHER9_API bool Sees(const TArray<double>& Ground, double MastA, double MastB);
	AETHER9_API bool SelfTest(FString& Out);
}
