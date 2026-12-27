// A9ExpeditionHome.cpp : Thomas'ın evi. Üssün kuzey çıkışından dümdüz 1,65 km asfalt, iki yanı mısır, ucunda tek bir ev (sahibin isteği, 26 Aralık 2026).
// Yol, mısır ve direkler 24 m'lik parçalarla yalnız yolcunun çevresinde dizilir; uzak tarla, ufuk ve ev yerinde durur. Modeller: Tools/a9_ev_tarla.py, a9_ev_ev.py.
// Eksen: tünel ekseni, metre, sağ elli. Ev üssün öbür yerleriyle karışmasın diye Y > 3000'de durur. Evin kendi ekseni: +X yoldan eve, +Y sol, sıfır verandanın dibi.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Misc/Paths.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9BikeSim.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Home, Log, All);

namespace
{
	const FVector2D HomeC(47.25, 2318.5);                             // ön duvarın ortası
	constexpr double HomeRaise = 0.15, HomeTileLen = 24.0, HomeRoad = -1702.0, HomeYard = -46.0, HomeCorn = 4.2;      // m: zemin, parça, yolun başı, avlunun başı
	constexpr int32 HomeField = 9;      // HomeRow'da tarlanın içindeki dört mısır kümesinin başı
	const FVector2D HomeGate(47.25, 189.6);                           // üssün kuzey ucu: dönel kavşağın arkası
	const TCHAR* const HomeMesh = TEXT("/Game/Aether9/EarthSide/Meshes/SM_EV_");
	FVector HomeUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	/** Evin ekseninden tünel eksenine: +X eve doğru = tünelin +Y'si. */
	FVector HomeOut(double X, double Y, double Up = 0.0) { return FVector(HomeC.X - Y, HomeC.Y + X, HomeRaise + Up); }
	FVector2D HomeIn(double X, double Y) { return FVector2D(Y - HomeC.Y, HomeC.X - X); }
	FTransform HomePlace(double X, double Y, double Turn = 0.0, double Up = 0.0) { return FTransform(FRotator(0.0, -(90.0 + Turn), 0.0), HomeUe(HomeOut(X, Y, Up))); }
	struct FHomeBlock { double X0, X1, Y0, Y1; };
	// Ev, mutfak çıkması, veranda korkulukları, basamak tırabzanları, sandalyeler, salıncak, ahır, sundurma, kulenin ayakları, meşe, posta kutusu
	const FHomeBlock HomeSolid[] = {
		{ 0.0, 7.6, -5.4, 5.4 }, { 7.6, 10.6, -5.4, -1.4 }, { 9.4, 10.7, -7.0, -5.4 }, { -2.72, -2.50, 1.12, 5.4 }, { -2.72, -2.50, -5.4, -1.12 }, { -2.72, 0.0, 5.2, 5.4 }, { -2.72, 0.0, -5.4, -5.2 },
		{ -4.0, -2.6, 1.08, 1.20 }, { -4.0, -2.6, -1.20, -1.08 }, { -1.80, -0.95, 1.95, 3.65 }, { -1.70, -1.05, -4.1, -2.5 },
		{ 22.0, 33.0, -31.6, -22.4 }, { 23.5, 31.0, -34.8, -31.6 }, { 21.8, 22.1, -31.6, -22.4 },
		{ 15.1, 18.9, -15.9, -12.1 },      // su kulesi: ayakların arası çapraz demirlidir, geçilmez
		{ -9.4, -8.6, 18.6, 19.4 }, { -6.3, -5.7, 21.7, 22.3 }, { -45.4, -44.8, -6.2, -5.4 }, { -0.7, 4.8, -14.6, -11.9 } };
	const double HomeTar[][2] = { { 0.0, 0.12 }, { 3.2, 0.07 }, { 4.5, 0.02 }, { 5.6, -0.05 }, { 6.9, -0.14 }, { 8.0, 0.0 } };
	// FUTURE CITY (sahibin kararı, 27 Aralık 2026 03:14): şehirle çiftlik arasında, kır yolunun solunda deneme mahallesi. Sokak yola diktir.
	// Açıklık Tools/a9_ev_tarla.py'deki MH ile aynıdır. Ev ve sokak parçası: Tools/a9_fc_ev.py; ön yüz sokağa bakar, sokağın ortası parçada y = -13,4.
	constexpr double FutX0 = -934.0, FutX1 = -838.0, FutY1 = 152.0, FutMid = -886.0, FutStep = 24.0, FutFront = 13.4, FutFirst = 26.0;
	struct FFutLot { double Side; int32 Row; bool bHouse; float Paint[3]; };      // Side +1: çiftlik yanı, -1: şehir yanı
	const FFutLot FutLots[] = {      // boya: sıvanın doğrusal rengine çarpan (tereyağı, pembe, beyaz, gök, şeftali); 1 = evin kendi deniz yeşili
		{ 1.0, 0, true, { 1.f, 1.f, 1.f } }, { 1.0, 1, true, { 4.2f, 1.28f, 0.74f } }, { 1.0, 2, false, { 1.f, 1.f, 1.f } }, { 1.0, 3, true, { 4.1f, 0.80f, 0.86f } }, { 1.0, 4, false, { 1.f, 1.f, 1.f } },
		{ -1.0, 0, true, { 4.3f, 1.42f, 1.50f } }, { -1.0, 1, false, { 1.f, 1.f, 1.f } }, { -1.0, 2, true, { 1.65f, 0.92f, 1.62f } }, { -1.0, 3, true, { 4.3f, 1.00f, 0.66f } }, { -1.0, 4, false, { 1.f, 1.f, 1.f } } };
	/** City Park bitkileri ve eşyası (Tools/a9_cp_kur.py), parselin ekseninde. Lot -1: her parsel; 0-9 yalnız o parsel; 100 yalnız boş parseller; 200 yalnız evler. Trunk: gövdenin yarıçapı, 0 = içinden geçilir. */
	struct FFutPlant { const TCHAR* Mesh; int32 Lot; double X, Y, Yaw, Size, Trunk; };
	const FFutPlant FutPlants[] = {
		{ TEXT("Flora/Trees/SM_Elm10"), 200, -4.6, -8.78, 20.0, 0.82, 0.26 }, { TEXT("Flora/Trees/SM_Maple10"), 100, -4.6, -8.78, 140.0, 0.66, 0.24 }, { TEXT("Flora/Trees/SM_Elm12"), 200, -3.0, 16.5, 80.0, 0.80, 0.34 },
		{ TEXT("Flora/Trees/SM_WeepingWillow01"), 100, 2.0, 7.0, 40.0, 0.72, 0.36 }, { TEXT("Flora/Trees/SM_Elm09"), 100, -8.0, 14.0, 10.0, 0.95, 0.26 }, { TEXT("Flora/Trees/SM_Maple11"), 200, 10.2, 13.5, 200.0, 0.72, 0.28 },
		{ TEXT("Flora/Bushs/SM_Bush2_02"), 200, -6.3, -0.95, 0.0, 0.62, 0.45 }, { TEXT("Flora/Bushs/SM_Bush2_02"), 200, -5.0, -0.95, 130.0, 0.56, 0.45 }, { TEXT("Flora/Bushs/SM_Bush4_03"), 200, -7.7, 1.6, 30.0, 0.80, 0.50 },
		{ TEXT("Flora/Bushs/SM_Bush5_01"), 100, -6.0, 2.0, 15.0, 0.80, 0.70 }, { TEXT("Flora/Bushs/SM_Bush4_03"), 100, 6.6, 1.2, 75.0, 0.95, 0.60 }, { TEXT("Flora/Bushs/SM_Bush1_03"), 100, 8.0, 3.0, 5.0, 0.70, 0.60 },
		{ TEXT("SM_FB_Yelpaze1"), 200, 3.95, -1.05, 0.0, 0.70, 0.30 }, { TEXT("SM_FB_Yelpaze2"), 200, -8.2, -0.6, 70.0, 0.80, 0.40 }, { TEXT("SM_FB_Yelpaze1"), 100, 8.0, -4.4, 20.0, 0.85, 0.40 }, { TEXT("SM_FB_Aleks1"), 200, -3.95, -1.05, 10.0, 0.95, 0.20 }, { TEXT("SM_FB_Aleks1"), 100, 9.8, -4.6, 200.0, 1.10, 0.25 },
		{ TEXT("SM_DP_Tropik1"), 200, -6.90, -1.00, 0.0, 0.62, 0.00 }, { TEXT("SM_DP_Tropik2"), 200, -9.00, 1.20, 40.0, 0.70, 0.00 }, { TEXT("SM_DP_Tropik3"), 200, -5.70, -1.55, 80.0, 0.75, 0.00 }, { TEXT("SM_DP_Tropik5"), 200, -4.70, -1.45, 20.0, 0.80, 0.00 },
		{ TEXT("SM_DP_Tropik4"), 200, -6.40, -1.90, 140.0, 0.90, 0.00 }, { TEXT("SM_DP_Tropik4"), 200, 3.90, -1.70, 10.0, 0.80, 0.00 }, { TEXT("SM_DP_Cicek1"), 200, -5.20, -2.05, 0.0, 1.00, 0.00 }, { TEXT("SM_DP_Cicek2"), 200, -5.90, -2.25, 60.0, 1.00, 0.00 },
		{ TEXT("SM_DP_Cicek1"), 200, -6.90, -2.10, 110.0, 0.95, 0.00 }, { TEXT("SM_DP_Tropik1"), 100, 7.40, 2.40, 15.0, 0.85, 0.00 }, { TEXT("SM_DP_Tropik2"), 100, 5.60, 2.00, 100.0, 0.80, 0.00 }, { TEXT("SM_DP_Tropik3"), 100, -5.00, 1.20, 50.0, 1.00, 0.00 },
		{ TEXT("SM_DP_Tropik5"), 100, -6.90, 1.30, 0.0, 1.00, 0.00 }, { TEXT("SM_DP_Cicek2"), 100, -4.40, 0.60, 0.0, 1.00, 0.00 }, { TEXT("SM_DP_Hindistan"), 100, 4.60, -4.90, 30.0, 0.62, 0.22 }, { TEXT("SM_DP_Hindistan"), 200, -9.20, 10.50, 200.0, 0.70, 0.22 },
		{ TEXT("SM_DP_Degirmen"), 200, -10.40, -3.90, 70.0, 0.36, 0.18 }, { TEXT("SM_DP_Degirmen"), 100, -9.80, -2.60, 10.0, 0.42, 0.18 }, { TEXT("SM_DP_Yaprak"), -1, -4.40, -5.20, 8.0, 0.80, 0.00 }, { TEXT("SM_DP_Tas1"), 100, -0.20, -4.70, 20.0, 0.62, 0.00 },
		{ TEXT("SM_DP_Tas2"), 100, 0.30, -3.80, 100.0, 0.62, 0.00 }, { TEXT("SM_DP_Tas1"), 100, 0.50, -2.90, 200.0, 0.62, 0.00 }, { TEXT("SM_DP_Tas2"), 100, 1.00, -2.00, 320.0, 0.62, 0.00 }, { TEXT("SM_DP_Tas1"), 100, 1.10, -1.10, 60.0, 0.62, 0.00 },
		{ TEXT("SM_DP_Musluk"), 1, 8.60, -8.75, 0.0, 0.82, 0.19 }, { TEXT("SM_DP_Musluk"), 7, 8.60, -8.75, 0.0, 0.82, 0.19 }, { TEXT("SM_DP_Havuz"), 1, -3.40, -4.30, 0.0, 0.80, 0.80 }, { TEXT("SM_DP_Bicme"), 0, -2.70, -4.40, 35.0, 0.95, 0.45 },
		{ TEXT("SM_DP_Toprak"), 3, -7.90, -2.90, 20.0, 0.80, 0.50 }, { TEXT("SM_DP_Kurek"), 3, -6.40, -2.90, 0.0, 0.90, 0.00 }, { TEXT("SM_DP_Saksi"), 3, -6.90, -3.30, 0.0, 1.00, 0.00 }, { TEXT("SM_DP_Saksi"), 3, -7.20, -3.60, 0.0, 0.80, 0.00 },
		{ TEXT("SM_DP_Saksi"), 5, 3.40, -1.30, 0.0, 1.10, 0.00 }, { TEXT("SM_DP_Saksi"), 8, -0.75, -1.20, 0.0, 1.10, 0.00 },
		{ TEXT("Props/SM_Bench01_1"), 100, -1.2, -5.6, 0.0, 1.0, 0.75 }, { TEXT("SM_DP_Direk"), -1, 10.4, -8.75, 90.0, 0.95, 0.16 }, { TEXT("SM_DP_Degirmen"), 200, 9.9, -3.0, 0.0, 0.34, 0.16 }, { TEXT("SM_DP_Degirmen"), 100, 9.0, 1.4, 40.0, 0.44, 0.18 } };
	bool FutHas(const FFutPlant& P, const FFutLot& L) { return P.Lot == -1 || (P.Lot < 100 && &FutLots[FMath::Clamp(P.Lot, 0, 9)] == &L) || (P.Lot == 100 && !L.bHouse) || (P.Lot == 200 && L.bHouse); }
	bool InFuture(const FVector2D& H) { return H.X > FutX0 && H.X < FutX1 && H.Y > 8.0 && H.Y < FutY1; }
	/** Evin ekseninden parselin eksenine: x sokak boyunca, y ön duvardan geriye. */
	FVector2D FutIn(const FFutLot& L, const FVector2D& H) { return FVector2D((FutFirst + L.Row * FutStep - H.Y) * L.Side, (H.X - FutMid) * L.Side - FutFront); }
	const FHomeBlock FutSolid[] = {
		{ -7.0, -2.55, 0.0, 8.0 }, { -2.55, -0.85, 1.1, 8.0 }, { -0.85, 3.5, 0.0, 8.0 }, { -0.40, 3.10, -0.82, 0.0 }, { -3.75, -2.80, -0.50, -0.34 }, { 4.2, 7.9, 6.1, 8.0 }, { 7.60, 7.90, -0.85, -0.65 }, { 7.60, 7.90, 3.5, 3.7 }, { -7.35, -7.0, 2.85, 3.55 } };
	/** Örnek ev "The Orbit" (FutLots[0]): içine yürünür. Duvarlar ve eşya, evin ekseninde (Tools/a9_fi_future_ic.py). */
	const FHomeBlock FutRoom[] = {
		{ -7.0, -6.86, 0.0, 8.0 }, { -7.0, -2.55, 0.0, 0.14 }, { -2.65, -2.55, 0.0, 3.20 }, { -2.65, -2.55, 4.05, 8.0 }, { -2.55, -1.89, 1.10, 1.26 }, { -0.95, -0.79, 1.10, 1.26 }, { -0.85, -0.79, 0.0, 1.26 }, { -0.85, 3.5, 0.0, 0.14 }, { 3.36, 3.5, 0.0, 8.0 },
		{ -2.55, -0.70, 4.50, 4.60 }, { 0.35, 3.36, 4.50, 4.60 }, { -7.0, -2.0, 7.86, 8.0 }, { 0.6, 3.5, 7.86, 8.0 }, { -2.0, -0.68, 7.86, 7.92 }, { -6.86, -2.65, 4.20, 8.0 },
		{ 0.55, 2.70, 3.58, 4.50 }, { 0.90, 2.20, 2.33, 2.91 }, { 2.88, 3.18, 3.98, 4.27 }, { 2.40, 3.36, 0.55, 1.48 }, { -0.46, 0.22, 0.75, 1.45 }, { -2.51, -1.99, 4.02, 4.50 }, { 2.72, 3.36, 4.65, 7.76 },
		{ -1.55, -0.65, 5.98, 6.86 }, { -2.40, -2.04, 7.30, 7.68 }, { -6.86, -4.78, 1.55, 2.95 }, { -6.86, -6.40, 3.10, 3.58 }, { -5.25, -3.95, 3.70, 4.20 },
		{ -0.40, 3.10, -0.82, 0.0 }, { -3.75, -2.80, -0.50, -0.34 }, { 4.2, 7.9, 6.1, 8.0 }, { 7.60, 7.90, -0.85, -0.65 }, { 7.60, 7.90, 3.5, 3.7 }, { -7.35, -7.0, 2.85, 3.55 } };
	/** Kapı kanadı: menteşe x = -1,89, y = 1,14; oyuncu itince içeri açılır. */
	float FutDoor = 0.f, FutDoorV = 0.f;
	bool FutInside(const FVector2D& P) { return P.X > -6.9 && P.X < 3.4 && P.Y > 0.1 && P.Y < 7.95 && !(P.X > -2.55 && P.X < -0.85 && P.Y < 1.1); }
	double HomeProfile(double W)
	{
		for (int32 i = 1; i < UE_ARRAY_COUNT(HomeTar); ++i) { if (W < HomeTar[i][0]) { return FMath::Lerp(HomeTar[i - 1][1], HomeTar[i][1], (W - HomeTar[i - 1][0]) / (HomeTar[i][0] - HomeTar[i - 1][0])); } }
		return 0.0;
	}
	TAutoConsoleVariable<int32> CVarHomeStorm(TEXT("a9.EvHava"), -1, TEXT("Kasabada ve evde hava: -1 sırayla (her üçüncü yolculuk fırtınalı), 0 açık, 1 fırtına."));
	TAutoConsoleVariable<int32> CVarTownNoon(TEXT("a9.KasabaSaat"), -1, TEXT("Kasabada gün: -1 kendiliğinden (eve gitmeden önce öğle, dönüşte akşam), 0 öğle, 1 akşam."));
	TAutoConsoleVariable<int32> CVarTownBlue(TEXT("a9.KasabaGok"), -1, TEXT("Kasabada öğle göğü: -1 yolculuktan yolculuğa değişir, 0 puslu, 1 masmavi."));
	TAutoConsoleVariable<float> CVarHomeHour(TEXT("a9.EvSaat"), -1.f, TEXT("Evde akşamın yeri: -1 kendiliğinden akar, 0 altın saat, 1 yıldızlı gece."));
}

