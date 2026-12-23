// A9FarSide.cpp

#include "Horizon/A9FarSide.h"

double A9FarSide::EarthSignal(const FVector& ShipKm, const FVector& EarthDir)
{
	const double R = FMath::Sqrt(ShipKm.X * ShipKm.X + ShipKm.Y * ShipKm.Y + ShipKm.Z * ShipKm.Z);
	if (R <= MoonRadiusKm) { return 0.0; }
	const double Along = ShipKm.X * EarthDir.X + ShipKm.Y * EarthDir.Y + ShipKm.Z * EarthDir.Z;
	if (Along >= 0.0) { return 1.0; }
	// Görüş çizgisinin Ay merkezine en yakın geçtiği uzaklık.
	const double Miss = FMath::Sqrt(FMath::Max(0.0, R * R - Along * Along));
	return FMath::Clamp((Miss - (MoonRadiusKm - 2.0)) / 14.0, 0.0, 1.0);
}

void A9FarSide::RelayLook(double Hours, double& Az, double& El)
{
	// Röle, Ay'ın Dünya'ya bakmayan yüzünün üstünde, L2 noktasının çevresinde döner. Yerden: kuzeybatıya, ufkun ~41 derece üstüne bakılır.
	const double D = 3.14159265358979 / 180.0;
	const double Lat = SiteLat * D, Dl = (180.0 - SiteLon) * D;
	const double SinEl = cos(Lat) * cos(Dl);
	El = asin(SinEl) / D;
	Az = atan2(sin(Dl) * 1.0, -sin(Lat) * cos(Dl)) / D;
	// Hale: iki haftalık turun oyun için hızlandırılmış hali (kurgu; gerçekte saatte 1 dereceden az).
	Az += 9.0 * sin(Hours * 1.9);
	El += 6.0 * cos(Hours * 1.9) - 6.0;
}

double A9FarSide::LinkQuality(double AzDeg, double ElDeg, double Hours)
{
	const double D = 3.14159265358979 / 180.0;
	double Az, El;
	RelayLook(Hours, Az, El);
	const double C = sin(ElDeg * D) * sin(El * D) + cos(ElDeg * D) * cos(El * D) * cos((AzDeg - Az) * D);
	const double Off = acos(FMath::Clamp(C, -1.0, 1.0)) / D;
	// 1,2 m çanak, S bandı: yarı güç genişliği yaklaşık 7,5 derece.
	return FMath::Exp(-2.77 * (Off / 7.5) * (Off / 7.5) * 0.5);
}

double A9FarSide::DataRate(double Q) { return Q < 0.25 ? 0.0 : 6.0 * Q; }

double A9FarSide::Delay(double RangeM) { return RangeM * (1.0 / 90.0 - 1.0 / 160.0); }   // gevşek toprakta S ~90 m/s, P ~160 m/s

double A9FarSide::MeasuredRange(const FVector2D& At, const FVector2D& Source, int32 Index)
{
	const double Dx = At.X - Source.X, Dy = At.Y - Source.Y, True = FMath::Sqrt(Dx * Dx + Dy * Dy);
	static const double Err[] = { 0.018, -0.013, 0.009, -0.020 };
	return True * (1.0 + Err[Index & 3]);
}

