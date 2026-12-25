// A9ApolloFire.h - Apollo 1 (alternatif tarih): kabin yangını, basınç ve kapak. Kural: üç adam her zorlukta sağ çıkar; yangın denemesi boş kabinde yapılır (NASA'nın sonradan yaptığı gibi).
// Belgeler: Apollo 204 Review Board (desc.html, find.html), Apollo News Reference CSM "Safety" (s. 235-238).
#pragma once

#include "CoreMinimal.h"

namespace A9Historic
{
	/**
	 * Belgelenen eğri: 23:30:55 başlangıç, 23:31:11 basınç artışı ilk kez ölçülür, 23:31:16'da 17 psia'yı geçer, 23:31:19'da en az 29 psia ile gövde yırtılır.
	 * Üstel büyüme bu dört noktaya uyar: artış = 0,30 psi * exp((t/Yavaş - 16) / 2,15).
	 * Yavaş: havanın ve malzemenin yangını yavaşlatma oranı. Bu iki oran belgede YOKTUR, varsayımdır.
	 */
	struct FApolloFire
	{
		enum EFix : uint8 { Air = 1, Hatch = 2, Materials = 4, Wiring = 8, Extinguisher = 16 };
		static constexpr double StartPsi = 16.7, RupturePsi = 29.0, Tau = 2.15, SeenS = 9.7;
		static constexpr double NewHatchS = 7.0, OldHatchS = 90.0, LeaveS = 20.0, SafeRisePsi = 0.5, StuckPsi = 0.25;
		uint8 Plan = 0;
		bool bCrew = false;
		double T = 0.0, Psi = StartPsi, Opened = 0.0, Left = 0.0, Spray = 0.0;
		bool bOpen = false, bBurst = false, bDone = false, bOut = false;

		AETHER9_API void Begin(uint8 InPlan, bool bInCrew);
		/** bTurn: kapak kolu çevriliyor; bSpray: söndürücü ateşe tutuluyor. */
		AETHER9_API void Step(double Dt, bool bTurn, bool bSpray);
		double HatchS() const { return (Plan & Hatch) ? NewHatchS : OldHatchS; }
		bool Passed() const { return bDone && bOut; }
		AETHER9_API static double Slow(uint8 InPlan);
		AETHER9_API static double Rise(double Seconds, double InSlow);
	};
	AETHER9_API bool SelfTestFire(FString& Out);
}
