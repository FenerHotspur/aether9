// A9TrajectorySimulation.cpp

#include "Expedition/A9TrajectorySimulation.h"

namespace
{
	constexpr double Pi = 3.14159265358979323846;
	double Clamp01(double V) { return V < 0.0 ? 0.0 : (V > 1.0 ? 1.0 : V); }
	double ClampD(double V, double A, double B) { return V < A ? A : (V > B ? B : V); }
}

double FA9Vec2::Len() const { return FMath::Sqrt(X * X + Y * Y); }
FA9Vec2 FA9Vec2::Unit() const { const double L = Len(); return L > 1e-12 ? FA9Vec2(X / L, Y / L) : FA9Vec2(1.0, 0.0); }

const FA9TrajectorySimulation::FStage FA9TrajectorySimulation::Launch[3] = {
	{ 132000.0, 2140000.0, 34.5e6, 39.0e6, 283.0 },
	{ 40000.0, 452000.0, 4.6e6, 5.14e6, 421.0 },
	{ 13500.0, 107000.0, 0.95e6, 1.03e6, 421.0 } };

double FA9TrajectorySimulation::Density(double A)
{
	// Üstel katmanlar: ABD Standart Atmosferi 1976'ya 100 km'ye kadar birkaç yüzde içinde yeter.
	if (A > 180000.0) { return 0.0; }
	if (A < 11000.0) { return 1.225 * FMath::Exp(-A / 9700.0); }
	if (A < 25000.0) { return 0.3946 * FMath::Exp(-(A - 11000.0) / 6500.0); }
	return 0.0458 * FMath::Exp(-(A - 25000.0) / 6900.0);
}

FA9Vec2 FA9TrajectorySimulation::MoonPos(double T) const { const double A = MoonAngle0 + MoonRate * T; return FA9Vec2(MoonDistance * FMath::Cos(A), MoonDistance * FMath::Sin(A)); }
FA9Vec2 FA9TrajectorySimulation::MoonVel(double T) const { const double A = MoonAngle0 + MoonRate * T, W = MoonDistance * MoonRate; return FA9Vec2(-W * FMath::Sin(A), W * FMath::Cos(A)); }

FA9Vec2 FA9TrajectorySimulation::Gravity(const FA9Vec2& Pos, double T) const
{
	const double R = Pos.Len();
	FA9Vec2 A = Pos * (-EarthMu / (R * R * R));
	const FA9Vec2 M = MoonPos(T), D = Pos - M;
	const double L = D.Len();
	A = A + D * (-MoonMu / (L * L * L));
	// Dünya merkezi de Ay'a düşer: dolaylı terim (çerçeve Dünya merkezli).
	A = A - M * (MoonMu / (MoonDistance * MoonDistance * MoonDistance));
	return A;
}

double FA9TrajectorySimulation::ThrustNow() const
{
	if (Stage >= 3) { return Prop > 0.0 ? CruiseEngineN : 0.0; }
	if (Prop <= 0.0) { return 0.0; }
	const FStage& S = Launch[Stage];
	const double Sea = Clamp01(Density(FMath::Max(EarthAltitude(), 0.0)) / 1.225);
	return S.ThrustVac + (S.ThrustSL - S.ThrustVac) * Sea;
}

void FA9TrajectorySimulation::ResetOnPad()
{
	const double Moon = MoonAngle0;
	*this = FA9TrajectorySimulation();
	MoonAngle0 = Moon;
	P = FA9Vec2(0.0, EarthR);
	// Fırlatma yeri doğuya 408 m/s döner (28.5 derece enlem). Doğu = -X (saat yönü tersine yörünge).
	V = FA9Vec2(-408.0, 0.0);
	Stage = 0;
	Prop = Launch[0].PropKg;
	Mass = PayloadKg;
	for (const FStage& S : Launch) { Mass += S.DryKg + S.PropKg; }
}

void FA9TrajectorySimulation::SetCruise(double PropKg, bool bWithLander)
{
	Stage = 3;
	Prop = PropKg;
	Mass = PayloadKg - CruisePropKg - (bWithLander ? 0.0 : LanderKg) + PropKg;
	Throttle = 0.0;
	bPitchFromVelocity = true;
	Pitch = 0.0;
}

