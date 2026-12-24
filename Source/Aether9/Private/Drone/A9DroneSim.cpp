// A9DroneSim.cpp

#include "Drone/A9DroneSim.h"

namespace
{
	constexpr double G0 = 9.80665;
	/** Pervane, motor ve elektronik kaybı birlikte. Ingenuity'ye göre ayarlandı: 1.8 kg, 1.21 m, uçuşta yaklaşık 350 W. */
	constexpr double RotorGood = 0.25;
	FVector Flat(const FVector& V) { return FVector(V.X, V.Y, 0.0); }
}

const A9Drone::FSpec* A9Drone::Fleet()
{
	static const FSpec F[Count] = {
		{ TEXT("DRN-01"), TEXT("Lunar recon drone"), TEXT("Flies on small thrusters. There is no air to hold it up, so every second in flight costs gas."), false, true, 24.0, 6.0, 220.0, 100.0, 0.0, 180.0, 60.0, 0.0, 12.0, 3.0, 32.0, 40.0, 20.0, 60 },
		{ TEXT("DRN-02"), TEXT("Mars rotor drone"), TEXT("Two large rotors turn against each other in very thin air. Built after the first helicopter on Mars."), true, true, 4.2, 0.0, 0.0, 26.0, 2.54, 130.0, 25.0, 0.10, 10.0, 2.5, 26.0, 55.0, 12.0, 60 },
		{ TEXT("DRN-03"), TEXT("Heavy survey drone"), TEXT("Six thruster pods, an arm and a core drill."), false, false, 88.0, 30.0, 220.0, 420.0, 0.0, 600.0, 180.0, 0.0, 14.0, 3.0, 25.0, 25.0, 12.0, 80 },
		{ TEXT("DRN-04"), TEXT("High mapping drone"), TEXT("Long wings with solar cells. It needs a runway and speed: thin air carries only a fast wing."), true, false, 19.5, 0.0, 0.0, 40.0, 3.0, 900.0, 60.0, 0.12, 45.0, 4.0, 40.0, 30.0, 20.0, 200 },
		{ TEXT("DRN-05"), TEXT("Micro scout"), TEXT("Small, goes ahead and passes the radio signal on."), true, false, 2.8, 0.0, 0.0, 16.0, 1.3, 70.0, 12.0, 0.08, 8.0, 2.0, 26.0, 70.0, 4.0, 30 },
		{ TEXT("DRN-06"), TEXT("Inspection drone"), TEXT("Armoured, with strong lamps. For hulls, tanks and dark places."), false, false, 14.0, 4.0, 70.0, 60.0, 0.0, 200.0, 90.0, 0.0, 4.0, 1.5, 20.0, 45.0, 6.0, 40 },
		{ TEXT("DRN-07"), TEXT("Cargo drone"), TEXT("Four large pods and a container below."), false, false, 260.0, 90.0, 220.0, 1100.0, 0.0, 900.0, 220.0, 0.0, 15.0, 3.0, 20.0, 18.0, 6.0, 20 },
		{ TEXT("DRN-08"), TEXT("Experimental drone"), TEXT("Rotors to rise, wings to travel. An idea on paper."), true, false, 32.0, 0.0, 0.0, 190.0, 9.0, 1500.0, 90.0, 0.2, 40.0, 5.0, 35.0, 35.0, 20.0, 120 } };
	return F;
}

A9Drone::FAir A9Drone::Mars(double SunUp, const FVector& Wind)
{
	FAir A;
	A.G = 3.72;
	A.TempC = FMath::Lerp(-85.0, -18.0, FMath::Clamp(SunUp * 1.3, 0.0, 1.0));
	A.Rho = 610.0 / (188.9 * (A.TempC + 273.15));      // CO2 gaz sabiti 188.9 J/kgK, 610 Pa
	A.Wind = Wind;
	return A;
}

