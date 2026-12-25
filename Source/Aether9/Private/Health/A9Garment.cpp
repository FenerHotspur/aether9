// A9Garment.cpp
#include "Health/A9Garment.h"

float FA9Garment::Step(float Dt, float Heat, float Fold, float Scale)
{
	const float Made = FMath::Max(0.f, Heat) * WalkW;
	const float Can = CapacityW * Flow(Fold);
	// Isı birikmişse giysi elinden geleni taşır; yoksa yalnızca üretileni.
	const float Kj = Made * Dt * Scale * 0.001f, CanKj = Can * Dt * Scale * 0.001f;
	const float Taken = FMath::Min(StoredKj + Kj, CanKj);
	StoredKj = FMath::Clamp(StoredKj + Kj - Taken, 0.f, KjPerDegree * 1.5f);
	return Kj > 0.f ? Taken / Kj : 0.f;
}

bool FA9Garment::SelfTest(FString& Out)
{
	FString Bad;
	auto Say = [&](bool b, const TCHAR* N) { if (!b) { Bad += FString(TEXT(" ")) + N; } };
	auto Run = [](float Heat, float Fold, float Seconds, float Start) { FA9Garment G; G.StoredKj = Start; for (float T = 0.f; T < Seconds; T += 0.1f) { G.Step(0.1f, Heat, Fold, 1.f); } return G.StoredKj; };
	Say(Run(1.7f, 0.f, 3600.f, 0.f) < 0.1f, TEXT("saglam-kosu"));
	Say(Run(1.f, 2.f * FallFold, 3600.f, 0.f) < 0.1f, TEXT("iki-dusus-yuruyus"));
	// İki düşüş, koşu: 459 W üretilir, 360 W taşınır; bir saatte 355 kJ.
	const float Hot = Run(1.7f, 2.f * FallFold, 1800.f, 0.f);
	Say(FMath::IsNearlyEqual(Hot, (1.7f * WalkW - CapacityW * Flow(2.f * FallFold)) * 1.8f, 1.f), TEXT("korunum"));
	Say(Run(0.65f, 2.f * FallFold, 1200.f, Hot) < 1.f, TEXT("dinlenince-sogur"));
	Say(Run(1.f, 1.f, 3600.f, 0.f) > 90.f, TEXT("hepsi-ezik"));
	FA9Garment G; Say(FMath::IsNearlyEqual(G.Step(0.1f, 1.f, 0.f, 1.f), 1.f, 1.e-3f), TEXT("su-is-kadar")); Say(FMath::IsNearlyEqual(G.OxygenLoad(), 1.f, 1.e-3f), TEXT("oksijen-ayni"));
	Say(G.Step(0.1f, 1.7f, 1.f, 1.f) < 0.6f, TEXT("az-su"));
	Out = FString::Printf(TEXT("iki düşüşten sonra yarım saat koşu %.0f kJ (%.2f derece)%s"), Hot, Hot / KjPerDegree, *Bad);
	return Bad.IsEmpty();
}
