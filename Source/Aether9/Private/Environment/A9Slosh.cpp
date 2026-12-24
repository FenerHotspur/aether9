// A9Slosh.cpp

#include "Environment/A9Slosh.h"

double FA9Slosh::Omega(double G, double R, double H)
{
	const double K = 1.841 / FMath::Max(R, 0.1);
	return FMath::Sqrt(FMath::Max(G, 0.0) * K * FMath::Tanh(K * FMath::Max(H, 0.0)));
}

void FA9Slosh::Step(const FVector& Felt, const FVector& Axis, double R, double H, double Rim, double Dt)
{
	const double G = Felt.Size();
	if (G < 1.0 || Dt <= 0.0) { return; }          // ağırlıksızken bu kip geçerli değildir
	const FVector Want = -Felt / G;
	const double W = Omega(G, R, H);
	const int32 N = FMath::Clamp(FMath::CeilToInt(Dt * 120.0), 1, 8);
	const double Q = Dt / N;
	for (int32 i = 0; i < N; ++i)
	{
		Spin += (FVector::CrossProduct(Up, Want) * W * W - Spin * (2.0 * 0.06 * W)) * Q;
		Up = (Up + FVector::CrossProduct(Spin, Up) * Q).GetSafeNormal(UE_SMALL_NUMBER, Want);
	}
	// Dökülme: eğik yüzeyin yüksek kenarı ağzı geçemez.
	const double C = FMath::Clamp(FVector::DotProduct(Up, Axis), 0.02, 1.0);
	const double Edge = R * FMath::Sqrt(1.0 - C * C) / C;
	if (Level + Edge > Rim)
	{
		const double To = FMath::Max(Rim - Edge, -100.0), Was = Level;
		Level = FMath::Max(To, Level - 14.0 * Dt);
		Spilled += Was - Level;
	}
}

bool FA9Slosh::SelfTest(FString& Out)
{
	// Serbest salınımın süresi formülden gelen süreye uymalı: Dünya'da ve Ay'da. 3 cm yarıçap, 3 cm derinlik.
	auto Period = [](double G)
	{
		FA9Slosh S;
		S.Up = FVector(FMath::Sin(0.08), 0, FMath::Cos(0.08));
		double First = -1, Last = -1, Was = S.Up.X; int32 Count = 0;
		for (int32 i = 1; i < 480; ++i)
		{
			S.Step(FVector(0, 0, -G), FVector::UpVector, 3.0, 3.0, 50.0, 1.0 / 120.0);
			if ((S.Up.X > 0) != (Was > 0)) { if (First < 0) { First = i; } Last = i; ++Count; }
			Was = S.Up.X;
		}
		return Count > 2 ? 2.0 * (Last - First) / 120.0 / (Count - 1) : 0.0;
	};
	const double Earth = Period(981.0), Moon = Period(162.0), WantE = 2.0 * UE_DOUBLE_PI / Omega(981.0, 3.0, 3.0), WantM = 2.0 * UE_DOUBLE_PI / Omega(162.0, 3.0, 3.0);
	// Yan yatan bardakta sıvı kalmaz, dik bardakta eksilmez.
	FA9Slosh A, B;
	A.Level = B.Level = 1.0;
	for (int32 i = 0; i < 600; ++i)
	{
		A.Step(FVector(0, 0, -162), FVector(0, 1, 0.05).GetSafeNormal(), 3.0, 3.0, 2.4, 1.0 / 120.0);
		B.Step(FVector(0, 0, -162), FVector::UpVector, 3.0, 3.0, 2.4, 1.0 / 120.0);
	}
	Out = FString::Printf(TEXT("çalkantı süresi Dünya %.2f s (beklenen %.2f), Ay %.2f s (beklenen %.2f); dökülen %.1f / %.1f cm"), Earth, WantE, Moon, WantM, A.Spilled, B.Spilled);
	return FMath::Abs(Earth - WantE) < 0.03 && FMath::Abs(Moon - WantM) < 0.05 && A.Spilled > 3.0 && B.Spilled == 0.0;
}
