// A9Cascade.cpp

#include "Defense/A9Cascade.h"

double A9Cascade::Turn(double Km) { return FMath::Sqrt(EarthMu / FMath::Pow(EarthR + Km * 1000.0, 3.0)); }

FVector2D A9Cascade::Shift(double Km, double Dv, double T)
{
	const double N = Turn(Km);
	return FVector2D(Dv * (4.0 * FMath::Sin(N * T) / N - 3.0 * T), 2.0 * Dv / N * (1.0 - FMath::Cos(N * T))) * 0.001;
}

double A9Cascade::HitChance(double PerM2, double AreaM2) { return 1.0 - FMath::Exp(-PerM2 * AreaM2); }
double A9Cascade::Thin(double PerM2, double MissKm, double CloudKm) { return PerM2 * FMath::Exp(-0.5 * FMath::Square(MissKm / CloudKm)); }

double A9Cascade::DropPerDay(double Km, double KgPerM2, double Storm)
{
	// 410 km'de sakin-orta güneşte yaklaşık 4e-12 kg/m3, ölçek yüksekliği 60 km. Balistik katsayı m / (Cd A).
	const double Rho = 4.0e-12 * FMath::Exp((410.0 - Km) / 60.0) * Storm, A = EarthR + Km * 1000.0;
	return Rho * FMath::Sqrt(EarthMu * A) / KgPerM2 * 86400.0 * 0.001;
}

double A9Cascade::EntryAngle(double Km, double Dv)
{
	const double Ra = EarthR + Km * 1000.0, Ri = EarthR + 120000.0, Va = FMath::Sqrt(EarthMu / Ra) - Dv;
	const double Vi = FMath::Sqrt(Va * Va + 2.0 * EarthMu * (1.0 / Ri - 1.0 / Ra)), CosA = Ra * Va / (Ri * Vi);
	return CosA >= 1.0 ? 0.0 : FMath::RadiansToDegrees(FMath::Acos(CosA));
}

bool A9Cascade::SelfTest(FString& Out)
{
	const FVector2D Now = Shift(410.0, 1.75, 37.0 * 60.0), Late = Shift(410.0, 1.75, 5.0 * 60.0);
	const double Dense = 2.0e-3, Stay = HitChance(Dense, 900.0), Go = HitChance(Thin(Dense, Now.Size(), 2.0), 900.0), Slow = HitChance(Thin(Dense, Late.Size(), 2.0), 900.0), Edge = HitChance(Dense, 90.0);
	const double Calm = DropPerDay(410.0, 60.0, 1.0), Storm = DropPerDay(410.0, 60.0, 6.0), Angle = EntryAngle(410.0, 110.0);
	Out = FString::Printf(TEXT("1,75 m/s: hemen %.1f km, 32 dk geç kalınca %.1f km; çarpma %%%.0f -> %%%.2f (geç %%%.0f, panel yan %%%.0f); düşüş günde %.2f -> %.2f km; dönüş açısı %.1f derece"),
		Now.Size(), Late.Size(), Stay * 100.0, Go * 100.0, Slow * 100.0, Edge * 100.0, Calm, Storm, Angle);
	return FMath::IsWithin(Now.Size(), 9.0, 10.5) && Late.Size() < 0.7 && Stay > 0.7 && Go < 0.01 && Slow > 0.6 && Edge < 0.25 && FMath::IsWithin(Calm, 0.01, 0.5) && FMath::IsWithin(Storm / Calm, 5.9, 6.1) && FMath::IsWithin(Angle, 1.0, 2.5);
}
