// A9ExpeditionTown.cpp : Port Halcyon, üsle Thomas'ın evi arasındaki kurgu kasaba (Documentation/SEHIR_PLANI.md). Şimdilik ana cadde: yedi tür binadan dokuz yapı.
// Ev gibi ayrı bölgedir: girilince kurulur, çıkılınca kaldırılır. Modeller: Tools/a9_kb_bina.py, a9_kb_sokak.py; ağaçlar Tools/a9_ev_tarla.py.
// Kasabanın ekseni, metre, sağ elli: +X üsten eve doğru, +Y sol, cadde y = 0. Tünel ekseninde Y > 10000'de durur (InHome bölgesinin içinde).

#include "Expedition/A9ExpeditionController.h"

#include "Sound/SoundBase.h"
#include "Sound/SoundAttenuation.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9BikeSim.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Town, Log, All);

namespace
{
	const FVector2D TownC(47.25, 354.5);                              // tek parça Dünya (27 Aralık 2026): caddenin başı (-162) üssün kuzey kapısında, Y 192,5
	const TCHAR* const TownDir = TEXT("/Game/Aether9/EarthSide/Meshes/");
	FTransform TownPlace(double X, double Y, double Turn = 0.0, double Up = 0.0)
	{
		const FVector P = A9Base::TownOut(X, Y, Up);
		return FTransform(FRotator(0.0, -(90.0 + Turn), 0.0), FVector(P.X, -P.Y, P.Z) * 100.0);
	}
	struct FTownPiece { const TCHAR* Mesh; double X, Y, Z, Turn; bool bShadow; float Cull; };
	// Binanın ön yüzü y = 0'da ve -Y'ye bakar: soldakiler olduğu gibi, sağdakiler 180 derece dönük
	const FTownPiece TownPieces[] = {
		{ TEXT("SM_KB_Yol"), 0.0, 0.0, 0.0, 0.0, false, 0.f }, { TEXT("SM_KB_Esya"), 0.0, 0.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_EV_Kasaba"), 0.0, 0.0, 0.0, 0.0, false, 0.f }, { TEXT("SM_KB_Kir"), 0.0, 0.0, 0.0, 0.0, false, 0.f },
		// caddenin başındaki bitişik dükkânlar (Tools/a9_kb_carsi.py)
		{ TEXT("SM_KB_CarsiA"), 4.6, 10.45, 0.01, 0.0, true, 0.f }, { TEXT("SM_KB_CarsiB"), 5.5, -10.45, 0.01, 180.0, true, 0.f }, { TEXT("SM_KB_CarsiC"), 27.7, 10.45, 0.01, 0.0, true, 0.f },
		{ TEXT("SM_KB_Bakkal"), 20.0, 13.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_DukA"), 36.0, 10.45, 0.01, 0.0, true, 0.f }, { TEXT("SM_KB_DukB"), 48.0, 10.45, 0.01, 0.0, true, 0.f },
		{ TEXT("SM_KB_Lokanta"), 67.0, 14.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_Motel"), 93.0, 19.6, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_Havuz"), 99.2, 11.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_MotelTabela"), 92.2, 11.4, 0.0, 0.0, true, 0.f },
		{ TEXT("SM_KB_Tamir"), 28.0, -14.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_Benzin"), 48.0, -21.0, 0.0, 180.0, true, 0.f },
		{ TEXT("SM_KB_DukB"), 72.0, -10.45, 0.01, 180.0, true, 0.f }, { TEXT("SM_KB_DukA"), 83.5, -10.45, 0.01, 180.0, true, 0.f },
		{ TEXT("SM_DV_TbGeneral"), 20.0, 12.98, 4.72, 0.0, false, 16000.f }, { TEXT("SM_DV_TbHardware"), 36.0, 10.42, 3.68, 0.0, false, 16000.f }, { TEXT("SM_DV_TbBait"), 48.0, 10.42, 3.92, 0.0, false, 16000.f },
		{ TEXT("SM_DV_TbDiner"), 67.0, 14.35, 4.36, 0.0, false, 16000.f }, { TEXT("SM_DV_TbMotel"), 79.6, 13.2, 0.0, 0.0, true, 26000.f }, { TEXT("SM_DV_TbAuto"), 28.0, -13.96, 5.62, 180.0, false, 16000.f },
		{ TEXT("SM_TN_Van"), 24.5, -17.6, 0.02, 90.0, true, 12000.f }, { TEXT("SM_KB_Park"), 0.0, 0.0, 0.0, 0.0, true, 16000.f }, { TEXT("SM_KB_ParkCim"), 0.0, 0.0, 0.0, 0.0, false, 0.f },
		{ TEXT("SM_KB_Kafe"), 117.2, -10.45, 0.01, 180.0, true, 0.f }, { TEXT("SM_KB_Tugla"), 106.6, -10.45, 0.01, 180.0, true, 0.f }, { TEXT("SM_KB_Sinema"), 96.3, -10.45, 0.01, 180.0, true, 0.f }, { TEXT("SM_KB_Kose"), 0.0, 0.0, 0.0, 0.0, true, 18000.f },
		// kilise, ilkokul, sağlık ocağı, itfaiye ve okul bahçesi (Tools/a9_kb_kamu.py)
		{ TEXT("SM_KB_Kilise"), 172.0, 17.5, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_Okul"), 208.0, 19.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_Klinik"), 146.0, -16.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_Itfaiye"), 174.0, -14.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_KamuYer"), 0.0, 0.0, 0.0, 0.0, true, 0.f },
		// Gardenia Lane: ana cadde kasabaya girmeden evlerin arasından geçer (Tools/a9_kb_evler.py)
		{ TEXT("SM_KB_EvA"), -24.0, 15.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_EvC"), -47.0, 15.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_EvB"), -71.0, 15.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_EvD"), -95.0, 15.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_EvD"), -21.0, -15.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_EvB"), -45.0, -15.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_EvC"), -68.0, -15.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_EvA"), -92.0, -15.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_Bahce"), 0.0, 0.0, 0.0, 0.0, true, 20000.f } };      // parkın karşısındaki köşe (Tools/a9_kb_kose.py)
	// Halcyon Park (Tools/a9_pk_park.py, a9_pk_agac.py ile aynı yerler): kıvrılan yol, meydan, lambalar, banklar, ağaçlar
	const FVector2D ParkWay[] = { { 117.0, 7.6 }, { 117.3, 14.0 }, { 119.5, 18.2 }, { 122.6, 21.4 }, { 127.0, 24.5 }, { 132.5, 26.2 }, { 138.5, 27.0 }, { 144.0, 29.6 }, { 147.6, 34.6 }, { 149.0, 41.0 }, { 149.0, 49.0 } };
	const FVector2D ParkHeart(127.0, 24.5), ParkLamps[] = { { 119.6, 12.6 }, { 116.8, 20.4 }, { 131.6, 30.4 }, { 131.4, 20.2 }, { 140.6, 24.9 }, { 145.9, 37.6 } };
	const FVector ParkRound[] = { { 127.0, 24.5, 0.75 }, { 111.8, 20.5, 0.85 }, { 136.2, 17.2, 0.85 }, { 121.6, 34.6, 0.85 }, { 143.6, 20.8, 0.85 }, { 134.2, 37.2, 0.75 }, { 113.2, 37.0, 0.75 }, { 143.8, 43.6, 0.45 }, { 153.6, 36.0, 0.45 },
		{ 129.16, 29.34, 0.62 }, { 123.28, 28.27, 0.62 }, { 128.5, 19.42, 0.62 }, { 131.56, 21.81, 0.62 }, { 136.4, 28.9, 0.62 }, { 141.3, 25.4, 0.62 }, { 120.7, 16.0, 0.62 }, { 123.6, 30.4, 0.26 }, { 139.2, 29.6, 0.26 }, { 119.2, 14.6, 0.26 },
		{ 123.2, 27.0, 0.42 }, { 130.9, 22.6, 0.42 }, { 120.4, 25.6, 0.10 }, { 125.6, 31.8, 0.10 }, { 133.8, 24.4, 0.10 }, { 129.0, 17.4, 0.10 } };      // gövde, bank, sepet, masa, direk: yer ve yarıçap
	struct FParkSpot { double X, Y, Yaw, Size; };
	struct FParkGreen { const TCHAR* Mesh; bool bShadow; float Cull; FParkSpot At[8]; };      // boyu 0 olan yer boştur
	bool InPark(double X, double Y, double Grow) { return X > 106.5 + Grow && X < 158.0 - Grow && Y > 0.0 && Y < 51.0 - Grow; }
	bool OnParkWay(double X, double Y)
	{
		const FVector2D P(X, Y);
		if (FVector2D::Distance(P, ParkHeart) < 6.2) { return true; }
		for (int32 i = 0; i + 1 < UE_ARRAY_COUNT(ParkWay); ++i) { if (FMath::PointDistToSegment(FVector(P, 0.0), FVector(ParkWay[i], 0.0), FVector(ParkWay[i + 1], 0.0)) < 1.75) { return true; } }
		return false;
	}
	struct FTownBlock { double X0, X1, Y0, Y1; };
	const FTownBlock TownSolid[] = {
		{ -4.95, 14.15, 10.4, 22.0 }, { -4.05, 15.05, -22.0, -10.4 }, { 24.3, 31.15, 10.4, 19.6 },      // bitişik dükkânlar
		{ 15.9, 24.1, 10.4, 23.2 }, { 31.2, 40.8, 10.45, 19.5 }, { 44.0, 52.0, 10.45, 19.5 }, { 61.3, 72.7, 13.95, 20.6 }, { 80.9, 86.65, 17.35, 26.7 }, { 86.6, 105.1, 19.55, 26.7 }, { 86.6, 89.2, 17.0, 18.1 }, { 92.0, 92.4, 11.0, 12.0 }, { 93.7, 94.2, 11.0, 11.3 }, { 96.9, 97.9, 11.0, 11.3 }, { 100.5, 101.5, 11.0, 11.3 }, { 104.2, 104.75, 11.0, 11.3 }, { 95.4, 103.0, 12.6, 16.5 }, { 94.6, 95.3, 12.3, 13.1 }, { 103.2, 104.0, 12.4, 13.2 },      // motel, merdiven, tabela, kemerli duvar, havuz, şemsiyeler
		
		{ 21.5, 34.5, -24.1, -18.9 }, { 26.8, 29.2, -19.0, -13.9 }, { 21.4, 23.1, -19.0, -13.9 }, { 33.0, 34.6, -19.0, -13.9 }, { 44.3, 51.7, -26.6, -20.95 }, { 68.0, 76.0, -19.5, -10.45 }, { 78.7, 88.3, -19.5, -10.45 },
		{ 53.9, 54.9, 9.4, 10.4 }, { 46.2, 47.0, -15.8, -15.0 }, { 49.0, 49.8, -15.8, -15.0 }, { 44.3, 44.5, -15.5, -15.3 }, { 51.5, 51.7, -15.5, -15.3 }, { 76.8, 82.4, 13.0, 14.4 }, { 41.3, 41.9, 8.0, 8.6 }, { 22.6, 26.4, -20.6, -15.0 },
		{ 112.35, 122.15, -22.5, -10.35 }, { 101.0, 112.2, -22.5, -10.3 }, { 91.6, 101.0, -26.5, -10.4 }, { 123.7, 126.4, -19.6, -13.2 }, { 124.3, 124.9, -9.6, -9.0 }, { 125.5, 127.0, -10.0, -9.0 }, { 127.9, 128.1, -12.3, -12.1 }, { 127.9, 128.1, -20.9, -20.7 }, { 95.3, 95.7, -8.35, -7.95 }, { 123.2, 123.6, -8.35, -7.95 },
		{ 167.6, 176.4, 17.35, 33.65 }, { 170.3, 173.7, 13.9, 17.5 }, { 166.4, 168.8, 7.3, 7.5 }, { 190.0, 226.0, 18.9, 28.6 }, { 193.8, 197.7, 14.7, 15.2 }, { 186.5, 186.7, 8.5, 8.7 },      // kilise, levhası, okul, bisiklet demiri, bayrak
		{ 138.8, 153.2, -25.2, -15.9 }, { 134.2, 134.4, -16.5, -16.3 }, { 134.2, 134.4, -22.1, -21.9 }, { 148.3, 153.1, -15.7, -14.8 }, { 166.4, 181.6, -27.1, -13.9 }, { 183.0, 185.4, -7.3, -7.1 },      // sağlık ocağı, itfaiye
		{ 229.4, 236.4, 7.95, 8.05 }, { 239.6, 247.0, 7.95, 8.05 }, { 246.95, 247.05, 8.0, 30.0 }, { 229.5, 247.0, 29.95, 30.05 }, { 229.45, 229.55, 8.0, 30.0 }, { 236.8, 239.2, 13.0, 15.4 }, { 231.4, 231.8, 22.0, 24.0 }, { 236.2, 236.6, 22.0, 24.0 },
		{ 242.3, 242.9, 19.5, 24.1 }, { 231.35, 233.05, 9.0, 9.4 }, { 243.75, 245.45, 9.0, 9.4 },      // okul bahçesi: çit, roket demiri, salıncak, kaydırak, banklar
		{ -28.60, -19.40, 15.00, 23.30 }, { -25.10, -23.00, 13.90, 15.00 }, { -52.70, -42.90, 14.20, 22.70 }, { -39.35, -39.15, 15.00, 15.20 }, { -39.35, -39.15, 17.60, 17.80 }, { -43.00, -39.10, 20.50, 22.70 }, { -75.60, -66.40, 15.00, 23.30 }, { -72.00, -69.90, 13.90, 15.00 }, { -99.10, -89.30, 14.20, 22.70 }, { -102.85, -102.65, 15.00, 15.20 }, { -102.85, -102.65, 17.60, 17.80 }, { -102.90, -99.00, 20.50, 22.70 }, { -26.70, -16.90, -22.70, -14.20 }, { -13.35, -13.15, -15.20, -15.00 }, { -13.35, -13.15, -17.80, -17.60 }, { -17.00, -13.10, -22.70, -20.50 }, { -49.60, -40.40, -23.30, -15.00 }, { -46.10, -44.00, -15.00, -13.90 }, { -72.10, -62.30, -22.70, -14.20 }, { -75.85, -75.65, -15.20, -15.00 }, { -75.85, -75.65, -17.80, -17.60 }, { -75.90, -72.00, -22.70, -20.50 }, { -96.60, -87.40, -23.30, -15.00 }, { -93.00, -90.90, -15.00, -13.90 } };      // son satırlar: Gardenia Lane evleri, basamakları ve sundurma direkleri
	// Park etmiş arabalar: yer, yön (0 = eve doğru), boya
	struct FTownCar { double X, Y, Yaw; int32 Paint; bool bSedan = false; };
	const FTownCar TownParked[] = { { 13.0, 6.1, 180.0, 2 }, { 0.6, 6.1, 180.0, 1, true }, { 25.4, 6.1, 180.0, 4 }, { 7.0, -6.1, 0.0, 0 }, { 13.2, -6.1, 0.0, 3, true }, { 50.5, -6.1, 0.0, 2, true }, { 39.0, 6.1, 180.0, 5, true }, { 57.5, 6.1, 180.0, 0, true }, { 74.0, -6.1, 0.0, 3 }, { 92.0, -6.1, 0.0, 1, true }, { 62.6, 11.4, 90.0, 4 }, { 73.6, 12.6, 95.0, 4, true }, { 83.4, 14.4, 90.0, 0 }, { 87.6, 14.6, 90.0, 5 }, { 98.4, 6.1, 180.0, 0 }, { 104.6, 6.1, 180.0, 4, true }, { 40.6, -24.0, 70.0, 7 },
		{ -41.0, 16.6, 90.0, 3 }, { -101.0, 16.4, 90.0, 1, true }, { -27.0, -16.4, -90.0, 0, true }, { -51.6, -13.0, -90.0, 2 } };
	const double TownPole[][3] = { { 2.0, 5.7, 0.0 }, { 42.4, 5.7, 0.0 }, { 64.0, 5.7, 0.0 }, { 96.0, 5.7, 0.0 }, { 16.0, -5.7, 0.0 }, { 49.0, -5.7, 0.0 }, { 80.0, -5.7, 0.0 }, { 110.0, -5.7, 0.0 }, { 95.5, -5.6, 1.0 }, { 123.4, -5.6, 1.0 } };      // üçüncü sayı 1: kobra lamba, sodyum
}

