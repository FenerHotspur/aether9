// A9NavProblem.cpp

#include "Operations/A9NavProblem.h"

#include <cmath>

namespace A9Nav
{
	using namespace A9Orbit;

	namespace
	{
		constexpr double DegRad = Pi / 180.0;
		double Turn(double Deg) { double D = std::fmod(Deg, 360.0); if (D > 180.0) { D -= 360.0; } if (D <= -180.0) { D += 360.0; } return D; }
		double Low(double A, double B) { return A < B ? A : B; }

		/** Yörünge düzlemi bekleme gününde siteden geçiyor mu: derece uzaklık. */
		double TrackOff(double Tilt, double Wait)
		{
			if (Tilt < SiteLat) { return 180.0; }
			const double D = std::asin(Low(1.0, std::tan(SiteLat * DegRad) / std::tan(Low(Tilt, 89.99) * DegRad))) / DegRad, Node = FirstNode - LunarDegPerDay() * Wait;
			const double A = Turn(Node + D - SiteLon), B = Turn(Node + 180.0 - D - SiteLon);
			return std::fabs(A) < std::fabs(B) ? A : B;
		}
		double FirstWait(double Tilt)
		{
			double Best = -1.0;
			for (double W = 0.0; W <= 27.4; W += 0.01) { if (std::fabs(TrackOff(Tilt, W)) < 0.12) { Best = W; break; } }
			return Best;
		}
		double Cost(const FWorld& W, const int* S) { return S[0] * W.Price[0] + S[1] * W.Price[1] + S[2] * W.Price[2]; }
	}

	double LunarDegPerDay() { return 360.0 / MoonDays; }

	int LeftBehind(const FWorld& W, const int* Ships)
	{
		// En ağırdan başlayarak, sığan en küçük araca (uçuş başına kütle ve hacim sınırı).
		double Kg[40] = {}, M3[40] = {}, Ck[40], Cm[40];
		int N = 0, Left = 0;
		for (int c = 0; c < 3; ++c) { for (int i = 0; i < Ships[c] && N < 40; ++i) { Ck[N] = W.CapKg[c]; Cm[N++] = W.CapM3[c]; } }
		bool Done[16] = {};
		for (int n = 0; n < W.Pieces; ++n)
		{
			int P = -1;
			for (int i = 0; i < W.Pieces; ++i) { if (!Done[i] && (P < 0 || W.Kg[i] > W.Kg[P])) { P = i; } }
			Done[P] = true;
			bool bIn = false;
			for (int i = 0; i < N && !bIn; ++i) { if (Kg[i] + W.Kg[P] <= Ck[i] && M3[i] + W.M3[P] <= Cm[i]) { Kg[i] += W.Kg[P]; M3[i] += W.M3[P]; bIn = true; } }
			Left += bIn ? 0 : 1;
		}
		return Left;
	}

	void Prepare(FWorld& W, int Problem)
	{
		if (Problem == Expansion && W.BestCost < 0.0)
		{
			W.BestCost = 1e9;
			for (int a = 0; a <= 12; ++a) { for (int b = 0; b <= 8; ++b) { for (int c = 0; c <= 8; ++c) { const int S[3] = { a, b, c }; const double K = Cost(W, S); if (K < W.BestCost && LeftBehind(W, S) == 0) { W.BestCost = K; } } } }
		}
		if (Problem == MarsWindow && W.BestMars < 0.0)
		{
			const FMarsTrip T = BestMars(W.Today + 30.0, W.Today + 1600.0);
			W.BestMars = T.Total; W.BestMarsDay = T.Depart - W.Today; W.BestMarsTrip = T.Days;
		}
	}

