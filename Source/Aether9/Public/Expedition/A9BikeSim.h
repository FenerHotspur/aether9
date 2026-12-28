// A9BikeSim.h : üs bisikletinin hareketi. Motordan bağımsız (yalnız <cmath>); sınama: Tools/a9_bisiklet_test.cpp.
// Yatma: nokta kütleli bisiklet (Whipple/Meijaard 2007 modelinin sadesi): yatma ivmesi = (g/h) sin(yatma) - V2/(b h) tan(gidon) - a V/(b h) gidon hızı.
//   Bisikleti ayakta tutan sihir değil, gidonu düşülen yana kıran bir sürücüdür: gecikmeli, kas hızı sınırlı. Gidon payı V2 ile ters orantılıdır;
//   yavaşta gidon bu yüzden çok, hızlıda az oynar. Viraja girerken gidon önce ters yana gider (ters gidon) - denklemden çıkar, eklenmedi.
// İtiş: pedal gücü (Martin 1998 güç dengesi: hava, yuvarlanma, yokuş). Tek vites, kontra yok; bırakınca boşta döner.
// Zemin: tekerlekler yolun gerçek yüksekliğinde yürür (doku, derz, çukur, taş, bordür); çatal ve sele yayı bunu gidona ve göze iletir.
// Sadeleştirmeler: lastik kayma açısı ve jiroskop momenti yok; düşme yok (sınırda sürücü ayağını koyar).
#pragma once
#include <cmath>

namespace A9Bike
{
	enum EGround : int { Asphalt, Concrete, Gravel, Sand, Grass, GroundCount };
	struct FSurface { double Crr, Grip; };                   // yuvarlanma direnci (32-47 mm lastik), tutunma
	inline const FSurface& Surface(int K) { static const FSurface S[GroundCount] = { { 0.008, 0.80 }, { 0.007, 0.78 }, { 0.020, 0.50 }, { 0.055, 0.36 }, { 0.036, 0.45 } }; return S[K]; }

	constexpr double G = 9.81, Base = 1.10, Height = 1.08, ComBack = 0.46, WheelR = 0.335, Mass = 104.0;   // dingil arası; ağırlık merkezi yüksekliği ve arka dingilden önü; bisiklet 22 kg, sürücü ve giysisi 82 kg
	constexpr double Drag = 0.5 * 1.19 * 0.62;               // dik oturan sürücü, CdA 0,62 m2
	constexpr double Metres = 5.35;                          // pedalın bir turunda alınan yol: 46 x 18 diş
	constexpr double Cruise = 125.0, Sprint = 330.0, PushMax = 240.0, CadenceMax = 1.75;                    // W, W, arka tekerde N, tur/s
	constexpr double Pi = 3.14159265358979;