bool FA9TrajectorySimulation::DropStage()
{
	if (Stage >= 3) { return false; }
	Mass -= Launch[Stage].DryKg + Prop;
	++Stage;
	Throttle = 0.0;
	if (Stage < 3) { Prop = Launch[Stage].PropKg; }
	else { Mass = PayloadKg - (CruisePropKg - ShipProp); Prop = ShipProp; bPitchFromVelocity = true; Pitch = 0.0; }
	return true;
}

double FA9TrajectorySimulation::PickStep() const
{
	const double A = EarthAltitude(), B = MoonAltitude();
	if (Throttle > 0.0 || A < 200000.0) { return 0.25; }
	return ClampD(FMath::Min(A / 9000.0 * 0.9, B / 2200.0 * 0.9), 2.0, 240.0);
}

void FA9TrajectorySimulation::Step(double H)
{
	const double T = Time;
	auto Force = [this](const FA9Vec2& Pos, const FA9Vec2& Vel, double At)
	{
		FA9Vec2 A = Gravity(Pos, At);
		const double Alt = Pos.Len() - EarthR;
		if (Throttle > 0.0 && Mass > 1.0)
		{
			FA9Vec2 Dir;
			if (bMoonRetro)
			{
				const FA9Vec2 R = Pos - MoonPos(At), U = Vel - MoonVel(At), Up = R.Unit();
				const FA9Vec2 Along = Up.Perp() * (U.Dot(Up.Perp()) >= 0.0 ? 1.0 : -1.0);
				Dir = Along * -FMath::Cos(Pitch) + Up * FMath::Sin(Pitch);
			}
			else if (bPitchFromVelocity)
			{
				const FA9Vec2 Rel = (Pos - MoonPos(At)).Len() < 6.0e7 ? Vel - MoonVel(At) : Vel;
				const FA9Vec2 U = Rel.Unit();
				Dir = U * FMath::Cos(Pitch) + U.Perp() * FMath::Sin(Pitch);
			}
			else
			{
				const FA9Vec2 Up = Pos.Unit(), East = Up.Perp();
				Dir = East * FMath::Cos(Pitch) + Up * FMath::Sin(Pitch);
			}
			A = A + Dir * (ThrustNow() * Throttle / Mass);
		}
		if (Alt < 180000.0 && Stage < 3)
		{
			const FA9Vec2 Air = Vel - Pos.Unit().Perp() * 408.0;
			const double S = Air.Len(), CdA = Stage == 0 ? 80.0 * 0.45 : 80.0 * 0.6;
			A = A - Air.Unit() * (0.5 * Density(Alt) * S * S * CdA / FMath::Max(Mass, 1.0));
		}
		return A;
	};
	const FA9Vec2 K1v = Force(P, V, T), K1p = V;
	const FA9Vec2 K2v = Force(P + K1p * (H * 0.5), V + K1v * (H * 0.5), T + H * 0.5), K2p = V + K1v * (H * 0.5);
	const FA9Vec2 K3v = Force(P + K2p * (H * 0.5), V + K2v * (H * 0.5), T + H * 0.5), K3p = V + K2v * (H * 0.5);
	const FA9Vec2 K4v = Force(P + K3p * H, V + K3v * H, T + H), K4p = V + K3v * H;
	const FA9Vec2 G = Gravity(P, T);
	GLoad = (K1v - G).Len() / G0;
	P = P + (K1p + K2p * 2.0 + K3p * 2.0 + K4p) * (H / 6.0);
	V = V + (K1v + K2v * 2.0 + K3v * 2.0 + K4v) * (H / 6.0);
	Time += H;
	if (Throttle > 0.0)
	{
		const double Isp = Stage >= 3 ? CruiseIsp : Launch[Stage].Isp;
		const double Burn = FMath::Min(ThrustNow() * Throttle / (Isp * G0) * H, Prop);
		Prop -= Burn;
		Mass -= Burn;
		if (Prop <= 0.0) { Prop = 0.0; Throttle = 0.0; }
	}
	const double Alt = EarthAltitude();
	const FA9Vec2 Air = V - P.Unit().Perp() * 408.0;
	DynamicQ = Stage < 3 ? 0.5 * Density(FMath::Max(Alt, 0.0)) * Air.Dot(Air) : 0.0;
	MaxQ = FMath::Max(MaxQ, DynamicQ);
	if (Alt < -1.0) { bImpact = true; ImpactBody = 1; }
	if (MoonAltitude() < 0.0) { bImpact = true; ImpactBody = 2; }
}