	FOut Solve(int Problem, const double* X, const FWorld& W)
	{
		FOut R;
		switch (Problem)
		{
		case Transfer:
		{
			const FMoonTrip T = MoonTrip(X[0]);
			if (!T.bOk) { R.Fail = 1; return R; }
			const double Off = Turn(X[1] - T.Lead), Miss = std::fabs(Off) * DegRad * MoonDist, Fix = Miss / (0.5 * X[0] * Day);
			R.Days = X[0]; R.Dv = T.Total + Fix; R.Prop = Propellant(T.Tli, TliIsp, ShipKg);
			R.V[0] = T.Tli; R.V[1] = T.Loi; R.V[2] = Miss; R.V[3] = Fix; R.V[4] = Off; R.V[5] = T.Lead; R.V[6] = T.Sweep; R.V[7] = (TliMax + LoiMax - R.Dv) / (TliMax + LoiMax) * 100.0;
			if (Miss > 14000.0) { R.Fail = 2; return R; }
			if (T.Tli > TliMax) { R.Fail = 3; return R; }
			if (T.Loi + Fix > LoiMax) { R.Fail = 4; return R; }
			R.Grade = 1 + (Miss < 6000.0 ? 1 : 0) + (Miss < 2500.0 && R.V[7] > 2.0 ? 1 : 0);
			return R;
		}
		case FirstCargo:
		{
			const double End = LanderDry + X[0], Has = DeltaV(LanderIsp, End + X[1], End), Need = Propellant(DescentDv, LanderIsp, End);
			R.Dv = Has; R.Prop = X[1]; R.Days = 0.04;
			R.V[0] = End; R.V[1] = End + X[1]; R.V[2] = Has; R.V[3] = (Has / DescentDv - 1.0) * 100.0; R.V[4] = Need; R.V[5] = X[1] - Need;
			if (R.V[1] > LanderMax) { R.Fail = 1; return R; }
			if (Has < DescentDv) { R.Fail = 2; return R; }
			if (X[0] < CargoLeast) { R.Fail = 3; return R; }
			R.Grade = R.V[3] < 3.0 ? 1 : (R.V[3] > 12.0 ? 2 : 3);
			return R;
		}
		case Landing:
		{
			const double Acc = FullAcc * X[1] / 100.0, B = Low(X[0], DropH), V = std::sqrt(DropV * DropV + 2.0 * 1.62 * (DropH - B));
			double Stop = 0.0;
			const double Hit = A9Orbit::Landing(DropH, DropV, B, Acc, Stop), Burn = Acc > 1.62 ? (Stop >= 0.0 ? V : V - Hit) / (Acc - 1.62) : 0.0, Hover = Stop > 0.0 ? Stop / 3.0 : 0.0;
			const double Fuel = Burn * FuelRate * X[1] / 100.0 + Hover * FuelRate * 1.62 / FullAcc;
			R.Prop = Fuel; R.Dv = Burn * Acc / 1000.0 + Hover * 1.62 / 1000.0; R.Days = (Burn + Hover) / Day;
			R.V[0] = V; R.V[1] = Acc - 1.62; R.V[2] = Stop; R.V[3] = Hit; R.V[4] = Fuel; R.V[5] = (FuelKg - Fuel) / FuelKg * 100.0; R.V[6] = LandingBurn(DropH, DropV, Acc); R.V[7] = Burn; R.V[8] = Hover;
			if (Acc <= 1.62) { R.Fail = 1; return R; }
			if (Hit > 3.0) { R.Fail = 2; return R; }
			if (Fuel > FuelKg) { R.Fail = 3; return R; }
			R.Grade = Stop < 8.0 ? 1 : (Stop < 90.0 && R.V[5] > 25.0 ? 3 : 2);
			return R;
		}
		case FarSide:
		{
			const double Vc = Circular(MuMoon, MoonR + LunarKm), Dv = 2.0 * Vc * std::sin(std::fabs(X[0] - FirstTilt) * 0.5 * DegRad), Off = TrackOff(X[0], X[1]);
			R.Dv = Dv; R.Days = X[1]; R.Prop = Propellant(Dv, 314.0, 15000.0);
			R.V[0] = Vc; R.V[1] = Dv; R.V[2] = Off; R.V[3] = std::fabs(Off) * DegRad * MoonR * std::cos(SiteLat * DegRad); R.V[4] = FirstNode - LunarDegPerDay() * X[1];
			if (X[0] < SiteLat) { R.Fail = 1; return R; }
			if (Dv > TurnMax) { R.Fail = 2; return R; }
			if (std::fabs(Off) > 3.0) { R.Fail = 3; return R; }
			R.Grade = 1 + (std::fabs(Off) < 1.7 ? 1 : 0) + (std::fabs(Off) < 1.7 && Dv < 0.85 && X[1] < 9.0 ? 1 : 0);
			return R;
		}
		case Correction:
		{
			const double Left = CoastH - X[0], Need = SideMs * CoastH / Left, Blur = 900.0 / std::pow(X[0], 1.2), Miss = std::fabs(Need - X[1]) * Left * 3.6 + Blur;
			R.Dv = X[1] / 1000.0; R.Days = X[0] / 24.0; R.Prop = Propellant(R.Dv, 314.0, ShipKg);
			R.V[0] = Left; R.V[1] = SideMs * CoastH * 3.6; R.V[2] = Need; R.V[3] = Blur; R.V[4] = Miss;
			if (X[1] > FixMax) { R.Fail = 1; return R; }
			if (Miss > FixMiss) { R.Fail = Blur > FixMiss * 0.8 ? 2 : 3; return R; }
			R.Grade = 1 + (Miss < 40.0 ? 1 : 0) + (Miss < 40.0 && X[1] < 12.0 ? 1 : 0);
			return R;
		}
		case Expansion:
		{
			const int S[3] = { static_cast<int>(X[0] + 0.5), static_cast<int>(X[1] + 0.5), static_cast<int>(X[2] + 0.5) };
			double Kg = 0.0;
			for (int i = 0; i < W.Pieces; ++i) { Kg += W.Kg[i]; }
			R.V[0] = Kg; R.V[1] = LeftBehind(W, S); R.V[2] = Cost(W, S); R.V[3] = W.BestCost; R.V[4] = S[0] + S[1] + S[2];
			R.V[5] = S[0] * W.CapKg[0] + S[1] * W.CapKg[1] + S[2] * W.CapKg[2];
			R.Dv = DescentDv; R.Prop = Propellant(DescentDv, LanderIsp, Kg);
			if (R.V[1] > 0.0) { R.Fail = 1; return R; }
			R.Grade = R.V[2] <= W.BestCost + 0.5 ? 3 : (R.V[2] <= W.BestCost * 1.2 ? 2 : 1);
			return R;
		}
		case MarsWindow:
		{
			const FMarsTrip T = MarsTrip(W.Today + X[0], X[1]);
			if (!T.bOk) { R.Fail = 1; return R; }
			R.Dv = T.Total; R.Days = X[1]; R.Prop = Propellant(T.Out, DepotIsp, 47000.0);
			R.V[0] = T.Out; R.V[1] = T.In; R.V[2] = T.C3; R.V[3] = T.Total; R.V[4] = W.BestMars;
			if (T.Out > MarsOutMax) { R.Fail = 2; return R; }
			if (T.In > MarsInMax) { R.Fail = 3; return R; }
			R.Grade = T.Total < W.BestMars + 0.12 ? 3 : (T.Total < W.BestMars + 0.35 ? 2 : 1);
			return R;
		}
		case MarsSupply:
		{
			const double Share = X[0] / 100.0, Prop = Propellant(DepotDv, DepotIsp, DepotDry + X[1]), Lox = Prop * LoxPart, Dig = Lox * Share * LiftCost, Made = LoxKgDay * WindowDays / 1000.0;
			const double Earth = X[1] + (Prop - Lox) + Lox * (1.0 - Share);
			R.Dv = DepotDv; R.Prop = Prop * 1000.0; R.Days = WindowDays;
			R.V[0] = Prop; R.V[1] = Lox; R.V[2] = Dig; R.V[3] = Made; R.V[4] = Earth; R.V[5] = Earth / X[1]; R.V[6] = Dig * 1000.0 / LoxKgDay;
			if (Dig > Made) { R.Fail = 1; return R; }
			if (X[1] < SupplyLeast) { R.Fail = 2; return R; }
			R.Grade = R.V[5] < 1.31 ? 3 : (R.V[5] < 1.6 ? 2 : 1);
			return R;
		}
		default: return R;
		}
	}