	inline double Clamp(double X, double A, double B) { return X < A ? A : (X > B ? B : X); }
	inline double Smooth(double A, double B, double X) { const double T = Clamp((X - A) / (B - A), 0.0, 1.0); return T * T * (3.0 - 2.0 * T); }
	inline double Hash(int X, int Y) { unsigned N = static_cast<unsigned>(X) * 374761393u + static_cast<unsigned>(Y) * 668265263u; N = (N ^ (N >> 13)) * 1274126177u; return static_cast<double>((N ^ (N >> 16)) & 0xffffffu) / 16777215.0; }
	/** -1..1, sürekli. */
	inline double Noise(double X, double Y)
	{
		const double Fx = std::floor(X), Fy = std::floor(Y); const int I = static_cast<int>(Fx), J = static_cast<int>(Fy);
		double U = X - Fx, V = Y - Fy; U = U * U * (3.0 - 2.0 * U); V = V * V * (3.0 - 2.0 * V);
		return 2.0 * ((Hash(I, J) * (1.0 - U) + Hash(I + 1, J) * U) * (1.0 - V) + (Hash(I, J + 1) * (1.0 - U) + Hash(I + 1, J + 1) * U) * V) - 1.0;
	}
	/** Zeminin pürüzü, m. Çatlak ve derzler modellerdeki adımla aynıdır (Tools/a9_dv_yol.py). */
	inline double Texture(int Kind, double X, double Y)
	{
		auto Joint = [](double P, double Step, double Wide) { const double D = P / Step - std::floor(P / Step + 0.5); const double M = D * Step / Wide; return std::exp(-M * M); };
		switch (Kind)
		{
		case Asphalt:  return 0.0007 * Noise(X * 16.0, Y * 16.0) + 0.0022 * Noise(X * 0.9, Y * 0.9) - 0.0065 * Joint(X + 0.3 * Noise(Y * 0.7, 3.0), 4.6, 0.030) - 0.0065 * Joint(Y + 0.3 * Noise(X * 0.7, 9.0), 4.6, 0.030);
		case Concrete: return 0.0004 * Noise(X * 14.0, Y * 14.0) - 0.0060 * Joint(X, 2.0, 0.022) - 0.0060 * Joint(Y, 2.0, 0.022);
		case Gravel:   return 0.0055 * Noise(X * 11.0, Y * 11.0) + 0.0040 * Noise(X * 27.0, Y * 27.0) + 0.008 * Noise(X * 1.3, Y * 1.3);
		case Sand:     return 0.0100 * Noise(X * 1.1, Y * 1.1) + 0.0030 * Noise(X * 7.0, Y * 7.0);
		default:       return 0.0120 * Noise(X * 1.9, Y * 1.9) + 0.0050 * Noise(X * 6.5, Y * 6.5);
		}
	}
	/** Yola düşmüş taşlar: 1,5 m'lik her gözde en çok bir tane. Oyunda aynı yerde görünürler. */
	constexpr double StoneCell = 1.5;
	inline bool Stone(int I, int J, int Kind, double& X, double& Y, double& Size)
	{
		static const double Odds[GroundCount] = { 0.045, 0.030, 0.30, 0.16, 0.05 };
		if (Hash(I * 7 + 3, J * 13 + 5) > Odds[Kind]) { return false; }
		X = (I + 0.15 + 0.7 * Hash(I + 91, J - 17)) * StoneCell; Y = (J + 0.15 + 0.7 * Hash(I - 33, J + 71)) * StoneCell; Size = 0.014 + 0.020 * Hash(I + 5, J + 201);
		return true;
	}

	struct FState
	{
		double X = 0, Y = 0, Yaw = 0;                       // ön dingil altı (m), yön (radyan, sola artı)
		double V = 0, Lean = 0, LeanRate = 0, Steer = 0, SteerRate = 0;                 // sola artı
		double Crank = 0, Spin = 0, Want = 0, Drift = 0, Clock = 0;                    // pedal açısı, tekerlek açısı, istenen yatma, sürücünün dalgınlığı
		double Zf = 0, Vf = 0, Zr = 0, Vr = 0, Head = 0, HeadV = 0;                    // ön ve arka aks, göz (zemine göre salınım, m)
		double GroundF = 0, GroundR = 0;                    // tekerleklerin altındaki yükseklik
		double Buzz = 0, Hit = 0, Effort = 0, Accel = 0;    // gidondaki titreşim (m/s2, yumuşatılmış), bu adımdaki en sert darbe (m/s2), pedal gücü (0-1), ivme
		void VfKick(double Speed) { Vf += Speed; HeadV += 0.5 * Speed; }
		double Course = 0;                                  // sürücünün baktığı yön: gidon bırakılınca bisiklet oraya döner
		bool bCoast = false, bReady = false;
		int Kind = 0;
	};
	struct FInput { double Pedal = 0, Turn = 0, Brake = 0; bool bSprint = false; double Help = 0.0; };      // Help: sürücünün ustalığı (0-1): gövdesi sakin durur, pedal bisikleti daha az sallar, dalgınlık azalır; kuvvetler aynıdır