void FA9TrajectorySimulation::Advance(double Dt)
{
	double Left = Dt;
	for (int32 i = 0; i < 20000 && Left > 1e-9 && !bImpact; ++i)
	{
		const double H = FMath::Min(PickStep(), Left);
		// Rampada: itki ağırlığı geçene kadar durur.
		if (Stage == 0 && EarthAltitude() < 1.0 && (Throttle <= 0.0 || ThrustNow() * Throttle < Mass * G0))
		{
			const double Ang = 408.0 / EarthR * H;
			const FA9Vec2 U = P.Unit();
			P = (U * FMath::Cos(Ang) + U.Perp() * FMath::Sin(Ang)) * EarthR;
			V = P.Unit().Perp() * 408.0;
			Time += H;
			GLoad = 1.0;
		}
		else { Step(H); }
		Left -= H;
	}
}

namespace
{
	FA9Orbit Elements(const FA9Vec2& R, const FA9Vec2& V, double Mu, double Body)
	{
		FA9Orbit O;
		const double L = R.Len(), S = V.Len();
		O.AltitudeM = L - Body;
		O.Speed = S;
		O.VerticalSpeed = V.Dot(R.Unit());
		O.HorizontalSpeed = FMath::Abs(R.Unit().Cross(V));
		const double E = S * S * 0.5 - Mu / L, H = R.Cross(V);
		O.Eccentricity = FMath::Sqrt(FMath::Max(0.0, 1.0 + 2.0 * E * H * H / (Mu * Mu)));
		O.PeriapsisM = H * H / Mu / (1.0 + O.Eccentricity) - Body;
		O.bClosed = E < 0.0;
		if (O.bClosed)
		{
			const double A = -Mu / (2.0 * E);
			O.ApoapsisM = A * (1.0 + O.Eccentricity) - Body;
			O.PeriodS = 2.0 * Pi * FMath::Sqrt(A * A * A / Mu);
		}
		else { O.ApoapsisM = -1.0; }
		return O;
	}
}

FA9Orbit FA9TrajectorySimulation::EarthOrbit() const { return Elements(P, V, EarthMu, EarthR); }
FA9Orbit FA9TrajectorySimulation::MoonOrbit() const { return Elements(P - MoonPos(Time), V - MoonVel(Time), MoonMu, MoonR); }

double FA9TrajectorySimulation::LaunchGuidance() const
{
	const double Alt = EarthAltitude();
	const FA9Orbit O = EarthOrbit();
	if (Alt < 250.0) { return Pi * 0.5; }
	if (Stage == 0)
	{
		// Yerçekimi dönüşü: yanma ilerledikçe dikten yataya yatar.
		const double Burn = 1.0 - Prop / Launch[0].PropKg;
		const double Deg = 90.0 - 66.0 * FMath::Pow(Clamp01((Burn - 0.05) / 0.95), 0.72);
		return Deg * Pi / 180.0;
	}
	// Üst kademeler: hedef irtifaya yumuşak varış için gereken düşey ivme.
	const double R = P.Len(), Grav = EarthMu / (R * R) - O.HorizontalSpeed * O.HorizontalSpeed / R;
	const double A = FMath::Max(ThrustNow() / FMath::Max(Mass, 1.0), 0.5);
	const double VGo = FMath::Max(FMath::Sqrt(EarthMu / (EarthR + ParkingM)) - O.HorizontalSpeed, 0.0);
	double TGo = ClampD(VGo / A, 25.0, 420.0);
	const double Err = ParkingM - Alt;
	// Sabit iki uçlu çözüm: h(T)=hedef, vs(T)=0.
	const double Need = 6.0 * Err / (TGo * TGo) - 4.0 * O.VerticalSpeed / TGo;
	return FMath::Asin(ClampD((Need + Grav) / A, -0.45, 0.80));
}

