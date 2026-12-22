// A9ReentrySimulation.cpp

#include "EarthReturn/A9ReentrySimulation.h"

namespace
{
	constexpr double EarthR = 6.371e6;
	constexpr double G0 = 9.80665;
	constexpr double MassKg = 5560.0;
	constexpr double AreaM2 = 12.02;
	constexpr double Cd = 1.29;
	constexpr double LiftToDrag = 0.30;
	constexpr double NoseR = 4.69;

	struct FAtmo { double Km; double Rho; };
	// ABD Standart Atmosferi 1976
	constexpr FAtmo Atmo[] = {
		{0,1.225},{2,1.007},{5,.7364},{8,.5258},{11,.3648},{15,.1948},{20,.08891},{25,.04008},{30,.01841},{35,8.463e-3},{40,3.996e-3},
		{45,1.966e-3},{50,1.027e-3},{55,5.681e-4},{60,3.097e-4},{65,1.632e-4},{70,8.283e-5},{75,3.992e-5},{80,1.846e-5},{85,8.220e-6},
		{90,3.416e-6},{95,1.393e-6},{100,5.604e-7},{110,9.708e-8},{120,2.222e-8},{130,8.152e-9} };
}

double FA9ReentrySimulation::Density(double AltitudeM)
{
	const double Km = FMath::Max(AltitudeM * 0.001, 0.0);
	constexpr int32 N = UE_ARRAY_COUNT(Atmo);
	if (Km >= Atmo[N - 1].Km) { return 0.0; }
	for (int32 i = 1; i < N; ++i)
	{
		if (Km < Atmo[i].Km)
		{
			const double F = (Km - Atmo[i - 1].Km) / (Atmo[i].Km - Atmo[i - 1].Km);
			return FMath::Exp(FMath::Lerp(FMath::Loge(Atmo[i - 1].Rho), FMath::Loge(Atmo[i].Rho), F));
		}
	}
	return 0.0;
}

double FA9ReentrySimulation::MainFill() const
{
	if (MainTime < 0.0) { return 0.0; }
	if (MainTime < ReefSeconds) { return 0.09 * FMath::Min(1.0, MainTime / 2.0); }
	return 0.09 + 0.91 * FMath::Min(1.0, (MainTime - ReefSeconds) / 4.0);
}

void FA9ReentrySimulation::Reset(double StartAltitudeM)
{
	const double Angle = EntryAngleDeg;
	const bool bAuto = bAutoBank;
	const int32 Mains = GoodMains;
	*this = FA9ReentrySimulation();
	EntryAngleDeg = Angle; bAutoBank = bAuto; GoodMains = Mains;
	AltitudeM = EntryInterfaceM;
	Speed = 11030.0;
	Gamma = FMath::DegreesToRadians(EntryAngleDeg);
	// Boşlukta geriye doğru: yörünge denklemi zaman tersinir.
	double Back = 0.0;
	while (AltitudeM < StartAltitudeM && Back < 40000.0)
	{
		constexpr double Dt = 0.1;
		const double Gr = G0 * FMath::Square(EarthR / (EarthR + AltitudeM));
		const double DV = -Gr * FMath::Sin(Gamma);
		const double DG = -(Gr / Speed - Speed / (EarthR + AltitudeM)) * FMath::Cos(Gamma);
		AltitudeM -= Speed * FMath::Sin(Gamma) * Dt;
		RangeM -= Speed * FMath::Cos(Gamma) * Dt * EarthR / (EarthR + AltitudeM);
		Speed -= DV * Dt;
		Gamma -= DG * Dt;
		Back += Dt;
	}
	SimTime = -Back;
}

void FA9ReentrySimulation::DeployDrogue()
{
	if (DrogueTime >= 0.0 || MainTime >= 0.0 || Fate != EA9ReentryFate::Flying) { return; }
	DrogueTime = 0.0;
	if (Speed > DrogueMaxSpeed) { bDrogueTorn = true; Fate = EA9ReentryFate::ChutesTorn; }
}

void FA9ReentrySimulation::DeployMains()
{
	if (MainTime >= 0.0 || Fate != EA9ReentryFate::Flying) { return; }
	MainTime = 0.0;
	if (Speed > MainMaxSpeed) { GoodMains = 0; Fate = EA9ReentryFate::ChutesTorn; }
}