A9Drone::FState A9Drone::Fresh(const FSpec& A, const FVector& Home)
{
	FState S;
	S.P = S.Home = Home;
	S.Ground = Home.Z;
	S.Gas = A.Gas;
	S.Energy = A.Battery;
	return S;
}

double A9Drone::RotorWatts(const FSpec& A, const FAir& Air, double Thrust)
{
	if (A.Disk <= 0.0 || Air.Rho <= 0.0 || Thrust <= 0.0) { return 0.0; }
	return FMath::Pow(Thrust, 1.5) / FMath::Sqrt(2.0 * Air.Rho * A.Disk) / RotorGood;
}

double A9Drone::HoverTime(const FState& S, const FSpec& A, const FAir& Air)
{
	const double Dry = A.Mass - A.Gas, M = Dry + S.Gas;
	const double Cold = FMath::Lerp(0.60, 1.0, FMath::Clamp((Air.TempC + 80.0) / 80.0, 0.0, 1.0));
	const double Power = S.Energy * 3600.0 * (A.bMars ? Cold : 1.0) / (A.Idle + RotorWatts(A, Air, M * Air.G));
	return A.bMars ? Power : FMath::Min(Power, A.Isp * G0 / Air.G * FMath::Loge(M / Dry));
}

double A9Drone::Link(double Metres, bool bHidden)
{
	// Serbest uzay kaybı uzaklık iki katına çıkınca 6 dB artar; sırtın arkası 22 dB daha yutar. 46 dB pay 100 m'de.
	const double Db = 46.0 - 20.0 * FMath::LogX(10.0, FMath::Max(Metres, 10.0) / 100.0) - (bHidden ? 22.0 : 0.0);
	return FMath::Clamp(Db / 46.0, 0.0, 1.0);
}

double A9Drone::EarthDelay(bool bMars, double Au) { return bMars ? Au * 499.005 : 384400.0 / 299792.458; }

double A9Drone::SkinC(bool bMars, double C)
{
	// Işıma dengesi: soğurulan güneş = sigma T^4; gölge tarafı toprağın ısısıyla tutulur.
	const double Sun = (bMars ? 590.0 * 0.75 : 1361.0 * 0.89) * FMath::Max(0.0, C), Floor = bMars ? 175.0 : 120.0;
	return FMath::Pow(Sun / (0.95 * 5.670374e-8) + FMath::Pow(Floor, 4.0), 0.25) - 273.15;
}

