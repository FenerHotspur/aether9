// A9Defense.cpp

#include "Defense/A9Defense.h"

double A9Defense::MassKg(const FBody& B) { return UE_DOUBLE_PI / 6.0 * FMath::Pow(B.DiameterM, 3.0) * B.DensityKgM3; }

double A9Defense::Push(const FBody& B, double ImpactorKg, double SpeedMs) { return B.Beta * ImpactorKg * SpeedMs / MassKg(B); }

double A9Defense::DriftKm(double PushMs, double Days) { return 3.0 * PushMs * Days * 86400.0 * 0.001; }

double A9Defense::KeyholeChance(double MissKm, double HalfWidthKm, double SigmaKm)
{
	// Normal dağılımın aralık payı; hata işlevi yerine dar adımlı toplam.
	const double S = FMath::Max(SigmaKm, 0.001);
	double Sum = 0.0;
	constexpr int32 Steps = 200;
	for (int32 i = 0; i < Steps; ++i)
	{
		const double X = (MissKm - HalfWidthKm + 2.0 * HalfWidthKm * (i + 0.5) / Steps) / S;
		Sum += FMath::Exp(-0.5 * X * X);
	}
	return FMath::Clamp(Sum * 2.0 * HalfWidthKm / Steps / (S * FMath::Sqrt(UE_DOUBLE_TWO_PI)), 0.0, 1.0);
}

void A9Defense::Observe(FKnown& K, double Hours, double SunAngleDeg, double RangeKm)
{
	if (Hours <= 0.0 || SunAngleDeg < 25.0) { return; }
	// Yörünge: ölçüm süresinin kareköküyle. Çap: ısı görüntüsüyle bir sınıra kadar. Kütle: yalnız yakın geçişte, aracın yolundaki sapmadan.
	K.TrackKm = FMath::Max(4.0, K.TrackKm / FMath::Sqrt(1.0 + Hours * FMath::Clamp(1.0e6 / FMath::Max(RangeKm, 1.0), 0.02, 40.0)));
	K.Diameter = FMath::Max(0.02, K.Diameter / FMath::Sqrt(1.0 + Hours * FMath::Clamp(2.0e4 / FMath::Max(RangeKm, 1.0), 0.0, 20.0)));
	K.Mass = FMath::Max(3.0 * K.Diameter, FMath::Max(0.05, K.Mass / FMath::Sqrt(1.0 + Hours * FMath::Clamp(5.0 / FMath::Max(RangeKm, 0.2), 0.0, 10.0))));
}

A9Defense::FBurst A9Defense::Enter(double L, double Rho, double V, double AngleDeg)
{
	FBurst R;
	constexpr double H = 8000.0, Ground = 1.0, Drag = 2.0, Spread = 7.0;
	const double Slope = FMath::Sin(FMath::DegreesToRadians(FMath::Clamp(AngleDeg, 1.0, 90.0)));
	R.Kilotons = UE_DOUBLE_PI / 12.0 * Rho * L * L * L * V * V / 4.184e12;
	const double Strength = FMath::Pow(10.0, 2.107 + 0.0624 * FMath::Sqrt(Rho));
	const double Hard = 4.07 * Drag * H * Strength / (Rho * L * V * V * Slope);
	if (Hard >= 1.0) { return R; }                                          // yere bütün iner
	const double Break = -H * (FMath::Loge(Strength / (Ground * V * V)) + 1.308 - 0.314 * Hard - 1.303 * FMath::Sqrt(1.0 - Hard));
	const double Air = Ground * FMath::Exp(-Break / H), Long = L * Slope * FMath::Sqrt(Rho / (Drag * Air));
	const double Burst = Break - 2.0 * H * FMath::Loge(1.0 + Long / (2.0 * H) * FMath::Sqrt(Spread * Spread - 1.0));
	R.BreakKm = Break * 0.001;
	R.bBursts = Burst > 0.0;
	R.BurstKm = FMath::Max(Burst, 0.0) * 0.001;
	return R;
}

double A9Defense::ShockDelay(double BurstKm, double GroundKm) { return FMath::Sqrt(BurstKm * BurstKm + GroundKm * GroundKm) / 0.31; }      // soğuk üst havayla ortalama 310 m/s

