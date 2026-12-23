// A9ItvFlight.cpp

#include "Itv/A9ItvFlight.h"

#include <cmath>

namespace A9Itv
{
	using namespace A9Orbit;

	namespace
	{
		constexpr double Sigma = 5.670374e-8;
		FV Add(const FV& A, const FV& B, double K) { return { A.X + B.X * K, A.Y + B.Y * K, A.Z + B.Z * K }; }
		FV Pull(const FV& P) { const double R = Len(P), K = -MuSun / (R * R * R); return { P.X * K, P.Y * K, P.Z * K }; }
		// Ay'ın uzaklığındaki yüksek Dünya yörüngesinden, yerberide ateşleme (Ay üssünden kalkış); Mars'ta 5 günlük eliptik yörünge.
		double FromMoon(double Vinf)
		{
			const double R = EarthR + 400.0, Fall = std::sqrt(2.0 * MuEarth / R - 2.0 * MuEarth / (R + MoonDist));
			return 0.15 + std::sqrt(Vinf * Vinf + 2.0 * MuEarth / R) - Fall;    // 0.15: Ay çevresinden ayrılıp alçak geçişe inmek
		}
		double AtMars(double Vinf)
		{
			const double R = MarsR + 400.0, Period = 5.0 * Day, A = std::cbrt(MuMars * Period * Period / (4.0 * Pi * Pi));
			return std::sqrt(Vinf * Vinf + 2.0 * MuMars / R) - std::sqrt(2.0 * MuMars / R - MuMars / A);
		}
	}

	double HallThrust(int Running, double PowerW, double& OutFlow)
	{
		const int N = Running < 0 ? 0 : (Running > Thrusters ? Thrusters : Running);
		const double Room = PowerW - HouseW, Want = N * ThrusterW * 0.9;       // yaşam yükü önce gelir; 1,8 MW yirmi iticiye bölünür
		const double P = Room < 0.0 ? 0.0 : (Room < Want ? Room : Want);
		const double Ve = HallIsp * G0 * 1000.0 / 1000.0;
		const double F = 2.0 * HallEfficiency * P / Ve;
		OutFlow = F / Ve;
		return F;
	}

	double Radiates(double AreaM2, double MeanK) { return RadiatorEmits * Sigma * AreaM2 * MeanK * MeanK * MeanK * MeanK; }
	double RadiatorK(double HeatW, double AreaM2) { return AreaM2 <= 0.0 ? 0.0 : std::pow(HeatW / (RadiatorEmits * Sigma * AreaM2), 0.25); }

	void Step(FV& P, FV& V, const FV& Push, double S)
	{
		auto Acc = [&Push](const FV& X) { return Add(Pull(X), Push, 1.0); };
		const FV A1 = Acc(P), V2 = Add(V, A1, S * 0.5), A2 = Acc(Add(P, V, S * 0.5)), V3 = Add(V, A2, S * 0.5), A3 = Acc(Add(P, V2, S * 0.5)), V4 = Add(V, A3, S), A4 = Acc(Add(P, V3, S));
		P = Add(P, { V.X + 2.0 * V2.X + 2.0 * V3.X + V4.X, V.Y + 2.0 * V2.Y + 2.0 * V3.Y + V4.Y, V.Z + 2.0 * V2.Z + 2.0 * V3.Z + V4.Z }, S / 6.0);
		V = Add(V, { A1.X + 2.0 * A2.X + 2.0 * A3.X + A4.X, A1.Y + 2.0 * A2.Y + 2.0 * A3.Y + A4.Y, A1.Z + 2.0 * A2.Z + 2.0 * A3.Z + A4.Z }, S / 6.0);
	}

	FV Steer(const FV& P, const FV& V, const FV& AimP, const FV& AimV, double Tgo)
	{
		FV Fp, Fv;
		if (Tgo < 1.0 || !Propagate(P, V, Tgo, MuSun, Fp, Fv)) { return {}; }
		const FV Zem = Sub(AimP, Fp), Zev = Sub(AimV, Fv);
		const double A = 6.0 / (Tgo * Tgo), B = -2.0 / Tgo;
		return { Zem.X * A + Zev.X * B, Zem.Y * A + Zev.Y * B, Zem.Z * A + Zev.Z * B };
	}