	int Answers(int Problem, const double* X, const FWorld& W, double* A)
	{
		const FOut R = Solve(Problem, X, W);
		switch (Problem)
		{
		case Transfer: A[0] = Circular(MuEarth, EarthR + 185.0); A[1] = R.V[5]; A[2] = R.Prop; return 3;
		case FirstCargo: A[0] = LanderDry + X[0]; A[1] = std::exp(DescentDv * 1000.0 / (LanderIsp * G0)); A[2] = R.V[4]; return 3;
		case Landing: A[0] = R.V[1]; A[1] = R.V[6]; A[2] = std::sqrt(DropV * DropV + 2.0 * 1.62 * (DropH - R.V[6])) / R.V[1]; return 3;
		case FarSide: A[0] = R.V[0]; A[1] = R.V[1]; A[2] = FirstWait(X[0]); return A[2] < 0.0 ? 2 : 3;
		case Correction: A[0] = R.V[1]; A[1] = R.V[0]; A[2] = R.V[2]; return 3;
		case Expansion: A[0] = R.V[0]; A[1] = std::ceil(R.V[0] / W.CapKg[2] - 1e-9); A[2] = R.V[2]; return 3;
		case MarsWindow: A[0] = HohmannDays(AU, BodyAU(EBody::Mars) * AU, MuSun); A[1] = Synodic(365.256, 686.98); A[2] = Escape(MuEarth, EarthR + 185.0, std::sqrt(R.V[2])); return 3;
		case MarsSupply: A[0] = R.V[0]; A[1] = R.V[1]; A[2] = R.V[6]; return 3;
		default: return 0;
		}
	}
}
