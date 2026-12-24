// A9MarsLandingSim.cpp

#include "Mars/A9MarsLandingSim.h"

namespace
{
	constexpr double MarsG0 = 9.80665, MarsDragArea = 1.4 * 28.0;      // sürükleme katsayısı x kesit, m2

	/** Uç noktası ve uç hızı verilen en kısa süreli yol: ivme zamanla doğrusal değişir (Apollo'nun iniş denkleminin sade biçimi). */
	bool MarsPlan(const A9MarsLanding::FState& S, const FVector& Gate, const FVector& GateV, FVector& Acc)
	{
		using namespace A9MarsLanding;
		const FVector R = Gate - S.P, G(0, 0, Gravity);
		const double M = S.Mass();
		for (double T = 4.0; T < 120.0; T += 1.0)
		{
			const FVector A0 = R * (6.0 / (T * T)) - (S.V * 4.0 + GateV * 2.0) / T, A1 = R * (-6.0 / (T * T)) + (S.V * 2.0 + GateV * 4.0) / T;
			if ((A0 + G).Size() * M > 0.80 * MaxThrust || (A1 + G).Size() * M * 0.93 > 0.80 * MaxThrust || A0.Z + Gravity < 1.0) { continue; }
			double Low = TNumericLimits<double>::Max();
			for (int32 k = 0; k <= 11; ++k) { const double t = T * k / 11.0; Low = FMath::Min(Low, S.P.Z + S.V.Z * t + A0.Z * t * t * 0.5 + (A1.Z - A0.Z) * t * t * t / (6.0 * T)); }
			if (Low > Gate.Z - 4.0) { Acc = A0; return true; }
		}
		Acc = R * (6.0 / 3600.0) - (S.V * 4.0 + GateV * 2.0) / 60.0;
		return false;
	}
}

double A9MarsLanding::Density(double Height) { return 0.0155 * FMath::Exp(-FMath::Max(0.0, Height) / 10800.0); }
double A9MarsLanding::BurnTime(const FState& S) { return S.Fuel / FMath::Max(1.0, FMath::Max(MinThrottle, S.Throttle) * MaxThrust / (Isp * MarsG0)); }

A9MarsLanding::FState A9MarsLanding::Fresh(const FVector& Target, const FVector& From)
{
	FState S;
	S.Target = Target;
	S.P = From;
	const FVector To = (Target - From).GetSafeNormal2D();
	S.V = To * 205.0 + FVector(0, 0, -62.0);
	S.Yaw = To.Rotation().Yaw;
	S.Up = (FVector(0, 0, 0.62) - To * 0.78).GetSafeNormal();
	return S;
}