double FA9TrajectorySimulation::InsertionGuidance() const
{
	const FA9Orbit O = MoonOrbit();
	const double R = MoonR + O.AltitudeM, Grav = MoonMu / (R * R) - O.HorizontalSpeed * O.HorizontalSpeed / R;
	const double A = FMath::Max(ThrustNow() / FMath::Max(Mass, 1.0), 0.5);
	const double TGo = ClampD((O.HorizontalSpeed - FMath::Sqrt(MoonMu / R)) / A, 20.0, 500.0);
	const double Need = 6.0 * (LunarOrbitM - O.AltitudeM) / (TGo * TGo) - 4.0 * O.VerticalSpeed / TGo;
	return FMath::Asin(ClampD((Need + Grav) / A, -0.7, 0.7));
}

void FA9TrajectorySimulation::Impulse(const FA9Vec2& Dir, double Dv)
{
	V = V + Dir.Unit() * Dv;
	const double Burn = FMath::Min(Mass * (1.0 - FMath::Exp(-FMath::Abs(Dv) / (CruiseIsp * G0))), Prop);
	Prop -= Burn;
	Mass -= Burn;
}

void FA9TrajectorySimulation::Coast(FA9TrajectorySimulation& S, double H) { S.Step(H); }

FA9Prediction FA9TrajectorySimulation::PredictMoon(double MaxS) const
{
	FA9TrajectorySimulation S = *this;
	S.Throttle = 0.0;
	FA9Prediction Out;
	double Best = S.MoonRange(), Last = Best;
	const double T0 = S.Time;
	bool bClosing = false;
	while (S.Time - T0 < MaxS && !S.bImpact)
	{
		const double Range = S.MoonRange();
		// Yakın geçişte daha ince adım.
		const double H = ClampD(FMath::Min(S.EarthAltitude() / 9000.0, (Range - MoonR * 0.8) / 2300.0), 2.0, 600.0);
		S.Step(H);
		const double Now = S.MoonRange();
		if (Now < Last) { bClosing = true; if (Now < Best) { Best = Now; Out.PeriluneTime = S.Time - T0; } }
		else if (bClosing && Now < 7.0e7) { break; }
		Last = Now;
	}
	if (S.bImpact && S.ImpactBody == 2)
	{
		// Yüzeye çarpıyor: iki cisimle yeraltı en yakın noktası.
		Out.PeriluneM = S.MoonOrbit().PeriapsisM;
		Out.PeriluneTime = S.Time - T0;
		return Out;
	}
	Out.PeriluneM = Best < 6.6e7 ? Best - MoonR : -1.0;
	return Out;
}

FA9Prediction FA9TrajectorySimulation::PredictEarth(double MaxS) const
{
	FA9TrajectorySimulation S = *this;
	S.Throttle = 0.0;
	S.Stage = 3;
	FA9Prediction Out;
	const double T0 = S.Time;
	double Last = S.P.Len();
	while (S.Time - T0 < MaxS && !S.bImpact)
	{
		const double Alt = S.EarthAltitude();
		if (Alt < 6.0e7 && S.MoonRange() > 1.0e8)
		{
			// Dünya'nın çekim alanı baskın: iki cisim yeter.
			const FA9Orbit O = S.EarthOrbit();
			if (S.V.Dot(S.P) < 0.0)
			{
				Out.PerigeeM = O.PeriapsisM;
				Out.EntryTime = S.Time - T0;
				if (O.PeriapsisM < EntryInterfaceM)
				{
					const double R = EarthR + EntryInterfaceM, E = O.Speed * O.Speed * 0.5 - EarthMu / S.P.Len(), H = FMath::Abs(S.P.Cross(S.V));
					const double Ve = FMath::Sqrt(2.0 * (E + EarthMu / R));
					Out.EntryAngleDeg = -FMath::Acos(ClampD(H / (R * Ve), -1.0, 1.0)) * 180.0 / Pi;
				}
				return Out;
			}
		}
		const double H = ClampD(FMath::Min(Alt / 9000.0, (S.MoonRange() - MoonR * 0.8) / 2300.0), 2.0, 600.0);
		S.Step(H);
		Last = S.P.Len();
	}
	Out.PerigeeM = 1.0e9;
	(void)Last;
	return Out;
}