namespace A9Base
{
	bool InTown(double X, double Y) { return Y > 192.5 && Y <= 616.5 && X < 1000.0; }
	FVector TownOut(double X, double Y, double Up) { return FVector(TownC.X - Y, TownC.Y + X, Up); }
	FVector2D TownIn(double X, double Y) { return FVector2D(Y - TownC.Y, TownC.X - X); }
	double TownUp(double X, double Y)
	{
		const FVector2D T = TownIn(X, Y);
		const double A = FMath::Abs(T.Y);
		if (A < 4.5) { return A < 3.2 ? FMath::Lerp(0.10, 0.05, A / 3.2) : FMath::Lerp(0.05, 0.02, (A - 3.2) / 1.3); }
		if (T.Y > 10.3 && InPark(T.X, T.Y, 0.0)) { return OnParkWay(T.X, T.Y) ? 0.045 : -0.03; }
		if (T.X > 122.0 && T.X < 128.1 && T.Y < -7.8 && T.Y > -23.4) { return 0.126; }      // kafenin yanındaki tuğla meydan
		if (T.X > -6.0 && T.X < 126.0) { return A < 7.6 ? 0.02 : (A < 7.9 ? FMath::Lerp(0.02, 0.12, (A - 7.6) / 0.3) : (A < 10.3 ? 0.12 : 0.0)); }
		return FMath::Lerp(0.02, -0.03, FMath::Clamp((A - 4.5) / 5.8, 0.0, 1.0));
	}
	bool TownFree(double X, double Y, double Grow)
	{
		const FVector2D T = TownIn(X, Y);
		if (T.X < -162.0 || T.X > 262.1 || FMath::Abs(T.Y) > 295.0) { return false; }      // kasabanın arkası da açık: çayır ve ağaçlık (SM_EV_Kasaba)
		if (T.Y > 9.0 && T.X > 106.0)
		{
			for (const FVector& R : ParkRound) { if (R.Z > 0.44 && R.Z != 0.62 && !OldPlants()) { continue; } if (FVector2D::Distance(T, FVector2D(R)) < R.Z + Grow) { return false; } }
			for (const FVector2D& L : ParkLamps) { if (FVector2D::Distance(T, L) < 0.20 + Grow) { return false; } }
		}
		for (const FTownBlock& B : TownSolid) { if (T.X > B.X0 - Grow && T.X < B.X1 + Grow && T.Y > B.Y0 - Grow && T.Y < B.Y1 + Grow) { return false; } }
		for (const FTownCar& C : TownParked)
		{
			const FVector2D L = (T - FVector2D(C.X, C.Y)).GetRotated(-C.Yaw);
			if (L.X > -4.6 - Grow && L.X < 1.3 + Grow && FMath::Abs(L.Y) < 0.95 + Grow) { return false; }
		}
		for (const double (&P)[3] : TownPole) { if (FMath::Abs(T.X - P[0]) < 0.17 + Grow && FMath::Abs(T.Y - FMath::Sign(P[1]) * 8.25) < 0.17 + Grow) { return false; } }
		return true;
	}
	int TownKind(double X, double Y)
	{
		const FVector2D T = TownIn(X, Y);
		const double A = FMath::Abs(T.Y);
		if (A < 4.5 || (T.X > -6.0 && T.X < 126.0 && A < 10.3)) { return A9Bike::Asphalt; }
		if (T.Y > 0.0 && T.X > 106.5 && InPark(T.X, T.Y, 0.0)) { return OnParkWay(T.X, T.Y) ? A9Bike::Asphalt : A9Bike::Grass; }
		// bahçelerdeki beton yollar (araba ve ev yolu): orta çizgi, yarı genişlik, bittiği yer (Tools/a9_kb_evler.py, YER)
		static const double Paved[][3] = { { -30.60, 1.47, 18.0 }, { -24.28, 0.55, 13.8 }, { -41.00, 1.47, 20.4 }, { -45.55, 0.55, 13.8 }, { -64.40, 1.47, 18.0 }, { -70.72, 0.55, 13.8 }, { -101.00, 1.47, 20.4 }, { -96.45, 0.55, 13.8 }, { -15.00, 1.47, -20.4 }, { -19.55, 0.55, -13.8 }, { -51.60, 1.47, -18.0 }, { -45.28, 0.55, -13.8 }, { -74.00, 1.47, -20.4 }, { -69.45, 0.55, -13.8 }, { -85.40, 1.47, -18.0 }, { -91.72, 0.55, -13.8 } };
		if (T.X < 0.0 && A > 5.9) { for (const double (&W)[3] : Paved) { if (FMath::Abs(T.X - W[0]) < W[1] && T.Y * W[2] > 0.0 && A < FMath::Abs(W[2])) { return A9Bike::Concrete; } } }
		// ortak yapıların yolları, otoparkları ve kum bahçesi (Tools/a9_kb_kamu.py, yer)
		struct FTownGround { double X0, X1, Y0, Y1; int Kind; };
		static const FTownGround Ground[] = { { 171.0, 173.0, 4.6, 13.9, A9Bike::Concrete }, { 176.8, 184.6, 4.6, 27.0, A9Bike::Gravel }, { 206.8, 209.2, 4.6, 14.4, A9Bike::Concrete }, { 191.0, 204.0, 4.6, 12.0, A9Bike::Asphalt }, { 189.2, 226.8, 14.4, 29.8, A9Bike::Concrete },
			{ 145.0, 147.0, -14.6, -4.6, A9Bike::Concrete }, { 132.4, 139.0, -23.0, -4.6, A9Bike::Asphalt }, { 149.0, 157.0, -13.0, -4.6, A9Bike::Asphalt }, { 138.4, 153.6, -25.6, -14.5, A9Bike::Concrete }, { 164.6, 181.4, -14.0, -4.6, A9Bike::Concrete }, { 230.5, 246.0, 9.0, 28.0, A9Bike::Sand } };
		if (T.X > 130.0 && T.X < 250.0) { for (const FTownGround& G : Ground) { if (T.X > G.X0 && T.X < G.X1 && T.Y > G.Y0 && T.Y < G.Y1) { return G.Kind; } } }
		return T.X > 9.0 && T.X < 121.0 && A < 33.0 ? A9Bike::Gravel : A9Bike::Grass;
	}
	bool TownRoadAt(double X, double Y) { const FVector2D T = TownIn(X, Y); return FMath::Abs(T.Y) < (T.X > -6.0 && T.X < 126.0 ? 7.6 : 4.5); }
}