void A9Drone::Step(FState& S, const FSpec& A, const FAir& Air, const FInput& In, double Ground, double Dt)
{
	S.Clock += Dt;
	S.Ground = Ground;
	S.bTouched = false;
	const double Cold = A.bMars ? FMath::Lerp(0.60, 1.0, FMath::Clamp((Air.TempC + 80.0) / 80.0, 0.0, 1.0)) : 1.0;
	const bool bPower = S.Energy > 0.0;
	const bool bLinked = S.Signal > 0.06;
	S.Silent = bLinked ? 0.0 : S.Silent + Dt;

	// ---- Karar: telsiz kesilirse ya da yedek biterse araç kendi döner.
	const FVector Back = Flat(S.Home - S.P);
	const double Need = Back.Size() / (A.Speed * 0.7) + S.Altitude() / A.Climb + 8.0;
	const double Left = HoverTime(S, A, Air);
	S.bReserve = S.bFlying && Left < Need * 1.45 + 15.0;
	if (S.bFlying && !S.bBroken && S.Auto != EAuto::Home && S.Auto != EAuto::Land && (S.Silent > 1.5 || Left < Need * 1.12 + 6.0)) { S.Auto = EAuto::Home; }
	const FVector Stick = bLinked ? In.Move.GetClampedToMaxSize(1.0) : FVector::ZeroVector;
	if (bLinked)
	{
		if (In.bHome && S.bFlying) { S.Auto = EAuto::Home; }
		if (In.bRoute && S.bFlying && S.Route.Num()) { S.Auto = EAuto::Route; S.Next = FMath::Clamp(S.Next, 0, S.Route.Num() - 1); }
		if (In.bLand && S.bFlying) { S.Auto = EAuto::Land; }
		else if (S.Auto != EAuto::Manual && Stick.Size() > 0.25 && Left > Need * 1.12 + 6.0) { S.Auto = EAuto::Manual; }
	}
	if (!S.bFlying)
	{
		S.V = FVector::ZeroVector;
		S.P.Z = Ground;
		S.Thrust = 0.0;
		S.Up = FMath::VInterpNormalRotationTo(S.Up, FVector::UpVector, Dt, 60.0);
		S.Watts = bPower ? A.Idle : 0.0;
		S.Energy = FMath::Max(0.0, S.Energy - S.Watts * Dt / 3600.0 / Cold);
		if ((In.bLift || Stick.Z > 0.3) && bLinked && bPower && !S.bBroken && Left > 12.0) { S.bFlying = true; S.Auto = EAuto::Manual; S.V.Z = 0.4; S.P.Z += 0.05; }
		return;
	}

	// ---- İstenen hız.
	FVector Want = FRotator(0.0, S.Yaw, 0.0).RotateVector(FVector(Stick.X, Stick.Y, 0.0)) * A.Speed + FVector(0, 0, Stick.Z * A.Climb);
	auto Toward = [&](const FVector& To, double Agl)
	{
		const FVector D = Flat(To - S.P);
		// Durma yolu: Ay'da eğim az ivme verir, erken frenlenir.
		const double Brake = 0.55 * Air.G * FMath::Tan(FMath::DegreesToRadians(A.Tilt)), V = FMath::Min(A.Speed * 0.8, FMath::Sqrt(2.0 * Brake * 0.5 * D.Size()));
		Want = D.GetSafeNormal() * FMath::Min(V, D.Size() * 0.5);
		Want.Z = FMath::Clamp((Agl - S.Altitude()) * 0.5, -A.Climb, A.Climb);
		if (S.Altitude() < Agl * 0.6 && D.Size() > 6.0) { Want.X *= 0.25; Want.Y *= 0.25; }      // önce yüksel
		return D.Size();
	};
	if (S.Auto == EAuto::Home) { if (Toward(S.Home, FMath::Max(18.0, FMath::Min(S.Altitude(), 40.0))) < 1.2 && Flat(S.V).Size() < 0.6) { S.Auto = EAuto::Land; } }
	else if (S.Auto == EAuto::Route && S.Route.IsValidIndex(S.Next)) { if (Toward(S.Route[S.Next], S.Route[S.Next].Z) < 3.0 && ++S.Next >= S.Route.Num()) { S.Next = 0; S.Auto = EAuto::Manual; } }
	else if (S.Auto == EAuto::Land)
	{
		const bool bAtHome = Back.Size() < 4.0;
		Want = bAtHome ? Back * 0.4 : FVector::ZeroVector;
		Want.Z = -FMath::Clamp(S.Altitude() * 0.35, 0.35, A.Climb);
	}
	S.Yaw = FRotator::NormalizeAxis(S.Yaw + (bLinked ? FMath::Clamp(In.Turn, -1.0, 1.0) : 0.0) * 70.0 * Dt);

	// ---- Kuvvet: araç yalnız kendi tepesi yönünde iter; yana gitmek için eğilir.
	const double M = A.Mass - A.Gas + S.Gas;
	const FVector Rel = S.V - Air.Wind, Drag = Rel * (-0.5 * Air.Rho * A.Drag * Rel.Size());
	FVector Pull = (Want - S.V) * (A.bMars ? 1.1 : 0.8);
	Pull.Z = FMath::Clamp(Pull.Z, -0.75 * Air.G, 0.9 * Air.G);
	FVector Need3 = (Pull + FVector(0, 0, Air.G)) * M - Drag;
	const double Most = FMath::Tan(FMath::DegreesToRadians(A.Tilt)) * FMath::Max(Need3.Z, 0.2 * M * Air.G);
	const FVector Side = Flat(Need3).GetClampedToMaxSize(Most);
	Need3 = FVector(Side.X, Side.Y, Need3.Z);
	S.Up = FMath::VInterpNormalRotationTo(S.Up, Need3.GetSafeNormal(), Dt, A.Rate);
	const bool bPush = bPower && !S.bBroken && (A.bMars || S.Gas > 0.0);
	// Pervane ucu ses hızına yaklaşır: ince havada itki tavanı yoğunlukla düşer.
	const double Top = A.bMars ? A.Thrust * Air.Rho / 0.0170 : A.Thrust;
	const double Ask = bPush ? FMath::Clamp(FVector::DotProduct(Need3, S.Up), 0.0, Top) : 0.0;
	S.Thrust += (Ask - S.Thrust) * FMath::Min(1.0, Dt / (A.bMars ? 0.12 : 0.05));
	S.V += (S.Up * (S.Thrust / M) + Drag / M - FVector(0, 0, Air.G)) * Dt;
	S.P += S.V * Dt;
	if (A.Isp > 0.0) { S.Gas = FMath::Max(0.0, S.Gas - S.Thrust / (A.Isp * G0) * Dt); }
	S.Watts = bPower ? A.Idle + RotorWatts(A, Air, S.Thrust) : 0.0;
	S.Energy = FMath::Max(0.0, S.Energy - S.Watts * Dt / 3600.0 / Cold);

	// ---- Yer.
	if (S.P.Z <= Ground && S.V.Z <= 0.0)
	{
		const double Down = -S.V.Z, Slide = Flat(S.V).Size(), Lean = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(S.Up.Z, -1.0, 1.0)));
		S.Harm = FMath::Min(1.0, S.Harm + FMath::Max(0.0, Down - 1.2) * 0.35 + FMath::Max(0.0, Slide - 0.8) * 0.20 + FMath::Max(0.0, Lean - 14.0) * 0.02);
		S.bBroken = S.bBroken || S.Harm >= 1.0;
		S.P.Z = Ground;
		S.V = FVector::ZeroVector;
		S.bFlying = false;
		S.bTouched = true;
		S.Auto = EAuto::Manual;
	}
}

