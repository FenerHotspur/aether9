// A9MotoSim.h : motosikletin hareketi (1968, 1200 cc V2, dört vites). Motordan bağımsız (yalnız <cmath>); sınama: Tools/a9_moto_test.cpp.
// Gövde: boyuna, yanal, savrulma, yatma; yaylı kütle iner kalkar ve öne arkaya yatar (çatal ve amortisör). Kütle 330 kg + sürücü 82 kg.
// Lastik: her tekerlek kendi dönme hızını taşır (patinaj, kilitlenme); boyuna kayma ve yanal kayma açısı aynı tutunma dairesini paylaşır (Pacejka 2012, birleşik kayma);
//   yatık lastiğin kendi yan itişi (camber) virajın çoğunu verir. Dikey yük yaylardan gelir: gazda arka, frende ön ağırlaşır.
// Denge: yatma ivmesi = (g sin - a_yan cos) h / k2. Sürücü istediği yatmaya ön tekeri ters yana kırarak gider (ters gidon denklemden çıkar, eklenmedi).
// Zemin: kuru ve ıslak asfalt, beton, çakıl, kum, çim. Kumda lastik batar ve önünde sırt iter; ön teker yolunu arar.
// Motor: tork eğrisi, debriyaj kayması, volan. Sadeleştirmeler: jiroskop momenti ve lastik ısısı yok, zincir boşluğu yok, sürücünün gövde hareketi yok.
#pragma once
#include "Expedition/A9BikeSim.h"

namespace A9Moto
{
	using A9Bike::Clamp; using A9Bike::Smooth; using A9Bike::Noise; using A9Bike::G; using A9Bike::Pi;
	struct FTyre { double Peak, Slide, Crr, Stiff; };        // en yüksek ve tam kayan tutunma, yuvarlanma direnci, tutunmanın zirveye varışındaki sertlik çarpanı
	inline FTyre Tyre(int K, double Wet)
	{
		static const FTyre Dry[A9Bike::GroundCount] = { { 0.98, 0.76, 0.014, 1.0 }, { 0.92, 0.72, 0.013, 1.0 }, { 0.58, 0.50, 0.030, 0.45 }, { 0.46, 0.42, 0.105, 0.28 }, { 0.52, 0.42, 0.050, 0.42 } };
		static const FTyre Rain[A9Bike::GroundCount] = { { 0.62, 0.42, 0.017, 0.85 }, { 0.54, 0.35, 0.016, 0.85 }, { 0.52, 0.44, 0.036, 0.42 }, { 0.50, 0.45, 0.080, 0.32 }, { 0.34, 0.26, 0.070, 0.35 } };      // ıslak kum sıkışır: biraz daha iyi tutar
		const FTyre& A = Dry[K]; const FTyre& B = Rain[K]; auto L = [Wet](double X, double Y) { return X + (Y - X) * Wet; };
		return { L(A.Peak, B.Peak), L(A.Slide, B.Slide), L(A.Crr, B.Crr), L(A.Stiff, B.Stiff) };
	}
	constexpr double Base = 1.63, WheelR = 0.333, Mass = 412.0, Height = 0.60, Back = 0.76, Fore = Base - Back;      // dingil arası; ağırlık merkezi: yerden, arka ve ön dingilden
	constexpr double RollK = 0.27, YawI = 62.0, PitchI = 58.0;                                      // yatma dönme yarıçapı m; savrulma ve yunuslama ataleti, kg m2
	constexpr double Drag = 0.5 * 1.19 * 0.78;                                                      // CdA 0,78 m2 (dik oturuş, geniş gidon)
	constexpr double SpringF = 21000.0, SpringR = 32000.0, DampF = 1750.0, DampR = 2100.0, TravelF = 0.150, TravelR = 0.105;      // N/m, N s/m, m
	constexpr double Ratio[5] = { 0.0, 11.2, 7.0, 4.85, 3.73 };                                      // motor devri / tekerlek devri
	constexpr double Idle = 850.0, Red = 5200.0;
	constexpr double BrakeF = 520.0, BrakeR = 430.0;                                                  // kampana frenlerin en büyük torku, N m