namespace A9Base
{
	bool InHome(double X, double Y) { return Y > 192.5 && X < 1000.0; }      // kasaba da bu bölgededir
	/** Future City'nin örnek evinin içi ya da saçağının altı: yağmur girmez. */
	bool FutureRoof(double X, double Y) { const FVector2D H = HomeIn(X, Y); if (!InHome(X, Y) || !InFuture(H)) { return false; } for (const FFutLot& L : FutLots) { const FVector2D P = FutIn(L, H); if (L.bHouse && P.X > -7.6 && P.X < 8.2 && P.Y > -0.9 && P.Y < 8.9) { return true; } } return false; }
	double HomeUp(double X, double Y)
	{
		if (InTown(X, Y)) { return TownUp(X, Y); }
		const FVector2D H = HomeIn(X, Y);
		if (InFuture(H))
		{
			const double W = FMath::Abs(H.X - FutMid);      // sokağın ortasından uzaklık: asfalt, bordür, çim şeridi, kaldırım, bahçe
			const double Up = W < 3.3 ? 0.055 - 0.07 * FMath::Square(W / 3.3) : W < 3.75 ? -0.015 : W < 4.0 ? 0.15 : W < 5.3 ? 0.13 : W < 6.8 ? 0.15 : 0.13;
			{ const FVector2D P = FutIn(FutLots[0], H); if (FutInside(P) || (P.X > -2.6 && P.X < -0.8 && P.Y > -1.1 && P.Y <= 1.1)) { return HomeRaise + 0.26; } }      // örnek evin döşemesi ve kapı önü
			return HomeRaise + FMath::Lerp(HomeProfile(H.Y), Up, FMath::Clamp((H.Y - 8.0) / 6.0, 0.0, 1.0));
		}
		if (H.X < HomeYard) { return HomeRaise + HomeProfile(FMath::Abs(H.Y)); }
		if (H.X > -2.75 && H.X < 0.2 && FMath::Abs(H.Y) < 5.55) { return HomeRaise + 0.75; }
		if (H.X > -3.95 && H.X <= -2.75 && FMath::Abs(H.Y) < 1.1) { return HomeRaise + 0.75 * FMath::Clamp((H.X + 3.95) / 1.15, 0.0, 1.0); }
		return HomeRaise + 0.12 * (1.0 - FMath::SmoothStep(HomeYard, HomeYard + 3.0, H.X)) * (1.0 - FMath::SmoothStep(3.2, 5.0, FMath::Abs(H.Y))) + 0.015;
	}
	bool HomeFree(double X, double Y, double Grow)
	{
		if (DepotHits(X, Y, Grow)) { return false; }
		if (InTown(X, Y)) { return TownFree(X, Y, Grow); }
		const FVector2D H = HomeIn(X, Y);
		// Açık arazi (sahibin isteği, 27 Aralık): tarla modeli 1,8 x 3 km; içinde yürünür, mısırın arasından geçilir. Sınır, modelin bittiği yerin gerisidir.
		if (H.X > 1000.0 || FMath::Abs(H.Y) > 850.0) { return false; }
		if (InFuture(H))
		{
			for (const FFutLot& L : FutLots)
			{
				const FVector2D P = FutIn(L, H);
				if (FMath::Abs(P.X) > 12.5) { continue; }
				if (FMath::Abs(P.X - 3.35) < 0.10 + Grow && FMath::Abs(P.Y + 8.78) < 0.24 + Grow) { return false; }      // posta kutusu
				if (L.Side < 0.0 && L.Row == 0 && P.X > -10.65 - Grow && P.X < -8.55 + Grow && FMath::Abs(P.Y + 5.22) < 0.06 + Grow) { return false; }      // tanıtım levhası
				for (const FFutPlant& T : FutPlants) { if (OldPlants() && T.Trunk > 0.0 && FutHas(T, L) && FMath::Square(P.X - T.X) + FMath::Square(P.Y - T.Y) < FMath::Square(T.Trunk + Grow)) { return false; } }
				if (!L.bHouse) { continue; }
				if (&L == &FutLots[0])
				{
					for (const FHomeBlock& B : FutRoom) { if (P.X > B.X0 - Grow && P.X < B.X1 + Grow && P.Y > B.Y0 - Grow && P.Y < B.Y1 + Grow) { return false; } }
					continue;
				}
				for (const FHomeBlock& B : FutSolid) { if (P.X > B.X0 - Grow && P.X < B.X1 + Grow && P.Y > B.Y0 - Grow && P.Y < B.Y1 + Grow) { return false; } }
			}
			return true;
		}
		for (const FHomeBlock& B : HomeSolid) { if (H.X > B.X0 - Grow && H.X < B.X1 + Grow && H.Y > B.Y0 - Grow && H.Y < B.Y1 + Grow) { return false; } }
		// Veranda yerden 75 cm yüksektir: yanından girilmez, yalnız basamaktan.
		return !(H.X > -2.75 - Grow && H.X < -2.45 && FMath::Abs(H.Y) > 1.12 - Grow && FMath::Abs(H.Y) < 5.5 + Grow);
	}
	int HomeKind(double X, double Y)
	{
		{ double Up; if (DepotUp(X, Y, Up)) { return A9Bike::Concrete; } }
		if (InTown(X, Y)) { return TownKind(X, Y); }
		const FVector2D H = HomeIn(X, Y);
		if (InFuture(H)) { const double W = FMath::Abs(H.X - FutMid); return W < 3.7 || (W > 5.2 && W < 6.9) ? A9Bike::Asphalt : A9Bike::Grass; }
		if (H.X < HomeYard) { const double A = FMath::Abs(H.Y); return A < 3.35 ? A9Bike::Asphalt : A < 4.4 ? A9Bike::Gravel : A9Bike::Grass; }
		return FMath::Square((H.X + 24.0) / 15.5) + FMath::Square(H.Y / 13.0) < 1.0 ? A9Bike::Gravel : A9Bike::Grass;
	}
	bool HomeRoadAt(double X, double Y) { { double Up; if (DepotUp(X, Y, Up)) { return true; } } if (InTown(X, Y)) { return TownRoadAt(X, Y); } const FVector2D H = HomeIn(X, Y); return (H.X < HomeYard + 2.0 && FMath::Abs(H.Y) < 3.4) || (InFuture(H) && FMath::Abs(H.X - FutMid) < 3.4); }
}

