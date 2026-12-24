// A9Lab.cpp

#include "Moonbase/A9Lab.h"

#include "Industry/A9Geology.h"
#include "Moonbase/A9BaseSim.h"

namespace
{
	constexpr double MoonG = 1.625, DropM = 0.25;
	/** Geri kazanılan su için sınır: istasyon içme suyu standardı, mililitrede 50 koloni. */
	constexpr float CfuLimit = 50.f;

	/** Laboratuvardaki karotların en titanlısı: ilmenit oradadır. Yoksa -1. */
	int32 BestCore(const FA9BaseRecord& B)
	{
		int32 Best = -1;
		for (int32 i = 0; i < B.Industry.Sites.Num() && i < A9Geo::Types().Num(); ++i)
		{
			const FA9GeoSite& S = B.Industry.Sites[i];
			if (!(S.Steps & A9Geo::InLab) || !A9Geo::Types().IsValidIndex(S.Type)) { continue; }
			if (Best < 0 || A9Geo::Types()[S.Type].Ox[1] > A9Geo::Types()[B.Industry.Sites[Best].Type].Ox[1]) { Best = i; }
		}
		return Best;
	}
}

const A9Lab::FBench& A9Lab::Bench(int32 K)
{
	static const FBench List[Count] = {
		{ TEXT("SM_LB_Bio"), TEXT("Biology"), TEXT("Test the recycled water"), 56.0, 438.0, 40.0, 48.f },                       // ısıya dayanıklı bakteri sayımı: 48 saat bekletme
		{ TEXT("SM_LB_Kimya"), TEXT("Chemistry"), TEXT("Make oxygen from a soil sample"), 98.0, 438.0, 40.0, 4.f },
		{ TEXT("SM_LB_Fizik"), TEXT("Physics"), TEXT("Drop a hammer and a feather in the bell jar"), 134.0, 436.0, 40.0, 0.f },
		{ TEXT("SM_LB_Depo"), TEXT("Sample storage"), TEXT("Put the cores in the cold store"), 170.0, 436.0, 40.0, 0.f },
		{ TEXT("SM_LB_Robot"), TEXT("Robotics"), TEXT("Repair the drones"), 212.0, 430.0, 48.0, 3.f },
		{ TEXT("SM_LB_Botanik"), TEXT("Botany"), TEXT("Sow lettuce"), 256.0, 430.0, 48.0, 28.f * 24.f },                         // istasyondaki kırmızı marul: 28 gün
		{ TEXT("SM_LB_Teleskop"), TEXT("Telescope"), TEXT("Look at the Earth"), 0.0, 0.0, 60.0, 0.f } };
	return List[FMath::Clamp(K, 0, Count - 1)];
}

double A9Lab::OxygenFromSoil(double TiO2Percent) { return FMath::Max(0.0, TiO2Percent) / 79.866 * 15.999; }
double A9Lab::FallTime(double Metres, double Gravity) { return FMath::Sqrt(2.0 * Metres / FMath::Max(0.01, Gravity)); }

FString A9Lab::CanStart(const FA9BaseRecord& B, int32 K)
{
	if (K < 0 || K >= Count) { return TEXT("Nothing here"); }
	if (B.Lab.Run[K] >= 0.f) { return TEXT("The experiment is running"); }
	if (K == Chemistry && BestCore(B) < 0) { return TEXT("Bring a core to SCI-02 first"); }
	if (K == Storage && A9Geo::Carried(B) == 0) { return TEXT("No new cores to store"); }
	if (K == Botany && B.Water < 8.f) { return TEXT("Not enough water"); }
	if (K == Robotics)
	{
		float Worst = 0.f;
		for (const float H : B.Drone.Harm) { Worst = FMath::Max(Worst, H); }
		if (Worst < 0.01f) { return TEXT("The drones are in order"); }
	}
	return FString();
}

bool A9Lab::Start(FA9BaseRecord& B, int32 K)
{
	if (!CanStart(B, K).IsEmpty()) { return false; }
	if (K == Botany) { B.Water -= 8.f; }
	B.Lab.Run[K] = 0.f;
	return true;
}

bool A9Lab::IsReady(const FA9BaseRecord& B, int32 K) { return K >= 0 && K < Count && B.Lab.Run[K] >= Bench(K).Hours && B.Lab.Run[K] >= 0.f; }

