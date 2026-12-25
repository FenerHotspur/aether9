// A9Shadowline.cpp

#include "Defense/A9Shadowline.h"

double A9Shadow::FHeat::Drag() const { return 1.0 + 2.0 * FMath::Clamp((220.0 - HubK) / 40.0, 0.0, 1.5); }

void A9Shadow::FHeat::Step(double Seconds, double DriveW, double HubHeatW, double Sun, double GroundK)
{
	// Gövde: 100 kg, 900 J/kgK, 4 m2, etkin yayma 0,03. Teker motorları: dört adet, toplam 20 kg, 0,8 m2, yayma 0,8. Panel 2 m2, verim 0,28.
	const double Cold = FMath::Pow(GroundK, 4.0) * 0.5;                                  // yarısı zemin, yarısı siyah gök
	const double Lost = 4.0 * 0.03 * Sigma * (FMath::Pow(BodyK, 4.0) - Cold), Bare = 0.8 * 0.8 * Sigma * (FMath::Pow(HubK, 4.0) - Cold);
	const double Work = DriveW * Drag(), Keep = ChargeWh > 0.0 && BodyK < 283.0 ? 70.0 : 0.0, Hub = ChargeWh > 0.0 ? HubHeatW : 0.0;
	const double Base = ChargeWh > 0.0 ? 25.0 : 0.0;                                  // bilgisayar, telsiz, far
	BodyK += (Base + Keep + 1361.0 * 0.03 * Sun - Lost) / (100.0 * 900.0) * Seconds;
	HubK += ((ChargeWh > 0.0 ? Work * 0.35 : 0.0) + Hub + 1361.0 * 0.2 * 0.4 * Sun - Bare) / (20.0 * 900.0) * Seconds;
	ChargeWh = FMath::Clamp(ChargeWh + (1361.0 * 2.0 * 0.28 * Sun - Work - Keep - Hub - Base) * Seconds / 3600.0, 0.0, Full);
}

double A9Shadow::Slip(double SlopeDeg) { return FMath::Clamp(0.04 + 0.96 * FMath::Pow(FMath::Max(SlopeDeg, 0.0) / 25.0, 3.0), 0.0, 1.0); }

double A9Shadow::StopM(double V, double SlopeDeg)
{
	const double S = FMath::DegreesToRadians(SlopeDeg), A = G * (0.55 * FMath::Cos(S) - FMath::Sin(S));
	return A <= 0.0 ? -1.0 : V * V / (2.0 * A);
}

double A9Shadow::TipSpeed(double R, double Track, double High) { return FMath::Sqrt(G * R * Track * 0.5 / High); }

bool A9Shadow::Sees(const TArray<double>& Ground, double A, double B)
{
	const int32 N = Ground.Num() - 1;
	if (N < 1) { return true; }
	const double H0 = Ground[0] + A, H1 = Ground[N] + B;
	for (int32 i = 1; i < N; ++i) { if (Ground[i] > FMath::Lerp(H0, H1, static_cast<double>(i) / N)) { return false; } }
	return true;
}

bool A9Shadow::SelfTest(FString& Out)
{
	// Gölgede sekiz saat, saatte iki yüz watt sürüş; teker ısıtıcısı kapalı ve açık.
	auto Hours = [](double HubW) { FHeat H; double T = 0.0; while (H.ChargeWh > 0.0 && T < 60.0) { H.Step(60.0, 200.0, HubW, 0.0, 90.0); T += 1.0 / 60.0; } return T; };
	const double Cold = Hours(0.0), Warm = Hours(90.0);
	FHeat Idle;
	double Still = 0.0;
	while (Idle.HubK > 200.0 && Still < 48.0) { Idle.Step(60.0, 0.0, 0.0, 0.0, 90.0); Still += 1.0 / 60.0; }
	FHeat Sunny;
	Sunny.ChargeWh = 0.0; Sunny.HubK = 180.0; Sunny.BodyK = 270.0;
	double Fill = 0.0;
	while (Sunny.ChargeWh < FHeat::Full * 0.98 && Fill < 48.0) { Sunny.Step(60.0, 0.0, 0.0, 1.0, 200.0); Fill += 1.0 / 60.0; }
	// Krater kenarı: dudakta 1,1 m direk, iç yamaç; dipteki anteni ancak kenara konan röle görür.
	TArray<double> Wall;
	for (int32 i = 0; i <= 20; ++i) { Wall.Add(i <= 10 ? 0.0 : -(i - 10) * 20.0); }
	TArray<double> Edge(Wall.GetData() + 10, 11);
	const bool bBlind = !Sees(Wall, 1.1, 1.1), bRelay = Sees(Edge, 1.1, 1.1);
	const double Stop = StopM(2.0, 15.0), Never = StopM(1.0, 30.0), Tip = TipSpeed(4.0, 1.6, 0.8);
	Out = FString::Printf(TEXT("gölgede pil %.1f sa (teker ısıtmadan), %.1f sa (ısıtarak); duran aracın tekeri %.1f saatte 200 K; güneşte dolum %.1f sa; 15 derecede duruş %.1f m, 30 derecede %.0f; devrilme %.1f m/s; röle %d"),
		Cold, Warm, Still, Fill, Stop, Never, Tip, bBlind && bRelay);
	return Cold > 8.0 && Cold < 30.0 && Warm < Cold && FMath::IsWithin(Still, 1.0, 8.0) && FMath::IsWithin(Fill, 5.0, 16.0) && Stop > 3.0 && Never < 0.0 && FMath::IsWithin(Tip, 2.0, 3.5)
		&& bBlind && bRelay && Slip(5.0) < 0.1 && Slip(20.0) > 0.4 && Slip(25.0) >= 1.0;
}