	/** Ground(X, Y, Kind) -> yükseklik (m). bBlocked: önünde duvar var. */
	template <typename FGround> void Step(FState& S, const FInput& In, double Dt, FGround&& Ground)
	{
		S.Clock += Dt;
		const double C = std::cos(S.Yaw), N = std::sin(S.Yaw);
		int Kf = 0, Kr = 0;
		auto Rolled = [&](double X, double Y, int& K) { int A = 0; const double Mid = Ground(X, Y, K), Fore = Ground(X + 0.045 * C, Y + 0.045 * N, A), Aft = Ground(X - 0.045 * C, Y - 0.045 * N, A); return (Fore > Mid ? Fore : Mid) * 0.34 + Mid * 0.33 + (Aft > Mid ? Aft : Mid) * 0.33; };
		const double Gf = Rolled(S.X, S.Y, Kf), Gr = Rolled(S.X - Base * C, S.Y - Base * N, Kr);
		if (!S.bReady) { S.bReady = true; S.Course = S.Yaw; S.Zf = S.GroundF = Gf; S.Zr = S.GroundR = Gr; S.Head = 0.5 * (Gf + Gr); }
		S.Kind = Kf;
		const double Crr = 0.4 * Surface(Kf).Crr + 0.6 * Surface(Kr).Crr, Grip = Surface(Kf).Grip < Surface(Kr).Grip ? Surface(Kf).Grip : Surface(Kr).Grip;
		const double Slope = (S.Zf - S.Zr) / Base;

		// ---- pedal: güç bacağın konumuyla dalgalanır, ölü noktada zayıflar
		const double Cadence = S.V / Metres, Ask = Clamp(In.Pedal, 0.0, 1.0);
		const bool bPush = Ask > 0.02 && In.Brake < 0.05 && Cadence < CadenceMax;
		S.Effort += ((bPush ? Ask * (In.bSprint ? 1.0 : (Cruise + 150.0 * (1.0 - Smooth(2.0, 4.6, S.V))) / Sprint) : 0.0) - S.Effort) * (1.0 - std::exp(-Dt / 0.22));
		S.bCoast = !bPush && S.V > 0.4;
		const double Fade = 1.0 - Smooth(CadenceMax * 0.82, CadenceMax, Cadence);
		double Push = S.Effort * Sprint * Fade / (S.V > 0.9 ? S.V : 0.9);
		const double Cap = PushMax * (In.bSprint ? 1.35 : 1.0); Push = Push < Cap ? Push : Cap;
		Push *= 1.0 - 0.55 * std::cos(2.0 * S.Crank);
		if (bPush) { S.Crank += 2.0 * Pi * (S.V > 0.35 ? S.V : 0.35) / Metres * Dt; }
		// ---- direnç ve fren
		const double Stop = Clamp(In.Brake, 0.0, 1.0) * (4.6 < Grip * 6.2 ? 4.6 : Grip * 6.2);
		double A = (Push - Drag * S.V * S.V) / Mass - G * Slope;
		const double Hold = G * Crr + Stop + (S.V < 0.25 && Ask < 0.02 ? 1.6 : 0.0);        // durunca ayak yere iner, geri kaymaz
		const double Before = S.V;
		S.V += A * Dt; S.V -= (S.V > 0 ? 1.0 : -1.0) * (Hold * Dt < std::fabs(S.V) ? Hold * Dt : std::fabs(S.V));
		if (S.V < 0.0) { S.V = 0.0; }

		// ---- denge
		const double V = S.V > 0.9 ? S.V : 0.9, Free = Smooth(0.60, 1.50, S.V);              // Free: ayaklar pedalda
		const double SteerMax = 0.70 * (1.0 - Smooth(1.5, 5.0, S.V)) + 0.22, Side = Grip * G * 0.62 < 3.9 ? Grip * G * 0.62 : 3.9;
		const double KMax = std::tan(SteerMax) / Base, KGrip = Side / (V * V); double K = Clamp(In.Turn, -1.0, 1.0) * (KMax < KGrip ? KMax : KGrip);
		// Kumanda bırakılınca sürücü gittiği yönü tutar: sapmayı küçük yatmalarla düzeltir (kalkışta gidon oynar ama yol bozulmaz).
		if (std::fabs(In.Turn) > 0.04) { S.Course = S.Yaw + 0.40 * S.V * std::tan(S.Steer) / Base; }
		else
		{
			const double Top = 0.45 * (KMax < KGrip ? KMax : KGrip), Err = std::remainder(S.Course - S.Yaw, 2.0 * Pi);
			K = Clamp(0.85 * Err / V, -Top, Top);
		}
		const double LeanAsk = std::atan(V * V * K / G);
		const double Quick = 1.15 + 0.55 * Clamp(In.Help, 0.0, 1.0); S.Want += Clamp(LeanAsk - S.Want, -Quick * Dt, Quick * Dt);
		const double Wave = 3.1, Damp = 0.80, Gain = Base * Height / (V * V);
		S.Drift += (-S.Drift / 0.45) * Dt + 1.55 * std::sqrt(Dt) * (Hash(static_cast<int>(S.Clock * 997.0), 17) - 0.5);
		const double Aim = std::atan(Base * G * std::tan(S.Want) / (V * V)) + Gain * ((G / Height + Wave * Wave) * (S.Lean - S.Want) + 2.0 * Damp * Wave * S.LeanRate);
		const double Reach = Clamp(Aim, -0.95, 0.95) * Free + (1.0 - Free) * 0.55 * Clamp(In.Turn, -1.0, 1.0);
		const double RateAsk = Clamp((Reach - S.Steer) / 0.075, -6.5, 6.5);
		S.SteerRate += (RateAsk - S.SteerRate) * (1.0 - std::exp(-Dt / 0.030));
		S.Steer += S.SteerRate * Dt;
		const double Rough = (S.Kind == Gravel ? 0.55 : S.Kind == Sand ? 0.95 : S.Kind == Grass ? 0.45 : 0.12);
		const double Upset = (1.0 - 0.75 * Clamp(In.Help, 0.0, 1.0)) * (0.34 * S.Effort * Fade * std::sin(S.Crank) * 1.6 * (0.25 + 0.75 * Smooth(1.0, 3.0, S.V)) + 0.34 * S.Drift + Rough * Noise(S.X * 1.7 + 40.0, S.Y * 1.7) * Smooth(0.5, 3.0, S.V));
		const double Acc = G / Height * std::sin(S.Lean) - (S.V * S.V / (Base * Height) * std::tan(S.Steer) + ComBack * S.V / (Base * Height) * S.SteerRate) * std::cos(S.Lean) + Upset;
		const double Feet = -26.0 * (S.Lean - 0.05 * (1.0 - Smooth(0.0, 0.5, S.V))) - 8.5 * S.LeanRate;                      // yere basan ayak: sola hafif yaslı
		S.LeanRate += (Acc * Free + Feet * (1.0 - Free)) * Dt; S.Lean += S.LeanRate * Dt;
		if (std::fabs(S.Lean) > 0.62) { S.Lean = S.Lean > 0 ? 0.62 : -0.62; S.LeanRate *= -0.1; S.V *= 1.0 - 1.5 * Dt; }

		// ---- yol: arka tekerlek iz sürer
		const double Turn = S.V * std::tan(S.Steer) / (Base * std::cos(S.Lean));
		const double Rx = S.X - Base * C, Ry = S.Y - Base * N, Mid = S.Yaw + 0.5 * Turn * Dt;
		S.Yaw += Turn * Dt;
		S.X = Rx + S.V * std::cos(Mid) * Dt + Base * std::cos(S.Yaw); S.Y = Ry + S.V * std::sin(Mid) * Dt + Base * std::sin(S.Yaw);
		S.Spin += S.V / WheelR * Dt;

		// ---- sarsıntı: lastik (aks) sert yay, sele ve kollar yumuşak yay
		auto Spring = [&](double& Z, double& Vz, double Gz, double Hz, double Zeta) { const double W = 2.0 * Pi * Hz, Az = W * W * (Gz - Z) - 2.0 * Zeta * W * Vz; Vz += Az * Dt; Z += Vz * Dt; return Az; };
		const double Af = Spring(S.Zf, S.Vf, Gf, 11.0, 0.34), Ar = Spring(S.Zr, S.Vr, Gr, 10.0, 0.36);
		S.GroundF = Gf; S.GroundR = Gr;
		const double Shock = std::fabs(Af) > std::fabs(Ar) * 0.8 ? std::fabs(Af) : std::fabs(Ar) * 0.8;
		if (Shock > S.Hit) { S.Hit = Shock; }
		S.Buzz += (std::fabs(Af) - S.Buzz) * (1.0 - std::exp(-Dt / 0.12));
		if (Shock > 25.0) { S.V *= 1.0 - Clamp((Shock - 25.0) * 0.0045, 0.0, 0.5) * Dt * 6.0; }
		Spring(S.Head, S.HeadV, 0.38 * S.Zf + 0.62 * S.Zr, 2.7, 0.46);
		S.Accel += ((S.V - Before) / Dt - S.Accel) * (1.0 - std::exp(-Dt / 0.10));
	}
}
