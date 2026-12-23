// A9OrbitMath.cpp

#include "Operations/A9OrbitMath.h"

#include <cmath>

namespace A9Orbit
{
	namespace
	{
		constexpr double Rad = Pi / 180.0;
		double Dot(const FV& A, const FV& B) { return A.X * B.X + A.Y * B.Y + A.Z * B.Z; }
		FV Mix(const FV& A, double Ka, const FV& B, double Kb) { return { A.X * Ka + B.X * Kb, A.Y * Ka + B.Y * Kb, A.Z * Ka + B.Z * Kb }; }
		double Wrap(double Deg) { const double W = std::fmod(Deg, 360.0); return W < 0.0 ? W + 360.0 : W; }

		// JPL "Approximate Positions of the Planets", Tablo 1: a, e, I, L, perihel boylamı, düğüm; ikinci satır yüzyıl başına değişim.
		struct FEl { const TCHAR* Name; double A, E, I, L, W, N, dA, dE, dI, dL, dW, dN; };
		const FEl El[] = {
			{ TEXT("MERCURY"), 0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593, 0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081 },
			{ TEXT("VENUS"), 0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255, 0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418 },
			{ TEXT("EARTH"), 1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0, 0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0 },
			{ TEXT("MARS"), 1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343 },
			{ TEXT("JUPITER"), 5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106 },
		};

		double StumpC(double Z) { return Z > 1e-6 ? (1.0 - std::cos(std::sqrt(Z))) / Z : (Z < -1e-6 ? (std::cosh(std::sqrt(-Z)) - 1.0) / -Z : 0.5 - Z / 24.0); }
		double StumpS(double Z)
		{
			if (Z > 1e-6) { const double Q = std::sqrt(Z); return (Q - std::sin(Q)) / (Q * Q * Q); }
			if (Z < -1e-6) { const double Q = std::sqrt(-Z); return (std::sinh(Q) - Q) / (Q * Q * Q); }
			return 1.0 / 6.0 - Z / 120.0;
		}
	}

	double Len(const FV& A) { return std::sqrt(Dot(A, A)); }
	FV Sub(const FV& A, const FV& B) { return Mix(A, 1.0, B, -1.0); }
	const TCHAR* BodyName(EBody B) { return El[static_cast<int>(B)].Name; }
	double BodyAU(EBody B) { return El[static_cast<int>(B)].A; }

	double DaysFromDate(int Year, int Month, int DayOfMonth)
	{
		const int A = (14 - Month) / 12, Y = Year + 4800 - A, M = Month + 12 * A - 3;
		return DayOfMonth + (153 * M + 2) / 5 + 365 * Y + Y / 4 - Y / 100 + Y / 400 - 32045 - 2451545 - 0.5;
	}

	void DateFromDays(double Days, int& Year, int& Month, int& DayOfMonth)
	{
		const int A = static_cast<int>(std::floor(Days + 0.5)) + 2451545 + 32044, B = (4 * A + 3) / 146097, C = A - 146097 * B / 4;
		const int D = (4 * C + 3) / 1461, E = C - 1461 * D / 4, M = (5 * E + 2) / 153;
		DayOfMonth = E - (153 * M + 2) / 5 + 1; Month = M + 3 - 12 * (M / 10); Year = 100 * B + D - 4800 + M / 10;
	}

	void Planet(EBody Body, double Days, FV& P, FV& V)
	{
		const FEl& K = El[static_cast<int>(Body)];
		const double T = Days / 36525.0, A = (K.A + K.dA * T) * AU, Ec = K.E + K.dE * T, I = (K.I + K.dI * T) * Rad, N = (K.N + K.dN * T) * Rad;
		const double W = (K.W + K.dW * T) * Rad - N, M = Wrap(K.L + K.dL * T - K.W - K.dW * T) * Rad;
		double E = M;
		for (int j = 0; j < 12; ++j) { E -= (E - Ec * std::sin(E) - M) / (1.0 - Ec * std::cos(E)); }
		const double B = std::sqrt(1.0 - Ec * Ec), R = 1.0 - Ec * std::cos(E), Rate = std::sqrt(MuSun / A) / R;
		const double X = A * (std::cos(E) - Ec), Y = A * B * std::sin(E), U = -Rate * std::sin(E), Q = Rate * B * std::cos(E);
		const double Cw = std::cos(W), Sw = std::sin(W), Cn = std::cos(N), Sn = std::sin(N), Ci = std::cos(I), Si = std::sin(I);
		auto Turn = [&](double Px, double Py) { return FV{ (Cw * Cn - Sw * Sn * Ci) * Px + (-Sw * Cn - Cw * Sn * Ci) * Py, (Cw * Sn + Sw * Cn * Ci) * Px + (-Sw * Sn + Cw * Cn * Ci) * Py, Sw * Si * Px + Cw * Si * Py }; };
		P = Turn(X, Y);
		V = Turn(U, Q);
	}