void FA9ReentrySimulation::Advance(double Seconds)
{
	// Adım sabittir ve artan süre bir sonraki kareye kalır: sonuç kare hızından bağımsızdır.
	Pending += Seconds;
	while (Fate == EA9ReentryFate::Flying)
	{
		const double Dt = AltitudeM > 200000.0 ? 0.1 : 0.02;
		if (Pending < Dt) { return; }
		Step(Dt);
		Pending -= Dt;
	}
}

double FA9ReentrySimulation::AutoBankTarget() const
{
	const double GammaDeg = FMath::RadiansToDegrees(Gamma);
	if (Speed > 7900.0) { return GammaDeg < -0.6 ? 0.0 : (GammaDeg > -0.1 ? 180.0 : 90.0); }
	return GLoad < 5.0 ? 55.0 : 0.0;
}

void FA9ReentrySimulation::Step(double Dt)
{
	const double Rho = Density(AltitudeM);
	const double Q = 0.5 * Rho * Speed * Speed;
	double ChuteCdA = 0.0;
	if (MainTime >= 0.0) { ChuteCdA = MainFill() * GoodMains * 0.88 * 511.0 * 0.62; }
	else if (DrogueTime >= 0.0 && !bDrogueTorn) { ChuteCdA = DrogueFill() * 2.0 * 0.55 * 19.9 * 1.25; }
	const bool bChute = DrogueTime >= 0.0 || MainTime >= 0.0;
	const double Drag = Q * (Cd * AreaM2 + ChuteCdA);
	const double Lift = bChute ? 0.0 : Q * LiftToDrag * Cd * AreaM2 * FMath::Cos(FMath::DegreesToRadians(FMath::Clamp(AttitudeErrorDeg, 0.0, 90.0)));
	GLoad = FMath::Sqrt(Drag * Drag + Lift * Lift) / MassKg / G0;

	if (bAutoBank) { BankCommandDeg = AutoBankTarget(); }
	BankDeg += FMath::Clamp(BankCommandDeg - BankDeg, -20.0 * Dt, 20.0 * Dt);

	const double Gr = G0 * FMath::Square(EarthR / (EarthR + AltitudeM));
	const double DV = -Drag / MassKg - Gr * FMath::Sin(Gamma);
	const double DG = Lift * FMath::Cos(FMath::DegreesToRadians(BankDeg)) / (MassKg * Speed) - (Gr / Speed - Speed / (EarthR + AltitudeM)) * FMath::Cos(Gamma);
	AltitudeM += Speed * FMath::Sin(Gamma) * Dt;
	RangeM += Speed * FMath::Cos(Gamma) * Dt * EarthR / (EarthR + AltitudeM);
	Speed = FMath::Max(Speed + DV * Dt, 0.5);
	Gamma += DG * Dt;
	SimTime += Dt;
	if (DrogueTime >= 0.0) { DrogueTime += Dt; }
	if (MainTime >= 0.0) { MainTime += Dt; }

	HeatRate = 1.7415e-4 * FMath::Sqrt(Rho / NoseR) * Speed * Speed * Speed / 1.0e4;
	HeatLoad += HeatRate * Dt;
	PeakG = FMath::Max(PeakG, GLoad);
	PeakHeat = FMath::Max(PeakHeat, HeatRate);

	OverloadTime = GLoad > MaxG && !bChute ? OverloadTime + Dt : 0.0;
	BurnTime = (HeatRate > 25.0 && AttitudeErrorDeg > 35.0) ? BurnTime + Dt : 0.0;
	if (OverloadTime > 3.0 || GLoad > 20.0) { Fate = EA9ReentryFate::Overload; }
	else if (BurnTime > 4.0) { Fate = EA9ReentryFate::BurnedThrough; }
	else if (AltitudeM > 135000.0 && Gamma > 0.0) { Fate = EA9ReentryFate::SkippedOut; }
	else if (AltitudeM <= 0.0) { AltitudeM = 0.0; SplashSpeed = Speed; Fate = EA9ReentryFate::Splashed; }
}