double A9Defense::Overpressure(double Kilotons, double BurstKm, double GroundKm)
{
	// Uzak alan: ölçekli uzaklıkla (m / kt^1/3) yaklaşık 1/r^1,1. 1 kt için 10 km'de 1 kPa dolayı. Yansıma sayılmaz.
	const double Z = FMath::Sqrt(BurstKm * BurstKm + GroundKm * GroundKm) * 1000.0 / FMath::Pow(FMath::Max(Kilotons, 0.001), 1.0 / 3.0);
	return FMath::Pow(10000.0 / FMath::Max(Z, 200.0), 1.1);
}

double A9Defense::Gravity(double R, double Rho) { return 4.0 / 3.0 * UE_DOUBLE_PI * 6.674e-11 * Rho * R; }
double A9Defense::Escape(double R, double Rho) { return FMath::Sqrt(2.0 * Gravity(R, Rho) * R); }

double A9Defense::BounceSeconds(double R, double Rho, double Up)
{
	if (Up >= Escape(R, Rho)) { return -1.0; }
	// Dikey sıçrama, yerçekimi uzaklıkla azalır: küçük adımlı toplam.
	const double G0 = Gravity(R, Rho);
	double H = 0.0, V = Up, T = 0.0;
	while (H >= 0.0 && T < 1.0e6) { V -= G0 * FMath::Square(R / (R + H)) * 2.0; H += V * 2.0; T += 2.0; }
	return T;
}

bool A9Defense::SelfTest(FString& Out)
{
	// DART: 580 kg, 6,1 km/s, Dimorphos 4,3e9 kg, beta 3,6: ölçülen yaklaşık 2,7 mm/s.
	FBody Moonlet; Moonlet.DiameterM = 151.0; Moonlet.DensityKgM3 = 2400.0;
	const double Dart = Push(Moonlet, 580.0, 6140.0) * 1000.0;
	// Çelyabinsk 2013: 19 m, 3300 kg/m3, 19 km/s, 18 derece: yaklaşık 30 km'de, yaklaşık 500 kt; ses 1,5-2,5 dakika sonra geldi.
	const FBurst C = Enter(19.0, 3300.0, 19000.0, 18.0);
	const double Late = ShockDelay(C.BurstKm, 40.0);
	const FBody B;
	const double One = DriftKm(Push(B, 580.0, 6300.0), 14 * 30.44);
	FKnown K;
	Observe(K, 8.0, 12.0, 5.0e6);
	const bool bBlind = K.TrackKm == 9000.0;
	Observe(K, 8.0, 60.0, 5.0e4); const double Far = K.Mass;
	Observe(K, 24.0, 60.0, 1.0);
	const double Before = KeyholeChance(0.0, 60.0, 60.0), After = KeyholeChance(One, 60.0, 60.0);
	// Philae 2014: 67P (yarıçap 1650 m, 533 kg/m3); 0,38 m/s ile zıpladı, 1 saat 50 dakika sonra indi.
	const double Hop = BounceSeconds(1650.0, 533.0, 0.38) / 60.0, Away = Escape(1650.0, 533.0);
	Out = FString::Printf(TEXT("kuyruklu yıldızda zıplama %.0f dk (Philae 110), kaçış %.2f m/s; DART %.2f mm/s (ölçülen 2,7); Çelyabinsk %.0f km, %.0f kt, ses %.0f s; 14 ayda kayma %.0f km (Dünya yarıçapı 6378); delik %%%.0f -> %%%.2f; yörünge ±%.0f km, kütle ±%%%.0f"),
		Hop, Away, Dart, C.BurstKm, C.Kilotons, Late, One, Before * 100.0, After * 100.0, K.TrackKm, K.Mass * 100.0);
	return FMath::IsWithin(Hop, 60.0, 180.0) && FMath::IsWithin(Away, 0.7, 1.2) && FMath::IsWithin(Dart, 2.2, 3.4) && C.bBursts && FMath::IsWithin(C.BurstKm, 26.0, 35.0) && FMath::IsWithin(C.Kilotons, 400.0, 620.0) && Late > 90.0 && Late < 200.0
		&& One > 200.0 && One < 600.0 && bBlind && Far > 0.3 && K.Mass < 0.2 && FMath::IsWithin(Before, 0.66, 0.70) && After < 0.01
		&& Overpressure(500.0, 30.0, 0.0) > 1.0 && Overpressure(500.0, 30.0, 0.0) < 6.0;
}
