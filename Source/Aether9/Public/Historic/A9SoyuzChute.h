// A9SoyuzChute.h - Soyuz 1'in paraşüt zinciri (alternatif tarih). Kural: Komarov her zorlukta sağ iner; yanlış plan boş kapsülle yapılan denemede görülür.
// Belgeler: thespacereview.com 3226 ve 3229 (A. Siddiqi), russianspaceweb.com "Soyuz-1 investigation".
#pragma once

#include "CoreMinimal.h"

namespace A9Historic
{
	/**
	 * Kapak 9,5 km'de atılır. Küçük paraşüt 17 saniyede hızı yaklaşık 40 m/s'ye düşürür (belge), sonra 1000 m2'lik ana paraşütü çeker.
	 * Kabin deniz seviyesi basıncında, kabın içi 9,5 km basıncındadır; fark kabı sıkar: gereken çekiş = sürtünme * basınç farkı * temas alanı.
	 * Temas alanı ve sürtünme katsayısı belgede YOKTUR; yalnız belgelenen sonucu (sıkışma) verecek biçimde seçildi, varsayımdır.
	 */
	struct FSoyuzChute
	{
		enum EFix : uint8 { Cone = 1, Polish = 2, DrogueCut = 4, CleanBox = 8, Photos = 16 };
		static constexpr double MassKg = 2800.0, LidM = 9500.0, DrogueS = 17.0, DrogueMS = 40.0, MainM2 = 1000.0, ReserveM2 = 570.0;
		static constexpr double SafeMS = 10.0, Margin = 2.0, ReserveM = 5500.0;
		uint8 Plan = 0;
		bool bCrew = false;
		double T = 0.0, H = LidM, V = 200.0, Load = 1.0;
		double DrogueArea = 0.0, MainOpen = 0.0, ReserveOpen = 0.0;
		bool bStuck = false, bDrogueGone = false, bReserveOut = false, bDone = false;

		AETHER9_API void Begin(uint8 InPlan, bool bInCrew);
		/** bCut: oyuncu küçük paraşütü ayıran kolu çekiyor (yalnız DrogueCut planında vardır). */
		AETHER9_API void Step(double Dt, bool bCut);
		bool Passed() const { return bDone && FMath::Abs(V) <= SafeMS; }
		/** Newton. */
		AETHER9_API static double PullNeeded(uint8 InPlan);
		AETHER9_API static double PullGiven();
		AETHER9_API static double Density(double HeightM);
	};
	AETHER9_API bool SelfTestChute(FString& Out);
}