	/** Tam gazda motor torku, N m; gazsızken motor freni. */
	inline double Torque(double Rpm, double Gas)
	{
		static const double R[] = { 0, 600, 1200, 2000, 2800, 3600, 4400, 5000, 5400, 6000 }, T[] = { 0, 52, 78, 91, 96, 93, 84, 72, 40, 0 };
		double Full = 0.0; for (int i = 0; i < 9; ++i) { if (Rpm >= R[i] && Rpm < R[i + 1]) { Full = T[i] + (T[i + 1] - T[i]) * (Rpm - R[i]) / (R[i + 1] - R[i]); } }
		const double Loss = 7.0 + 0.0036 * Rpm;
		const double Fill = Gas > 0.0 ? std::pow(Gas, 0.35 + 0.55 * Rpm / 5200.0) : 0.0;           // düşük devirde az açılmış kelebek de silindiri doldurur
		return Fill * (Full + Loss) - Loss;
	}

	struct FInput { double Gas = 0, BrakeF = 0, BrakeR = 0, Turn = 0, Wet = 0, Help = 0.6; int Shift = 0; bool bManual = false, bKick = false; };      // Help: sürücünün ustalığı (0-1): patinajda gazı, kilitte freni gevşetir, tutunmaya göre yatar
	struct FWheel { double Spin = 0, Omega = 0, Load = 0, Slip = 0, Side = 0, Fx = 0, Fy = 0, Ground = 0, Z = 0, Vz = 0, Mu = 1; int Kind = 0; bool bAir = false; };
	struct FState
	{
		double X = 0, Y = 0, Yaw = 0;                          // ön dingilin altı (m), yön (radyan, sola artı)
		double U = 0, W = 0, R = 0;                            // ağırlık merkezinin ileri ve sola hızı, savrulma hızı
		double Lean = 0, LeanRate = 0, Steer = 0, SteerRate = 0, Want = 0;
		double Heave = 0, HeaveV = 0, Pitch = 0, PitchV = 0;   // yaylı kütle: yere göre yükselme (m), burun yukarı (radyan)
		FWheel F, B;                                           // ön, arka
		double DiveF = 0, DiveB = 0;                           // çatalın ve amortisörün sıkışması, m (dinlenmeden; + sıkışık)
		double Rpm = 0, Clutch = 0, Cut = 0, Since = 0, Load = 0; int Gear = 1; bool bRun = false;
		double Accel = 0, SideAcc = 0, Buzz = 0, Hit = 0, Scrape = 0, Upset = 0, Clock = 0, Course = 0;
		bool bReady = false, bDown = false, bHeld = false;     // bHeld: ayaklar yerde
	};

	/** Birleşik kayma: Kx boyuna, Ky yanal (ikisi de zirvede 1). Dönen değer tutunma katsayısı. */
	inline double Curve(double K, const FTyre& T) { return K < 1.0 ? T.Peak * K * (1.5 - 0.5 * K * K) : T.Slide + (T.Peak - T.Slide) * std::exp(-(K - 1.0) * 0.55); }

