// A9HeliSim.h : Huey'nin (UH-1H) uçuşu. Motordan bağımsız (yalnız <cmath>); sınama: Tools/a9_heli_test.cpp.
// Rotor: pal elemanı + momentum kuramı (Leishman, "Principles of Helicopter Aerodynamics", böl. 2, 3 ve 5): itki, içinden geçen havaya bağlıdır; hava akışı gecikmeyle kurulur.
//   Yer etkisi: Cheeseman ve Bennett 1955. İleri hızda daha az güç gerektiği (geçiş kaldırması) aynı denklemden çıkar, eklenmedi.
//   Kendi havasına çökme (vortex ring): inişin rotor akışına oranına göre artan akış; Leishman'daki ölçüm eğrisinin sadesi.
// Güç: indüklenmiş + pal sürtünmesi + kuyruk. Türbin 820 kW ile (şanzıman sınırı) devri tutar; fazlası istenirse rotor devri düşer.
// Kuyruk: motor torku gövdeyi sağa döndürür, kuyruk rotoru karşılar ve gövdeyi sağa iter; bu yüzden Huey havada hafif sola yatık durur.
// Duruş: sallanan (teetering) rotor ve dengeleme çubuğu, çubukla orantılı dönme hızı ve gecikme olarak alındı. Atalet: Ixx 3800, Iyy 16700, Izz 13500 kg m2.
// Yardım (FInput::Assist): fiziği değiştirmez; yalnız çubuğu ve pedalı bir insandan daha iyi oynatır. 1: bırakınca durur ve asılı kalır; 0,5: gövdeyi düz tutar; 0: yok.
// Sadeleştirmeler: pal dinamiği, geri kayan palın tutunma kaybı ve motor arızası yok. Eksen: metre, +X ön, +Y sol, +Z yukarı; yaw sola artı.
#pragma once
#include <cmath>

namespace A9Heli
{
	constexpr double G = 9.81, Rho = 1.18, Mass = 3450.0, R = 7.315, Pi = 3.14159265358979, Area = Pi * R * R, Omega = 324.0 * Pi / 30.0, Solidity = 0.0464, Slope = 5.73, Cd0 = 0.0095;
	constexpr double PowerMax = 820e3, RotorInertia = 3800.0, HubUp = 4.10, TailArm = 8.17, Ixx = 3800.0, Iyy = 16700.0, Izz = 13500.0, SkidX = 1.55, SkidY = 1.27, ComUp = 1.75;
	inline double Clamp(double X, double A, double B) { return X < A ? A : (X > B ? B : X); }
	inline double Smooth(double A, double B, double X) { const double T = Clamp((X - A) / (B - A), 0.0, 1.0); return T * T * (3.0 - 2.0 * T); }

	struct FState
	{
		double X = 0, Y = 0, Z = 0;                          // kızakların ortası, yerden (m)
		double U = 0, V = 0, W = 0;                          // dünya hızı
		double Yaw = 0, Pitch = 0, Roll = 0;                 // burun yukarı artı; sağa yatış artı
		double Yr = 0, Pr = 0, Rr = 0;
		double Rotor = 0;                                    // devir oranı (1 = 324 devir/dk)
		double Inflow = 0, Thrust = 0, Power = 0, Engine = 0, Coll = 0, Torque = 0;
		double Fuel = 640.0;                                 // kg (209 galon)
		double Ring = 0, Hit = 0, Worst = 0, Shake = 0;      // çökme payı; bu adımdaki çarpma hızı; en sert çarpma; titreşim 0-1
		double Azimuth = 0, HoldX = 0, HoldY = 0, HoldZ = 0, HoldYaw = 0, CycP = 0, CycR = 0, Ped = 0;
		int Skids = 4;
		bool bRun = false, bBroken = false, bHoldXY = false, bHoldZ = false, bHoldYaw = false;
	};
	struct FInput { double Lift = 0, Fore = 0, Side = 0, Turn = 0, Assist = 1, WindX = 0, WindY = 0, Ground = 0; };      // Lift: kolektifi oynatma (-1..1); Fore ileri, Side sola, Turn sola artı