void AA9ExpeditionController::BuildHome()
{
	if (HomeRow.Num() || !Tunnel) { return; }
	// Sıra LayHome ile aynıdır: 0 yol, 1-4 mısır, 5 direk, 6 tel
	for (const TCHAR* N : { TEXT("Yol"), TEXT("Misir0"), TEXT("Misir1"), TEXT("Misir2"), TEXT("Misir3"), TEXT("Direk"), TEXT("Tel"), TEXT("MisirKenar"), TEXT("Cit"), TEXT("Misir0"), TEXT("Misir1"), TEXT("Misir2"), TEXT("Misir3") })
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s%s.SM_EV_%s"), HomeMesh, N, N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Home, Error, TEXT("[A9] EKSIK VARLIK: %s%s"), HomeMesh, N); }
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Tunnel);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->bReceivesDecals = false;
		C->RegisterComponent();
		HomeRow.Add(C);
	}
	auto One = [&](const TCHAR* N, const FTransform& T, bool bShadow) { UStaticMeshComponent* C = AddMesh(FString(HomeMesh) + N, Tunnel, T, bShadow); HomePart.Add(C); return C; };
	for (const TCHAR* N : { TEXT("Tarla"), TEXT("Duvar"), TEXT("Ufuk"), TEXT("Avlu"), TEXT("Agac") }) { One(N, HomePlace(0.0, 0.0), false); }
	One(TEXT("Ev"), HomePlace(0.0, 0.0), true);
	One(TEXT("Ahir"), HomePlace(22.0, -27.0), true);
	// Veranda lambası ve alt kat pencerelerinden dışarı düşen ışık: gölgesiz üç küçük ışık, akşamla yanar (TickHome)
	for (const FVector& At : { FVector(-1.1, 0.0, 2.75), FVector(-3.6, 3.3, 1.6), FVector(-3.6, -3.3, 1.6) })
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocation(HomePlace(At.X, At.Y, 0.0, At.Z).GetLocation());
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(FLinearColor(1.f, 0.66f, 0.34f));
		L->SetAttenuationRadius(HomeLamp.Num() ? 700.f : 1100.f);
		L->SetSourceRadius(HomeLamp.Num() ? 40.f : 5.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		HomeLamp.Add(L);
	}
	One(TEXT("Kule"), HomePlace(17.0, -14.0), true);
	One(TEXT("Kamyonet"), HomePlace(0.5, -13.2, 172.0), true);                      // Thomas'ın mavi-krem kamyoneti (Tools/a9_ev_kamyonet.py)
	One(TEXT("Posta"), HomePlace(-45.1, -6.1), false);
	One(TEXT("Levha"), HomePlace(HomeRoad + 30.0, -5.2), false);
	One(TEXT("Kova"), HomePlace(-1.2, -6.6, 90.0), false);
	TArray<FTransform> Rim, Rail;
	for (int32 i = 0; i < 4; ++i)
	{
		Rim.Add(HomePlace(-48.0 + 24.0 * i, 44.0));
		Rim.Add(HomePlace(-24.0 + 24.0 * i, -44.0, 180.0));
		Rim.Add(HomePlace(46.0, 48.0 - 24.0 * i, -90.0));
		Rim.Add(HomePlace(-46.0, i < 2 ? 9.6 + 18.0 * i : -33.6 - 18.0 * (i - 2), 90.0));
	}
	// Future City'nin çevresindeki mısır kenarı, çimi, sokağı ve evleri
	for (int32 i = 0; i < 4; ++i) { Rim.Add(HomePlace(FutX0 + 24.0 * i, FutY1)); }
	for (int32 i = 0; i < 6; ++i) { Rim.Add(HomePlace(FutX1, 34.0 + 24.0 * i, -90.0)); Rim.Add(HomePlace(FutX0, 10.0 + 24.0 * i, 90.0)); }
	One(TEXT("Mahalle"), HomePlace(0.0, 0.0), false);
	for (const FFutLot& L : FutLots)
	{
		// İki yanın sokak parçası ortada üst üste biner: şehir yanı 1,2 cm aşağıdadır, titreme olmaz.
		const FTransform T = HomePlace(FutMid + L.Side * FutFront, FutFirst + L.Row * FutStep, -90.0 * L.Side, 0.26 - (L.Side < 0.0 ? 0.012 : 0.0));
		if (UStaticMeshComponent* Y = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KB_FcYol"), Tunnel, T, false)) { for (int32 k = 0; k < 3; ++k) { Y->SetCustomPrimitiveDataFloat(k, L.Paint[k]); } HomePart.Add(Y); }      // posta kutusu evin boyasındadır
		if (L.Side < 0.0 && L.Row == 0) { HomePart.Add(AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KB_FcLevha"), Tunnel, T, true)); }      // tanıtım levhası yalnız sokağın başında
		if (!L.bHouse) { continue; }
		UStaticMeshComponent* C = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KB_FcEv"), Tunnel, T, true);
		if (C) { for (int32 k = 0; k < 3; ++k) { C->SetCustomPrimitiveDataFloat(k, L.Paint[k]); } C->SetCullDistance(60000.f); HomePart.Add(C); }
		// İçi bütün evlerde camdan görünür; yalnız örnek evin (ilk parsel) kapısı açılır.
		if (UStaticMeshComponent* In = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_FI_Oda"), Tunnel, T, false)) { In->SetCastShadow(false); In->SetLightingChannels(false, true, false); In->SetCullDistance(9000.f); HomePart.Add(In); }
		if (UStaticMeshComponent* Leaf = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KB_FcKapi"), Tunnel, FTransform(FVector(-189.0, -114.0, 0.0)) * T, false)) { Leaf->SetCullDistance(12000.f); HomePart.Add(Leaf); if (&L == &FutLots[0]) { FutLeaf = Leaf; FutLeafAt = T; } }
	}
	for (const FFutPlant& P : FutPlants)
	{
		UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s%s.%s"), FCString::Strchr(P.Mesh, TEXT('/')) ? TEXT("/Game/CityPark/Meshes/") : TEXT("/Game/Aether9/EarthSide/Meshes/"), P.Mesh, *FPaths::GetCleanFilename(P.Mesh)), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Home, Error, TEXT("[A9] EKSIK VARLIK: CityPark/%s"), P.Mesh); C->MarkAsGarbage(); continue; }
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Tunnel);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(true);
		C->bReceivesDecals = false;
		C->SetLightingChannels(true, true, false);
		C->SetCullDistances(0, FCString::Strstr(P.Mesh, TEXT("Trees")) || FCString::Strstr(P.Mesh, TEXT("Hindistan")) || FCString::Strstr(P.Mesh, TEXT("Degirmen")) || FCString::Strstr(P.Mesh, TEXT("Direk")) ? 60000 : 12000);
		C->RegisterComponent();
		TArray<FTransform> At;
		for (int32 i = 0; i < UE_ARRAY_COUNT(FutLots); ++i)
		{
			const FFutLot& L = FutLots[i];
			if (!FutHas(P, L)) { continue; }
			// Parselden parsele boyu ve dönüşü değişir: aynı ağaç sıraya dizilmiş görünmez.
			const double Mix = FMath::Frac(FMath::Sin(i * 12.9898 + P.X * 4.1) * 43758.5453);
			FTransform T = HomePlace(FutMid + L.Side * (FutFront + P.Y), FutFirst + L.Row * FutStep - L.Side * P.X, -90.0 * L.Side + P.Yaw + (P.Trunk > 0.2 && P.Trunk < 0.7 ? 360.0 * Mix : 0.0), (P.Y < -8.2 ? 0.13 : 0.12) + (FCString::Strstr(P.Mesh, TEXT("Kurek")) ? 0.62 : 0.0));      // küreğin ekseni sapının ortasındadır: ağzı toprağa saplı durur
			T.SetScale3D(FVector(P.Size * (P.Trunk > 0.2 && P.Trunk < 0.7 ? 0.88 + 0.26 * Mix : 1.0)));
			At.Add(T);
		}
		C->AddInstances(At, false);
		HomePart.Add(C);
	}
	A9Base::DepotRim([&Rim](double X, double Y, double Turn) { Rim.Add(HomePlace(X, Y, Turn)); });
	HomeRow[7]->AddInstances(Rim, false);
	for (int32 i = 0; i < 3; ++i) { Rail.Add(HomePlace(-45.3, 7.2 + 12.0 * i, 90.0)); Rail.Add(HomePlace(-45.3, -19.2 - 12.0 * i, 90.0)); }
	HomeRow[8]->AddInstances(Rail, false);
	for (const TCHAR* N : { TEXT("Palm"), TEXT("Bocek"), TEXT("Cam") }) { HomeLoop.Add(AddLoop(*(FString(TEXT("/Game/Aether9/Expedition/Audio/SW_OY_")) + N))); }
	HomeTile = -1000;
	UE_LOG(LogA9Home, Display, TEXT("[A9] EV kuruldu, %d kalem"), HomeRow.Num() + HomePart.Num());
}

void AA9ExpeditionController::ClearHome()
{
	for (UInstancedStaticMeshComponent* C : HomeRow) { if (C) { C->DestroyComponent(); } }
	HomeRow.Reset();
	for (UStaticMeshComponent* C : HomePart) { if (C) { C->DestroyComponent(); } }
	HomePart.Reset();
	FutLeaf = nullptr;
	for (UPointLightComponent* L : HomeLamp) { if (L) { L->DestroyComponent(); } }
	HomeLamp.Reset();
	for (UAudioComponent* L : HomeLoop) { if (L) { L->Stop(); L->DestroyComponent(); } }
	HomeLoop.Reset();
}

/** Yol, iki yanındaki mısır, direkler ve teller bir kez, baştan sona dizilir. Eskiden araçla birlikte 360 m ileriye kuruluyordu: ufukta bitkiler peş peşe beliriyordu (sahip, 27 Aralık 12:47). */
void AA9ExpeditionController::LayHomeRoad()
{
	TArray<FTransform> At[7];
	const int32 Ends = FMath::RoundToInt32((HomeYard - HomeRoad) / HomeTileLen);
	for (int32 K = 0; K < Ends; ++K)
	{
		const double A = HomeRoad + K * HomeTileLen;
		const uint32 Seed = GetTypeHash(K * 7919 + 13);
		At[0].Add(HomePlace(A, 0.0));
		if ((A + HomeTileLen < FutX0 + 1.0 || A > FutX1 - 1.0) && !A9Base::DepotField(A, A + HomeTileLen, 12.0, 14.0)) { At[1 + Seed % 4].Add(HomePlace(A, 0.0)); }      // Future City'nin önü açıktır
		At[1 + (Seed / 4 + 1 + Seed % 4) % 4].Add(HomePlace(A + HomeTileLen, 0.0, 180.0));
	}
	for (int32 K = 0; K * 48.0 < HomeYard - HomeRoad - 8.0; ++K)
	{
		const double A = HomeRoad + 10.0 + K * 48.0;
		At[5].Add(HomePlace(A, 7.7));
		if (A + 48.0 < HomeYard + 2.0) { At[6].Add(HomePlace(A, 7.7)); }
	}
	for (int32 i = 0; i < 7; ++i) { if (HomeRow[i]) { HomeRow[i]->ClearInstances(); if (At[i].Num()) { HomeRow[i]->AddInstances(At[i], false); } } }
}

void AA9ExpeditionController::LayHome(double X)
{
	if (HomeRow.Num() < HomeField + 4) { return; }
	if (HomeTile == -1000) { LayHomeRoad(); }
	const int32 Now = FMath::FloorToInt32((X - HomeRoad) / HomeTileLen);
	const int32 Line = FMath::Abs(HomeSide) > 9.0 ? FMath::RoundToInt32(HomeSide / HomeCorn) : 0;
	if (Now == HomeTile && Line == HomeLine) { return; }
	const bool bHad = HomeLine != 0;
	HomeTile = Now; HomeLine = Line;
	if (Line == 0 && !bHad) { return; }      // yolda gidenin çevresinde hiçbir şey kurulup silinmez
	TArray<FTransform> At[5];
	// Tarlanın içi: yoldan çıkanın çevresinde mısır sıraları durur, uzağı tek yüzeydir (SM_EV_Tarla).
	if (Line != 0)
	{
		for (int32 i = -3; i <= 3; ++i)
		{
			for (int32 j = -7; j <= 7; ++j)
			{
				const double A = HomeRoad + (Now + i) * HomeTileLen, B = (Line + j) * HomeCorn;
				if (A < HomeRoad || A > 1000.0 || (B < 12.4 && B + HomeCorn > -12.4) || (A + HomeTileLen > -47.0 && A < 47.0 && B + HomeCorn > -45.0 && B < 45.0) || (A + HomeTileLen > FutX0 + 1.0 && A < FutX1 - 1.0 && B + HomeCorn > 0.0 && B < FutY1) || A9Base::DepotField(A, A + HomeTileLen, B, B + HomeCorn)) { continue; }
				At[1 + GetTypeHash((Now + i) * 7919 + (Line + j) * 104729) % 4].Add(HomePlace(A, B - 8.0));
			}
		}
	}
	for (int32 i = 1; i < 5; ++i) { UInstancedStaticMeshComponent* C = HomeRow[HomeField + i - 1]; if (C) { C->ClearInstances(); if (At[i].Num()) { C->AddInstances(At[i], false); } } }
}

/** Üs (0), kasaba (1), ev (2) arasında geçiş: varılan yer aradaki kararmada kurulur, bırakılan yer silinir. Araçla, bisikletle ya da yürüyerek. */
void AA9ExpeditionController::PassHome(int32 To)
{
	const bool bFromHome = AtHome();
	if (To == 2) { BuildHome(); } else if (To == 1) { BuildTown(); }
	const FVector At = To == 2 ? HomeOut(HomeRoad + 8.0, -1.65) : To == 1 ? A9Base::TownOut(bFromHome ? 246.0 : -138.0, bFromHome ? 1.65 : -1.65) : FVector(HomeGate.X - 1.7, HomeGate.Y - 21.0, 0.0);
	const double Way = To == 2 || (To == 1 && !bFromHome) ? 90.0 : 270.0;
	if (bDriving) { A9Base::CarAt() = FVector(At.X, At.Y, 0.0); A9Base::CarYaw() = Way; DriveV = FMath::Min(FMath::Abs(DriveV), 7.0); WalkAt = A9Base::FromBase(A9Base::CarAt()); }
	else if (bBike) { BikeNow.X = At.X; BikeNow.Y = At.Y; BikeNow.Yaw = FMath::DegreesToRadians(Way); BikeNow.Lean = BikeNow.Steer = BikeNow.LeanRate = BikeNow.SteerRate = 0.0; BikeNow.bReady = false; PoseBike(0.f); }
	else { PutWalker(FVector(At.X, At.Y, 0.0)); WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - Way)); WalkPitch = 0.f; WalkSpeed = FVector::ZeroVector; }
	if (To == 2) { LayHome(HomeRoad + 8.0); } else { ClearHome(); }
	if (To != 1) { ClearTown(); }
	UE_LOG(LogA9Home, Display, TEXT("[A9] YOL %s, arac %d bisiklet %d"), To == 2 ? TEXT("ev") : (To == 1 ? TEXT("kasaba") : TEXT("us")), bDriving ? 1 : 0, bBike ? 1 : 0);
}

bool AA9ExpeditionController::AtHome() const { return HomeRow.Num() > 0; }

/** Akşamın yeri, 0 altın saat .. 1 yıldızlı gece: eve varınca yavaşça akar, on dakikada kararır. */
float AA9ExpeditionController::HomeHour() const
{
	const float Set = CVarHomeHour.GetValueOnGameThread();
	if (InOpening() && Set < 0.f) { return Op.Hour; }      // açılışın saati: sabah 06.20, akşam 19.45
	return Set >= 0.f ? FMath::Min(Set, 1.f) : static_cast<float>(DaySec < 1500.0 ? FMath::Clamp(1.0 - DaySec / 600.0, 0.0, 1.0) : FMath::Clamp((DaySec - 2400.0) / 720.0, 0.0, 1.0));
}

/** Öğlenin payı, 0-1: sabahtan öğleye ve öğleden akşama beş dakikada geçer. */
float AA9ExpeditionController::NoonNow() const
{
	const int32 Set = CVarTownNoon.GetValueOnGameThread();
	if (Set >= 0) { return Set == 0 ? 1.f : 0.f; }
	if (InOpening() || CVarHomeHour.GetValueOnGameThread() >= 0.f) { return 0.f; }
	return static_cast<float>(FMath::SmoothStep(600.0, 900.0, DaySec) * (1.0 - FMath::SmoothStep(2100.0, 2400.0, DaySec)));
}

double AA9ExpeditionController::DayTime() const
{
	static const double At[] = { 0.0, 600.0, 900.0, 2100.0, 2400.0, 3120.0, 3600.0 }, Is[] = { 5.5, 7.5, 10.0, 16.0, 18.0, 19.8, 29.5 };
	int32 k = 0;
	while (k < 5 && DaySec > At[k + 1]) { ++k; }
	return FMath::Fmod(FMath::Lerp(Is[k], Is[k + 1], FMath::Clamp((DaySec - At[k]) / (At[k + 1] - At[k]), 0.0, 1.0)), 24.0);
}

bool AA9ExpeditionController::WorldSky() const { return Phase <= EA9ExPhase::Preflight && (AtHome() || AtTown() || (bWalk && LiftSide < -1)); }

/** Saat hiç sıçramaz: yalnız ileri akar. Hava da öyle: bora iki buçuk dakikada toplanır, dört dakikada dağılır. */
void AA9ExpeditionController::TickDay(float Dt)
{
	if (InOpening()) { DaySec = Op.MoonAz < 180.0 ? 2400.0 + 720.0 * Op.Hour : 600.0 * (1.0 - Op.Hour); }      // açılış kendi saatini söyler; bitince gün oradan sürer
	else { DaySec += Dt; if (DaySec >= 3600.0) { DaySec -= 3600.0; ++DayN; } }
	const int32 Set = InOpening() ? 0 : CVarHomeStorm.GetValueOnGameThread();
	if (Set >= 0) { StormNow = Set > 0 ? 1.f : 0.f; }
	else { StormNow = FMath::FInterpConstantTo(StormNow, DayN % 2 == 1 && DaySec > 1700.0 && DaySec < 2500.0 ? 1.f : 0.f, Dt, StormNow > 0.f && DaySec >= 2500.0 ? 1.f / 240.f : 1.f / 150.f); }
}

/** Kasabanın ve evin göğü: dört hava kuşağı (Tools/a9_ev_gok.py), fırtınada yağmur, şimşek ve uzaklığı kadar geç gelen gök gürültüsü. TickDawn'dan çağrılır. */
void AA9ExpeditionController::TickEveningSky(float Dt)
{
	const bool bHere = WorldSky();
	if (!bHere)
	{
		if (EveningSky && EveningSky->IsVisible()) { EveningSky->SetVisibility(false); }
		StormNow = 0.f; bEvening = false;
		return;
	}
	if (!bEvening) { bEvening = true; BoltIn = 9.f; ThunderIn = -1.f; BoltFor = 9.f; }
	TickDay(Dt);
	if (!EveningSky)
	{
		EveningSky = AddMesh(TEXT("/Engine/BasicShapes/Sphere"), Root, FTransform::Identity, false);
		if (!EveningSky) { return; }
		EveningSky->SetUsingAbsoluteLocation(true); EveningSky->SetUsingAbsoluteRotation(true); EveningSky->SetUsingAbsoluteScale(true);
		EveningSky->SetWorldScale3D(FVector(56000.0));                                    // 28 km: her şeyin arkasında, uzay kubbesinin önünde
		EveningSky->SetTranslucentSortPriority(-20);
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_EV_Gok.M_EV_Gok"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { EveningSky->SetMaterial(0, M); }
		else { UE_LOG(LogA9Home, Error, TEXT("[A9] EKSIK MALZEME: M_EV_Gok")); EveningSky->SetVisibility(false); }
	}
	const float Hour = HomeHour(), Late = FMath::SmoothStep(0.35f, 0.62f, Hour), Night = FMath::SmoothStep(0.70f, 0.98f, Hour), Calm = 1.f - StormNow;
	EveningSky->SetVisibility(true);
	EveningSky->SetWorldLocation(Camera->GetComponentLocation());
	const float Weight[] = { Calm * (1.f - Late), StormNow * (1.f - Late), Calm * Late * (1.f - Night), StormNow * Late };      // altın saat, fırtına, alacakaranlık, yağmurlu gece; açık gecede yıldızlar kalır
	const float Noon = NoonNow() * Calm, Low = 1.f - NoonNow();
	for (int32 i = 0; i < 4; ++i) { EveningSky->SetCustomPrimitiveDataFloat(i, Weight[i] * (i % 2 ? 1.f : Low)); }
	const float Blue = (CVarTownBlue.GetValueOnGameThread() < 0 ? DayN % 2 == 0 : CVarTownBlue.GetValueOnGameThread() > 0) ? Noon : 0.f;
	EveningSky->SetCustomPrimitiveDataFloat(8, Noon - Blue);
	EveningSky->SetCustomPrimitiveDataFloat(9, Blue);
	EveningSky->SetCustomPrimitiveDataFloat(4, static_cast<float>(FMath::Atan2(SunL.Y, SunL.X)));
	// Açık gece: gün batımının rengi kalmaz, yıldızlar 8 Kasım 1968 akşamının yerindedir. Ay yalnız açılışta doğar.
	EveningSky->SetCustomPrimitiveDataFloat(10, Calm * Night * Low);
	EveningSky->SetCustomPrimitiveDataFloat(11, InOpening() && Op.MoonAlt > -0.6 ? static_cast<float>(FMath::SmoothStep(-0.3, 3.0, Op.MoonAlt)) : 0.f);
	EveningSky->SetCustomPrimitiveDataFloat(12, static_cast<float>(FMath::DegreesToRadians(170.0 + Op.MoonAz)));
	EveningSky->SetCustomPrimitiveDataFloat(13, static_cast<float>(FMath::DegreesToRadians(Op.MoonAlt)));
	float Flash = 0.f;
	if (StormNow > 0.6f)
	{
		BoltIn -= Dt; BoltFor += Dt;
		if (BoltIn <= 0.f)
		{
			BoltIn = FMath::FRandRange(11.f, 27.f); BoltFor = 0.f;
			BoltAt = FMath::FRandRange(-PI, PI);
			BoltKm = FMath::FRandRange(1.1f, 5.0f);
			ThunderIn = BoltKm / 0.343f;                                                   // ses kilometreyi üç saniyede alır
		}
		if (BoltFor < 0.7f) { Flash = FMath::Exp(-BoltFor * 9.f) + 0.7f * FMath::Exp(-FMath::Abs(BoltFor - 0.16f) * 30.f) + 0.5f * FMath::Exp(-FMath::Abs(BoltFor - 0.30f) * 26.f); }
		if (ThunderIn > 0.f && (ThunderIn -= Dt) <= 0.f) { PlayOne(BoltKm < 1.9f ? TEXT("/Game/Aether9/Expedition/Audio/SW_EV_Gok0") : BoltKm < 3.4f ? TEXT("/Game/Aether9/Expedition/Audio/SW_EV_Gok1") : TEXT("/Game/Aether9/Expedition/Audio/SW_EV_Gok2"), FMath::Clamp(1.15f - 0.17f * BoltKm, 0.25f, 0.95f) * (UnderRoof() ? 0.6f : 1.f), FMath::FRandRange(0.93f, 1.06f)); }
	}
	EveningSky->SetCustomPrimitiveDataFloat(5, Flash);
	EveningSky->SetCustomPrimitiveDataFloat(6, BoltAt);
	EveningSky->SetCustomPrimitiveDataFloat(7, 1.f / FMath::Max(BoltKm, 1.f));
}

void AA9ExpeditionController::TickHome(float Dt)
{
	const FVector Me = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	if (HomeMove > 0.f)
	{
		HomeMove -= Dt;
		if (HomeMove <= 0.f) { HomeMove = 0.f; PassHome(HomeTo); Fade(1.f, 0.f, 1.8f); }
		return;
	}
	if (bCrane) { return; }
	if (!A9Base::InHome(Me.X, Me.Y))
	{
		if (HomeRow.Num()) { ClearHome(); }
		// Kasaba kapıya yaklaşınca kurulur, uzaklaşınca kalkar: kararma yok.
		const bool bClose = FMath::Abs(Me.X - HomeGate.X) < 90.0 && Me.X > -80.0;
		if (!AtTown() && bClose && Me.Y > 64.0) { BuildTown(); }
		else if (AtTown() && (Me.Y < 24.0 || !bClose)) { ClearTown(); }
		return;
	}
	if (A9Base::InTown(Me.X, Me.Y))
	{
		if (!AtTown()) { BuildTown(); }
		TickTown(Dt);
		const double T = A9Base::TownIn(Me.X, Me.Y).X;
		if (T > 70.0) { if (!HomeRow.Num()) { BuildHome(); } LayHome(FMath::Max(HomeIn(Me.X, Me.Y).X, HomeRoad)); }
		else if (T < 30.0 && HomeRow.Num()) { ClearHome(); }
		return;
	}
	if (!HomeRow.Num()) { BuildHome(); }
	const FVector2D H = HomeIn(Me.X, Me.Y);
	HomeSide = H.Y;
	LayHome(H.X);
	if (H.X < HomeRoad + 640.0) { if (!AtTown()) { BuildTown(); } TickTown(Dt); }
	else if (H.X > HomeRoad + 700.0 && AtTown()) { ClearTown(); }
	if (bMorning && H.X < -340.0) { bMorning = false; UE_LOG(LogTemp, Display, TEXT("[A9] SERBEST: evden ayrıldı")); }
	if (FutLeaf)
	{
		// Kapıya dokunulmaz: yürüyen iter, kapı yaylı menteşesinde açılır, geçince yavaşça kapanır.
		const FVector2D P = FutIn(FutLots[0], H);
		const double Near = FVector2D::Distance(P, FVector2D(-1.42, 1.14));
		const float Want = Near < 1.25 && !bDriving && !bBike ? 98.f : 0.f, Was = FutDoor;
		FutDoorV += ((Want - FutDoor) * (Want > 0.f ? 34.f : 5.f) - FutDoorV * (Want > 0.f ? 10.5f : 4.4f)) * FMath::Min(Dt, 0.05f);
		FutDoor = FMath::Clamp(FutDoor + FutDoorV * FMath::Min(Dt, 0.05f), 0.f, 104.f);
		if (Was <= 1.f && FutDoor > 1.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.22f, 1.5f); }
		if (Was > 1.f && FutDoor <= 1.f) { FutDoor = 0.f; FutDoorV = 0.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.26f, 0.9f); }
		FutLeaf->SetRelativeTransform(FTransform(FRotator(0.0, -FutDoor, 0.0), FVector(-189.0, -114.0, 0.0)) * FutLeafAt);
	}
	const float Hour = HomeHour(), Gust = 0.55f + 0.45f * FMath::PerlinNoise1D(Clock * 0.11f) + 0.20f * FMath::PerlinNoise1D(Clock * 0.37f + 3.f), In = bDriving ? 0.35f : 1.f;
	const float Glow = FMath::SmoothStep(0.30f, 0.75f, Hour);
	for (int32 i = 0; i < HomeLamp.Num(); ++i) { if (HomeLamp[i]) { HomeLamp[i]->SetIntensity(Glow * (i ? 26000.f : 60000.f)); } }
	const float Vol[] = { A9Base::OldPlants() ? 0.40f * Gust * Gust * In : 0.f, (0.05f + 0.22f * Hour) * In, 0.10f * Gust * In };       // mısır hışırtısı, cırcır böcekleri, rüzgâr
	for (int32 i = 0; i < HomeLoop.Num() && i < 3; ++i) { if (HomeLoop[i]) { HomeLoop[i]->SetVolumeMultiplier(FMath::Max(Vol[i], 0.001f)); } }
}

