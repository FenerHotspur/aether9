// A9MarsAscent.cpp

#include "Mars/A9MarsAscent.h"

namespace
{
	constexpr double G0 = 9.80665;
	/** Yörüngenin tepe noktası, m (merkezden); kaçışta çok büyük. */
	double Apex(const A9Ascent::FFlight& F, double& H)
	{
		const double E = (F.Up * F.Up + F.Out * F.Out) * 0.5 - A9Ascent::Mu / F.R;
		H = F.R * F.Out;
		if (E >= 0.0) { return 1.0e12; }
		return -A9Ascent::Mu / (2.0 * E) * (1.0 + FMath::Sqrt(FMath::Max(0.0, 1.0 + 2.0 * E * H * H / (A9Ascent::Mu * A9Ascent::Mu))));
	}
}

float A9Ascent::MakePerHour(float Kw) { return FMath::Clamp(Kw, 0.f, PlantKw) / KwhPerKg; }

void A9Ascent::Send(FA9AscentRecord& R) { if (R.State == 0) { R = FA9AscentRecord(); R.State = 1; } }

FString A9Ascent::Tick(FA9AscentRecord& R, float Hours, float Kw)
{
	if (Hours <= 0.f) { return FString(); }
	if (R.State == 1)
	{
		R.Hours += Hours;
		if (R.Hours < TripHours) { return FString(); }
		R.State = 2;
		R.bRadio = true;
		return TEXT("The ascent vehicle stands on Mars and answers by radio");
	}
	if (R.State != 2) { return FString(); }
	R.OxygenKg = FMath::Min(static_cast<float>(Oxygen), R.OxygenKg + MakePerHour(Kw) * Hours);
	if (R.OxygenKg + 0.5f < static_cast<float>(Oxygen)) { return FString(); }
	R.State = 3;
	return TEXT("The ascent vehicle is full of oxygen made on Mars. The crew may land");
}

FString A9Ascent::CannotLand(const FA9AscentRecord& R)
{
	if (R.State == 0) { return TEXT("No way home: send the ascent vehicle first"); }
	if (R.State == 1) { return TEXT("The ascent vehicle is still on the way"); }
	if (!R.bRadio) { return TEXT("The ascent vehicle does not answer"); }
	if (R.State == 2) { return FString::Printf(TEXT("The ascent vehicle has %.0f of %.0f t oxygen"), R.OxygenKg / 1000.f, Oxygen / 1000.0); }
	return R.State == 3 ? FString() : FString(TEXT("The ascent vehicle has already flown"));
}

A9Ascent::FFlight A9Ascent::Begin(double OxygenKg)
{
	FFlight F;
	// Metan oksijensiz yanmaz: eksik oksijen ikisini de aynı oranda azaltır (karışım 25,0 : 7,9).
	const double Share = FMath::Clamp(OxygenKg / Oxygen, 0.0, 1.0);
	F.Fuel = FMath::Min(Fuel1, Share * (Oxygen + Methane));
	F.Mass = Cabin + Dry1 + Dry2 + Methane + FMath::Clamp(OxygenKg, 0.0, Oxygen);
	return F;
}

double A9Ascent::PitchAt(double T, double Height) { return T < 12.0 ? 90.0 : FMath::Max(Height > 60000.0 ? 0.0 : 4.0, 90.0 - 0.5 * (T - 12.0)); }

void A9Ascent::Step(FFlight& F, double Dt, double TopKm)
{
	if (F.bCut) { return; }
	double H = 0.0;
	if (Apex(F, H) - Radius >= TopKm * 1000.0 && F.Height() > 40000.0) { F.bCut = true; return; }
	if (F.Fuel <= 0.0)
	{
		if (F.Stage == 2) { F.bCut = true; return; }
		// Birinci kademe düşer; ikincinin yakıtı kütlede zaten vardır.
		F.Stage = 2;
		F.Mass -= Dry1;
		F.Fuel = FMath::Max(0.0, F.Mass - Cabin - Dry2);
	}
	const double Thrust = F.Stage == 1 ? Thrust1 : Thrust2, A = FMath::DegreesToRadians(PitchAt(F.T, F.Height()));
	const double Wind = F.Out - 239.0, V = FMath::Sqrt(F.Up * F.Up + Wind * Wind), Drag = 0.5 * 0.020 * FMath::Exp(-F.Height() / 11100.0) * V * V * 16.0;
	const double G = Mu / (F.R * F.R), U = FMath::Max(V, 1.0);
	const double Ax = (Thrust * FMath::Cos(A) - Drag * Wind / U) / F.Mass, Az = (Thrust * FMath::Sin(A) - Drag * F.Up / U) / F.Mass;
	const double Burn = FMath::Min(F.Fuel, Thrust / (Isp * G0) * Dt);
	F.Mass -= Burn;
	F.Fuel -= Burn;
	F.Up += (Az - G + F.Out * F.Out / F.R) * Dt;
	F.Out += (Ax - F.Up * F.Out / F.R) * Dt;
	F.R += F.Up * Dt;
	F.T += Dt;
}

double A9Ascent::Left(const FFlight& F, double ParkKm)
{
	double H = 0.0;
	const double Top = Apex(F, H);
	if (F.Stage != 2 || Top < Radius + 100000.0 || Top > 1.0e11) { return -1.0; }
	auto Burn = [](double Mass, double Dv) { return Mass * (1.0 - FMath::Exp(-Dv / (Isp * G0))); };
	double Mass = F.Mass, Fuel = F.Fuel;
	const double Round = Burn(Mass, FMath::Sqrt(Mu / Top) - H / Top);
	Mass -= Round; Fuel -= Round;
	return Fuel - Burn(Mass, FMath::Sqrt(2.0 * Mu * (1.0 / Top - 1.0 / (Top + Radius + ParkKm * 1000.0))) - FMath::Sqrt(Mu / Top));
}

bool A9Ascent::SelfTest(FString& Out)
{
	FFlight F = Begin();
	const double Full = F.Mass;
	while (!F.bCut && F.T < 1500.0) { Step(F, 0.25); }
	const double Spare = Left(F);
	FFlight Half = Begin(Oxygen * 0.7);
	while (!Half.bCut && Half.T < 1500.0 && Half.R >= Radius - 10.0) { Step(Half, 0.25); }
	const double Short = Left(Half);
	FA9AscentRecord R;
	bool bRule = !CannotLand(R).IsEmpty();
	Send(R);
	bRule &= !CannotLand(R).IsEmpty();
	Tick(R, TripHours, 0.f);
	bRule &= R.State == 2 && !CannotLand(R).IsEmpty();
	float Days = 0.f;
	while (R.State == 2 && Days < 2000.f) { Tick(R, 24.f, PlantKw); Days += 1.f; }
	bRule &= R.State == 3 && CannotLand(R).IsEmpty();
	const bool bFlight = FMath::IsNearlyEqual(Full, 42900.0, 1.0) && F.Stage == 2 && F.T > 380.0 && F.T < 560.0 && Spare > 800.0 && Spare < 2600.0;
	Out = FString::Printf(TEXT("kalkış %.1f t, %.0f sn'de %.0f km, ITV-01 yörüngesinde kalan %.0f kg; %%70 oksijenle kalan %.0f kg; dolum %.0f gün; iniş kuralı %d"), Full / 1000.0, F.T, F.Height() / 1000.0, Spare, Short, Days, bRule);
	return bFlight && Short < 0.0 && bRule && Days > 400.f && Days < 600.f;
}