	double MoonAngle(double Days) { return Wrap(218.316 + 13.176396 * Days); }

	bool Lambert(const FV& P1, const FV& P2, double Seconds, double Mu, FV& V1, FV& V2)
	{
		const double R1 = Len(P1), R2 = Len(P2);
		double Th = std::acos(std::fmax(-1.0, std::fmin(1.0, Dot(P1, P2) / (R1 * R2))));
		if (P1.X * P2.Y - P1.Y * P2.X < 0.0) { Th = 2.0 * Pi - Th; }
		const double A = std::sin(Th) * std::sqrt(R1 * R2 / (1.0 - std::cos(Th)));
		if (std::fabs(A) < 1.0 || Seconds <= 0.0) { return false; }
		auto Yof = [&](double Z) { return R1 + R2 + A * (Z * StumpS(Z) - 1.0) / std::sqrt(StumpC(Z)); };
		auto Time = [&](double Z) { const double Y = Yof(Z); if (Y < 0.0) { return -1.0; } const double X = std::sqrt(Y / StumpC(Z)); return (X * X * X * StumpS(Z) + A * std::sqrt(Y)) / std::sqrt(Mu); };
		// Süre Z ile artar: ikiye bölme her zaman yakınsar.
		double Lo = -60.0, Hi = 4.0 * Pi * Pi - 1e-7;
		for (int j = 0; j < 90; ++j) { const double Z = (Lo + Hi) * 0.5; if (Time(Z) < Seconds) { Lo = Z; } else { Hi = Z; } }
		const double Z = (Lo + Hi) * 0.5, Y = Yof(Z);
		if (Y <= 0.0 || std::fabs(Time(Z) - Seconds) > Seconds * 1e-5) { return false; }
		const double F = 1.0 - Y / R1, G = A * std::sqrt(Y / Mu), Gd = 1.0 - Y / R2;
		V1 = Mix(P2, 1.0 / G, P1, -F / G);
		V2 = Mix(P2, Gd / G, P1, -1.0 / G);
		return true;
	}

	bool Propagate(const FV& P, const FV& V, double Seconds, double Mu, FV& OutP, FV& OutV)
	{
		const double R0 = Len(P), Vr = Dot(P, V) / R0, Al = 2.0 / R0 - Dot(V, V) / Mu, Sm = std::sqrt(Mu);
		double X = Sm * std::fabs(Al) * Seconds;
		if (std::fabs(Seconds) < 1e-9) { OutP = P; OutV = V; return true; }
		for (int j = 0; j < 60; ++j)
		{
			const double Z = Al * X * X, C = StumpC(Z), S = StumpS(Z);
			const double F = R0 * Vr / Sm * X * X * C + (1.0 - Al * R0) * X * X * X * S + R0 * X - Sm * Seconds;
			const double D = R0 * Vr / Sm * X * (1.0 - Z * S) + (1.0 - Al * R0) * X * X * C + R0;
			const double Step = F / D;
			X -= Step;
			if (std::fabs(Step) < 1e-7) { break; }
		}
		const double Z = Al * X * X, C = StumpC(Z), S = StumpS(Z), F = 1.0 - X * X / R0 * C, G = Seconds - X * X * X * S / Sm;
		OutP = Mix(P, F, V, G);
		const double R = Len(OutP);
		OutV = Mix(P, Sm / (R * R0) * (Z * S - 1.0) * X, V, 1.0 - X * X / R * C);
		return std::isfinite(R);
	}

	double Circular(double Mu, double R) { return std::sqrt(Mu / R); }
	double Escape(double Mu, double R, double Vinf) { return std::sqrt(Vinf * Vinf + 2.0 * Mu / R) - std::sqrt(Mu / R); }

	double LongestMoonTrip(double ParkKm) { return HohmannDays(EarthR + ParkKm, MoonDist, MuEarth); }