FString AA9ExpeditionController::HomeText() const
{
	const FVector Me = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const FVector2D H = HomeIn(Me.X, Me.Y);
	return FString::Printf(TEXT("EV %d yer %.2f %.2f zemin %.2f serbest %d saat %.2f arac %d hiz %.1f"), AtHome() ? 1 : 0, H.X, H.Y, A9Base::GroundUp(Me.X, Me.Y), A9Base::HomeFree(Me.X, Me.Y, 0.28) ? 1 : 0, HomeHour(), bDriving ? 1 : 0, DriveV);
}

/** Sınama: evin ekseninde bir yere koyar; yüzü eve dönük. */
void AA9ExpeditionController::PutAtHome(double X, double Y)
{
	BuildHome();
	const FVector At = HomeOut(X, Y);
	if (bDriving) { A9Base::CarAt() = FVector(At.X, At.Y, 0.0); A9Base::CarYaw() = 90.0; DriveV = 0.0; WalkAt = A9Base::FromBase(A9Base::CarAt()); }
	else { PutWalker(FVector(At.X, At.Y, 0.0)); WalkYaw = 170.f; WalkPitch = 0.f; }
	LayHome(X);
}

/** Oyun evin avlusunda, sabah başlar: motosiklet yola dönük durur, nereye gidileceğine oyuncu karar verir. */
void AA9ExpeditionController::StartAtHome()
{
	if (LiftSide > -2) { return; }
	const FVector2D Stand[] = { FVector2D(-12.0, -3.0), FVector2D(-13.5, -9.5), FVector2D(-30.0, 9.0) };
	for (const FVector2D& P : Stand)
	{
		const FVector At = HomeOut(P.X, P.Y), Stood = HomeOut(P.X - 3.2, P.Y - 1.8);
		if (!A9Base::HomeFree(At.X, At.Y, 0.35) || !A9Base::HomeFree(Stood.X, Stood.Y, 1.1)) { continue; }
		PutAtHome(P.X, P.Y);
		WalkYaw = -10.f; WalkPitch = 2.f;
		MotoNow.X = Stood.X; MotoNow.Y = Stood.Y; MotoNow.Yaw = FMath::DegreesToRadians(-90.0); MotoNow.bReady = false;
		PoseMoto(0.f);
		bMorning = true;
		UE_LOG(LogTemp, Display, TEXT("[A9] SERBEST: oyun evde başladı, yer %.1f %.1f"), P.X, P.Y);
		return;
	}
	UE_LOG(LogTemp, Error, TEXT("[A9] SERBEST: evde boş yer bulunamadı, hangarda başlanıyor"));
}