void A9MarsLanding::Step(FState& S, const FInput& In, double Ground, const FVector& Wind, double Dt)
{
	const double H = S.P.Z - Ground;
	const FVector Ahead = FRotator(0.0, S.Yaw, 0.0).Vector(), Side(-Ahead.Y, Ahead.X, 0.0);
	FVector Want = FVector::UpVector;      // istenen itki yönü
	double Throttle = 0.0;
	if (S.Mode == EMode::Autopilot)
	{
		// Çubuk işareti kaydırır: yüksekte hızlı, alçakta ince.
		const FVector2D Push = In.Tilt.GetClampedToMaxSize(1.0) * FMath::Clamp(H * 0.12, 2.0, 40.0) * Dt;
		S.Target += Ahead * Push.X + Side * Push.Y;
		const FVector D = S.Target - S.P;
		const double Far = D.Size2D(), Over = S.P.Z - S.Target.Z;
		FVector A;
		if (Over > 110.0 || (Over > 60.0 && S.V.Size2D() > 16.0)) { S.bShort = !MarsPlan(S, S.Target + FVector(0, 0, 45.0), FVector(0, 0, -6.0), A); }
		else
		{
			S.bShort = false;
			double Vz = -FMath::Clamp(0.12 * Over + 0.6, 0.8, 6.0);
			if (Far > FMath::Max(4.0, Over * 0.35)) { Vz = FMath::Max(Vz, Over > 25.0 ? -0.5 : 0.6); }      // yana giderken alçalmaz
			const FVector Vd = D.GetSafeNormal2D() * FMath::Min(14.0, 0.22 * Far);
			A = FVector((Vd.X - S.V.X) * 0.55, (Vd.Y - S.V.Y) * 0.55, (Vz - S.V.Z) * 0.9);
		}
		FVector F = A + FVector(0, 0, Gravity);
		F.Z = FMath::Max(F.Z, 0.6);
		const double Side2 = F.Size2D(), Most = FMath::Tan(FMath::DegreesToRadians(Over > 300.0 ? 62.0 : Over > 60.0 ? 30.0 : 12.0)) * F.Z;
		if (Side2 > Most) { F.X *= Most / Side2; F.Y *= Most / Side2; }
		Want = F.GetSafeNormal();
		Throttle = FMath::Max(0.0, FVector::DotProduct(F, S.Up)) * S.Mass() / MaxThrust;
	}
	else if (S.Mode == EMode::Abort) { Throttle = 1.0; S.Lever = S.Throttle; }      // önce doğrulur, itki hep gövde ekseninde
	else
	{
		const FVector2D T = In.Tilt.GetClampedToMaxSize(1.0) * FMath::Tan(FMath::DegreesToRadians(32.0));
		Want = (FVector::UpVector + Ahead * T.X + Side * T.Y).GetSafeNormal();
		if (S.Mode == EMode::Rate)
		{
			S.Sink = FMath::Clamp(S.Sink - In.Gas * Dt * FMath::Clamp(H * 0.05, 1.5, 12.0), -3.0, 60.0);
			Throttle = FMath::Max(0.0, Gravity + (-S.Sink - S.V.Z) * 0.8) * S.Mass() / (MaxThrust * FMath::Max(0.45, S.Up.Z));
			S.Lever = S.Throttle;
		}
		else { S.Lever = FMath::Clamp(S.Lever + In.Gas * Dt * 0.35, 0.0, 1.0); Throttle = S.Lever; }
	}
	S.Yaw = FRotator::NormalizeAxis(S.Yaw + In.Turn * 14.0 * Dt);
	// Gövde saniyede en çok 12 derece döner; motorların gazı saniyede yarım kademe değişir.
	const double Angle = FMath::Acos(FMath::Clamp(FVector::DotProduct(Want, S.Up), -1.0, 1.0));
	if (Angle > 1e-6) { S.Up = (S.Up + (Want - S.Up) * FMath::Min(1.0, FMath::DegreesToRadians(12.0) * Dt / Angle)).GetSafeNormal(); }
	S.Throttle += FMath::Clamp(FMath::Clamp(Throttle, MinThrottle, 1.0) - S.Throttle, -0.5 * Dt, 0.5 * Dt);
	if (S.Fuel <= 0.0) { S.Throttle = 0.0; }
	const FVector Rel = S.V - Wind, Push = S.Up * (S.Throttle * MaxThrust / S.Mass()) - Rel * (0.5 * Density(H) * Rel.Size() * MarsDragArea / S.Mass());
	S.Load = Push.Size() / MarsG0;
	S.V += (Push - FVector(0, 0, Gravity)) * Dt;
	S.P += S.V * Dt;
	S.Fuel = FMath::Max(0.0, S.Fuel - S.Throttle * MaxThrust / (Isp * MarsG0) * Dt);
	S.Clock += Dt;
}

A9MarsLanding::EEnd A9MarsLanding::Judge(double Down, double Slide, double Lean, double Slope)
{
	if (Down > 6.0 || Slide > 3.0 || Lean > 20.0 || Slope > 18.0) { return EEnd::Lost; }
	return Down > 2.5 || Slide > 1.2 || Lean > 8.0 || Slope > 10.0 ? EEnd::Hard : EEnd::Safe;
}