	inline double Air(const FState& S) { return std::sqrt(S.U * S.U + S.V * S.V); }

	inline void Step(FState& S, const FInput& In, double Dt)
	{
		const double Cy = std::cos(S.Yaw), Sy = std::sin(S.Yaw), Cp = std::cos(S.Pitch), Sp = std::sin(S.Pitch), Cr = std::cos(S.Roll), Sr = std::sin(S.Roll);
		// gövde eksenleri (ön, sol, yukarı) dünyada
		const double F[3] = { Cy * Cp, Sy * Cp, Sp };
		const double Lh[3] = { -Sy, Cy, 0.0 }, Uh[3] = { -Cy * Sp, -Sy * Sp, Cp };
		const double L[3] = { Lh[0] * Cr + Uh[0] * Sr, Lh[1] * Cr + Uh[1] * Sr, Lh[2] * Cr + Uh[2] * Sr };
		const double Up[3] = { Uh[0] * Cr - Lh[0] * Sr, Uh[1] * Cr - Lh[1] * Sr, Uh[2] * Cr - Lh[2] * Sr };
		const double A[3] = { S.U - In.WindX, S.V - In.WindY, S.W };
		const double Af = A[0] * F[0] + A[1] * F[1] + A[2] * F[2], Al = A[0] * L[0] + A[1] * L[1] + A[2] * L[2], Au = A[0] * Up[0] + A[1] * Up[1] + A[2] * Up[2];
		const double Fwd = S.U * Cy + S.V * Sy, Left = -S.U * Sy + S.V * Cy, High = S.Z - In.Ground;

		// ---- Eller: çubuk, pedal, kolektif
		double WantP = -In.Fore, WantR = -In.Side, WantY = In.Turn;
		const bool bAir = S.Skids == 0;
		if (In.Assist > 0.75)      // hız komutu: çubuk ne kadar, o kadar hız; bırakınca olduğu yerde durur
		{
			double Vf = In.Fore * (In.Fore > 0 ? 46.0 : 9.0), Vl = In.Side * 11.0;
			const bool bFree = std::fabs(In.Fore) < 0.04 && std::fabs(In.Side) < 0.04;
			if (!bFree || !bAir) { S.bHoldXY = false; }
			else if (!S.bHoldXY && Air(S) < 0.8) { S.bHoldXY = true; S.HoldX = S.X; S.HoldY = S.Y; }
			if (S.bHoldXY) { const double Dx = S.HoldX - S.X, Dy = S.HoldY - S.Y; Vf = Clamp((Dx * Cy + Dy * Sy) * 0.45, -2.0, 2.0); Vl = Clamp((-Dx * Sy + Dy * Cy) * 0.45, -2.0, 2.0); }
			if (In.Fore > 0.25 && std::fabs(In.Side) > 0.04 && Fwd > 14.0) { Vl = Left; }      // hızlıyken yana çubuk: yatarak dönüş
			const double Ap = -Clamp((Vf - Fwd) * 0.055, -0.24, 0.26) - 3.2e-5 * Af * std::fabs(Af), Ar = -Clamp((Vl - Left) * 0.060, -0.24, 0.24) - 0.040;
			const double Bank = Smooth(10.0, 20.0, Fwd) * -In.Side * 0.55;
			WantP = Clamp((Ap - S.Pitch) * 2.6 - S.Pr * 0.55, -1.0, 1.0);
			WantR = Clamp((Ar * (1.0 - Smooth(10.0, 20.0, Fwd)) + Bank - S.Roll) * 2.8 - S.Rr * 0.5, -1.0, 1.0);
			if (!bAir) { WantP = Clamp(-S.Pitch * 2.0, -0.4, 0.4); WantR = Clamp(-S.Roll * 2.0, -0.4, 0.4); }
		}
		else if (In.Assist > 0.25)      // duruş komutu: çubuk eğimi seçer, bırakınca gövde düzelir ama helikopter kayar
		{
			WantP = Clamp((-In.Fore * 0.21 - 3.2e-5 * Af * std::fabs(Af) - S.Pitch) * 2.4 - S.Pr * 0.5, -1.0, 1.0);
			WantR = Clamp((-In.Side * 0.60 - 0.035 * (bAir ? 1.0 : 0.0) - S.Roll) * 2.6 - S.Rr * 0.5, -1.0, 1.0);
		}
		const double Hand = 1.0 - std::exp(-Dt / 0.07);
		S.CycP += (WantP - S.CycP) * Hand; S.CycR += (WantR - S.CycR) * Hand;

		const double Tip = Omega * R * S.Rotor + 1e-6, Mu = std::sqrt(Af * Af + Al * Al) / (Tip + 1.0);
		if (In.Assist > 0.25 && S.Rotor > 0.93)
		{
			const bool bStill = std::fabs(In.Lift) < 0.04;
			if (bStill && bAir) { if (!S.bHoldZ && std::fabs(S.W) < 0.9) { S.bHoldZ = true; S.HoldZ = S.Z; } } else { S.bHoldZ = false; }
			double Vz = In.Lift > 0 ? In.Lift * 7.6 : In.Lift * (In.Assist > 0.75 ? (High < 14.0 ? 0.7 + High * 0.16 : 4.2) : 9.0);      // yardımlı iniş yere yaklaştıkça yavaşlar
			if (S.bHoldZ) { Vz = Clamp((S.HoldZ - S.Z) * 0.8, -1.5, 1.5); }
			if (!bAir && In.Lift <= 0.04) { S.Coll -= Dt * 0.35; }
			else
			{
				const double Weight = Mass * G / (Clamp(Up[2], 0.6, 1.0)), WantT = Weight * (1.0 + Clamp((Vz - S.W) * 0.16, -0.35, 0.30));
				S.Coll += Clamp((WantT - S.Thrust) / Weight * 1.9, -0.45, 0.45) * Dt * 2.0;
			}
		}
		else { S.Coll += In.Lift * 0.30 * Dt; }
		if (In.Assist > 0.25 && S.Rotor > 0.6) { S.Coll -= Clamp((0.975 - S.Rotor) * 14.0, 0.0, 1.2) * Dt; }      // devir düşüyorsa kolektif geri verilir
		S.Coll = Clamp(S.Coll, 0.0, 1.0);

		// ---- Rotor
		const double Theta = (1.0 + S.Coll * 15.5) * Pi / 180.0, Lam = (Au + S.Inflow) / Tip;      // 0,75 yarıçaptaki pal açısı
		double Ct = Solidity * Slope / 2.0 * (Theta / 3.0 * (1.0 + 1.5 * Mu * Mu) - Lam / 2.0);
		Ct = Clamp(Ct, -0.0015, Solidity * 0.155);
		const double Hub = High + HubUp, Ig = R / (4.0 * (Hub < 2.0 ? 2.0 : Hub)), Vi = std::fabs(S.Inflow) + 0.5, Par = std::sqrt(Af * Af + Al * Al);
		const double Cushion = 1.0 / (1.0 - 0.80 * Ig * Ig / (1.0 + (Par / Vi) * (Par / Vi)));
		const double T = Rho * Area * Tip * Tip * Ct * (Hub < 18.0 ? Cushion : 1.0);
		S.Thrust = T;
		{
			const double Flow = std::sqrt(Par * Par + (Au + S.Inflow) * (Au + S.Inflow)), Vh = std::sqrt(std::fabs(T) / (2.0 * Rho * Area)) + 0.1;
			const double D = -Au / Vh, Slow = std::exp(-(Par / (0.75 * Vh)) * (Par / (0.75 * Vh)));
			const double Ring = Slow * Smooth(0.42, 0.85, D) * (1.0 - Smooth(1.5, 2.1, D)) * Smooth(5.0, 14.0, High);
			S.Ring += (Ring - S.Ring) * Dt / 0.8;
			const double Ss = Clamp(T / (2.0 * Rho * Area * (Flow < 0.55 * Vh ? 0.55 * Vh : Flow)), -4.0, 2.2 * Vh) + S.Ring * 1.15 * Vh;
			S.Inflow += (Ss - S.Inflow) * Dt / 0.14;
		}
		const double Profile = Rho * Area * Tip * Tip * Tip * Solidity * Cd0 / 8.0 * (1.0 + 4.65 * Mu * Mu), Induced = T * (Au + S.Inflow) * 1.13;
		const double Need = (Profile + Induced) * 1.07;
		if (S.bRun && S.Fuel > 0.0)
		{
			const double Want = S.Rotor < 0.93 ? 60e3 + 150e3 * S.Rotor : Clamp(Need + (1.0 - S.Rotor) * 9.0e6, 0.0, PowerMax);
			S.Engine += (Want - S.Engine) * Dt / (S.Rotor < 0.93 ? 1.6 : 0.35);
			S.Fuel -= Dt * (0.020 + S.Engine * 8.6e-8); if (S.Fuel < 0.0) { S.Fuel = 0.0; }
		}
		else { S.Engine += -S.Engine * Dt / 0.8; }
		S.Power = Need;
		const double Spin = Omega * (S.Rotor > 0.06 ? S.Rotor : 0.06), Break = S.bRun ? 0.0 : 900.0;
		S.Rotor = Clamp(S.Rotor + ((S.Engine - Need) / Spin - Break) / RotorInertia / Omega * Dt, 0.0, 1.10);
		const double Load = S.Engine / Spin; S.Torque += (S.Engine / PowerMax - S.Torque) * Dt / 0.3;
		S.Azimuth += Omega * S.Rotor * Dt; if (S.Azimuth > 2.0 * Pi) { S.Azimuth -= 2.0 * Pi; }

		// ---- Kuvvet
		const double Side = Load / TailArm;      // kuyruk rotoru gövdeyi sağa iter
		const double Df = -0.5 * Rho * 1.85 * Af * std::fabs(Af), Dl = -0.5 * Rho * 7.5 * Al * std::fabs(Al), Du = -0.5 * Rho * 4.6 * Au * std::fabs(Au);
		double Fo[3];
		for (int i = 0; i < 3; ++i) { Fo[i] = Up[i] * (T + Du) + F[i] * Df + L[i] * (Dl - Side); }
		Fo[2] -= Mass * G;

		// ---- Dönme: rotorun etkisi devrin karesiyle
		const double Bite = S.Rotor * S.Rotor * Clamp(T / (Mass * G), 0.15, 1.3);
		double Mq = Iyy * ((S.CycP * 0.62 + 0.0022 * Af - S.Pr) / 0.42) * Bite, Mp = Ixx * ((S.CycR * 0.95 + 0.0060 * Al - S.Rr) / 0.30) * Bite;
		Mq -= Iyy * S.Pr * 0.25; Mp -= Ixx * S.Rr * 0.4;
		double Pedal = WantY;
		if (In.Assist > 0.25)
		{
			double WantRate = In.Turn * 0.95;
			if (In.Assist > 0.75 && Fwd > 14.0) { WantRate += Smooth(14.0, 24.0, Fwd) * -G * std::tan(S.Roll) / (Fwd + 2.0) ; }
			if (std::fabs(In.Turn) < 0.04 && Fwd < 14.0 && bAir) { if (!S.bHoldYaw && std::fabs(S.Yr) < 0.10) { S.bHoldYaw = true; S.HoldYaw = S.Yaw; } } else { S.bHoldYaw = false; }
			if (S.bHoldYaw) { double E = S.HoldYaw - S.Yaw; while (E > Pi) { E -= 2 * Pi; } while (E < -Pi) { E += 2 * Pi; } WantRate = Clamp(E * 1.2, -0.4, 0.4); }
			Pedal = Clamp((WantRate - S.Yr) * 1.8 + WantRate * 0.55, -1.0, 1.0);
		}
		S.Ped += (Pedal - S.Ped) * (1.0 - std::exp(-Dt / 0.09));
		static const double TrimLoad = 560e3 / Omega;
		const double Raw = In.Assist > 0.25 ? 0.0 : (Load - TrimLoad * (0.55 + 0.45 * S.Coll / 0.5)) * -1.0;      // yardımsız: tork değişince burun sağa kaçar, pedalı sen basarsın
		double Mr = (S.Ped * 21000.0 - S.Yr * 14500.0) * S.Rotor * S.Rotor + Raw * 0.8 + 0.5 * Rho * Al * std::sqrt(Af * Af + Al * Al) * 1.6 * 7.6 * 1.4;      // son terim: kuyruk yüzeyi rüzgârgülü gibi çalışır

		// ---- Kızaklar
		S.Skids = 0; S.Hit = 0.0;
		for (int i = 0; i < 4; ++i)
		{
			const double Bx = i < 2 ? SkidX : -SkidX, By = i % 2 ? -SkidY : SkidY;
			const double Pz = S.Z + F[2] * Bx + L[2] * By - In.Ground;
			if (Pz > 0.0) { continue; }
			++S.Skids;
			const double Vz = S.W + S.Pr * Bx + S.Rr * By;      // o köşenin düşey hızı
			if (-Vz > S.Hit && Pz > -0.05) { S.Hit = -Vz; }
			const double N = Clamp(-Pz * 165000.0 - Vz * 15500.0, 0.0, 160000.0);
			Fo[2] += N; Mq += N * Bx; Mp += N * By;
			const double Gx = S.U - S.Yr * (Sy * Bx + Cy * By), Gy = S.V + S.Yr * (Cy * Bx - Sy * By), Gs = std::sqrt(Gx * Gx + Gy * Gy) + 0.02, Fr = 0.62 * N * (Gs < 0.12 ? Gs / 0.12 : 1.0);
			const double Qx = -Fr * Gx / Gs, Qy = -Fr * Gy / Gs; Fo[0] += Qx; Fo[1] += Qy;
			Mr += (Cy * Bx - Sy * By) * Qy - (Sy * Bx + Cy * By) * Qx;
		}
		if (S.Hit > S.Worst) { S.Worst = S.Hit; }
		if (S.Hit > 5.5 || (S.Skids > 0 && (std::fabs(S.Roll) > 0.50 || std::fabs(S.Pitch) > 0.60))) { S.bBroken = true; }
		if (S.bBroken) { S.bRun = false; }

		S.U += Fo[0] / Mass * Dt; S.V += Fo[1] / Mass * Dt; S.W += Fo[2] / Mass * Dt;
		S.X += S.U * Dt; S.Y += S.V * Dt; S.Z += S.W * Dt;
		S.Pr += Mq / Iyy * Dt; S.Rr += Mp / Ixx * Dt; S.Yr += Mr / Izz * Dt;
		S.Pitch = Clamp(S.Pitch + S.Pr * Dt, -1.2, 1.2); S.Roll = Clamp(S.Roll + S.Rr * Dt, -1.4, 1.4); S.Yaw += S.Yr * Dt;
		const double Shake = S.Rotor * (0.10 + 0.55 * S.Ring + 0.22 * Smooth(5.0, 9.0, Par) * (1.0 - Smooth(9.0, 15.0, Par)) + 0.30 * Smooth(50.0, 64.0, Par));      // geçiş kaldırmasında ve yüksek hızda titrer
		S.Shake += (Shake - S.Shake) * Dt / 0.4;
	}
}