	FMoonTrip MoonTrip(double Days, double ParkKm, double LunarKm)
	{
		FMoonTrip T;
		T.Days = Days;
		const double R0 = EarthR + ParkKm, R1 = MoonDist, Want = Days * Day;
		// Yerberiden başlayan konikte e büyüdükçe süre kısalır.
		auto Time = [&](double E, double& Nu)
		{
			const double P = R0 * (1.0 + E);
			Nu = std::acos(std::fmax(-1.0, std::fmin(1.0, (P / R1 - 1.0) / E)));
			if (E < 1.0 - 1e-9) { const double A = R0 / (1.0 - E), Ea = 2.0 * std::atan(std::sqrt((1.0 - E) / (1.0 + E)) * std::tan(Nu * 0.5)); return std::sqrt(A * A * A / MuEarth) * (Ea - E * std::sin(Ea)); }
			if (E > 1.0 + 1e-9) { const double A = R0 / (E - 1.0), H = 2.0 * std::atanh(std::sqrt((E - 1.0) / (E + 1.0)) * std::tan(Nu * 0.5)); return std::sqrt(A * A * A / MuEarth) * (E * std::sinh(H) - H); }
			const double D = std::tan(Nu * 0.5);
			return 0.5 * std::sqrt(P * P * P / MuEarth) * (D + D * D * D / 3.0);
		};
		double Lo = (R1 - R0) / (R1 + R0), Hi = 6.0, Nu = 0.0;
		if (Want > Time(Lo, Nu) * 1.0005) { return T; }
		for (int j = 0; j < 80; ++j) { const double E = (Lo + Hi) * 0.5; if (Time(E, Nu) > Want) { Lo = E; } else { Hi = E; } }
		T.E = (Lo + Hi) * 0.5;
		Time(T.E, Nu);
		T.A = R0 / (1.0 - T.E);
		T.Sweep = Nu / Rad;
		T.StartV = std::sqrt(MuEarth * (1.0 + T.E) / R0);
		T.Tli = T.StartV - Circular(MuEarth, R0);
		// Varışta Ay'a göre hız
		const double V1 = std::sqrt(std::fmax(0.0, MuEarth * (2.0 / R1 - (1.0 - T.E) / R0))), Vt = R0 * T.StartV / R1, Vr = std::sqrt(std::fmax(0.0, V1 * V1 - Vt * Vt));
		const double Vm = Circular(MuEarth, R1), Inf = std::sqrt((Vt - Vm) * (Vt - Vm) + Vr * Vr);
		T.Loi = Escape(MuMoon, MoonR + LunarKm, Inf);
		T.Total = T.Tli + T.Loi;
		T.Lead = Wrap(T.Sweep - 360.0 * Days / MoonDays);
		T.bOk = true;
		return T;
	}

	FMarsTrip MarsTrip(double Depart, double Days, bool bFromMoon)
	{
		FMarsTrip T;
		T.Depart = Depart;
		T.Days = Days;
		FV Ve, Vm, V2;
		Planet(EBody::Earth, Depart, T.P1, Ve);
		Planet(EBody::Mars, Depart + Days, T.P2, Vm);
		if (!Lambert(T.P1, T.P2, Days * Day, MuSun, T.V1, V2)) { return T; }
		T.VinfOut = Len(Sub(T.V1, Ve));
		T.VinfIn = Len(Sub(V2, Vm));
		T.C3 = T.VinfOut * T.VinfOut;
		if (bFromMoon)
		{
			// Ay yörüngesinden: Dünya'nın yakınından geçen kaçış. Ay'dan ayrıl (0.82), yerberide itiş (185 km).
			const double R = EarthR + 185.0, Drop = std::sqrt(2.0 * MuEarth / R - 2.0 * MuEarth / (R + MoonDist));
			T.Out = Escape(MuMoon, MoonR + 110.0, 0.83) + std::sqrt(T.C3 + 2.0 * MuEarth / R) - Drop;
		}
		else { T.Out = Escape(MuEarth, EarthR + 185.0, T.VinfOut); }
		T.In = Escape(MuMars, MarsR + 400.0, T.VinfIn);
		T.Total = T.Out + T.In;
		T.bOk = true;
		return T;
	}

	FMarsTrip BestMars(double From, double To, bool bFromMoon)
	{
		FMarsTrip Best;
		auto Look = [&](double A, double B, double Sa, double C, double D, double Sd) { for (double X = A; X <= B; X += Sa) { for (double Y = C; Y <= D; Y += Sd) { const FMarsTrip T = MarsTrip(X, Y, bFromMoon); if (T.bOk && (!Best.bOk || T.Total < Best.Total)) { Best = T; } } } };
		Look(From, To, 10.0, 120.0, 400.0, 10.0);
		if (Best.bOk) { const FMarsTrip S = Best; Look(std::fmax(From, S.Depart - 9.0), std::fmin(To, S.Depart + 9.0), 1.0, S.Days - 9.0, S.Days + 9.0, 1.0); }
		return Best;
	}

