// A9Defense.h
// Gezegen savunması (sahibin 25 Aralık 2026 tarihli dört görevi): kuralların hesabı. Sahne ve arayüz yoktur. Kaynaklar: Documentation/PLANETARY_DEFENSE.md
// Olaylar 2029'da geçer ve kurgudur; fizik gerçektir. Hiçbir sonuç zarla verilmez: ölçümün hatası oyuncunun ne kadar ve nasıl ölçtüğünden gelir.
#pragma once

#include "CoreMinimal.h"

namespace A9Defense
{
	/** Asteroidin gerçek hali; oyuncu yalnız ölçtüğünü görür. */
	struct AETHER9_API FBody { double DiameterM = 180.0, DensityKgM3 = 1400.0, Beta = 3.6, Albedo = 0.05; };
	/** Oyuncunun bildiği: çapın, kütlenin ve yörüngenin belirsizliği (bir sigma, oran ya da km). */
	struct AETHER9_API FKnown { double Diameter = 0.45, Mass = 0.80, TrackKm = 9000.0; };

	AETHER9_API double MassKg(const FBody& B);
	/** Çarpıcının verdiği hız değişimi, m/s. Beta: fırlayan toprağın geri tepmesi (DART'ta yaklaşık 3,6). */
	AETHER9_API double Push(const FBody& B, double ImpactorKg, double SpeedMs);
	/** Yörünge boyunca kayma, km: üç kat hız değişimi çarpı süre. */
	AETHER9_API double DriftKm(double PushMs, double Days);
	/** Anahtar deliğine düşme olasılığı: tahminin çevresinde çan eğrisi. */
	AETHER9_API double KeyholeChance(double MissKm, double HalfWidthKm, double SigmaKm);
	/** Her gözlem gecesi yörünge hatasını azaltır; güneşe 25 dereceden yakın hedef ölçülemez. */
	AETHER9_API void Observe(FKnown& K, double Hours, double SunAngleDeg, double RangeKm);

	struct AETHER9_API FBurst { bool bBursts = false; double BreakKm = 0.0, BurstKm = 0.0, Kilotons = 0.0; };
	/** Atmosfere giren kayanın parçalanması ve patlaması (Collins, Melosh, Marcus 2005). */
	AETHER9_API FBurst Enter(double DiameterM, double DensityKgM3, double SpeedMs, double AngleDeg);
	/** Şok dalgasının yere varışı, s. Işık hemen gelir, ses bu kadar sonra: pencereden uzak durma süresi. */
	AETHER9_API double ShockDelay(double BurstKm, double GroundKm);
	/** Yerdeki aşırı basınç, kPa (havada patlama, yaklaşık). Pencere camı 1-3 kPa'da kırılır. */
	AETHER9_API double Overpressure(double Kilotons, double BurstKm, double GroundKm);
	/** Kuyruklu yıldıza konuş: yerçekimi (m/s2), kaçış hızı (m/s) ve zıplayan aracın geri düşme süresi (s; kaçarsa -1). Yuvarlak cisim. */
	AETHER9_API double Gravity(double RadiusM, double DensityKgM3);
	AETHER9_API double Escape(double RadiusM, double DensityKgM3);
	AETHER9_API double BounceSeconds(double RadiusM, double DensityKgM3, double UpMs);
	AETHER9_API bool SelfTest(FString& Out);
}