bool AA9ExpeditionController::AtTown() const { return TownPart.Num() > 0; }

void AA9ExpeditionController::BuildTown()
{
	if (TownPart.Num() || !Tunnel) { return; }
	for (const FTownPiece& P : TownPieces)
	{
		UStaticMeshComponent* C = AddMesh(FString(TownDir) + P.Mesh, Tunnel, TownPlace(P.X, P.Y, P.Turn, P.Z), P.bShadow);
		if (!C) { UE_LOG(LogA9Town, Error, TEXT("[A9] EKSIK MODEL: %s"), P.Mesh); continue; }
		if (P.Cull > 0.f) { C->SetCullDistance(P.Cull); }
		TownPart.Add(C);
		if (FCString::Strcmp(P.Mesh, TEXT("SM_KB_Lokanta")) == 0) { DinerShell = C; }
	}
	if (UStaticMesh* CarMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Ahsap.SM_DV_Ahsap"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		TownCars = NewObject<UInstancedStaticMeshComponent>(this);
		TownCars->SetMobility(EComponentMobility::Movable);
		TownCars->SetStaticMesh(CarMesh);
		TownCars->SetNumCustomDataFloats(1);
		TownCars->SetupAttachment(Tunnel);
		TownCars->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		TownCars->SetCastShadow(true);
		TownCars->RegisterComponent();
		for (const FTownCar& C : TownParked) { if (C.bSedan) { continue; } TownCars->SetCustomDataValue(TownCars->AddInstance(TownPlace(C.X, C.Y, C.Yaw, 0.03)), 0, static_cast<float>(C.Paint), true); }
	}
	BuildTownCars();
	for (const FTownCar& C : TownParked) { if (C.bSedan) { AddSedan(C.X, C.Y, C.Yaw, C.Paint); } }
	// Parkın ağaçları ve çalıları
	const FParkGreen Green[] = {
		{ TEXT("SM_KB_Mese0"), true, 26000.f, { { 111.8, 20.5, 0.0, 1.0 }, { 136.2, 17.2, 109.0, 0.94 }, { 121.6, 34.6, 218.0, 1.05 }, { 143.6, 20.8, 327.0, 0.98 } } },
		{ TEXT("SM_KB_Mese1"), true, 26000.f, { { 134.2, 37.2, 75.0, 1.04 }, { 113.2, 37.0, 184.0, 1.08 }, { 127.0, 24.5, 151.0, 1.0 }, { 143.8, 43.6, 20.0, 0.92 }, { 153.6, 36.0, 140.0, 0.84 } } },      // eskiden çınardı: Brevard kayıtlarında yok (SEHIR_PLANI.md)
		{ TEXT("SM_KB_Ortanca"), false, 7000.f, { { 119.2, 27.9, 10.0, 1.0 }, { 119.9, 29.2, 70.0, 0.85 }, { 134.4, 30.6, 40.0, 1.0 }, { 141.6, 33.6, 90.0, 0.9 } } },
		{ TEXT("SM_KB_Kutucali"), false, 7000.f, { { 132.9, 30.3, 0.0, 0.9 }, { 135.9, 30.9, 50.0, 1.0 }, { 124.0, 15.0, 20.0, 0.95 }, { 140.6, 32.8, 80.0, 0.8 } } },
		{ TEXT("SM_KB_Egrelti"), false, 5000.f, { { 125.2, 16.4, 0.0, 1.0 }, { 110.6, 21.2, 40.0, 1.1 }, { 112.9, 19.4, 95.0, 0.9 }, { 137.3, 18.2, 15.0, 1.0 }, { 122.5, 33.5, 60.0, 1.1 }, { 126.0, 23.4, 0.0, 0.8 }, { 128.1, 25.5, 70.0, 0.9 } } },
		{ TEXT("SM_KB_Ot"), false, 5000.f, { { 120.4, 28.7, 30.0, 1.0 }, { 133.6, 31.1, 0.0, 1.0 }, { 142.2, 33.0, 60.0, 1.0 }, { 144.4, 21.9, 10.0, 1.0 }, { 135.0, 16.3, 80.0, 1.0 }, { 114.3, 36.2, 45.0, 1.0 } } } };
	for (const FParkGreen& G : Green)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s%s.%s"), TownDir, G.Mesh, G.Mesh), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Town, Error, TEXT("[A9] EKSIK MODEL: %s"), G.Mesh); continue; }
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Tunnel);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(G.bShadow);
		C->SetCullDistances(static_cast<int32>(G.Cull * 0.9f), static_cast<int32>(G.Cull));
		C->RegisterComponent();
		for (const FParkSpot& At : G.At) { if (At.Size > 0.0) { FTransform T = TownPlace(At.X, At.Y, At.Yaw, -0.03); T.SetScale3D(FVector(At.Size)); C->AddInstance(T); } }
		ParkGreen.Add(C);
	}
	for (const FVector2D& P : ParkLamps)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocation(TownPlace(P.X, P.Y, 0.0, 3.4).GetLocation());
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(FLinearColor(1.f, 0.72f, 0.42f));
		L->SetAttenuationRadius(1100.f);
		L->SetSourceRadius(18.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		TownLamp.Add(L);
	}
	// Sokak lambaları: gölgesiz, yalnız karanlıkta yanar
	for (const double (&P)[3] : TownPole)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocation(TownPlace(P[0], P[1], 0.0, 7.0).GetLocation());
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(P[2] > 0.5 ? FLinearColor(1.f, 0.56f, 0.20f) : FLinearColor(1.f, 0.70f, 0.40f));
		L->SetAttenuationRadius(1700.f);
		L->SetSourceRadius(14.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		TownLamp.Add(L);
	}
	UE_LOG(LogA9Town, Display, TEXT("[A9] KASABA kuruldu, %d parca"), TownPart.Num());
}

