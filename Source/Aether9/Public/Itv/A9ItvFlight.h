// A9ItvFlight.h
// AETHER9 ITV-01'in uçuş hesabı: kütleler, iki motor, güç, ısı ve gezegenler arası yol.
// Sayıların kaynağı Documentation/ITV01_RESEARCH.md (NASA ve ORNL çalışmaları); geri kalanı oyunun kendi tahminidir.
// Yaklaşım: gezegen yakınında kimyasal ateşleme yamalı konik; aradaki aylar güneşin çekimi ve sürekli elektrik itkisiyle sayısal hesaplanır.
// Motor dışında da derlenir: Tools/a9_itv_test.cpp. Birimler: kg, km, km/s, saniye, gün (J2000).
#pragma once

#include "Operations/A9OrbitMath.h"

namespace A9Itv
{
	// ---- gemi
	constexpr double DryNep = 75000.0, Living = 62000.0, Frame = 14000.0, DryStage = 14000.0, Capsule = 10000.0;
	constexpr double XenonMax = 124000.0, ChemMax = 160000.0;
	constexpr double DryAll = DryNep + Living + Frame + DryStage + Capsule;
	// ---- metan ve oksijen motoru: iki adet
	constexpr double ChemIsp = 360.0, ChemThrustN = 133447.0, OxygenShare = 0.78;
	// ---- elektrik: 1,9 MW, 20 Hall iticisi
	constexpr double ElectricW = 1.9e6, HouseW = 1.0e5, ThrusterW = 1.0e5, HallIsp = 2600.0, HallEfficiency = 0.594;
	constexpr int Thrusters = 20;
	// ---- ısı: her MW elektrik için 2 MW atık ısı
	constexpr double WasteW = 4.0e6, RadiatorM2 = 3200.0, RadiatorEmits = 0.90;

	/** Çalışan itici ve üretilen güçle toplam itki, N; yakıt akışı kg/s. */
	AETHER9_API double HallThrust(int Running, double PowerW, double& OutFlow);
	/** Radyatörün atabildiği ısı, W (ortalama yüzey sıcaklığı K). */
	AETHER9_API double Radiates(double AreaM2, double MeanK);
	/** Bu ısıyı atmak için gereken ortalama yüzey sıcaklığı, K. */
	AETHER9_API double RadiatorK(double HeatW, double AreaM2);

	struct FLeg
	{
		bool bOk = false;
		double Depart = 0.0, Days = 0.0;
		double VinfOut = 0.0, VinfIn = 0.0;       // kimyasal motorun verdiği ve sileceği hız
		double DvOut = 0.0, DvIn = 0.0;           // kimyasal ateşlemeler, km/s
		double Chem = 0.0, Xenon = 0.0;           // harcanan, kg
		double StartMass = 0.0, EndMass = 0.0;
		double MissKm = 0.0, ElectricDv = 0.0, ThrustDays = 0.0;
		A9Orbit::FV StartV;                       // güneş merkezli, ayrılıştan hemen sonra
	};
	/** Hedefe yetişme yönlendirmesi: kalan yer ve hız hatasından istenen itme, km/s2. */
	AETHER9_API A9Orbit::FV Steer(const A9Orbit::FV& P, const A9Orbit::FV& V, const A9Orbit::FV& AimP, const A9Orbit::FV& AimV, double TimeToGo);
	/** Bir adım: güneşin çekimi ve verilen itme (km/s2), dördüncü derece. */
	AETHER9_API void Step(A9Orbit::FV& P, A9Orbit::FV& V, const A9Orbit::FV& Push, double Seconds);

	/** Bir yön: Home false Dünya'dan Mars'a, true Mars'tan Dünya'ya. Kimyasal hızlar verilir, yol sayısal uçulur. */
	AETHER9_API FLeg Fly(double Depart, double Days, double VinfOut, double VinfIn, double StartMass, bool bHome, int Running = Thrusters);
	/** Verilen gün aralığında en az yakıtla giden yol. */
	AETHER9_API FLeg Best(double From, double To, double StartMass, bool bHome);

	struct FMission
	{
		bool bOk = false;
		FLeg Out, Back;
		double StayDays = 0.0, TotalDays = 0.0, ChemLeft = 0.0, XenonLeft = 0.0;
	};
	/** Gidiş, bekleme, dönüş. Yakıt iki yöne de yetmeli. */
	AETHER9_API FMission Plan(double From, double StayMin = 25.0);
}