bool A9FarSide::Locate(const TArray<FVector>& S, FVector2D& Out, double& OutError)
{
	if (S.Num() < 3) { return false; }
	// Gauss-Newton: başlangıç, ağırlık merkezi ve çevresindeki dört yön; en küçük kalan seçilir.
	double Cx = 0.0, Cy = 0.0;
	for (int32 i = 0; i < S.Num(); ++i) { Cx += S[i].X * 0.01 / S.Num(); Cy += S[i].Y * 0.01 / S.Num(); }
	double Best = 1.0e30;
	for (int32 k = 0; k < 5; ++k)
	{
		double X = Cx + (k == 1 ? 300.0 : k == 2 ? -300.0 : 0.0), Y = Cy + (k == 3 ? 300.0 : k == 4 ? -300.0 : 0.0), Sum = 0.0;
		for (int32 n = 0; n < 40; ++n)
		{
			double A = 0, B = 0, D = 0, E = 0, F = 0;
			Sum = 0.0;
			for (int32 i = 0; i < S.Num(); ++i)
			{
				const double Dx = X - S[i].X * 0.01, Dy = Y - S[i].Y * 0.01, R = FMath::Max(FMath::Sqrt(Dx * Dx + Dy * Dy), 0.5), Q = S[i].Z - R;
				A += Dx * Dx / (R * R); B += Dx * Dy / (R * R); D += Dy * Dy / (R * R); E += Dx / R * Q; F += Dy / R * Q; Sum += Q * Q;
			}
			const double Det = A * D - B * B;
			if (FMath::Abs(Det) < 0.02) { X += 7.0; Y += 5.0; continue; }
			X += FMath::Clamp((D * E - B * F) / Det, -200.0, 200.0); Y += FMath::Clamp((A * F - B * E) / Det, -200.0, 200.0);
		}
		if (Sum < Best) { Best = Sum; Out = FVector2D(X, Y); }
	}
	// Aynı hizadaki aletler kaynağın hangi yanda olduğunu ayıramaz.
	const double Ax = (S[1].X - S[0].X) * 0.01, Ay = (S[1].Y - S[0].Y) * 0.01, Bx = (S[2].X - S[0].X) * 0.01, By = (S[2].Y - S[0].Y) * 0.01;
	if (FMath::Abs(Ax * By - Ay * Bx) < 2500.0) { return false; }
	OutError = FMath::Max(8.0, FMath::Sqrt(Best / S.Num()) * 2.5);
	return Best < 40000.0;
}

const TArray<FA9FarCargo>& A9FarSide::Cargo()
{
	static const TArray<FA9FarCargo> L = {
		{ TEXT("Basin floor soil"), TEXT("Fine soil beside the lander"), 3.f, 6 },
		{ TEXT("Dark basalt"), TEXT("Lava that filled the basin later"), 5.f, 8 },
		{ TEXT("Bright ejecta"), TEXT("Thrown here by a younger impact"), 6.f, 9 },
		{ TEXT("Green glass beads"), TEXT("Frozen drops from deep below the crust"), 2.f, 12 },
		{ TEXT("Layered melt rock"), TEXT("Cut from the buried slab itself"), 9.f, 22 },
		{ TEXT("Drill core, 2.4 m"), TEXT("Every layer in its true order"), 14.f, 24 },
		{ TEXT("Seismic recorder"), TEXT("The full record. Only a part went out by radio"), 7.f, 11 },
		{ TEXT("Radio telescope tape"), TEXT("Hours of sky without Earth's noise"), 8.f, 13 },
		{ TEXT("Camera magazines"), TEXT("The first pictures of the ground from up close"), 4.f, 7 },
		{ TEXT("Drill motor"), TEXT("Engineers want to see how it wore"), 12.f, 4 } };
	return L;
}

float A9FarSide::LoadKg(int32 Bits) { float K = 0.f; for (int32 i = 0; i < Cargo().Num(); ++i) { if (Bits & (1 << i)) { K += Cargo()[i].Kg; } } return K; }
int32 A9FarSide::Science(int32 Bits) { int32 K = 0; for (int32 i = 0; i < Cargo().Num(); ++i) { if (Bits & (1 << i)) { K += Cargo()[i].Science; } } return K; }

int32 A9FarSide::Score(const FA9FarSideRecord& R)
{
	// En iyi yük (45 kg) 89 bilim puanı taşır; ağırlıklar toplamı 100.
	int32 Kits = 0;
	for (int32 b = 0; b < 7; ++b) { Kits += R.Kits & (1 << b) ? 1 : 0; }
	const double Home = FMath::Min(1.0, Science(R.Loaded & R.Collected) / 88.0);
	return FMath::Clamp(static_cast<int32>(Home * 50.0 + (R.bSource ? 20.0 : 0.0) + Kits * 2.0 + FMath::Min(1.0, R.SentMb / 40.0) * 16.0 + 0.5), 0, 100);
}

