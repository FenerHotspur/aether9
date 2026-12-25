#include "Historic/A9ApolloFire.h"

namespace A9Historic
{
	double FApolloFire::Slow(uint8 InPlan)
	{
		double K = 1.0;
		if (InPlan & Air) { K *= 2.2; }             // varsayım: %60 oksijen, %40 azot
		if (InPlan & Materials) { K *= 3.0; }       // varsayım: naylon ağ ve bantlar kalkınca
		return K;
	}

	double FApolloFire::Rise(double Seconds, double InSlow) { return 0.30 * FMath::Exp(FMath::Min(20.0, (Seconds / InSlow - 16.0) / Tau)); }

	void FApolloFire::Begin(uint8 InPlan, bool bInCrew)
	{
		*this = FApolloFire();
		Plan = InPlan; bCrew = bInCrew;
	}

	void FApolloFire::Step(double Dt, bool bTurn, bool bSpray)
	{
		if (bDone) { return; }
		T += Dt;
		if ((Plan & Extinguisher) && bSpray && T > SeenS) { Spray += Dt; }
		const double Up = Rise(FMath::Max(0.0, T - Spray * 0.6), Slow(Plan));
		// Açık kapak basıncı boşaltır.
		Psi = bOpen ? FMath::FInterpTo(Psi, StartPsi - 2.0, Dt, 3.0) : StartPsi + Up;
		const bool bHands = T > SeenS && (bTurn || (bCrew && T > SeenS + 2.5));        // oyuncu geç kalırsa mürettebat kendisi açar
		// Eski iç kapak içeri açılır: içerideki basınç onu yerine bastırır.
		const bool bHeld = !(Plan & Hatch) && Up > StuckPsi;
		if (!bOpen && bHands && !bHeld) { Opened += Dt / HatchS(); if (Opened >= 1.0) { Opened = 1.0; bOpen = true; } }
		if (bOpen)
		{
			Left += Dt / LeaveS;
			if (Left >= 1.0) { bOut = Up <= SafeRisePsi * 1.0001 || Rise(T - LeaveS * 0.5, Slow(Plan)) <= SafeRisePsi; bDone = true; }
		}
		if (Psi >= RupturePsi) { bBurst = true; bDone = true; bOut = false; }
	}

	bool SelfTestFire(FString& Out)
	{
		const auto Run = [](uint8 Plan, bool bCrew, double Delay)
		{
			FApolloFire F; F.Begin(Plan, bCrew);
			for (int32 i = 0; i < 40000 && !F.bDone; ++i) { F.Step(0.02, F.T > FApolloFire::SeenS + Delay, false); }
			return F;
		};
		const FApolloFire Real = Run(0, false, 0.0);
		bool bOk = Real.bBurst && FMath::Abs(Real.T - 24.0) < 1.5 && FApolloFire::Rise(21.0, 1.0) > 0.3;
		int32 Fly = 0; bool bAll = true;
		for (uint8 P = 0; P < 32; ++P)
		{
			if (!Run(P, false, 1.0).Passed()) { continue; }
			++Fly;
			bAll &= Run(P, true, 1.0e6).Passed();       // oyuncu hiç dokunmasa da
		}
		bOk &= Fly > 0 && bAll;
		Out = FString::Printf(TEXT("Apollo 1: gerçek düzende gövde %.1f. saniyede yırtılır (belge 24); %d plan geçer, hepsinde üç kişi çıkar: %s"), Real.T, Fly, bAll ? TEXT("evet") : TEXT("HAYIR"));
		return bOk;
	}
}
