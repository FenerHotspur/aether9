// A9Stepper.cpp : bkz. A9Stepper.h.
#include "Florida/A9Stepper.h"

namespace { double Ease9(double T) { T = FMath::Clamp(T, 0.0, 1.0); return T * T * (3.0 - 2.0 * T); } }

bool FA9Stepper::Go(float Dt, const AA9CrewBody& Body, const FVector& To, double Face, double Top, TFunctionRef<double(const FVector&)> Floor, FA9BodyAct& Act, FVector& Hips)
{
	const FVector Way(To.X - P.X, To.Y - P.Y, 0.0); const double Left = Way.Size(); const bool bThere = Left < 2.5; const FVector Dir = bThere ? FVector::ZeroVector : Way / Left;
	// Uzaktaysa önce yüzünü döner, sonra yürür; bir adımlık yere yan basar.
	const bool bSide = Left < 45.0; const double WantYaw = bThere || bSide ? Face : FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X)), Err = FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, WantYaw));
	const double WantV = bThere ? 0.0 : bSide ? FMath::Min(Top, 14.0 + Left * 1.4) : FMath::Min(Top, 9.0 + Left * 1.1) * FMath::Clamp(1.25 - Err / 62.0, 0.0, 1.0);
	Speed = FMath::FInterpConstantTo(Speed, WantV, static_cast<double>(Dt), WantV > Speed ? 130.0 : 170.0);
	Yaw = FRotator::NormalizeAxis(Yaw + (bFirst ? 0.0 : FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, WantYaw) * 3.0, -120.0, 120.0) * Dt));
	const FVector Fwd = FRotator(0.0, Yaw, 0.0).Vector(), Right(-Fwd.Y, Fwd.X, 0.0), Vel = Dir * Speed; P += Dir * FMath::Min(Speed * Dt, Left);
	const double Ground = Floor(FVector(P.X, P.Y, Up)); Up = bFirst ? Ground : FMath::FInterpTo(Up, Ground, static_cast<double>(Dt), 9.0);

	const FA9Gait& G9 = AA9CrewBody::Gait(); const double LegK = Body.LegCm() / FMath::Max(40.f, G9.Leg), Usual = G9.Ok() ? G9.Stride * 0.826 : 85.0, Big = FMath::Clamp(FMath::Sqrt(FMath::Max(Speed, 1.0) / Usual), 0.50, 1.32);
	const bool bGait = G9.Ok() && !bThere && !bSide && Speed > (Gait > 0.5 ? 28.0 : 36.0); Gait = bFirst ? (bGait ? 1.0 : 0.0) : FMath::FInterpConstantTo(Gait, bGait ? 1.0 : 0.0, static_cast<double>(Dt), 3.6);
	const FVector Base(P.X, P.Y, 0.0); auto Ideal = [&](int32 s) { return Base + Right * (s ? 9.5 : -9.5); };
	if (bFirst) { for (int32 s = 0; s < 2; ++s) { Plant[s] = Foot[s] = From[s] = Lock[s] = Ideal(s); Step[s] = 1.f; bLock[s] = false; } }
	if (bGait && !bLock[0])      // geride kalan ayak ilk kalkandır
	{
		Phase = FVector::DotProduct(Foot[0] - Base, Fwd) < FVector::DotProduct(Foot[1] - Base, Fwd) ? 0.56 : 0.06; for (int32 s = 0; s < 2; ++s) { Lock[s] = Foot[s]; bLock[s] = true; }
	}
	Hips = FVector(P.X, P.Y, Up + Body.HipUp() - 2.6);
	if (bGait)
	{
		const double Tour = G9.Stride * LegK * Big, Reach = LegK * Big, Mild = FMath::Clamp(Big, 0.55, 1.1), Toe = Body.FootCm(), Was = Phase; constexpr double Off = 0.56, Rest = 0.15;      // Off: parmak ucu kalkar; Rest: taban tümüyle yerde
		Phase = FMath::Fmod(Phase + Speed * Dt / Tour, 1.0); const double RestOn = (G9.Sample(Rest).On + 4.0) * Reach - Toe;
		for (int32 s = 0; s < 2; ++s)
		{
			const double Q = FMath::Fmod(Phase + (s ? 0.5 : 0.0), 1.0), Q0 = FMath::Fmod(Was + (s ? 0.5 : 0.0), 1.0); const FA9Gait::FAt A = G9.Sample(Q);
			if (Q < Off) { if (Q0 >= Off) { Lock[s] = Foot[s]; } Foot[s] = Lock[s]; }
			else { const FVector Land = Ideal(s) + Fwd * ((1.0 - Q + Rest) * Tour + RestOn); Foot[s] = FMath::Lerp(Lock[s], Land, Ease9((Q - Off) / (0.985 - Off))); }
			Foot[s].Z = 0.0; const double Tilt = A.Tilt * Mild, Rise = FMath::Max(0.0, A.Lift * Mild - FMath::Max(0.0, FMath::Sin(FMath::DegreesToRadians(-Tilt))) * (Toe + 5.0));
			Plant[s] = From[s] = Foot[s]; Step[s] = Q < Off ? 1.f : 0.f; const FVector T = Foot[s] + Fwd * Toe;
			Act.Foot[s] = FVector(Foot[s].X, Foot[s].Y, Floor(FVector(T.X, T.Y, Up)) + (Q < Off ? 0.0 : Rise)); Act.Heel[s] = static_cast<float>(Tilt);
		}
		const FA9Gait::FAt H0 = G9.Sample(Phase);
		Hips += Fwd * (H0.HipOn * Reach) - Right * (H0.HipLeft * 0.55) + FVector(0.0, 0.0, FMath::Lerp(0.0, 4.4 + H0.HipUp * LegK - FMath::Max(0.0, Big * Big - 1.0) * 3.6, Gait));
	}
	else
	{
		const double Span = FMath::Lerp(0.36, 0.46, FMath::Clamp(Speed / 100.0, 0.0, 1.0)); double Dip = 0.0;
		if (Step[0] >= 1.f && Step[1] >= 1.f)
		{
			const FVector G = Vel.GetSafeNormal(); const double D0 = FVector::Dist2D(Plant[0], Ideal(0)), D1 = FVector::Dist2D(Plant[1], Ideal(1)), B0 = FVector::DotProduct(Ideal(0) - Plant[0], G), B1 = FVector::DotProduct(Ideal(1) - Plant[1], G);
			const int32 s = Speed > 8.0 ? (B0 > B1 ? 0 : 1) : (D0 > D1 ? 0 : 1); if (FMath::Max(D0, D1) > 6.0) { From[s] = Plant[s]; Step[s] = 0.f; }
		}
		for (int32 s = 0; s < 2; ++s)
		{
			if (Step[s] < 1.f)
			{
				const FVector To1 = Ideal(s) + Vel * ((1.0 - Step[s]) * Span + Span * 0.5); Step[s] = FMath::Min(1.f, Step[s] + Dt / static_cast<float>(Span)); Foot[s] = FMath::Lerp(From[s], To1, Ease9(Step[s]));
				Foot[s].Z = FMath::Sin(UE_DOUBLE_PI * FMath::Pow(static_cast<double>(Step[s]), 0.85)) * FMath::Clamp(FVector::Dist2D(From[s], To1) * 0.09, 1.2, 4.0); if (Step[s] >= 1.f) { Plant[s] = FVector(Foot[s].X, Foot[s].Y, 0.0); Foot[s] = Plant[s]; }
			}
			else { Foot[s] = Plant[s]; }
			Dip = FMath::Max(Dip, FMath::Abs(FVector::DotProduct(Foot[s] - Base, Fwd))); Act.Foot[s] = FVector(Foot[s].X, Foot[s].Y, Foot[s].Z + Floor(FVector(Foot[s].X, Foot[s].Y, Up))); bLock[s] = false;
		}
		Hips.Z += 1.6 - FMath::Min(6.0, Dip * Dip / 210.0);
	}
	Act.Phase = static_cast<float>(Phase); Act.Gait = static_cast<float>(Ease9(Gait)); Act.Stand = 1.f; Act.Still = 1.f; bFirst = false;
	return bThere && FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Face)) < 6.0;
}