bool A9FarSide::SelfTest(FString& OutText)
{
	// 1) Dünya'nın kaybolması: 110 km yörüngede ön yüzde tam, arka yüzde sıfır, arada kesintisiz.
	const FVector Earth(1.0, 0.0, 0.0);
	const double Orbit = MoonRadiusKm + 110.0;
	bool bShadow = EarthSignal(FVector(Orbit, 0, 0), Earth) == 1.0 && EarthSignal(FVector(-Orbit, 0, 0), Earth) == 0.0;
	double Hidden = 0.0, Last = 1.0;
	for (int32 i = 0; i <= 1800; ++i) { const double A = i * 3.14159265358979 / 1800.0, Q = EarthSignal(FVector(Orbit * cos(A), Orbit * sin(A), 0), Earth); bShadow = bShadow && Q <= Last + 1.0e-9; Last = Q; Hidden += Q <= 0.0 ? 1.0 / 1800.0 : 0.0; }
	// 2) Röle: doğru açıda güçlü, 25 derece yanlışta yok; yarım saatte ayar kaçar.
	double Az, El;
	RelayLook(0.0, Az, El);
	const double Good = LinkQuality(Az, El, 0.0), Bad = LinkQuality(Az + 40.0, El, 0.0), Later = LinkQuality(Az, El, 0.6);
	const bool bLink = Good > 0.999 && Bad < 0.02 && Later < 0.6 && El > 38.0 && El < 45.0 && Az > -40.0 && Az < -31.0;
	// 3) Kaynak bulma: üç dağınık alet bulur; hizalı aletler ve iki alet bulmaz.
	const FVector2D Src(260.0, 330.0);
	auto Put = [&Src](std::initializer_list<FVector2D> L) { TArray<FVector> S; int32 i = 0; for (const FVector2D& P : L) { S.Add(FVector(P.X * 100.0, P.Y * 100.0, MeasuredRange(P, Src, i++))); } return S; };
	FVector2D At(0, 0); double Err = 0.0;
	const bool bFix = Locate(Put({ FVector2D(40, 20), FVector2D(-70, 150), FVector2D(150, 90) }), At, Err);
	const double Off = FMath::Sqrt((At.X - Src.X) * (At.X - Src.X) + (At.Y - Src.Y) * (At.Y - Src.Y));
	FVector2D No(0, 0); double NoErr = 0.0;
	const bool bRefuse = !Locate(Put({ FVector2D(0, 0), FVector2D(120, 0) }), No, NoErr) && !Locate(Put({ FVector2D(0, 0), FVector2D(120, 0), FVector2D(240, 1) }), No, NoErr);
	// 4) Yük: her şey sığmaz; en iyi seçim sınırın içinde.
	const int32 All = (1 << Cargo().Num()) - 1;
	int32 Top = 0, TopBits = 0;
	for (int32 b = 0; b <= All; ++b) { if (LoadKg(b) <= CapacityKg && Science(b) > Top) { Top = Science(b); TopBits = b; } }
	FA9FarSideRecord R;
	R.Collected = All; R.Loaded = TopBits; R.bSource = true; R.Kits = 127; R.SentMb = 60.f;
	const int32 Full = Score(R);
	R.Loaded = 1;
	const int32 Poor = Score(R);
	const bool bCargo = LoadKg(All) > CapacityKg * 1.4f && Full == 100 && Poor < 60;
	OutText = FString::Printf(TEXT("Dunya yorungenin %%%.0f'inde gorunmez; role %.0f/%.0f derece, bag %.2f / %.2f / %.2f; kaynak hatasi %.1f m; yuk %.0f kg'dan %.0f'i, en iyi %d puan (%.0f kg), skor %d / %d"), Hidden * 100.0, Az, El, Good, Bad, Later, Off, LoadKg(All), CapacityKg, Top, LoadKg(TopBits), Full, Poor);
	return bShadow && Hidden > 0.35 && Hidden < 0.45 && bLink && bFix && Off < 20.0 && bRefuse && bCargo;
}