	/** Dt en çok 1/900 s. Ground(X, Y, Kind) -> yükseklik; bSample: zemin bu adımda okunsun (240 Hz yeter). */
	template <typename FGround> void Step(FState& S, const FInput& In, double Dt, bool bSample, FGround&& Ground)
	{
		S.Clock += Dt;
		const double C = std::cos(S.Yaw), N = std::sin(S.Yaw);
		if (bSample || !S.bReady)
		{
			// Lastik küçük çukuru köprüler: temas izinin üç noktası.
			auto Read = [&](FWheel& Q, double X, double Y) { int A = 0; const double M = Ground(X, Y, Q.Kind), P = Ground(X + 0.090 * C, Y + 0.090 * N, A), B = Ground(X - 0.090 * C, Y - 0.090 * N, A); Q.Ground = (P > M ? P : M) * 0.32 + M * 0.36 + (B > M ? B : M) * 0.32; };
			Read(S.F, S.X, S.Y); Read(S.B, S.X - Base * C, S.Y - Base * N);
		}
		if (!S.bReady)
		{
			S.bReady = true; S.F.Z = S.F.Ground; S.B.Z = S.B.Ground; S.F.Vz = S.B.Vz = 0; S.Pitch = std::atan2(S.F.Z - S.B.Z, Base); S.Heave = (S.F.Z * Back + S.B.Z * Fore) / Base; S.HeaveV = S.PitchV = 0; S.Course = S.Yaw;
			S.F.Omega = S.B.Omega = S.U / WheelR; S.F.Load = Mass * G * Back / Base; S.B.Load = Mass * G * Fore / Base;
		}
		const FTyre Tf = Tyre(S.F.Kind, In.Wet), Tb = Tyre(S.B.Kind, In.Wet);
		S.F.Mu = Tf.Peak; S.B.Mu = Tb.Peak;

		// ---- yaylar: tekerlek yolu izler (lastik sert yay), gövde yaylarda asılıdır
		auto Hop = [&](FWheel& Q) { const double Wn = 2.0 * Pi * 13.0, A = Wn * Wn * (Q.Ground - Q.Z) - 2.0 * 0.32 * Wn * Q.Vz; Q.Vz += A * Dt; Q.Z += Q.Vz * Dt; return A; };
		const double Af = Hop(S.F), Ab = Hop(S.B);
		const double Zf = S.Heave + Fore * S.Pitch, Zb = S.Heave - Back * S.Pitch, Vf = S.HeaveV + Fore * S.PitchV, Vb = S.HeaveV - Back * S.PitchV;
		const double Cf = S.F.Z - Zf, Cb = S.B.Z - Zb;                                                      // sıkışma (dinlenmede 0)
		const double RestF = Mass * G * Back / Base, RestB = Mass * G * Fore / Base;
		auto Force = [](double Rest, double K, double D, double X, double V, double Travel) { const double Over = X > Travel * 0.62 ? X - Travel * 0.62 : 0.0; double F = Rest + K * X + D * (V > 0.0 ? 0.62 * V : 1.25 * V) + 260000.0 * Over; return F > 0.0 ? F : 0.0; };      // sonda lastik takoz
		S.F.Load = Force(RestF, SpringF, DampF, Cf, S.F.Vz - Vf, TravelF); S.B.Load = Force(RestB, SpringR, DampR, Cb, S.B.Vz - Vb, TravelR);
		S.F.bAir = S.F.Load < 40.0; S.B.bAir = S.B.Load < 40.0;
		S.DiveF = Cf; S.DiveB = Cb;

		// ---- motor ve debriyaj
		if (S.bRun) { S.Since += Dt; }
		S.Cut = S.Cut > Dt ? S.Cut - Dt : 0.0;
		if (S.bRun && S.Cut <= 0.0)
		{
			const double RoadRpm = (S.U > 0 ? S.U : 0.0) / WheelR * Ratio[S.Gear] * 30.0 / Pi, Up = 2500.0 + 2300.0 * Smooth(0.35, 1.0, In.Gas), Down = 1250.0 + 1150.0 * Smooth(0.5, 1.0, In.Gas);
			int Ask = 0;
			if (In.bManual) { Ask = In.Shift; }
			else if (RoadRpm > Up && S.Gear < 4 && S.B.Slip < 0.25) { Ask = 1; }
			else if (RoadRpm < Down && S.Gear > 1 && RoadRpm * Ratio[S.Gear - 1] / Ratio[S.Gear] < Up * 0.86) { Ask = -1; }
			const int To = S.Gear + Ask;
			if (Ask && To >= 1 && To <= 4 && !(Ask < 0 && RoadRpm * Ratio[To] / Ratio[S.Gear] > Red * 1.04)) { S.Gear = To; S.Cut = 0.30; }
		}
		// Sürücünün eli: patinajda gazı toplar.
		const double Spin = (S.B.Omega * WheelR - S.U) / (std::fabs(S.U) > 2.5 ? std::fabs(S.U) : 2.5);
		double Gas = S.bRun ? Clamp(In.Gas, 0.0, 1.0) * (1.0 - In.Help * Smooth(0.10, 0.45, Spin)) : 0.0;
		Gas *= 1.0 - 0.8 * Smooth(0.86, 1.0, In.Help) * Smooth(0.10, 0.30, std::fabs(S.Lean) - std::fabs(S.Want));      // beklenenden çok yatınca gazı toplar
		if (S.Cut > 0.0) { Gas *= 0.12; }
		const double Box = Ratio[S.Gear], We = S.Rpm * Pi / 30.0, Wg = S.B.Omega * Box;
		// Debriyaj: kalkışta kayar, devir yolun devrine yetişince kilitlenir.
		const double Bite = S.Cut > 0.0 ? 0.0 : (S.Gear == 1 || Wg < 1300.0 * Pi / 30.0 ? Smooth(0.02, 0.45, Gas) * 0.72 + Smooth(900.0, 1500.0, Wg * 30.0 / Pi) : 1.0);
		S.Clutch += (Clamp(Bite, 0.0, 1.0) - S.Clutch) * (1.0 - std::exp(-Dt / (S.Cut > 0.0 ? 0.03 : 0.09)));
		double Tq = 0.0;
		if (S.bRun)
		{
			const double Stay = S.Rpm < Idle * 1.15 ? Clamp((Idle - S.Rpm) * 0.10, 0.0, 45.0) : 0.0;           // karbüratörün rölanti ayarı
			Tq = Torque(S.Rpm, Gas) + Stay + (S.Rpm < Idle ? 7.0 + 0.0036 * S.Rpm : 0.0);
			if (S.Rpm > Red) { Tq = -0.02 * (S.Rpm - Red) - 20.0; }
		}
		else { Tq = -(9.0 + 0.004 * S.Rpm); }
		const double Hold = 210.0 * S.Clutch, Pass = Clamp((We - Wg) * 9.0 * S.Clutch, -Hold, Hold);
		S.Rpm += (Tq - Pass) / 0.115 * Dt * 30.0 / Pi; if (S.Rpm < 0.0) { S.Rpm = 0.0; }
		S.Load = Gas;
		const double Drive = Pass * Box * 0.93;

		// ---- hızlar, kayma açıları
		const double Speed = std::fabs(S.U), Us = Speed > 1.2 ? Speed : 1.2, Go = Smooth(0.7, 2.6, S.U);
		const double Cd = std::cos(S.Steer), Sd = std::sin(S.Steer), Wf = S.W + Fore * S.R, Wb = S.W - Back * S.R;
		const double Uf = S.U * Cd + Wf * Sd, Nf = Wf * Cd - S.U * Sd;                                       // ön tekerleğin kendi yönündeki hızları
		// Sürücünün parmağı: kilitlenen tekerleğin frenini gevşetir.
		auto Ease = [&](double Slip) { return 1.0 - 0.85 * In.Help * Smooth(0.10, 0.32, -Slip); };
		const double Upright = 1.0 - 0.80 * In.Help * Smooth(0.10, 0.42, std::fabs(S.Lean));      // yatıkken ön freni yumuşatır: usta sürücü önce doğrulur
		const double StopF = BrakeF * Clamp(In.BrakeF, 0.0, 1.0) * Ease(S.F.Slip) * Upright, StopB = BrakeR * Clamp(In.BrakeR, 0.0, 1.0) * Ease(S.B.Slip) * (1.0 - 0.75 * Smooth(0.86, 1.0, In.Help) * Smooth(0.10, 0.42, std::fabs(S.Lean)));
		auto Roll = [&](FWheel& Q, const FTyre& T, double Along, double Cross, double Drv, double Stop, double I, double Camber)
		{
			const double Ref = std::fabs(Along) > 1.6 ? std::fabs(Along) : 1.6;
			const double Sx = (Q.Omega * WheelR - Along) / Ref;
			const double Ky = 1.0 / (0.125 / T.Stiff), Kx = 1.0 / (0.105 / T.Stiff);                          // zirve: yanal 7 derece, boyuna yüzde 10 (sert zeminde)
			const double Ax = Sx * Kx, Ay = -Cross / Ref * Ky + Camber * 0.62 * T.Stiff;
			const double K = std::sqrt(Ax * Ax + Ay * Ay), Mu = Curve(K, T);
			const double Fx = K > 1e-6 ? Mu * Q.Load * Ax / K : 0.0, Fy = K > 1e-6 ? Mu * Q.Load * Ay / K : 0.0;
			// Tekerlek dönmesi yarı kapalı adımla: kuvvetin kaymaya eğimi paydaya girer, titremez.
			const double Gain = (K > 1e-6 && K > 0.25 ? Mu / K : T.Peak * 1.5) * Kx / Ref * Q.Load * WheelR * WheelR;
			double Tw = Drv - Fx * WheelR; Q.Omega += Tw * Dt / (I + Gain * Dt);
			const double Cap = Stop * Dt / (I + Gain * Dt); Q.Omega -= Clamp(Q.Omega, -Cap, Cap);
			Q.Slip = Sx; Q.Side = Cross / Ref;
			const double Relax = 1.0 - std::exp(-(std::fabs(Along) > 2.0 ? std::fabs(Along) : 2.0) * Dt / 0.14);       // yanal kuvvet 14 cm yolda kurulur
			Q.Fx = Fx; Q.Fy += (Fy - Q.Fy) * Relax;
			Q.Spin += Q.Omega * Dt;
		};
		Roll(S.F, Tf, Uf, Nf, 0.0, StopF, 0.75, std::tan(Clamp(S.Lean, -1.0, 1.0)));
		Roll(S.B, Tb, S.U, Wb, Drive, StopB, 0.95, std::tan(Clamp(S.Lean, -1.0, 1.0)));

		// ---- gövdeye gelen kuvvetler
		const double Slope = S.Pitch, Sink = (S.F.Kind == A9Bike::Sand ? 1.0 : 0.0) * (1.0 - 0.35 * In.Wet);
		const double RollF = (Tf.Crr * S.F.Load + Tb.Crr * S.B.Load) * Smooth(0.0, 0.4, Speed) * (S.U > 0 ? 1.0 : -1.0) * (1.0 + 0.9 * Sink * (1.0 - Smooth(5.0, 13.0, Speed)));      // hızlanınca lastik kumun üstüne çıkar
		const double FxF = S.F.Fx * Cd - S.F.Fy * Sd, FyF = S.F.Fy * Cd + S.F.Fx * Sd, FxB = S.B.Fx, FyB = S.B.Fy;
		const double Along = FxF + FxB - RollF - Drag * S.U * Speed - Mass * G * Slope;
		const double Before = S.U;
		S.U += (Along / Mass + S.W * S.R) * Dt;
		if (S.U < 0.0 && Before >= 0.0 && In.Gas < 0.02) { S.U = 0.0; }
		const double Ay = (FyF + FyB) / Mass;
		S.W += (Ay - S.U * S.R) * Dt; S.R += (Fore * FyF - Back * FyB) / YawI * Dt;

		// ---- yunuslama ve inip kalkma: fren ve gaz yaylardan geçer
		const double Lift = (S.F.Load + S.B.Load) / Mass - G, Nose = (Fore * S.F.Load - Back * S.B.Load + (FxF + FxB) * Height * 0.72) / (PitchI + Mass * 0.05);
		S.HeaveV += Lift * Dt; S.Heave += S.HeaveV * Dt; S.PitchV += Nose * Dt; S.Pitch += S.PitchV * Dt;

		// ---- sürücü: istenen yatma, ters gidon
		const double Hold2 = S.F.Mu < S.B.Mu ? S.F.Mu : S.B.Mu, Care = Smooth(0.86, 1.0, In.Help), Spent = Clamp(In.BrakeF > In.BrakeR ? In.BrakeF : In.BrakeR, 0.0, 1.0), Grip = Hold2 * (1.02 - 0.36 * In.Help) * (1.0 - Care * (0.10 + 0.45 * Spent));      // Care: en kolay düzeyde sürücü frende ve sınırda daha az yatar; lastik ve yol aynıdır
		const double Top = std::atan(Clamp(Grip, 0.12, 0.90)) < 0.62 ? std::atan(Clamp(Grip, 0.12, 0.90)) : 0.62;
		const double KMax = std::tan(0.62) / Base, Uk = Speed > 2.0 ? Speed : 2.0;                            // yavaşta gidonun sonu dönüşü sınırlar
		double Ask = 0.0;
		if (std::fabs(In.Turn) > 0.03) { const double T = In.Turn; Ask = T * (Top < std::atan(Uk * Uk * KMax / G) ? Top : std::atan(Uk * Uk * KMax / G)); S.Course = S.Yaw + 0.35 * S.R; }
		else { const double Err = std::remainder(S.Course - S.Yaw, 2.0 * Pi); Ask = std::atan(Clamp(0.9 * Err - 0.25 * S.R, -0.35, 0.35) * Uk / G); }      // gidon bırakılınca yolu tutar
		const double Quick = 1.35 + 0.45 * Care; S.Want += Clamp(Ask - S.Want, -Quick * Dt, Quick * Dt);
		const double Inert = Height + RollK * RollK / Height;                                              // sarkaç boyu
		const double Wn = 3.6, Zeta = 0.85, Cosl = std::cos(S.Lean);
		const double Need = (G * std::sin(S.Lean) + Inert * (Wn * Wn * (S.Lean - S.Want) + 2.0 * Zeta * Wn * S.LeanRate)) / (Cosl > 0.4 ? Cosl : 0.4);      // bunu sağlayan yan ivme
		const double Loose = Wb / Us, Slide = std::fabs(Loose) > 0.07 ? Loose - (Loose > 0 ? 0.07 : -0.07) : 0.0;      // arka kayınca gidon kayılan yana döner
		const double Aim2 = std::atan(Clamp(Need / (Uk * Uk), -KMax, KMax) * Base) + Clamp(0.85 * Slide, -0.45, 0.45) * Smooth(3.0, 6.0, Speed);
		const double Mix = Smooth(2.5, 5.0, Speed);
		const double Dig = Sink * 0.045 * Noise(S.X * 0.9 + 7.0, S.Y * 0.9) + (S.F.Kind == A9Bike::Gravel ? 0.012 : S.F.Kind == A9Bike::Grass ? 0.010 : 0.0) * Noise(S.X * 1.9, S.Y * 1.9 + 3.0);      // kumda ön teker yolunu arar
		const double Aim = Clamp(Aim2 * Go + (1.0 - Go) * 0.60 * Clamp(In.Turn, -1.0, 1.0) + Dig * Go + S.Upset, -0.66, 0.66);
		const double Rate = Clamp((Aim - S.Steer) / 0.045, -7.0, 7.0);
		S.SteerRate += (Rate - S.SteerRate) * (1.0 - std::exp(-Dt / 0.020)); S.Steer += S.SteerRate * Dt;
		S.Upset *= std::exp(-Dt / 0.16);

		// ---- yatma
		const double LoadMul = Clamp((S.F.Load + S.B.Load) / (Mass * G), 0.0, 1.8);
		const double Roll2 = (G * LoadMul * std::sin(S.Lean) - Ay * Cosl) / Inert;
		// Denge payı: sürücünün gövdesi, dizleri ve modelde olmayan jiroskop ile iz etkisi. Lastik kaydıkça tükenir: kayan motosiklet yatar.
		const double Used = std::fabs(S.F.Fy) + std::fabs(S.B.Fy), Room = 1.0 - Smooth(0.90, 1.02, Used / (Hold2 * (S.F.Load + S.B.Load) + 1.0)) * (1.0 - 0.5 * In.Help);
		const double Body = Clamp(-7.0 * (S.Lean - S.Want) - 1.9 * S.LeanRate, -1.0, 1.0) * (2.2 + 4.8 * In.Help + 5.0 * Care) * (Room + (1.0 - Room) * 0.7 * Care);
		const double Feet = -40.0 * (S.Lean - 0.03) - 12.0 * S.LeanRate;                                     // ayaklar yerde
		S.bHeld = Go < 0.5;
		S.LeanRate += ((Roll2 + Body) * Go + Feet * (1.0 - Go)) * Dt; S.Lean += S.LeanRate * Dt;
		const double Board = 0.60;                                                                         // basamak yere değer (34 derece)
		S.Scrape += ((std::fabs(S.Lean) > Board ? Clamp((std::fabs(S.Lean) - Board) / 0.12, 0.0, 1.0) : 0.0) * Smooth(2.0, 5.0, Speed) - S.Scrape) * (1.0 - std::exp(-Dt / 0.03));
		if (std::fabs(S.Lean) > 0.98 && Speed > 2.0) { S.bDown = true; }

		// Yavaşta yanal hareket yuvarlanmadan gelir (kayma açısı tanımsızlaşır).
		if (Mix < 1.0) { const double Rk = S.U * std::tan(S.Steer) / Base, K = (1.0 - Mix) * (1.0 - std::exp(-Dt / 0.03)); S.R += (Rk - S.R) * K; S.W += (Rk * Back - S.W) * K; }

		// ---- yol
		const double Cx = S.X - Fore * C, Cy = S.Y - Fore * N;
		S.Yaw += S.R * Dt; const double C2 = std::cos(S.Yaw), N2 = std::sin(S.Yaw);
		S.X = Cx + (S.U * C - S.W * N) * Dt + Fore * C2; S.Y = Cy + (S.U * N + S.W * C) * Dt + Fore * N2;

		// ---- darbe ve titreşim
		const double Shock = std::fabs(Af) > std::fabs(Ab) * 0.7 ? std::fabs(Af) : std::fabs(Ab) * 0.7;
		if (Shock > S.Hit) { S.Hit = Shock; }
		if (std::fabs(Af) > 60.0) { S.Upset = Clamp(S.Upset + (A9Bike::Hash(static_cast<int>(S.X * 40.0), static_cast<int>(S.Y * 40.0)) - 0.5) * (std::fabs(Af) - 60.0) * 0.0045 * Dt * 60.0 * Smooth(4.0, 14.0, Speed), -0.10, 0.10); }      // sert darbe gidonu çeker
		S.Buzz += (std::fabs(Af) - S.Buzz) * (1.0 - std::exp(-Dt / 0.12));
		S.Accel += ((S.U - Before) / Dt - S.Accel) * (1.0 - std::exp(-Dt / 0.08)); S.SideAcc += (Ay - S.SideAcc) * (1.0 - std::exp(-Dt / 0.08));
	}
}