bool FA9TrajectorySimulation::AimMoon(double Target)
{
	// Anma yanması: üçüncü kademenin kalan yakıtıyla hız yönünde, enerji -~0.9 MJ/kg'e (yaklaşık üç günlük yol) kadar.
	FA9TrajectorySimulation Burn = *this;
	Burn.bPitchFromVelocity = true;
	Burn.Pitch = 0.0;
	Burn.Throttle = 1.0;
	const double Start = Burn.Time;
	while (Burn.EarthOrbit().ApoapsisM < 5.6e8 && Burn.EarthOrbit().bClosed && Burn.Throttle > 0.0 && Burn.Time - Start < 900.0) { Burn.Step(Burn.EarthOrbit().ApoapsisM > 3.6e8 ? 0.05 : 0.5); }   // kesme anı duyarlı: 0,5 s adım hedefi Ay'ın merkezine kaydırıyordu
	if (Burn.Prop <= 0.0) { return false; }
	auto Miss = [&Burn](double Angle)
	{
		FA9TrajectorySimulation T = Burn;
		T.MoonAngle0 = Angle;
		// Ay'a göre işaretli en yakın geçiş: önünden mi arkasından mı.
		T.Throttle = 0.0;
		double Last = T.MoonRange();
		const double T0 = T.Time;
		bool bClosing = false;
		while (T.Time - T0 < 4.8e5 && !T.bImpact)
		{
			T.Step(ClampD(FMath::Min(T.EarthAltitude() / 9000.0, (T.MoonRange() - MoonR * 0.8) / 2300.0), 2.0, 600.0));
			const double Now = T.MoonRange();
			if (Now < Last) { bClosing = true; }
			else if (bClosing) { break; }
			Last = Now;
		}
		const FA9Vec2 R = T.P - T.MoonPos(T.Time), U = T.V - T.MoonVel(T.Time);
		const double E = U.Dot(U) * 0.5 - MoonMu / R.Len(), H = R.Cross(U);
		const double Ecc = FMath::Sqrt(FMath::Max(0.0, 1.0 + 2.0 * E * H * H / (MoonMu * MoonMu)));
		const double Rp = H * H / MoonMu / (1.0 + Ecc);
		return H < 0.0 ? Rp : -Rp;    // negatif açısal momentum: Ay'ın önünden, saat yönünde (serbest dönüş yönü)
	};
	const double Want = MoonR + Target;
	// Kaba tarama, sonra ikiye bölme.
	const FA9Vec2 Dir = Burn.P.Unit();
	const double Base = FMath::Atan2(Dir.Y, Dir.X) - MoonRate * Burn.Time;
	double PrevA = 0.0, PrevM = 0.0;
	bool bHave = false;
	for (double D = 1.9; D < 3.6; D += 0.01)
	{
		const double A = Base + D, M = Miss(A) - Want;
		if (bHave && PrevM * M < 0.0 && FMath::Abs(PrevM) < 6.0e7 && FMath::Abs(M) < 6.0e7)
		{
			double Lo = PrevA, Hi = A, FLo = PrevM;
			for (int32 i = 0; i < 40; ++i)
			{
				const double Mid = 0.5 * (Lo + Hi), FMid = Miss(Mid) - Want;
				if (FLo * FMid <= 0.0) { Hi = Mid; } else { Lo = Mid; FLo = FMid; }
			}
			const double Sol = 0.5 * (Lo + Hi);
			if (FMath::Abs(Miss(Sol) - Want) < 20000.0) { MoonAngle0 = Sol; return true; }
		}
		PrevA = A; PrevM = M; bHave = true;
	}
	return false;
}

void FA9TrajectorySimulation::RaiseOrbit(double Alt)
{
	const double R = EarthR + Alt;
	const FA9Vec2 U = P.Unit();
	const double Way = V.Dot(U.Perp()) >= 0.0 ? 1.0 : -1.0;
	P = U * R;
	V = U.Perp() * (Way * FMath::Sqrt(EarthMu / R));
}

void FA9TrajectorySimulation::PlaceInParkingOrbit(double AltitudeM)
{
	Stage = 2;
	const double R = EarthR + AltitudeM;
	P = FA9Vec2(-R * 0.62, R * FMath::Sqrt(1.0 - 0.62 * 0.62));
	V = P.Unit().Perp() * FMath::Sqrt(EarthMu / R);
	Prop = 74000.0;
	Mass = PayloadKg - (CruisePropKg - ShipProp) + Launch[2].DryKg + Prop;
	Throttle = 0.0;
	bImpact = false;
}