void AA9ExpeditionController::ClearTown()
{
	for (UStaticMeshComponent* C : TownPart) { if (C) { C->DestroyComponent(); } }
	TownPart.Reset(); DinerShell = nullptr;
	for (UPointLightComponent* L : TownLamp) { if (L) { L->DestroyComponent(); } }
	TownLamp.Reset();
	ClearTownCars();
	if (TownCars) { TownCars->DestroyComponent(); TownCars = nullptr; }
	for (UInstancedStaticMeshComponent* C : ParkGreen) { if (C) { C->DestroyComponent(); } }
	ParkGreen.Reset();
}

void AA9ExpeditionController::TickBell(float Dt)
{
	// Kilisenin çanı: yoldaki üç kişi için üç vuruş. Düzenli değil; papaz aklına geldikçe çalar. Ses, kuleden buraya gelene kadar geçen süre kadar geç duyulur.
	BellIn -= Dt;
	if (BellIn > 0.f || !Tunnel) { return; }
	const FVector Tower = Tunnel->GetComponentTransform().TransformPosition(TownPlace(172.0, 16.3, 0.0, 9.1).GetLocation());
	const float Late = Camera ? static_cast<float>(FVector::Dist(Tower, Camera->GetComponentLocation()) / 34300.0) : 0.f;
	if (BellLeft <= 0) { BellLeft = 3; BellIn = 0.4f + Late; return; }
	if (!BellFar)
	{
		BellFar = NewObject<USoundAttenuation>(this);
		BellFar->Attenuation.bAttenuate = true;
		BellFar->Attenuation.bSpatialize = true;
		BellFar->Attenuation.AttenuationShapeExtents = FVector(1800.0, 0.0, 0.0);
		BellFar->Attenuation.FalloffDistance = 42000.f;
		BellFar->Attenuation.bAttenuateWithLPF = true;
		BellFar->Attenuation.LPFRadiusMin = 6000.f;
		BellFar->Attenuation.LPFRadiusMax = 40000.f;
		BellFar->Attenuation.LPFFrequencyAtMax = 1800.f;
	}
	if (USoundBase* B = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_KB_Can.SW_KB_Can"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UGameplayStatics::PlaySoundAtLocation(this, B, Tower, FMath::FRandRange(0.52f, 0.62f), 1.f, 0.f, BellFar);
		UE_LOG(LogA9Town, Display, TEXT("[A9] CAN vurus, kalan %d, gecikme %.2f sn"), BellLeft - 1, Late);
	}
	else { UE_LOG(LogA9Town, Error, TEXT("[A9] EKSIK SES: SW_KB_Can")); BellLeft = 0; BellIn = 900.f; return; }
	BellIn = --BellLeft > 0 ? FMath::FRandRange(3.7f, 4.3f) : FMath::FRandRange(320.f, 700.f);
}