	FLeg Fly(double Depart, double Days, double VinfOut, double VinfIn, double StartMass, bool bHome, int Running)
	{
		FLeg R;
		R.Depart = Depart; R.Days = Days; R.VinfOut = VinfOut; R.VinfIn = VinfIn; R.StartMass = StartMass;
		const EBody From = bHome ? EBody::Mars : EBody::Earth, To = bHome ? EBody::Earth : EBody::Mars;
		FV P, Vp, Pt, Vt, Va, Vb;
		Planet(From, Depart, P, Vp);
		Planet(To, Depart + Days, Pt, Vt);
		if (!Lambert(P, Pt, Days * Day, MuSun, Va, Vb)) { return R; }
		// Kimyasal hız itkisiz yolun yönünde verilir; eksiğini elektrik tamamlar.
		const FV Do = Sub(Va, Vp), Di = Sub(Vb, Vt);
		const double Lo = Len(Do), Li = Len(Di);
		FV V = Add(Vp, Do, (VinfOut < Lo ? VinfOut : Lo) / Lo);
		const FV AimV = Add(Vt, Di, (VinfIn < Li ? VinfIn : Li) / Li);
		R.VinfOut = VinfOut < Lo ? VinfOut : Lo;
		R.VinfIn = VinfIn < Li ? VinfIn : Li;
		R.StartV = V;
		R.DvOut = bHome ? AtMars(R.VinfOut) : FromMoon(R.VinfOut);
		double M = StartMass / std::exp(R.DvOut * 1000.0 / (ChemIsp * G0));
		R.Chem = StartMass - M;
		double Flow = 0.0;
		const double F = HallThrust(Running, ElectricW, Flow);
		const double H = Day * 0.5;
		const int N = static_cast<int>(Days * 2.0);
		for (int i = 0; i < N; ++i)
		{
			const double Tgo = Days * Day - i * H;
			FV A = Steer(P, V, Pt, AimV, Tgo);
			const double Want = Len(A), Can = F / M / 1000.0;
			double Use = Want / Can;
			if (Use > 1.0) { A = Add({}, A, 1.0 / Use); Use = 1.0; }
			if (Use < 0.02) { A = {}; Use = 0.0; }
			Step(P, V, A, H);
			M -= Flow * Use * H; R.Xenon += Flow * Use * H; R.ElectricDv += Len(A) * H; R.ThrustDays += Use > 0.0 ? 0.5 : 0.0;
		}
		R.MissKm = Len(Sub(P, Pt));
		const double Vin = Len(Sub(V, Vt));
		// Varış: Mars'ta kimyasal frenleme. Dünya'da ekip kapsülle iner, gemi elektrikle yüksek yörüngeye oturur (varış hızı küçük olmalı).
		R.VinfIn = Vin;
		R.DvIn = bHome ? 0.0 : AtMars(Vin);
		const double After = M / std::exp(R.DvIn * 1000.0 / (ChemIsp * G0));
		R.Chem += M - After;
		R.EndMass = After;
		R.bOk = R.MissKm < 5.0e5;     // hedefin çekim alanı içinde; son düzeltme varışta yapılır
		return R;
	}

	FLeg Best(double From, double To, double StartMass, bool bHome)
	{
		FLeg Top;
		double Score = 1.0e30;
		auto Look = [&](double D, double T, double A, double B)
		{
			const FLeg L = Fly(D, T, A, B, StartMass, bHome);
			if (!L.bOk || L.Chem > ChemMax || L.Xenon > XenonMax || (bHome && L.VinfIn > 1.6)) { return; }
			const double S = L.Chem + L.Xenon * 1.6 + T * 40.0;     // ksenon Dünya'dan gelir: daha pahalı; her gün ekip için de yüktür
			if (S < Score) { Score = S; Top = L; }
		};
		for (double D = From; D <= To; D += 12.0) { for (double T = 180.0; T <= 420.0; T += 24.0) { for (double A = 0.4; A <= 3.4; A += 0.6) { for (double B = bHome ? 1.4 : 0.4; B <= (bHome ? 1.4 : 2.8); B += 0.6) { Look(D, T, A, B); } } } }
		if (!Top.bOk) { return Top; }
		for (double Sd = 6.0, St = 12.0, Sv = 0.3; Sv > 0.05; Sd *= 0.5, St *= 0.5, Sv *= 0.5)
		{
			const FLeg C = Top;
			for (int a = -1; a <= 1; ++a) { for (int b = -1; b <= 1; ++b) { for (int c = -1; c <= 1; ++c) { for (int d = bHome ? 0 : -1; d <= (bHome ? 0 : 1); ++d) { Look(C.Depart + a * Sd, C.Days + b * St, C.VinfOut + c * Sv < 0.1 ? 0.1 : C.VinfOut + c * Sv, C.VinfIn + d * Sv < 0.1 ? 0.1 : C.VinfIn + d * Sv); } } } }
		}
		return Top;
	}

	FMission Plan(double From, double StayMin)
	{
		FMission M;
		const double Full = DryAll + XenonMax + ChemMax;
		M.Out = Best(From, From + 800.0, Full, false);
		if (!M.Out.bOk) { return M; }
		const double Arrive = M.Out.Depart + M.Out.Days;
		M.Back = Best(Arrive + StayMin, Arrive + StayMin + 640.0, M.Out.EndMass, true);
		if (!M.Back.bOk) { return M; }
		M.StayDays = M.Back.Depart - Arrive;
		M.TotalDays = M.Back.Depart + M.Back.Days - M.Out.Depart;
		M.ChemLeft = ChemMax - M.Out.Chem - M.Back.Chem;
		M.XenonLeft = XenonMax - M.Out.Xenon - M.Back.Xenon;
		M.bOk = M.ChemLeft >= 0.0 && M.XenonLeft >= 0.0;
		return M;
	}
}
