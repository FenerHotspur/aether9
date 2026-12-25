#include "Historic/A9SoyuzChute.h"
#include "Historic/A9HistoricFlights.h"

namespace
{
	constexpr double ChuteG = 9.81, ChuteCd = 1.0;
}

namespace A9Historic
{
	double FSoyuzChute::Density(double HeightM) { return 1.225 * FMath::Exp(-FMath::Max(0.0, HeightM) / 8800.0); }

	double FSoyuzChute::PullNeeded(uint8 InPlan)
	{
		const double Squeeze = (101.3 - FSoyuzAir::OutsideKPa(LidM)) * 1000.0;
		const double Contact = (InPlan & Cone) ? 0.12 : 1.0;                 // m2, varsayım: koni açılınca boşa çıkar
		const double Mu = (InPlan & Polish) ? 0.28 : 0.55;                   // varsayım
		const double Sticky = (InPlan & CleanBox) ? 0.0 : 3000.0;            // Çertok'un anlattığı kaplama artığı; resmî bulgu değildir
		return Squeeze * Contact * Mu + Sticky;
	}

	double FSoyuzChute::PullGiven() { return MassKg * ChuteG; }              // düzgün inişte küçük paraşüt aracın ağırlığını taşır

	void FSoyuzChute::Begin(uint8 InPlan, bool bInCrew)
	{
		*this = FSoyuzChute();
		Plan = InPlan; bCrew = bInCrew;
	}

	void FSoyuzChute::Step(double Dt, bool bCut)
	{
		if (bDone) { return; }
		T += Dt;
		// küçük paraşüt: 9,5 km'de düzgün iniş hızı 40 m/s olacak alan
		const double Full = 2.0 * MassKg * ChuteG / (Density(LidM - 1200.0) * DrogueMS * DrogueMS * ChuteCd);
		DrogueArea = bDrogueGone ? 0.0 : Full * FMath::Clamp(T / 3.0, 0.0, 1.0);
		if (T >= DrogueS && !bDrogueGone && MainOpen <= 0.0 && !bStuck)
		{
			if (PullGiven() >= PullNeeded(Plan)) { MainOpen = 0.001; bDrogueGone = true; } else { bStuck = true; }
		}
		if (MainOpen > 0.0) { MainOpen = FMath::Min(1.0, MainOpen + Dt / 12.0); }     // önce büzgülü açılır
		if (bStuck)
		{
			if (!bReserveOut && H < ReserveM) { bReserveOut = true; }                 // hız ölçeri yedeği çıkarır
			const bool bAuto = bCrew && bReserveOut && H < ReserveM - 900.0;          // oyuncu geç kalırsa düzenek kendisi ayırır
			if ((Plan & DrogueCut) && bReserveOut && (bCut || bAuto || !bCrew)) { bDrogueGone = true; }
			if (bReserveOut && bDrogueGone) { ReserveOpen = FMath::Min(1.0, ReserveOpen + Dt / 9.0); }  // takılı küçük paraşüt dururken dolmaz
		}
		const double Area = DrogueArea + MainM2 * MainOpen * MainOpen * MainOpen + ReserveM2 * ReserveOpen * ReserveOpen * ReserveOpen;
		const double Drag = 0.5 * Density(H) * ChuteCd * Area / MassKg;
		// kapalı adım: büyük alanda da kararlı kalır
		const double Next = (V + ChuteG * Dt) / (1.0 + Drag * FMath::Abs(V) * Dt);
		Load = (V - Next) / FMath::Max(Dt, 1e-6) / ChuteG + 1.0;
		V = Next;
		H -= V * Dt;
		if (H <= 0.0) { H = 0.0; bDone = true; }
	}

	bool SelfTestChute(FString& Out)
	{
		const auto Run = [](uint8 Plan, bool bCrew, double& Peak)
		{
			FSoyuzChute C; C.Begin(Plan, bCrew); Peak = 0.0;
			for (int32 i = 0; i < 200000 && !C.bDone; ++i) { C.Step(0.02, false); Peak = FMath::Max(Peak, C.Load); }
			return C;
		};
		double Peak = 0.0;
		const FSoyuzChute Real = Run(0, false, Peak);
		bool bOk = Real.bDone && Real.bStuck && Real.V > 24.0 && Real.V < 41.0;       // belge: 26-30 m/s (russianspaceweb), 40 m/s (Space Review)
		int32 Flyable = 0; double Worst = 0.0, WorstLoad = 0.0;
		for (uint8 P = 0; P < 32; ++P)
		{
			double A = 0.0, B = 0.0;
			if (!Run(P, false, A).Passed()) { continue; }                             // boş denemede kalan plan uçmaz
			const FSoyuzChute F = Run(P, true, B);                                    // oyuncu hiç dokunmasa da
			++Flyable; Worst = FMath::Max(Worst, F.V); WorstLoad = FMath::Max(WorstLoad, B);
			bOk &= F.Passed();
		}
		bOk &= Flyable > 0;
		Out = FString::Printf(TEXT("Soyuz 1: gerçek düzen %.1f m/s (belge 26-40), gereken çekiş %.1f kN, eldeki %.1f kN; %d plan uçar, en hızlı iniş %.1f m/s, en çok %.1f g"),
			Real.V, FSoyuzChute::PullNeeded(0) / 1000.0, FSoyuzChute::PullGiven() / 1000.0, Flyable, Worst, WorstLoad);
		return bOk;
	}
}