	double Synodic(double T1, double T2) { return 1.0 / std::fabs(1.0 / T1 - 1.0 / T2); }
	double HohmannDays(double R1, double R2, double Mu) { const double A = (R1 + R2) * 0.5; return Pi * std::sqrt(A * A * A / Mu) / Day; }
	double Propellant(double Dv, double Isp, double EndMass) { return EndMass * (std::exp(Dv * 1000.0 / (Isp * G0)) - 1.0); }
	double DeltaV(double Isp, double StartMass, double EndMass) { return Isp * G0 * std::log(StartMass / EndMass) / 1000.0; }

	double Landing(double H0, double V0, double Burn, double Acc, double& OutStop)
	{
		constexpr double G = 1.62;
		const double B = std::fmin(Burn, H0), V2 = V0 * V0 + 2.0 * G * (H0 - B), Net = Acc - G;
		const double Need = Net > 0.0 ? V2 / (2.0 * Net) : 1e12;
		OutStop = B - Need;
		return OutStop >= 0.0 ? 0.0 : std::sqrt(std::fmax(0.0, V2 - 2.0 * Net * B));
	}

	double LandingBurn(double H0, double V0, double Acc) { return (V0 * V0 + 2.0 * 1.62 * H0) / (2.0 * Acc); }

	// ---- hesap makinesi: özyinelemeli iniş ----
	namespace
	{
		struct FCalc
		{
			const TCHAR* P;
			bool bOk = true;
			int Deep = 0;
			void Skip() { while (*P == TCHAR(' ')) { ++P; } }
			bool Eat(char C) { Skip(); if (*P == TCHAR(C)) { ++P; return true; } return false; }
			double Sum() { double V = Product(); for (;;) { if (Eat('+')) { V += Product(); } else if (Eat('-')) { V -= Product(); } else { return V; } } }
			double Product() { double V = Signed(); for (;;) { if (Eat('*')) { V *= Signed(); } else if (Eat('/')) { V /= Signed(); } else { return V; } } }
			double Signed() { if (++Deep > 64) { bOk = false; return 0.0; } double V; if (Eat('-')) { V = -Signed(); } else { Eat('+'); V = Power(); } --Deep; return V; }
			double Power() { const double B = Atom(); return Eat('^') ? std::pow(B, Signed()) : B; }
			double Atom()
			{
				Skip();
				if (Eat('(')) { const double V = Sum(); if (!Eat(')')) { bOk = false; } return V; }
				if ((*P >= TCHAR('0') && *P <= TCHAR('9')) || *P == TCHAR('.'))
				{
					double V = 0.0, F = 1.0; int Digits = 0;
					while (*P >= TCHAR('0') && *P <= TCHAR('9')) { V = V * 10.0 + static_cast<int>(*P++ - TCHAR('0')); ++Digits; }
					if (*P == TCHAR('.')) { ++P; while (*P >= TCHAR('0') && *P <= TCHAR('9')) { F *= 0.1; V += F * static_cast<int>(*P++ - TCHAR('0')); ++Digits; } }
					bOk = bOk && Digits > 0;
					return V;
				}
				char W[6] = {}; int N = 0;
				for (; ; ++P) { const TCHAR C = *P; const char L = C >= TCHAR('a') && C <= TCHAR('z') ? static_cast<char>(C) : (C >= TCHAR('A') && C <= TCHAR('Z') ? static_cast<char>(C + 32) : 0); if (!L) { break; } if (N >= 5) { bOk = false; return 0.0; } W[N++] = L; }
				auto Is = [&W](const char* S) { int j = 0; while (S[j] && S[j] == W[j]) { ++j; } return S[j] == W[j]; };
				if (N == 0) { bOk = false; return 0.0; }
				if (Is("pi")) { return Pi; }
				if (!Eat('(')) { bOk = false; return 0.0; }
				const double X = Sum();
				if (!Eat(')')) { bOk = false; }
				if (Is("sqrt")) { return std::sqrt(X); } if (Is("sin")) { return std::sin(X * Rad); } if (Is("cos")) { return std::cos(X * Rad); } if (Is("tan")) { return std::tan(X * Rad); }
				if (Is("asin")) { return std::asin(X) / Rad; } if (Is("acos")) { return std::acos(X) / Rad; } if (Is("atan")) { return std::atan(X) / Rad; }
				if (Is("ln")) { return std::log(X); } if (Is("log")) { return std::log10(X); } if (Is("exp")) { return std::exp(X); }
				bOk = false;
				return 0.0;
			}
		};
	}

	bool Calculate(const TCHAR* Text, double& Out)
	{
		FCalc C{ Text };
		const double V = C.Sum();
		C.Skip();
		if (!C.bOk || *C.P || !std::isfinite(V)) { return false; }
		Out = V;
		return true;
	}
}