FString A9Lab::Collect(FA9BaseRecord& B, int32 K)
{
	if (!IsReady(B, K)) { return FString(); }
	B.Lab.Run[K] = -1.f;
	if (B.Lab.Done[K]++ == 0) { B.Science += 2.f; }
	switch (K)
	{
	case Biology:
	{
		const float Cfu = 4.f + 90.f * A9Base::WearOf(B, static_cast<int32>(EA9Building::Habitat));
		B.Lab.Last[K] = Cfu;
		return FString::Printf(TEXT("%.0f colonies in a millilitre of water. The limit is %.0f. %s"), Cfu, CfuLimit, Cfu > CfuLimit ? TEXT("Service HAB-01") : TEXT("The water is good"));
	}
	case Chemistry:
	{
		const int32 S = BestCore(B);
		const double Ti = S >= 0 ? A9Geo::Types()[B.Industry.Sites[S].Type].Ox[1] : 0.0, O = OxygenFromSoil(Ti);
		B.Lab.Last[K] = static_cast<float>(O);
		return FString::Printf(TEXT("%.1f%% titanium oxide. Hydrogen can free at most %.2f g of oxygen from 100 g of this soil"), Ti, O);
	}
	case Physics:
	{
		const double T = FallTime(DropM, MoonG);
		B.Lab.Last[K] = static_cast<float>(T);
		return FString::Printf(TEXT("25 cm in %.2f seconds, both together. On Earth it is %.2f"), T, FallTime(DropM, 9.81));
	}
	case Storage:
	{
		const int32 N = A9Geo::HandOver(B);
		B.Lab.Last[K] = static_cast<float>(N);
		return FString::Printf(TEXT("%d cores in the laboratory. Choose a test at the base board, page Geology"), N);
	}
	case Robotics:
		for (float& H : B.Drone.Harm) { H = 0.f; }
		return TEXT("The drones are repaired");
	case Botany:
		B.Food = FMath::Min(400.f, B.Food + 0.5f);
		B.Lab.Last[K] = 0.5f;
		return TEXT("Fresh lettuce for the crew");
	default: break;
	}
	return FString();
}

void A9Lab::Tick(FA9BaseRecord& B, float Hours, bool bPower)
{
	if (!bPower) { return; }
	for (int32 k = 0; k < Count; ++k) { if (B.Lab.Run[k] >= 0.f) { B.Lab.Run[k] = FMath::Min(B.Lab.Run[k] + Hours, FMath::Max(Bench(k).Hours, 0.f)); } }
}

bool A9Lab::SelfTest(FString& Out)
{
	FA9BaseRecord B;
	// İlmenit kütlesinin %10,55'i bir oksijen atomudur; TiO2 payından aynı sonuç çıkmalı.
	const double ByMineral = 10.0 / 79.866 * 151.71 * 15.999 / 151.71, O = OxygenFromSoil(10.0), T = FallTime(DropM, MoonG);
	bool bOk = FMath::IsNearlyEqual(O, ByMineral, 1e-6) && FMath::IsNearlyEqual(O, 2.003, 0.002) && FMath::IsNearlyEqual(T, 0.5547, 0.001);
	bOk &= !Start(B, Chemistry) && !Start(B, Storage) && !Start(B, Robotics);      // karot yok, arıza yok: başlamaz
	bOk &= Start(B, Biology) && !Start(B, Biology);
	Tick(B, 100.f, false);
	bOk &= !IsReady(B, Biology);                                                       // elektriksiz ilerlemez
	Tick(B, 47.f, true);
	bOk &= !IsReady(B, Biology);
	Tick(B, 2.f, true);
	bOk &= IsReady(B, Biology) && !Collect(B, Biology).IsEmpty() && B.Lab.Done[Biology] == 1 && !IsReady(B, Biology);
	B.Drone.Harm[0] = 0.4f;
	bOk &= Start(B, Robotics);
	Tick(B, 3.f, true);
	Collect(B, Robotics);
	bOk &= B.Drone.Harm[0] == 0.f;
	Out = FString::Printf(TEXT("TiO2 %%10 -> %.3f g oksijen / 100 g; 25 cm düşme %.3f s"), O, T);
	return bOk;
}