void FA9TrajectorySimulation::PlaceInLunarOrbit(double Alt, double Phase)
{
	const FA9Vec2 M = MoonPos(Time), U(FMath::Cos(Phase), FMath::Sin(Phase));
	const double R = MoonR + Alt;
	P = M + U * R;
	V = MoonVel(Time) - U.Perp() * FMath::Sqrt(MoonMu / R);   // saat yönünde
	Throttle = 0.0;
	bImpact = false;
}

bool FA9TrajectorySimulation::PlanReturn(double TargetDeg, double& OutWait, double& OutDv) const
{
	const double Period = MoonOrbit().PeriodS;
	if (!(Period > 0.0)) { return false; }
	auto Try = [this](double Wait, double Dv)
	{
		FA9TrajectorySimulation S = *this;
		S.Throttle = 0.0;
		S.Advance(Wait);
		// Sonlu yanma: aynı motorla, hız yönünde.
		S.bPitchFromVelocity = true; S.Pitch = 0.0; S.Throttle = 1.0;
		double Got = 0.0;
		while (Got < Dv && S.Throttle > 0.0) { const double A = S.Accel(); const double H = FMath::Min(0.5, (Dv - Got) / FMath::Max(A, 0.1)); Got += A * H; S.Step(FMath::Max(H, 1e-3)); }
		S.Throttle = 0.0;
		return S.PredictEarth();
	};
	// Yörüngedeki yanma noktası taranır; Dünya'ya en yakın geçiş istenen açıyı verince ikiye bölünür.
	double BestWait = -1.0;
	const double Dv = 960.0;
	double PrevW = 0.0, PrevE = 0.0;
	bool bHave = false;
	const double WantPerigee = [TargetDeg]()
	{
		// Parabolik dönüş için açı -> yerberi yüksekliği.
		const double R = EarthR + EntryInterfaceM, C = FMath::Cos(TargetDeg * Pi / 180.0);
		return R * C * C - EarthR;
	}();
	for (double W = 600.0; W < 600.0 + Period * 1.02; W += Period / 90.0)
	{
		const FA9Prediction Q = Try(W, Dv);
		const double E = Q.PerigeeM - WantPerigee;
		if (bHave && PrevE * E < 0.0 && FMath::Abs(PrevE) < 9.0e7 && FMath::Abs(E) < 9.0e7)
		{
			double Lo = PrevW, Hi = W, FLo = PrevE;
			for (int32 i = 0; i < 26; ++i)
			{
				const double Mid = 0.5 * (Lo + Hi), FMid = Try(Mid, Dv).PerigeeM - WantPerigee;
				if (FLo * FMid <= 0.0) { Hi = Mid; } else { Lo = Mid; FLo = FMid; }
			}
			BestWait = 0.5 * (Lo + Hi);
			if (FMath::Abs(Try(BestWait, Dv).PerigeeM - WantPerigee) < 60000.0) { break; }
			BestWait = -1.0;
		}
		PrevW = W; PrevE = E; bHave = true;
	}
	OutWait = BestWait;
	OutDv = Dv;
	return BestWait > 0.0;
}

// ---------------------------------------------------------------------------
// Ay'dan kalkış
// ---------------------------------------------------------------------------

double FA9AscentSimulation::Guidance() const
{
	if (Time < 10.0 || AltitudeM < 90.0) { return Pi * 0.5; }
	const double R = FA9TrajectorySimulation::MoonR + AltitudeM;
	const double Grav = FA9TrajectorySimulation::MoonMu / (R * R) - HorizontalSpeed * HorizontalSpeed / R;
	const double A = ThrustN / (DryKg + Prop);
	const double TGo = ClampD((TargetSpeed - HorizontalSpeed) / A, 12.0, 420.0);
	const double Need = 6.0 * (TargetAltM - AltitudeM) / (TGo * TGo) - 4.0 * VerticalSpeed / TGo;
	return FMath::Asin(ClampD((Need + Grav) / A, -0.5, 0.80));
}

