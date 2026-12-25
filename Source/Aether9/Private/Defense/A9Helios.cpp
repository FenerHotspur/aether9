// A9Helios.cpp

#include "Defense/A9Helios.h"

double A9Helios::SpeedAt(double R, double Near, double Far) { return FMath::Sqrt(SunMu * (2.0 / R - 2.0 / (Near + Far))); }
double A9Helios::Flux(double R) { return FMath::Square(Au / R); }
double A9Helios::SunHalfAngle(double R) { return FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(SunRadius / R, 0.0, 1.0))); }
double A9Helios::FaceTemp(double R, double Ratio) { return FMath::Pow(Ratio * 1361.0 * Flux(R) / 5.670e-8, 0.25) - 273.15; }

double A9Helios::Tolerance(double R, double ShieldRadius, double Out, double L)
{
	return FMath::RadiansToDegrees(FMath::Atan2(ShieldRadius - Out, L)) - SunHalfAngle(R);
}

void A9Helios::FPointing::Step(double Dt, double R)
{
	// Tahmin: 4,5 m2 kalkan, basınç merkezi 2 cm kaçık, eylemsizlik 200 kg m2. Açı büyüdükçe kol da büyür.
	constexpr double Inertia = 200.0, Area = 4.5, Offset = 0.02;
	const double Push = 4.54e-6 * Flux(R) * 1.6 * Area, Torque = Push * (Offset + FMath::DegreesToRadians(Error) * 0.5);      // Nm
	double Wheel = 0.0;
	if (bAuto)
	{
		Wheel = -Torque - Inertia * (FMath::DegreesToRadians(Error) * 0.0025 + FMath::DegreesToRadians(Rate) * 0.10);
		Wheel = FMath::Clamp(Wheel, -0.05, 0.05);
		// Dolu tekerlek o yöne daha fazla dönemez.
		if (FMath::Abs(Stored) >= Capacity && Wheel * Stored < 0.0) { Wheel = 0.0; }
	}
	Stored = FMath::Clamp(Stored - Wheel * Dt, -Capacity, Capacity);
	Rate += FMath::RadiansToDegrees((Torque + Wheel) / Inertia) * Dt;
	Error += Rate * Dt;
}

double A9Helios::FPointing::Dump()
{
	// Hidrazin, 1 m kol, 220 s özgül itki.
	const double Need = FMath::Abs(Stored) / (1.0 * 220.0 * 9.80665), Used = FMath::Min(Need, Fuel);
	Stored *= Need > 0.0 ? 1.0 - Used / Need : 1.0;
	Fuel -= Used;
	return Used;
}

double A9Helios::DownlinkHours(double Gigabits, double Kbps) { return Gigabits * 1.0e6 / FMath::Max(Kbps, 0.001) / 3600.0; }

bool A9Helios::SelfTest(FString& Out)
{
	const double Near = 9.86 * SunRadius, Far = 0.73 * Au;
	const double V = SpeedAt(Near, Near, Far) * 0.001, F = Flux(Near), T = FaceTemp(Near), Half = SunHalfAngle(Near), Tol = Tolerance(Near, 1.2, 0.8, 3.0);
	FPointing Free, Held;
	Free.bAuto = false;
	double Lost = 0.0;
	while (Free.Error < 1.0 && Lost < 5000.0) { Free.Step(1.0, Near); Lost += 1.0; }
	double Full = 0.0, Worst = 0.0;
	while (FMath::Abs(Held.Stored) < FPointing::Capacity && Full < 200000.0) { Held.Step(1.0, Near); Worst = FMath::Max(Worst, FMath::Abs(Held.Error)); Full += 1.0; }
	const double Used = Held.Dump();
	Out = FString::Printf(TEXT("%.0f km/s, %.0f kat ışınım, ön yüz %.0f C, Güneş yarıçapı %.1f derece, izin %.1f derece; başıboş 1 dereceye %.0f s; otomatikte en çok %.3f derece, tekerlek %.1f saatte dolar, boşaltma %.1f g"),
		V, F, T, Half, Tol, Lost, Worst, Full / 3600.0, Used * 1000.0);
	return FMath::IsWithin(V, 188.0, 195.0) && FMath::IsWithin(F, 465.0, 485.0) && FMath::IsWithin(T, 1300.0, 1420.0) && FMath::IsWithin(Tol, 1.0, 3.0)
		&& FMath::IsWithin(Lost, 40.0, 400.0) && Worst < 0.2 && FMath::IsWithin(Full, 1800.0, 100000.0) && Used > 0.0 && FMath::Abs(Held.Stored) < 0.01;
}