bool A9Drone::Test(FString& Out)
{
	const FSpec &L = Fleet()[0], &R = Fleet()[1];
	const FAir Moon, Air = Mars(0.8, FVector::ZeroVector);
	bool bOk = true;
	auto Say = [&](const TCHAR* Name, bool b, double V) { bOk = bOk && b; Out += FString::Printf(TEXT("%s%s %.2f; "), b ? TEXT("") : TEXT("KALDI "), Name, V); };
	// Ingenuity ölçüsü: 1.8 kg, 1.21 m, ~350 W
	FSpec Ref = R; Ref.Disk = 1.15; FAir Jez = Air; Jez.Rho = 0.017;
	const double W = RotorWatts(Ref, Jez, 1.8 * 3.72);
	Say(TEXT("Ingenuity gucu W"), W > 300.0 && W < 400.0, W);
	auto Fly = [&](FState& S, const FSpec& A, const FAir& E, const FInput& I, double Sec) { for (double t = 0.0; t < Sec; t += 0.02) { Step(S, A, E, I, 0.0, 0.02); } };
	FInput Up; Up.Move.Z = 1.0; Up.bLift = true;
	{
		FState S = Fresh(L, FVector::ZeroVector);
		const double Said = HoverTime(S, L, Moon);
		Fly(S, L, Moon, Up, 6.0);
		const double Gas0 = S.Gas, T0 = HoverTime(S, L, Moon);
		Fly(S, L, Moon, FInput(), 60.0);
		Say(TEXT("Ay asili sure s"), Said > 300.0 && Said < 460.0, Said);
		Say(TEXT("60 s asili kalinca sure kaybi"), FMath::Abs(T0 - HoverTime(S, L, Moon) - 60.0) < 4.0, T0 - HoverTime(S, L, Moon));
		Say(TEXT("asili hiz m/s"), S.V.Size() < 0.1 && S.Gas < Gas0, S.V.Size());
		// boşlukta sürükleme yok: itki kesilince yatay hız değişmez
		S.V = FVector(8, 0, 6); S.Gas = 0.0; Step(S, L, Moon, FInput(), 0.0, 0.02); S.Thrust = 0.0; const double V0 = S.V.X;
		for (int32 i = 0; i < 100; ++i) { Step(S, L, Moon, FInput(), 0.0, 0.02); }
		Say(TEXT("boslukta yatay hiz farki"), FMath::Abs(S.V.X - V0) < 1.0e-6, S.V.X - V0);
	}
	{
		FState S = Fresh(R, FVector::ZeroVector);
		Fly(S, R, Air, Up, 8.0);
		FInput Go; Go.Move.X = 1.0;
		Fly(S, R, Air, Go, 15.0);
		Say(TEXT("Mars hizi m/s"), S.V.X > 8.0 && S.V.X < 10.5, S.V.X);
		FInput Home; Home.bHome = true;
		Step(S, R, Air, Home, 0.0, 0.02);
		Fly(S, R, Air, FInput(), 90.0);
		Say(TEXT("eve donus m"), !S.bFlying && !S.bBroken && S.Harm < 0.01 && FVector::Dist2D(S.P, S.Home) < 3.0, FVector::Dist2D(S.P, S.Home));
	}
	{
		// sırtın arkasında telsiz kesilir: araç kendi döner ve iner
		FState S = Fresh(L, FVector::ZeroVector);
		Fly(S, L, Moon, Up, 5.0);
		FInput Go; Go.Move.X = 1.0;
		Fly(S, L, Moon, Go, 12.0);
		S.Signal = 0.0;
		Fly(S, L, Moon, Go, 110.0);
		Say(TEXT("telsizsiz donus m"), !S.bFlying && !S.bBroken && FVector::Dist2D(S.P, S.Home) < 3.0, FVector::Dist2D(S.P, S.Home));
	}
	{
		FState S = Fresh(R, FVector::ZeroVector);
		S.Route = { FVector(60, 0, 20), FVector(60, 50, 25) };
		Fly(S, R, Air, Up, 5.0);
		FInput Go; Go.bRoute = true;
		Step(S, R, Air, Go, 0.0, 0.02);
		double Near = 1.0e9;
		for (double t = 0.0; t < 60.0; t += 0.02) { Step(S, R, Air, FInput(), 0.0, 0.02); Near = FMath::Min(Near, FVector::Dist2D(S.P, S.Route[1])); }
		Say(TEXT("ikinci nokta m"), Near < 3.2 && S.Auto == EAuto::Manual, Near);
		FState C = Fresh(R, FVector::ZeroVector);
		FAir Cold = Mars(0.0, FVector::ZeroVector);
		Say(TEXT("gece / gunduz suresi"), HoverTime(C, R, Cold) < HoverTime(C, R, Air) * 0.9, HoverTime(C, R, Cold) / HoverTime(C, R, Air));
	}
	Say(TEXT("isaret 5 km, sirt arkasi"), Link(100.0, false) > 0.99 && Link(5000.0, false) > 0.15 && Link(2000.0, true) < 0.06, Link(5000.0, false));
	Say(TEXT("Ay ogle C"), SkinC(false, 1.0) > 95.0 && SkinC(false, 1.0) < 130.0, SkinC(false, 1.0));
	Say(TEXT("Mars gecikme dk"), EarthDelay(true, 1.5) / 60.0 > 12.0, EarthDelay(true, 1.5) / 60.0);
	return bOk;
}