void AA9ExpeditionController::TickTown(float Dt)
{
	TickTownCars(Dt);
	TickBell(Dt);
	const float Glow = FMath::SmoothStep(0.30f, 0.60f, Dawn);
	for (int32 i = 0; i < TownLamp.Num(); ++i) { if (TownLamp[i]) { TownLamp[i]->SetIntensity(Glow * (i < UE_ARRAY_COUNT(ParkLamps) ? 22000.f : 70000.f)); } }      // ilk altısı parkın
}

FString AA9ExpeditionController::TownText() const
{
	const FVector Me = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const FVector2D T = A9Base::TownIn(Me.X, Me.Y);
	return FString::Printf(TEXT("KASABA %d yer %.2f %.2f zemin %.2f serbest %d arac %d"), AtTown() ? 1 : 0, T.X, T.Y, A9Base::GroundUp(Me.X, Me.Y), A9Base::TownFree(Me.X, Me.Y, 0.28) ? 1 : 0, bDriving ? 1 : 0);
}

/** Sınama: kasabada bir yere koyar; yüzü eve dönük. */
void AA9ExpeditionController::PutInTown(double X, double Y)
{
	BuildTown();
	const FVector At = A9Base::TownOut(X, Y);
	if (bDriving) { A9Base::CarAt() = FVector(At.X, At.Y, 0.0); A9Base::CarYaw() = 90.0; DriveV = 0.0; WalkAt = A9Base::FromBase(A9Base::CarAt()); }
	else { PutWalker(FVector(At.X, At.Y, 0.0)); WalkYaw = 170.f; WalkPitch = 0.f; }
}