bool A9MarsLanding::SelfTest(FString& Out)
{
	// Kılavuz on iki başlangıçta ve üç sapmada işarete inmeli; kasıtlı yakıtsız araç düşmeli.
	bool bOk = true;
	double WorstMiss = 0.0, WorstDown = 0.0, LeastFuel = Tank, MostLoad = 0.0;
	for (int32 k = 0; k < 12; ++k)
	{
		FState S = Fresh(FVector(0, 0, 0), FRotator(0.0, 30.0 * k, 0.0).Vector() * (4200.0 + 60.0 * (k % 3)) + FVector(0, 0, 2400.0 - 40.0 * (k % 4)));
		const int32 Swerve = k % 3;
		for (int32 i = 0; i < 20000 && S.P.Z > S.Target.Z; ++i)
		{
			if (Swerve == 1 && FMath::IsNearlyEqual(S.Clock, 30.0, 0.012)) { S.Target += FVector(150, -100, 3); }
			if (Swerve == 2 && FMath::IsNearlyEqual(S.Clock, 48.0, 0.012)) { S.Target += FVector(-60, 70, 2); }
			Step(S, FInput(), S.Target.Z, FVector(6, 2, 0), 0.025);
			MostLoad = FMath::Max(MostLoad, S.Load);
		}
		const double Miss = FVector::Dist2D(S.P, S.Target), Lean = FMath::RadiansToDegrees(FMath::Acos(S.Up.Z));
		WorstMiss = FMath::Max(WorstMiss, Miss); WorstDown = FMath::Max(WorstDown, -S.V.Z); LeastFuel = FMath::Min(LeastFuel, S.Fuel);
		bOk &= S.Fuel > 0.0 && Judge(-S.V.Z, S.V.Size2D(), Lean, 0.0) == EEnd::Safe;
	}
	FState D = Fresh(FVector::ZeroVector, FVector(-4200, 0, 2400));
	D.Fuel = 1500.0;
	for (int32 i = 0; i < 20000 && D.P.Z > 0.0; ++i) { Step(D, FInput(), 0.0, FVector::ZeroVector, 0.025); }
	bOk &= Judge(-D.V.Z, D.V.Size2D(), 0.0, 0.0) == EEnd::Lost;
	// Elle: alçalma hızı tutulur.
	FState R;
	R.P = FVector(0, 0, 200); R.Target = FVector::ZeroVector; R.Mode = EMode::Rate; R.Sink = 4.0;
	for (int32 i = 0; i < 400; ++i) { Step(R, FInput(), 0.0, FVector::ZeroVector, 0.025); }
	bOk &= FMath::IsNearlyEqual(-R.V.Z, 4.0, 0.15);
	// Vazgeçme: 60 m'de 12 m/s ile düşerken yere değmeden yükselmeli.
	FState Q;
	Q.P = FVector(0, 0, 60); Q.V = FVector(0, 0, -12); Q.Fuel = 3000.0; Q.Mode = EMode::Abort;
	double Low = 60.0;
	for (int32 i = 0; i < 800; ++i) { Step(Q, FInput(), 0.0, FVector::ZeroVector, 0.025); Low = FMath::Min(Low, Q.P.Z); }
	bOk &= Low > 5.0 && Q.V.Z > 20.0;
	bOk &= WorstMiss < 2.0 && WorstDown < 1.2 && LeastFuel > 800.0;
	Out = FString::Printf(TEXT("12 iniş: en çok sapma %.1f m, değme %.2f m/s, en az yakıt %.0f kg, en çok yük %.2f g; yakıtsız %.0f m/s; elle alçalma %.2f; vazgeçme en alçak %.0f m"), WorstMiss, WorstDown, LeastFuel, MostLoad, -D.V.Z, -R.V.Z, Low);
	return bOk;
}