void FA9AscentSimulation::Advance(double Dt)
{
	double Left = Dt;
	while (Left > 1e-9 && !bCrashed)
	{
		const double H = FMath::Min(Left, 0.05);
		const double R = FA9TrajectorySimulation::MoonR + AltitudeM;
		const double Mass = DryKg + Prop, A = Prop > 0.0 ? ThrustN * Throttle / Mass : 0.0;
		const double Grav = FA9TrajectorySimulation::MoonMu / (R * R) - HorizontalSpeed * HorizontalSpeed / R;
		VerticalSpeed += (A * FMath::Sin(Pitch) - Grav) * H;
		HorizontalSpeed += (A * FMath::Cos(Pitch) - VerticalSpeed * HorizontalSpeed / R) * H;
		if (AltitudeM <= 0.0 && VerticalSpeed < 0.0)
		{
			if (Time > 3.0 && VerticalSpeed < -3.0) { bCrashed = true; }
			VerticalSpeed = 0.0; HorizontalSpeed *= 0.5; AltitudeM = 0.0;
		}
		AltitudeM += VerticalSpeed * H;
		DownrangeM += HorizontalSpeed * H * FA9TrajectorySimulation::MoonR / R;
		if (Prop > 0.0) { Prop = FMath::Max(0.0, Prop - ThrustN * Throttle / (Isp * FA9TrajectorySimulation::G0) * H); }
		Time += H;
		Left -= H;
	}
}

namespace
{
	void AscentApses(const FA9AscentSimulation& S, double& Peri, double& Apo)
	{
		const double R = FA9TrajectorySimulation::MoonR + S.AltitudeM, Mu = FA9TrajectorySimulation::MoonMu;
		const double E = 0.5 * (S.VerticalSpeed * S.VerticalSpeed + S.HorizontalSpeed * S.HorizontalSpeed) - Mu / R, H = R * S.HorizontalSpeed;
		const double Ecc = FMath::Sqrt(FMath::Max(0.0, 1.0 + 2.0 * E * H * H / (Mu * Mu)));
		Peri = H * H / Mu / (1.0 + Ecc) - FA9TrajectorySimulation::MoonR;
		Apo = E < 0.0 ? -Mu / (2.0 * E) * (1.0 + Ecc) - FA9TrajectorySimulation::MoonR : 1.0e9;
	}
}

double FA9AscentSimulation::PeriluneM() const { double A, B; AscentApses(*this, A, B); return A; }
double FA9AscentSimulation::ApoluneM() const { double A, B; AscentApses(*this, A, B); return B; }
bool FA9AscentSimulation::IsInOrbit() const { return PeriluneM() > 9000.0; }

// ---------------------------------------------------------------------------
// Kenetlenme
// ---------------------------------------------------------------------------

void FA9DockingSimulation::Advance(double Dt, double Fwd, double Right, double Up)
{
	if (bDocked || bCollision) { return; }
	constexpr double A = 0.085;     // m/s²: dört itici
	double Left = Dt;
	while (Left > 1e-9)
	{
		const double H = FMath::Min(Left, 0.05);
		const double Use = FMath::Abs(Fwd) + FMath::Abs(Right) + FMath::Abs(Up);
		if (PropKg > 0.0)
		{
			VX += Fwd * A * H; VY += Right * A * H; VZ += Up * A * H;
			PropKg = FMath::Max(0.0, PropKg - Use * 0.16 * H);
		}
		X += VX * H; Y += VY * H; Z += VZ * H;
		Left -= H;
		if (X >= 0.0)
		{
			ContactSpeed = FMath::Sqrt(VX * VX + VY * VY + VZ * VZ);
			ContactOffset = FMath::Sqrt(Y * Y + Z * Z);
			X = 0.0;
			if (ContactSpeed <= MaxContactSpeed && ContactOffset <= MaxOffset) { bDocked = true; VX = VY = VZ = 0.0; return; }
			if (ContactSpeed > 1.6) { bCollision = true; return; }
			// Kaçırdı ya da sert: geri seker, yeniden denenir.
			VX = -FMath::Max(0.25, ContactSpeed * 0.4); X = -0.05;
		}
	}
}

void FA9DockingSimulation::AutoInput(double& Fwd, double& Right, double& Up) const
{
	const double R = Range();
	const double WantV = R > 60.0 ? ClampD(R / 45.0, 1.2, 6.5) : ClampD(R / 28.0 + 0.16, 0.18, 1.6);
	auto Bang = [](double E) { return ClampD(E * 6.0, -1.0, 1.0); };
	Fwd = Bang(WantV - VX);
	Right = Bang(ClampD(-Y * 0.09, -0.9, 0.9) - VY);
	Up = Bang(ClampD(-Z * 0.09, -0.9, 0.9) - VZ);
}
