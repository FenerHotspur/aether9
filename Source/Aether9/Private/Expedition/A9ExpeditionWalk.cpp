// A9ExpeditionWalk.cpp : kalkıştan önce rampada yürüyüş. Brifing odası -> yeraltı koridoru -> çıkış tüneli -> güverte -> asansör -> erişim kolu -> beyaz oda -> kapak. İstenirse Enter / A ile geçilir.
// Yer hesabı Tools/a9_ks_mesh.py çerçevesindedir (metre, sağ elli). Unreal'e geçerken Y işaret değiştirir: Out(). Bakış açıları Unreal'indir. Asansör hızı 3,05 m/s: hareketli rampanın asansörleri dakikada 600 ayaktı (NASA, Mobile Launcher).

#include "Expedition/A9ExpeditionController.h"
#include "UI/A9MapTable.h"
#include "Florida/A9Car.h"
#include "Expedition/A9ExpeditionCargo.h"

#include "Living/A9LivingMoon.h"
#include "Async/ParallelFor.h"
#include "Components/SpotLightComponent.h"
#include "Gamepad/A9PadGuide.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Defense/A9Airburst.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Mission/A9FlightLog.h"
#include "Player/AstronautPawn.h"
#include "Media/A9MediaSet.h"
#include "Media/A9Papers.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "Algo/BinarySearch.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Walk, Log, All);

/** Otoparktaki ve evlerin önündeki arabalar: hem çizim hem çarpışma aynı listeyi okur. */
namespace A9Base
{
#include "A9BaseGround.inl"
	double PlainUp(double X, double Y)
	{
		const double U = FMath::Clamp((X - BaseGroundX) / BaseGroundStep, 0.0, BaseGroundNX - 1.001), W = FMath::Clamp((Y - BaseGroundY) / BaseGroundStep, 0.0, BaseGroundNY - 1.001);
		const int32 i = static_cast<int32>(U), j = static_cast<int32>(W);
		const double G = FMath::BiLerp<double>(BaseGround[j][i], BaseGround[j][i + 1], BaseGround[j + 1][i], BaseGround[j + 1][i + 1], U - i, W - j);
		// Hangar B'nin düzlüğü (Tools/a9_dv_esya.py duz ile aynı)
		auto R = [](double T) { T = FMath::Clamp(T, 0.0, 1.0); return T * T * (3.0 - 2.0 * T); };
		return FMath::Lerp(G, 0.55, R((X - 100.0) / 4.8) * R((140.0 - X) / 4.8) * R((Y - 10.0) / 3.2) * R((60.0 - Y) / 5.4));
	}
	/** Gölün kıyısından uzaklık, yaklaşık metre: artı karada, eksi suda. Tools/a9_dv_gol.py ile aynı eğri. */
	double Shore(double X, double Y)
	{
		const double U = (X - 84.0) / 26.0, V = (Y + 105.0) / 18.0, T = FMath::Atan2(V, U);
		return (FMath::Sqrt(U * U + V * V) / (1.0 + 0.10 * FMath::Sin(2.0 * T + 0.6) + 0.07 * FMath::Sin(3.0 * T + 1.9) + 0.04 * FMath::Sin(5.0 * T + 0.4)) - 1.0) * 22.0;
	}
	bool OnDock(double X, double Y) { return X > 55.7 && X < 67.75 && FMath::Abs(Y + 105.0) < 1.12; }
	bool ByLake(double X, double Y) { return X > 42.0 && X < 126.0 && Y > -136.0 && Y < -72.5; }
	double GroundUp(double X, double Y)
	{
		if (X < -90.0 && !InHome(X, Y)) { return InSilo(X, Y) ? SiloUp(X, Y) : 0.0; }
		if (Indoors() && IndoorNear(X, Y)) { return IndoorUp(X, Y); }
		if (InTrail(X, Y)) { return TrailUp(X, Y); }
		if (InRail(X, Y)) { return RailUp(X, Y); }
		{ double Up; if (DepotUp(X, Y, Up)) { return Up; } }
		if (InHome(X, Y)) { return HomeUp(X, Y); }
		if (InGarage(X, Y)) { return 0.03; }
		if (FMath::Abs(X - MayX) < 3.25 && Y > MayY - 11.0 && Y < MayY + 1.0) { return FMath::Lerp(0.05, PlainUp(X, Y), FMath::Clamp(Y - MayY, 0.0, 1.0)); }      // MAY'ın garajının döşemesi (sahada 0,17; tünel ekseninde 0,05); altındaki arazi kesiktir (Tools/a9_mg_arazi.py)
		const double G = PlainUp(X, Y);
		if (!ByLake(X, Y)) { return G; }
		if (OnDock(X, Y)) { return FMath::Lerp(G, 0.18, FMath::Clamp((X - 55.7) / 0.5, 0.0, 1.0)); }
		const double S = Shore(X, Y);
		if (S >= 5.0) { return G; }
		if (S > 0.0) { const double K = S / 5.0; return FMath::Lerp(LakeZ, G, K * K * (3.0 - 2.0 * K)); }
		return LakeZ - FMath::Min(1.7, -0.16 * S);
	}
	int32 MarlowAt = -1;
	const FCar& MarlowCar() { const TArray<FCar>& L = Cars(); return L[MarlowAt]; }
	const TArray<FCar>& Cars()
	{
		// Liste tek seferde ve kilitli kurulur: yürüme taraması dört iş parçacığından aynı anda sorar (26 Aralık 2026, öz test çökmüştü).
		static const TArray<FCar> Kept = []()
		{
			TArray<FCar> List;
			// Gündüz vardiyası işte: sıralar girişe yakın yerde dolu, uçta seyrek. Boşluklar sabittir, her açılışta aynı araba aynı yerdedir.
			const double Rows[4] = { 50.4, 61.9, 67.7, 79.2 };
			FRandomStream R(1969);
			for (int32 Row = 0; Row < 4; ++Row)
			{
				for (int32 k = 0; k < 13; ++k)
				{
					const double X = 56.1 + 3.0 * k, Near = FMath::Abs(X - 81.0) / 26.0 + (3 - Row) * 0.14;
					const double Roll = R.FRand(), Shift = R.FRandRange(-0.16f, 0.16f), Tilt = R.FRandRange(-1.6f, 1.6f); const int32 Paint = R.RandRange(0, 5);
					if (Roll < Near * 0.62 || (Row == 3 && (k == 10 || k == 11))) { continue; }
					const bool bUp = Row == 2 || Row == 3 ? Row == 3 : Row == 1;        // karşılıklı sıralar burun buruna
					List.Add({ X + Shift, Rows[Row] + (bUp ? 1.7 : -1.7), (bUp ? 90.0 : -90.0) + Tilt, Paint });
				}
			}
			List.Add({ 87.75, 80.6, 101.0, 3 });                          // Komutan Marlow'un arabası: iki yere birden; camındaki not sahnede (MarlowCar)
			MarlowAt = List.Num() - 1;
			List.Add({ 32.7, 92.7, 180.0, 1 }); List.Add({ 37.4, 112.8, 180.0, 4 }); List.Add({ 32.9, 152.6, 180.0, 2 });   // evlerin sundurmaları
			return List;
		}();
		return Kept;
	}
	bool HitsCar(const FVector& L, double Grow)
	{
		for (const FCar& C : Cars())
		{
			const FVector D = FRotator(0.0, C.Yaw, 0.0).UnrotateVector(L - FVector(C.X, C.Y, 0.0));
			if (D.X > -4.35 - Grow && D.X < 0.95 + Grow && FMath::Abs(D.Y) < 1.02 + Grow) { return true; }
		}
		return false;
	}
}

namespace
{
	constexpr double Deck = 28.56, Upper = 124.53, EyeUp = 1.68, CageX = 13.5, CageY = -12.2, LiftSpeed = 3.05;
	const FVector2D ArmU(-0.96623, 0.25769), ArmN(-0.25769, -0.96623), ArmP(15.0, -8.5);      // kol: s ekseni, yan ekseni, başlangıç
	constexpr double HatchS = 16.684, HatchSide = -1.0;
	TAutoConsoleVariable<int32> CVarLastLine(TEXT("a9.SonHat"), 0, TEXT("Rampa yürüyüşünde göktaşı patlaması: 0 kariyerde bir kez (altıncı kalkış), 1 bu yürüyüşte, -1 hiç."));
	// Çıkış tüneli (Tools/a9_tn_mesh.py): ağzı rampadan 330 m ötede, rokete bakar; sabah güneşi (yaw 215, 12 derece) sol önden içeri girer. Yerel eksen: +X çıkış, +Y sol, zemin z = 0.
	const FVector Mouth(57.0, -325.0, 0.12);
	constexpr double MouthYaw = -260.0, HallStart = -57.7, HallEnd = -34.0;
	FVector FromTunnel(const FVector& L) { return Mouth + FRotator(0.0, MouthYaw, 0.0).RotateVector(L); }
	FVector ToTunnel(const FVector& P) { return FRotator(0.0, MouthYaw, 0.0).UnrotateVector(P - Mouth); }
	/** Tünelin içindeki yol: ağızdan içeri eksi. Tünelin ve SILO-4'ün dışında her yer açık havadır (+10).
	    Eskiden yalnız X'e bakılıyordu: Future City'nin ve batı tarlalarının yarısı tünel sayılıyor, göz karanlığa alışıyor (bir çeyrek durak fazla ışık), koşu ve kuş sesi kesiliyordu (sahibin bulduğu parlama, 27 Aralık 2026). */
	double UnderWay(const FVector& L) { return !A9Base::Indoors() && ((FMath::Abs(L.Y) < 6.0 && L.X > -64.0 && L.X < 14.0) || A9Base::InSilo(L.X, L.Y)) ? L.X : 10.0; }
	/** Arazinin yüksekliği: üs, kasaba ve ev kendi haritasından, rampa seti A9_Rampa.bin'den. */
	double LandUp(double X, double Y) { return A9Base::InField(X, Y) ? A9Base::FieldUp(X, Y) : A9Base::GroundUp(X, Y); }
	double PadFar(const FVector& L) { return A9Base::InField(L.X, L.Y) ? FVector2D::Distance(FVector2D(L), FVector2D(330.0, 0.0)) : 1.0e9; }
	double GroundAt(const FVector& P) { const FVector L = ToTunnel(P); return !A9Base::Indoors() && A9Base::InField(L.X, L.Y) ? A9Base::FieldUp(L.X, L.Y) : A9Base::GroundUp(L.X, L.Y); }
	bool In(const FVector& P, double X0, double X1, double Y0, double Y1) { return P.X >= X0 && P.X <= X1 && P.Y >= Y0 && P.Y <= Y1; }
	// Minibüs ağzın önünde bekler, ön yüzü ve şoför kapısı tünelden çıkana bakar. Kendi ekseni: +X ön, +Y sol, ön teker x = 0.
	const FVector HangarStart(121.0, 22.0, 0.0);      // tünel ekseninde, m
	const FVector VanPark(15.3, 4.4, 0.02);
	constexpr double VanParkYaw = 152.0;
	FVector VanAt = VanPark;                            // direksiyonundaki ya da son sürülen araç; sürdükçe değişir
	double VanYaw = VanParkYaw;
	/** Oyuncunun sürebildiği araçlar. Eksen: +X ön, +Y sol, ön dingil x = 0, metre. Ölçüler: Tools/a9_tn_minibus.py, a9_dv_tanker.py; göstergeler: a9_dv_kabin.py, a9_dv_kabin2.py. */
	constexpr int32 RideN = AA9ExpeditionController::RideCount;
	enum EDial : uint8 { DialSpeed, DialFuel, DialHeat, DialOil, DialAmps, DialRpm, DialAir };
	struct FRideSpec
	{
		const TCHAR* Mesh; const TCHAR* Cab; const TCHAR* Wheel; const TCHAR* Lever;
		double Base, Mass, Power, Pull[4], Drag, Grip, Lock;                     // dingil arası, kg, W, tekerdeki en büyük kuvvet (geri, 1, 2, 3), N/(m/s)2, m/s2, derece
		double Nose, Tail, Half;                                                 // ön dingilden öne, arkaya, yana
		FVector Eye, WheelAt, LeverAt; float Voice;
		EDial Dial[5]; FVector DialAt[5]; float DialSize[5];
	double Door = 1.0;                                                       // binilen yan: 1 sol, -1 sağ (otobüsün yolcu kapısı)
		float Sweep[5] = { 1.f, 1.f, 1.f, 1.f, 1.f }; double Top = 80.0;           // kadranın kendi taraması (yakıt yayı 92 derece, yağ 270), hızın son rakamı
	};
	const FRideSpec RideList[] = {
		{ TEXT("SM_TN_Van"), TEXT("Kabin"), TEXT("Direksiyon"), TEXT("Vites"), 2.67, 1900.0, 75000.0, { 5200.0, 5600.0, 3600.0, 2200.0 }, 0.87, 4.5, 32.0, 0.60, 3.45, 0.92,
			FVector(-0.60, 0.42, 1.66), FVector(-0.215, 0.42, 1.24), FVector(-0.28, 0.0, 0.72), 1.f,
			{ DialSpeed, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(-0.062, 0.40, 1.198), FVector(-0.062, 0.704, 1.21), FVector(-0.062, 0.5904, 1.21), FVector(-0.062, 0.2096, 1.21), FVector(-0.062, 0.096, 1.21) }, { 1.f, 0.6f, 0.6f, 0.6f, 0.6f } },
		// Yakıt tankeri: 5,4 t boş, 4500 litre JP-4 (3,4 t). Sıvı yükle yanal ivme 2,4 m/s2'de tutulur.
		{ TEXT("SM_DV_Tanker"), TEXT("Kabin2"), TEXT("Direksiyon2"), TEXT("Vites2"), 4.16, 8800.0, 135000.0, { 21000.0, 23000.0, 13000.0, 7000.0 }, 2.9, 2.4, 34.0, 0.82, 5.56, 1.20,
			FVector(-1.28, 0.42, 1.92), FVector(-0.94, 0.42, 1.46), FVector(-0.92, 0.0, 1.0), 0.72f,
			{ DialSpeed, DialRpm, DialAir, DialFuel, DialHeat }, { FVector(-0.717, 0.5917, 1.44), FVector(-0.717, 0.4213, 1.44), FVector(-0.722, 0.3033, 1.4924), FVector(-0.722, 0.7134, 1.4924), FVector(-0.714, 0.7134, 1.3876) }, { 1.12f, 1.12f, 0.56f, 0.56f, 0.56f } },
		// Servis otobüsü: 9,6 m, boş 7,4 t. Ağır ve uzun: yavaş kalkar, geniş döner. Ölçüler ve göstergeler: Tools/a9_dv_otobus.py.
		{ TEXT("SM_DV_Otobus"), TEXT("Kabin3"), TEXT("Direksiyon3"), TEXT("Vites3"), 5.20, 7400.0, 140000.0, { 17000.0, 19000.0, 11500.0, 6500.0 }, 3.1, 2.6, 38.0, 2.10, 7.50, 1.24,
			FVector(1.02, 0.62, 2.10), FVector(1.43, 0.62, 1.56), FVector(1.12, 0.18, 0.86), 0.64f,
			{ DialSpeed, DialRpm, DialAir, DialFuel, DialHeat }, { FVector(1.627, 0.6529, 1.60), FVector(1.627, 0.4656, 1.60), FVector(1.642, 0.3359, 1.6524), FVector(1.642, 0.7868, 1.6524), FVector(1.612, 0.7868, 1.5476) }, { 1.23f, 1.23f, 0.62f, 0.62f, 0.62f }, -1.0 },
		// Motor havuzunun kamyoneti: V8, kasası boş, 1,75 t. Araçların en çeviği. İçi sahibin resimlerinden: Tools/a9_dv_kamyonet_ic.py.
		{ TEXT("SM_DV_Kamyonet"), TEXT("Kabin4"), TEXT("Direksiyon4"), TEXT("Vites4"), 2.92, 1750.0, 118000.0, { 6000.0, 7600.0, 4600.0, 2900.0 }, 0.95, 5.0, 34.0, 0.88, 4.17, 0.99,
			FVector(-1.42, 0.42, 1.41), FVector(-1.035, 0.42, 0.955), FVector(-1.10, 0.0, 0.47), 1.f,
			{ DialSpeed, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(-0.895, 0.511, 0.9386), FVector(-0.895, 0.658, 0.9662), FVector(-0.895, 0.362, 0.9662), FVector(-0.895, 0.650, 0.885), FVector(-0.895, 0.365, 0.8692) }, { 1.26f, 0.62f, 0.62f, 0.72f, 0.62f }, 1.0, { 1.f, 0.77f, 0.77f, 2.25f, 0.77f }, 90.0 },
		// Thomas'ın çiftlik traktörü: dört silindirli dizel, 37 kW, 2,7 t, regülatörü 2200 devirde keser (20 km/s). Kabini ve radyosu yok. Ölçü ve model: Tools/a9_ev_traktor.py; ses: a9_traktor_ses.py.
		{ TEXT("SM_DV_Traktor"), TEXT("Kabin5"), TEXT("Direksiyon5"), TEXT("Vites5"), 2.09, 2700.0, 37000.0, { 11000.0, 15000.0, 9500.0, 6500.0 }, 1.3, 2.6, 48.0, 0.42, 2.95, 1.03,
			FVector(-2.20, 0.0, 2.30), FVector(-1.72, 0.0, 1.792), FVector(-1.788, 0.105, 1.06), 0.70f,
			{ DialRpm, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(-1.4356, 0.0, 1.6266), FVector(-1.4618, 0.1888, 1.5764), FVector(-1.4384, 0.1105, 1.6212), FVector(-1.4618, -0.1862, 1.5764), FVector(-1.4384, -0.1105, 1.6212) }, { 0.90f, 0.56f, 0.52f, 0.56f, 0.52f }, 1.0, { 1.f, 1.f, 1.f, 1.f, 1.f }, 12.5 },
		// İsmænd: 1964 dondurma arabası, altı silindir, 2,9 t. Satış penceresi sağda. Model: Tools/a9_ismaend.py; çanı: a9_ismaend_ses.py.
		{ TEXT("SM_DV_Ismaend"), TEXT("Kabin6"), TEXT("Direksiyon6"), TEXT("Vites6"), 2.60, 2900.0, 72000.0, { 7200.0, 8400.0, 5400.0, 3400.0 }, 1.75, 3.4, 36.0, 0.83, 3.72, 1.00,
			FVector(-0.80, 0.42, 1.80), FVector(-0.408, 0.42, 1.305), FVector(-0.512, 0.03, 0.91), 1.f,
			{ DialSpeed, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(-0.1867, 0.42, 1.2757), FVector(-0.1937, 0.5697, 1.2513), FVector(-0.1722, 0.5302, 1.3263), FVector(-0.1722, 0.3098, 1.3263), FVector(-0.1937, 0.2674, 1.2513) }, { 1.22f, 0.66f, 0.66f, 0.66f, 0.66f }, 1.0, { 1.f, 1.f, 1.f, 1.f, 1.f }, 90.0 },
		// Pistin sarı çekicisi (sahibin 26 Aralık kiti): altı silindir, 3,1 t demir; hızlı değil, güçlü. Kabini yok, göstergesi yok. Model: Tools/a9_mk_kit.py Yer.
		{ TEXT("SM_HV_MkCekici"), TEXT("Kabin7"), TEXT("Direksiyon7"), TEXT("Vites7"), 1.61, 3100.0, 48000.0, { 12000.0, 14500.0, 9000.0, 6000.0 }, 1.1, 3.2, 44.0, 0.60, 2.29, 0.80,
			FVector(-1.36, 0.28, 1.80), FVector(-0.9457, 0.28, 1.2984), FVector(-0.99, 0.02, 0.80), 0.82f,
			{ DialSpeed, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5) }, { 0.01f, 0.01f, 0.01f, 0.01f, 0.01f } },
		// Forklift (sahibin 26 Aralık kiti): 3,2 t, arkadan döner, sırtındaki döküm ağırlık yükü dengeler. Çatal ve yük: aşağıda TickFork. Model: Tools/a9_mk_kit.py Fork.
		{ TEXT("SM_HV_MkFork"), TEXT("Kabin8"), TEXT("Direksiyon8"), TEXT("Vites8"), 1.40, 3200.0, 30000.0, { 9000.0, 9500.0, 6500.0, 5000.0 }, 1.2, 2.2, 62.0, 0.31, 1.83, 0.575,
			FVector(-0.95, 0.0, 1.62), FVector(-0.5402, 0.0, 1.3592), FVector(-0.60, -0.24, 1.04), 0.78f,
			{ DialSpeed, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5), FVector(0.0, 0.0, 0.5) }, { 0.01f, 0.01f, 0.01f, 0.01f, 0.01f } },
		// MAY: sahibin babasının tankeri (Documentation/MAY.md). Üç dingil, 6,1 t boş, yarı dolu depoyla 13 t; altı silindirli dizel, 150 kW, havalı fren. Model: Tools/a9_may.py, içi a9_may_ic.py, sesi a9_may_ses.py.
		{ TEXT("SM_DV_May"), TEXT("Kabin9"), TEXT("Direksiyon9"), TEXT("Vites9"), 4.48, 13000.0, 150000.0, { 32000.0, 36000.0, 20000.0, 11000.0 }, 3.1, 2.5, 36.0, 0.82, 6.40, 1.26,
			FVector(-1.24, 0.405, 2.24), FVector(-0.90, 0.405, 1.777), FVector(-0.90, 0.0, 1.21), 0.80f,
			{ DialSpeed, DialFuel, DialHeat, DialOil, DialAmps }, { FVector(-0.676, 0.4021, 1.8778), FVector(-0.676, 0.5714, 1.9121), FVector(-0.676, 0.2354, 1.9121), FVector(-0.676, 0.6693, 1.8090), FVector(-0.676, 0.1349, 1.8090) }, { 1.24f, 0.64f, 0.64f, 0.64f, 0.64f }, 1.0, { 1.f, 1.f, 1.f, 1.f, 1.f }, 80.0 } };
	constexpr int32 Tug = 6, Fork = 7, May = 8;                  // 9, 10, 11: MAY yakıt şirketinin tankerleri, MAY'ın aynısı (A9ExpeditionCompany.cpp)
	struct { const FRideSpec& operator[](int32 i) const { return RideList[FMath::Min(i, 8)]; } } const Rides{};
	/** Aracın motoru (0 sıra altı, 1 V8, 2 dizel), kapı ve korna sesi, havalı freni. */
	constexpr double RideRake[RideN] = { 0.0, 0.0, 0.0, 24.0, 33.5, 38.0, 54.7, 57.3, 28.0, 28.0, 28.0, 28.0 }, RideDash[RideN] = { 0.0, 0.0, 0.0, 0.0, 27.53, 16.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0 };      // direksiyonun ve gösterge yüzünün yatıklığı, derece
	constexpr int32 RideMotor[RideN] = { 0, 1, 2, 3, 4, 0, 0, 0, 6, 6, 6, 6 }, RideVoice[RideN] = { 0, 1, 2, 0, 3, 4, 3, 3, 5, 5, 5, 5 };      // ses 3: kapısız, kornasız, radyosuz (traktör); 4: korna yerine dondurmacı çanı
	constexpr double RideLow[RideN] = { 600.0, 600.0, 600.0, 600.0, 620.0, 600.0, 600.0, 600.0, 550.0, 550.0, 550.0, 550.0 }, RideHigh[RideN] = { 3800.0, 3800.0, 2200.0, 3800.0, 2200.0, 3800.0, 2800.0, 2600.0, 2300.0, 2300.0, 2300.0, 2300.0 }, RideBlip[RideN] = { 900.0, 900.0, 500.0, 900.0, 900.0, 900.0, 700.0, 600.0, 450.0, 450.0, 450.0, 450.0 }, RideGearing[RideN] = { 1.0, 1.0, 0.60, 1.0, 1.85, 1.0, 1.6, 2.0, 0.66, 0.66, 0.66, 0.66 }, RideShift[RideN] = { 1.0, 1.0, 1.0, 1.0, 0.32, 1.0, 0.5, 0.4, 0.9, 0.9, 0.9, 0.9 };      // devir aralığı, boşta yükseliş, dişli oranı, vites hızlarının çarpanı
	constexpr bool RideAir[RideN] = { false, true, true, false, false, false, false, false, true, true, true, true };
	const FVector RidePark[RideN] = { VanPark, FVector(104.0, 132.7, 0.02), FVector(41.9, 47.6, 0.05), FVector(A9Base::GarageX, A9Base::GarageY - 3.75, 0.05), FVector(68.94, 2335.14, 0.0), FVector(41.15, 468.50, 0.0), FVector(127.20, 136.78, 0.16), FVector(125.6, 131.5, 0.16), FVector(128.0, 113.2, 0.0), FVector(30.95, 222.5, 0.0), FVector(30.95, 1036.5, 0.0), FVector(30.95, 1756.5, 0.0) };   // kamyonet motor havuzunun orta bölmesinde, burnu yola; tanker: helikopter pistinin yanındaki beton cepte, burnu caddeye bakar
	const double RideParkYaw[RideN] = { VanParkYaw, 180.0, -90.0, -90.0, 250.0, 270.0, -12.0, 180.0, 90.0, 0.0, 0.0, 0.0 };      // otobüs caddedeki durakta, burnu rampa yoluna bakar
	FVector RideAt[RideN] = { RidePark[0], RidePark[1], RidePark[2], RidePark[3], RidePark[4], RidePark[5], RidePark[6], RidePark[7], RidePark[8], RidePark[9], RidePark[10], RidePark[11] };
	double RideYaw[RideN] = { RideParkYaw[0], RideParkYaw[1], RideParkYaw[2], RideParkYaw[3], RideParkYaw[4], RideParkYaw[5], RideParkYaw[6], RideParkYaw[7], RideParkYaw[8], RideParkYaw[9], RideParkYaw[10], RideParkYaw[11] };
	/** Benzin: deponun boyu ve içindeki, litre. Kamyonetinki az kalmıştır (motor havuzunun pompası: A9ExpeditionPump.cpp). */
	constexpr double TankFull[RideN] = { 57.0, 190.0, 190.0, 68.0, 76.0, 90.0, 64.0, 30.0, 230.0, 230.0, 230.0, 230.0 };
	double Tank[RideN] = { 41.0, 118.0, 96.0, 12.0, 52.0, 63.0, 37.0, 21.0, 168.0, 168.0, 168.0, 168.0 };
	/** Azot arabası: çekicinin arkasında tek dingilli römork gibi izler. Yer: arabanın ortası; ok gözü 1,40 m önde. */
	const FVector CartPark(123.73, 137.52, 0.16);
	constexpr double CartParkYaw = -12.0, CartReach = 1.40, TugHook = 2.05;
	FVector CartAt = CartPark;
	double CartYaw = CartParkYaw;
	bool bCartOn = true;
	double ApronUp(const FVector& P) { return FMath::Abs(P.X - 112.0) < 27.0 && FMath::Abs(P.Y - 146.0) < 23.0 ? 0.16 : 0.03; }
	FVector InRideFrame(int32 i, const FVector& L) { return FRotator(0.0, RideYaw[i], 0.0).UnrotateVector(L - RideAt[i]); }
	bool InAnyRide(const FVector& L, double Grow, int32 Skip = -1)
	{
		for (int32 i = 0; i < RideN; ++i)
		{
			const FVector V = InRideFrame(i, L);
			if (i != Skip && V.X < Rides[i].Nose + Grow && V.X > -Rides[i].Tail - Grow && FMath::Abs(V.Y) < Rides[i].Half + Grow) { return true; }
		}
		if (Skip != Tug) { const FVector C = FRotator(0.0, CartYaw, 0.0).UnrotateVector(L - CartAt); if (FMath::Abs(C.X) < 1.15 + Grow && FMath::Abs(C.Y) < 0.55 + Grow) { return true; } }
		return false;
	}
	/** Şoför kapısının önünde durulan araç; yoksa -1. */
	int32 RideDoor(const FVector& L)
	{
		for (int32 i = 0; i < RideN; ++i)
		{
			const FVector V = InRideFrame(i, L);
			const double Side = i == Tug || i == 4 || i == Fork ? FMath::Abs(V.Y) : V.Y * Rides[i].Door;          // kabini olmayan araca iki yandan binilir
			if (V.X > Rides[i].Eye.X - 0.9 && V.X < Rides[i].Eye.X + 1.1 && Side > Rides[i].Half && Side < Rides[i].Half + 1.4) { return i; }
		}
		return -1;
	}
	FVector2D GoTo = FVector2D::ZeroVector; float GoFor = 0.f;
	const FVector CabinetAt(-49.0, -0.5, 1.45);         // koridorun sağ duvarı, tünel ekseninde
	// ---- Üssün açık alanı (tünel ekseni, metre; düzen: Tools/a9_dv_yol.py). Yürüyen de minibüs de bu kutulardan geçemez.
	struct FBlock { double X, Y, HX, HY; };
	const FBlock Solid[] = {
		{ 101.0, 100.0, 2.75, 2.10 }, { 101.0, 100.0, 2.10, 2.75 },                        // meydan fıskiyesi
		{ 72.0, -45.6, 1.38, 0.56 },                                                    // benzin pompasının adası
		{ 19.6, 7.4, 2.2, 1.95 }, { 23.2, 7.6, 1.3, 0.6 }, { 16.6, 8.6, 1.0, 1.1 }, { 19.9, -5.45, 0.6, 0.6 }, { 16.6, -5.35, 0.9, 0.35 }, { 14.7, -5.35, 0.35, 0.35 }, { 12.0, -5.0, 0.6, 0.5 }, { 22.0, -5.9, 0.15, 0.15 }, { 6.3, 6.2, 0.15, 0.15 },   // Kapı 3
		{ 25.0, 24.3, 0.12, 20.0 }, { 25.0, -24.3, 0.12, 20.0 }, { 27.1, 4.75, 2.1, 0.15 }, { 27.1, -4.6, 2.1, 0.15 }, { 24.2, -3.4, 0.06, 0.4 }, { 38.0, -21.0, 2.6, 2.6 },
		{ 29.0, -7.4, 0.2, 0.2 }, { 60.0, -7.4, 0.2, 0.2 }, { 91.0, -7.4, 0.2, 0.2 }, { 122.0, -7.4, 0.2, 0.2 }, { 40.6, -5.4, 0.1, 0.8 }, { 33.0, 5.7, 0.08, 0.3 }, { 43.2, 6.0, 0.1, 0.1 }, { 53.2, 51.6, 0.1, 0.8 },
		{ 75.0, 104.0, 18.1, 12.1 }, { 56.5, 104.0, 0.68, 3.65 }, { 55.35, 103.1, 0.28, 0.86 }, { 55.4, 105.77, 0.18, 0.18 }, { 55.4, 100.85, 0.20, 0.20 }, { 81.0, 89.2, 5.8, 2.9 }, { 72.7, 86.5, 1.8, 1.4 }, { 89.3, 86.5, 1.8, 1.4 }, { 58.0, 87.4, 1.2, 1.2 }, { 64.0, 87.4, 1.2, 1.2 }, { 70.0, 87.4, 1.2, 1.2 },                                              // görev kontrol
		{ 65.5, -20.0, 1.3, 2.2 }, { 86.2, -20.0, 1.0, 1.5 }, { 73.0, -15.0, 0.6, 0.6 }, { 73.4, -23.6, 0.6, 0.6 }, { 59.5, -28.0, 0.5, 0.4 }, { 65.2, -6.2, 0.1, 0.6 },                                                                   // basın yeri
		{ 69.0, 24.0, 7.6, 11.5 }, { 59.5, 28.0, 1.0, 0.95 },                                                                                                                                                                            // gölet, mola masası
		{ 84.0, -32.95, 9.75, 0.15 }, { 74.3, -38.75, 0.15, 5.9 }, { 93.7, -38.75, 0.15, 5.9 }, { 74.85, -44.75, 0.50, 0.45 }, { 80.8, -44.75, 0.95, 0.45 }, { 87.2, -44.75, 0.95, 0.45 }, { 93.15, -44.75, 0.50, 0.45 }, { 80.8, -44.2, 0.20, 0.30 }, { 87.2, -44.2, 0.20, 0.30 },      // motor havuzu garajı: duvarlar, kepenk araları, direkler
		{ 77.1, -33.62, 2.15, 0.55 }, { 79.75, -33.42, 0.38, 0.32 }, { 82.05, -33.46, 1.14, 0.30 }, { 84.75, -33.5, 0.85, 0.42 }, { 85.95, -33.45, 0.40, 0.42 }, { 92.5, -33.65, 0.85, 0.60 }, { 92.98, -34.22, 0.32, 0.32 }, { 91.72, -33.4, 0.22, 0.24 }, { 74.85, -37.55, 0.38, 0.72 }, { 92.98, -38.4, 0.40, 0.72 }, { 93.2, -39.55, 0.26, 0.28 },
		{ 77.5, -40.45, 0.62, 0.42 }, { 80.45, -39.15, 0.32, 0.48 }, { 86.75, -36.95, 0.62, 0.40 }, { 87.65, -36.1, 0.34, 0.24 }, { 88.55, -35.35, 0.55, 0.34 },      // motor ayağı, takım arabası, kriko, sehpalar, yatar tahta
		{ 62.0, -42.0, 1.6, 1.6 }, { 92.0, -62.0, 4.0, 4.0 }, { 68.0, -62.0, 8.4, 5.9 },                                                                                                                                                   // izleme istasyonu
		{ 106.0, 34.0, 0.35, 20.0 }, { 134.0, 34.0, 0.35, 20.0 }, { 109.4, 53.6, 3.65, 0.65 }, { 130.6, 53.6, 3.65, 0.65 }, { 107.8, 13.9, 1.95, 0.35 }, { 123.8, 13.9, 10.4, 0.35 }, { 111.6, 10.7, 2.0, 0.2 }, { 109.6, 12.3, 0.15, 1.8 }, { 113.6, 12.3, 0.15, 1.8 },      // Hangar B
		{ 118.7, 32.8, 1.55, 1.55 }, { 125.5, 36.35, 1.25, 2.95 }, { 116.6, 45.45, 1.35, 2.5 },                                                                                                                                                                          // bakımdaki araçlar
		{ 55.0, 137.0, 1.0, 1.8 }, { 97.7, 68.5, 1.0, 1.8 }, { 38.4, 50.0, 0.35, 1.55 }, { 39.3, 51.15, 0.22, 0.22 }, { 39.45, 48.05, 0.1, 0.1 },      // otobüs durağı
		{ 133.2, 37.6, 0.72, 1.2 }, { 133.4, 27.5, 0.42, 0.8 }, { 132.83, 27.15, 0.2, 0.2 }, { 133.5, 29.7, 0.3, 0.5 }, { 106.3, 46.0, 0.25, 0.45 },      // dolaplar, kahve köşesi, süpürge, hortum
		{ 131.9, 20.6, 0.7, 1.1 }, { 130.6, 25.0, 1.0, 1.5 }, { 126.1, 23.1, 0.6, 0.65 }, { 126.9, 21.7, 0.65, 0.65 }, { 133.1, 17.0, 0.35, 1.5 }, { 133.1, 32.0, 0.35, 1.5 }, { 133.1, 43.0, 0.35, 1.5 }, { 108.4, 37.0, 0.4, 0.3 }, { 107.6, 34.6, 0.45, 1.25 }, { 108.8, 38.6, 0.35, 0.35 }, { 108.1, 31.7, 0.55, 0.7 }, { 111.8, 29.4, 0.65, 0.7 }, { 109.0, 26.6, 0.95, 1.05 }, { 107.9, 22.7, 0.55, 1.6 }, { 107.8, 42.3, 0.5, 0.9 }, { 106.9, 48.0, 0.35, 1.5 }, { 131.8, 51.3, 0.6, 0.6 }, { 129.2, 50.0, 0.65, 0.7 },
		{ 103.8, 72.3, 0.95, 0.95 }, { 107.2, 72.1, 0.95, 0.95 }, { 110.4, 72.5, 0.95, 0.95 }, { 105.4, 75.5, 0.95, 0.95 }, { 108.9, 75.7, 0.95, 0.95 }, { 107.0, 78.5, 5.6, 0.6 }, { 112.9, 74.0, 0.6, 4.0 }, { 102.0, 74.4, 0.35, 0.9 }, { 102.1, 76.5, 0.35, 0.9 }, { 102.1, 70.45, 0.7, 0.3 }, { 111.85, 70.45, 0.7, 0.3 }, { 108.35, 90.0, 6.0, 0.75 }, { 110.2, 87.5, 0.95, 0.12 }, { 106.0, 87.4, 0.35, 0.35 }, { 115.3, 91.6, 0.15, 0.15 },      // mola bahçesi, renkli borular
		{ 95.0, 163.0, 0.55, 0.55 }, { 136.0, 136.0, 0.55, 0.55 }, { 105.2, 159.2, 2.45, 0.75 }, { 97.5, 140.0, 1.25, 1.05 }, { 94.5, 133.5, 0.42, 0.42 }, { 132.6, 141.6, 0.36, 0.62 }, { 132.9, 143.8, 0.36, 0.62 }, { 131.2, 137.4, 0.18, 0.92 }, { 131.3, 134.8, 0.18, 0.92 }, { 131.4, 132.2, 0.18, 0.92 }, { 112.4, 55.2, 0.16, 0.16 }, { 127.6, 55.2, 0.16, 0.16 },      // saha kiti: direkler, çekici, arabalar, bariyerler, dubalar
		{ 126.5, 159.5, 2.8, 2.8 }, { 123.1, 158.5, 0.9, 3.2 }, { 139.0, 158.0, 4.6, 3.2 }, { 99.0, 156.0, 0.6, 0.6 },                                                                                                                         // hava alanı
		{ 29.5, 62.0, 6.7, 9.2 }, { 62.0, 145.0, 5.3, 13.0 }, { 55.5, 158.3, 2.5, 0.9 }, { 137.0, 2.9, 0.35, 1.2 }, { 119.0, -4.4, 14.1, 0.14 }, { 62.2, 170.5, 1.9, 5.5 }, { 151.3, 100.8, 1.3, 3.05 }, { 151.3, 91.2, 1.3, 3.05 }, { 155.8, 96.0, 3.3, 7.6 }, { 147.9, 104.4, 2.1, 0.9 }, { 147.9, 87.6, 2.1, 0.9 }, { 59.0, 170.5, 0.9, 2.4 } };                                                                                                                      // postane, lojman, barikat
	const double Homes[] = { 84.0, 104.0, 124.0, 144.0 };
	/** Yoldaki çukurlar: Tools/a9_dv_yol.py, CUK. Tekerlek içine girince araç hızına göre sarsılır. */
	const FVector2D Pothole[] = { { 70.0, 123.0 }, { 88.4, 126.0 }, { 100.4, -22.0 }, { 60.0, -50.6 }, { 149.0, -12.0 }, { 54.6, 125.8 } };
	bool InPothole(const FVector& P) { for (const FVector2D& H : Pothole) { if (FVector2D::DistSquared(FVector2D(P.X, P.Y), H) < 0.55 * 0.55) { return true; } } return false; }
	bool InBlock(const FVector& L, double X, double Y, double HX, double HY, double Grow) { return FMath::Abs(L.X - X) < HX + Grow && FMath::Abs(L.Y - Y) < HY + Grow; }
	/** MAY'ın garajı: duvarlar ve eşya, garajın ekseninde (x sağa, y içeri). Tools/a9_mg_may_garaj.py -> kati.json. */
	const double MayWall[][4] = { { -3.25, -3.05, 0.00, 11.00 }, { 3.05, 3.25, 0.00, 11.00 }, { -3.25, 3.25, 10.80, 11.00 }, { -3.25, -2.58, 0.00, 0.20 }, { 2.58, 3.25, 0.00, 0.20 }, { 2.48, 3.35, -1.35, 0.25 }, { -3.35, -2.48, -1.35, 0.25 }, { 3.30, 4.00, 0.05, 0.78 }, { 3.25, 4.20, 1.70, 10.90 }, { -3.05, -2.25, 1.55, 4.35 }, { -3.05, -2.45, 4.55, 5.35 }, { 2.35, 3.05, 4.70, 6.20 }, { 2.25, 3.05, 7.10, 8.40 }, { 2.57, 3.05, 9.15, 10.55 }, { -3.05, -1.00, 9.80, 10.80 }, { -1.10, 0.05, 10.40, 10.80 }, { 2.30, 3.05, 0.75, 1.25 } };
	bool MayHits(const FVector& L, double Grow)
	{
		const double X = A9Base::MayX - L.X, Y = A9Base::MayY - L.Y;
		if (FMath::Abs(X) > 5.0 || Y < -2.5 || Y > 12.0) { return false; }
		for (const double (&B)[4] : MayWall) { if (X > B[0] - Grow && X < B[1] + Grow && Y > B[2] - Grow && Y < B[3] + Grow) { return true; } }
		return false;
	}
	bool Hits(const FVector& L, double Grow)
	{
		if (MayHits(L, Grow)) { return true; }
		if (A9Base::AtLamp(L.X, L.Y, Grow) || A9Cargo::Hits(L.X, L.Y, Grow) || A9Yard::Hits(L.X, L.Y, Grow) || A9Chain::Hits(L.X, L.Y, Grow) || A9Weld::Hits(L.X, L.Y, Grow)) { return true; }
		for (const FBlock& B : Solid) { if (InBlock(L, B.X, B.Y, B.HX, B.HY, Grow)) { return true; } }
		for (double Y : Homes) { if (InBlock(L, 32.2, Y, 4.1, 6.1, Grow) || InBlock(L, 30.0, Y + 8.6, 1.3, 2.7, Grow) || InBlock(L, 42.2, Y + 5.2, 0.12, 0.28, Grow)) { return true; } }
		for (double Y : Homes)                                                     // ev önleri: tarh, bisikletler, masa ya da çamaşır direkleri
		{
			if (InBlock(L, 36.72, Y - 3.8, 0.45, 1.75, Grow) || InBlock(L, 37.55, Y + 2.25, 0.30, 0.85, Grow)) { return true; }
			if (Y < 110.0 ? InBlock(L, 40.1, Y + 3.4, 0.95, 0.95, Grow) || InBlock(L, 37.75, Y + 3.75, 0.30, 0.60, Grow) : InBlock(L, 39.8, Y + 2.9, 0.35, 0.90, Grow) || InBlock(L, 40.2, Y - 5.4, 0.08, 0.08, Grow) || InBlock(L, 40.2, Y - 2.5, 0.08, 0.08, Grow)) { return true; }
		}
		return false;
	}
	bool InYard(const FVector& L) { return L.X >= 4.0 && L.X < (L.Y > 50.0 ? 172.0 : 135.6) && L.Y > -73.0 && L.Y < 193.0; }
	/** Göl kıyısı ve iskele: suya ancak ayak bileğine kadar girilir. */
	bool LakeWalk(const FVector& L) { return A9Base::ByLake(L.X, L.Y) && (A9Base::OnDock(L.X, L.Y) || A9Base::Shore(L.X, L.Y) > -0.7) && !InBlock(L, 66.55, -105.05, 0.05, 0.05, 0.42) && !InBlock(L, 66.35, -104.43, 0.18, 0.27, 0.12) && !InBlock(L, 54.9, -97.8, 0.10, 0.62, 0.25) && !InBlock(L, 64.55, -104.34, 1.50, 0.20, 0.12) && !InBlock(L, 66.40, -105.72, 0.22, 0.14, 0.10); }
	bool OnRoad(const FVector& L) { return (A9Base::InHome(L.X, L.Y) && A9Base::HomeRoadAt(L.X, L.Y)) || A9Base::InGarage(L.X, L.Y) || (FMath::Abs(L.X - A9Base::MayX) < 3.6 && L.Y > A9Base::MayY - 11.0 && L.Y < A9Base::MayY + 4.0) || (L.X > 74.0 && L.X < 94.0 && L.Y > -46.8 && L.Y < -44.0) || (L.Y > -2.9 && L.Y < 4.2) || (L.X > 43.6 && L.X < 50.9) || (L.X > 51.0 && L.X < 96.0 && L.Y > 46.0 && L.Y < 83.0) || (L.X > 50.0 && L.X < 122.5 && L.Y > 121.0 && L.Y < 134.0) || (L.X > 95.5 && L.X < 102.5 && L.Y > -52.5 && L.Y < 0.0) || FVector::Dist2D(L, FVector(128.3, 124.5, 0.0)) < 8.7 || (L.X > 50.0 && L.X < 96.0 && L.Y > -52.0 && L.Y < -46.5) || FVector::Dist2D(L, FVector(47.25, 184.0, 0.0)) < 10.6 || (L.X > 103.0 && L.X < 172.0 && L.Y > 55.0 && L.Y < 90.0); }
	const FVector AlarmPost(5.0, -20.62, 28.56);       // güverte korkuluğunun önünde
	TAutoConsoleVariable<float> CVarDash(TEXT("a9.Gosterge"), 420.f, TEXT("Araçta gösterge lambasının ışık şiddeti; pozlamaya göre ayarlıdır."));
	TAutoConsoleVariable<float> CVarBeam(TEXT("a9.Far"), 1.8e7f, TEXT("Araç farının ışık şiddeti. Üssün pozlaması gündüze göre sabittir; gerçek 12.000 kandela bu pozlamada görünmez, değer göze göre ayarlıdır."));
	TAutoConsoleVariable<int32> CVarWalk(TEXT("a9.RampaYuruyus"), 1, TEXT("Seferden önce rampada yürüyüş: 0 kapalı, 1 açık."));
	FVector Out(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }
	FVector2D ToArm(const FVector& P) { const FVector2D D = FVector2D(P.X, P.Y) - ArmP; return FVector2D(FVector2D::DotProduct(D, ArmU), FVector2D::DotProduct(D, ArmN)); }
	bool InCage(const FVector& P) { return In(P, CageX - 0.78, CageX + 0.78, CageY - 0.78, CageY + 0.78); }
	/** Lift: -2 tünelde, -1 aşağıda, 0 yolda, 1 yukarıda. */
	bool Allowed(const FVector& P, int32 Lift)
	{
		if (Lift < -1 && A9Base::Indoors()) { const FVector L = ToTunnel(P); return A9Base::IndoorFree(L.X, L.Y, 0.28); }
		if (Lift < -1) { const FVector L = ToTunnel(P); return
			// Brifing odası: masa, koltuk ve dosya dolabı yolu keser; kapıdan geçilir.
			In(L, -58.1, -52.6, -0.85, 1.42) || In(L, -58.1, -53.5, -1.4, -0.8) || In(L, -58.1, -56.55, 1.4, 3.4) || In(L, -53.95, -52.6, 1.4, 3.4) || In(L, -56.6, -55.85, 1.4, 1.95) || In(L, -54.95, -53.9, 1.4, 1.95) || In(L, -53.0, -51.2, 0.86, 1.36) ||
			(In(L, -51.6, -34.7, -0.1, 2.3) && !In(L, -41.5, -39.7, 1.95, 2.4)) || In(L, -34.8, -33.0, 0.86, 1.36) || In(L, -33.2, -0.2, -1.22, 3.62) || In(L, -0.3, 13.0, -1.6, 3.25) || ((In(L, 1.0, 4.5, -2.2, 3.9) || ((InYard(L) || LakeWalk(L) || (A9Base::InField(L.X, L.Y) && A9Base::FieldFree(L.X, L.Y, 0.25)) || (A9Base::InSilo(L.X, L.Y) && A9Base::SiloFree(L.X, L.Y, 0.30)) || (A9Base::InTrail(L.X, L.Y) && A9Base::TrailFree(L.X, L.Y, 0.30)) || (A9Base::InRail(L.X, L.Y) && A9Base::RailFree(L.X, L.Y, 0.30)) || (A9Base::InHome(L.X, L.Y) && A9Base::HomeFree(L.X, L.Y, 0.30))) && !Hits(L, 0.28) && !A9Base::HitsCar(L, 0.28))) && !InAnyRide(L, 0.42)); }
		if (InCage(P)) { return true; }
		if (Lift < 0) { return In(P, -9.9, 10.8, -20.5, -18.7) || In(P, -2.9, 3.1, -18.8, -17.5) || In(P, 9.0, 10.8, -20.5, -11.4) || In(P, 10.5, CageX, CageY - 0.8, CageY + 0.8); }
		if (Lift > 0)
		{
			// Sahanlık ile kol arasındaki kapı: iki alan 5 cm ayrıktı, yüksek kare hızında adım o aralığı aşamıyor ve oyuncu görünmez duvara çarpıyordu (25 Aralık 2026).
			if (In(P, CageX - 0.95, CageX + 0.95, CageY, -9.0) || In(P, 12.75, 14.35, -9.1, -8.35)) { return true; }
			const FVector2D A = ToArm(P);
			return (A.X > -0.6 && A.X < 9.7 && FMath::Abs(A.Y) < 0.58) || (A.X > 9.3 && A.X < 10.2 && FMath::Abs(A.Y) < 0.40) || (A.X > 9.8 && A.X < 17.2 && A.Y * HatchSide > -0.95 && A.Y * HatchSide < 1.12);
		}
		return false;
	}
}

FVector& A9Base::CarAt() { return VanAt; }
double& A9Base::CarYaw() { return VanYaw; }
FVector A9Base::MayAt() { return RideAt[May]; }
FVector A9Base::RidePlace(int32 i, double* Yaw) { if (Yaw) { *Yaw = RideYaw[i]; } return RideAt[i]; }
void A9Base::MoveRide(int32 i, const FVector& At, double Yaw) { RideAt[i] = At; RideYaw[i] = Yaw; }
double A9Base::RideSolid(const FVector& L, double Grow, int32 Skip) { return InAnyRide(L, Grow, Skip) ? 1.0 : 0.0; }
const TArray<TPair<FVector2D, FVector2D>>& A9Base::MayWalls() { static const TArray<TPair<FVector2D, FVector2D>> W = []() { TArray<TPair<FVector2D, FVector2D>> L; for (const double (&B)[4] : MayWall) { L.Emplace(FVector2D(B[0], B[2]), FVector2D(B[1], B[3])); } return L; }(); return W; }
double A9Base::MayFacing() { return RideYaw[May]; }
bool A9Base::InMayGarage(double X, double Y) { if (DepotRoof(X, Y)) { return true; } return FMath::Abs(X - MayX) < 3.25 && Y > MayY - 11.0 && Y < MayY + 0.1; }
bool A9Base::InGarage(double X, double Y) { return FMath::Abs(X - GarageX) < 9.6 && FMath::Abs(Y - GarageY) < 5.75; }
bool A9Base::WalkOpen(double X, double Y) { return Allowed(FromTunnel(FVector(X, Y, 0.0)), -2) && (Indoors() || !Walled(X, Y, 0.22)); }
FVector A9Base::ToBase(const FVector& P) { return ToTunnel(P); }
FVector A9Base::FromBase(const FVector& L) { return FromTunnel(L); }

void A9Base::PadWay(const FVector& P, int32 Lift, TArray<FVector>& Way)
{
	auto ArmAt = [](double S, double A) { return FVector(ArmP.X + ArmU.X * S + ArmN.X * A, ArmP.Y + ArmU.Y * S + ArmN.Y * A, 0.0); };
	if (Lift < 0)
	{
		if (InCage(P)) { return; }
		if (P.X < 8.9) { Way.Add(FVector(9.9, -19.6, 0.0)); }
		if (P.X < 10.4 && P.Y < -12.8) { Way.Add(FVector(10.0, -12.2, 0.0)); }
		Way.Add(FVector(CageX, CageY, 0.0));
		return;
	}
	const double S = ToArm(P).X;
	if (P.Y < -9.3 && P.X > 11.0) { Way.Add(FVector(CageX, -9.0, 0.0)); }
	if (S < 1.2 || Way.Num()) { Way.Add(ArmAt(1.6, 0.0)); }
	if (S < 9.6 || Way.Num()) { Way.Add(ArmAt(9.9, 0.0)); }
	if (S < HatchS - 0.5 || Way.Num()) { Way.Add(ArmAt(HatchS, 0.0)); }
	Way.Add(ArmAt(HatchS, HatchSide * 1.0));
}

/** Sınama: asansörden kapsülün kapağına kesintisiz yol var mı? 5 mm'lik adımla yürünür (kare hızından bağımsız). Boşsa açık, değilse kesildiği yer. */
FString A9Base::ArmPathGap()
{
	auto ArmAt = [](double S, double A) { return FVector(ArmP.X + ArmU.X * S + ArmN.X * A, ArmP.Y + ArmU.Y * S + ArmN.Y * A, 0.0); };
	const FVector Way[] = { FVector(CageX, CageY, 0.0), FVector(CageX, -9.2, 0.0), ArmAt(1.6, 0.0), ArmAt(9.9, 0.0), ArmAt(HatchS, 0.0), ArmAt(HatchS, HatchSide * 1.0) };
	for (int32 i = 0; i + 1 < UE_ARRAY_COUNT(Way); ++i)
	{
		const FVector D = Way[i + 1] - Way[i];
		const int32 N = FMath::CeilToInt32(D.Size() / 0.005);
		for (int32 k = 0; k <= N; ++k) { const FVector P = Way[i] + D * (static_cast<double>(k) / N); if (!Allowed(P, 1)) { return FString::Printf(TEXT("parca %d, yer %.2f %.2f"), i, P.X, P.Y); } }
	}
	return FString();
}

namespace
{
	/** Yürünebilir alanın taşkın taraması: Lift düzeyinde, dikdörtgende, From'dan başlayarak Step'lik adımla ulaşılan hücreler. */
	struct FWalkFlood
	{
		double X0, Y0, Step; int32 W, H, Lift; bool bTunnel;
		TArray<uint8> Cell;      // 0 kapalı, 1 açık, 2 ulaşıldı
		bool Open(double X, double Y) const { const FVector L(X, Y, 0.0); return Allowed(bTunnel ? FromTunnel(L) : L, Lift); }
		int32 At(double X, double Y) const { const int32 I = FMath::RoundToInt32((X - X0) / Step), J = FMath::RoundToInt32((Y - Y0) / Step); return I < 0 || J < 0 || I >= W || J >= H ? INDEX_NONE : J * W + I; }
		FWalkFlood(int32 InLift, bool bInTunnel, double A, double B, double C, double D, double InStep) : X0(A), Y0(C), Step(InStep), W(FMath::CeilToInt32((B - A) / InStep) + 1), H(FMath::CeilToInt32((D - C) / InStep) + 1), Lift(InLift), bTunnel(bInTunnel)
		{
			Cell.SetNumZeroed(W * H);
			ParallelFor(H, [this](int32 J) { for (int32 I = 0; I < W; ++I) { Cell[J * W + I] = Open(X0 + I * Step, Y0 + J * Step) ? 1 : 0; } });
		}
		void Fill(double X, double Y)
		{
			TArray<int32> Q; const int32 S = At(X, Y);
			if (S == INDEX_NONE || Cell[S] != 1) { return; }
			Cell[S] = 2; Q.Add(S);
			while (Q.Num())
			{
				const int32 K = Q.Pop(EAllowShrinking::No), I = K % W, J = K / W;
				const int32 N[4] = { I > 0 ? K - 1 : -1, I < W - 1 ? K + 1 : -1, J > 0 ? K - W : -1, J < H - 1 ? K + W : -1 };
				for (int32 M : N) { if (M >= 0 && Cell[M] == 1) { Cell[M] = 2; Q.Add(M); } }
			}
		}
		/** Hedefin R çevresinde ulaşılmış hücre var mı? */
		bool Reached(double X, double Y, double R) const
		{
			const int32 N = FMath::CeilToInt32(R / Step);
			for (int32 J = -N; J <= N; ++J) { for (int32 I = -N; I <= N; ++I) { const int32 K = At(X + I * Step, Y + J * Step); if (K != INDEX_NONE && Cell[K] == 2) { return true; } } }
			return false;
		}
		/** Ulaşılamayan açık alanlar (m2'den büyük olanların sayısı ve en büyüğünün yeri). */
		FString Islands(double Least)
		{
			FString R; int32 Count = 0;
			for (int32 K = 0; K < Cell.Num(); ++K)
			{
				if (Cell[K] != 1) { continue; }
				TArray<int32> Q; Q.Add(K); Cell[K] = 3; int32 Size = 0; double Sx = 0.0, Sy = 0.0;
				while (Q.Num())
				{
					const int32 C = Q.Pop(EAllowShrinking::No), I = C % W, J = C / W; ++Size; Sx += I; Sy += J;
					const int32 N[4] = { I > 0 ? C - 1 : -1, I < W - 1 ? C + 1 : -1, J > 0 ? C - W : -1, J < H - 1 ? C + W : -1 };
					for (int32 M : N) { if (M >= 0 && Cell[M] == 1) { Cell[M] = 3; Q.Add(M); } }
				}
				if (Size * Step * Step > Least) { ++Count; R += FString::Printf(TEXT("[%.1f %.1f: %.1f m2] "), X0 + Sx / Size * Step, Y0 + Sy / Size * Step, Size * Step * Step); }
			}
			return Count ? FString::Printf(TEXT("%d kopuk alan "), Count) + R : FString();
		}
	};
}

/** Sınama: üssün yürünen her yeri birbirine bağlı mı? 2 cm (dar yerler) ve 15 cm (açık alan). Boş dönerse hepsi bağlı. */
FString A9Base::WalkGaps()
{
	FString Out0;
	auto Note = [&Out0](const TCHAR* Where, const FString& T) { if (!T.IsEmpty()) { Out0 += FString(Where) + TEXT(": ") + T + TEXT(" | "); } };
	{ FWalkFlood F(-1, false, -11.0, 15.0, -21.5, -10.0, 0.02); F.Fill(CageX, CageY); Note(TEXT("rampa güvertesi"), F.Islands(0.05)); }
	{ FWalkFlood F(1, false, -4.0, 17.0, -13.5, -1.0, 0.02); F.Fill(CageX, CageY); Note(TEXT("kol"), F.Islands(0.05)); }
	{ FWalkFlood F(-2, true, -59.0, 6.0, -3.0, 5.0, 0.02); F.Fill(-20.0, 1.0); Note(TEXT("tünel"), F.Islands(0.05)); }
	{
		FWalkFlood F(-2, true, 1.0, 172.0, -73.0, 193.0, 0.15); F.Fill(HangarStart.X, HangarStart.Y);
		struct FSpot { const TCHAR* N; double X, Y; };
		const FSpot Spots[] = { { TEXT("tünel ağzı"), 3.0, 1.0 }, { TEXT("minibüs"), VanPark.X, VanPark.Y }, { TEXT("tanker"), RidePark[1].X, RidePark[1].Y }, { TEXT("kamyonet"), RidePark[3].X, RidePark[3].Y }, { TEXT("hangar kapısı"), 121.0, 56.0 }, { TEXT("görev kontrol"), 57.0, 104.0 }, { TEXT("hava alanı"), 130.0, 150.0 }, { TEXT("basın yeri"), 70.0, -12.0 }, { TEXT("garaj"), 82.0, -35.6 }, { TEXT("garajın koltuğu"), 91.6, -38.4 }, { TEXT("ev 1"), 38.0, 84.0 }, { TEXT("ev 4"), 38.0, 144.0 } };
		for (const FSpot& S : Spots) { if (!F.Reached(S.X, S.Y, 3.2)) { Note(S.N, TEXT("ULAŞILAMIYOR")); } }
		Note(TEXT("açık alan"), F.Islands(1.5));
	}
	return Out0;
}

double A9Base::PotholeDepth(double X, double Y)
{
	for (const FVector2D& H : Pothole) { const double R = FMath::Square((X - H.X) / 0.55) + FMath::Square((Y - H.Y) / 0.55); if (R < 1.0) { return -0.050 * (1.0 - R * R * R); } }
	return 0.0;
}

/**
 * Motor sesi: Tools/a9_motor_ses.c silindirleri tek tek hesaplar (yanma, egzoz borusu, susturucu, emme, blok, supaplar). Dört devirde yük altında ve gaz kesikken
 * birer döngü vardır; hepsi 48 motor çevrimi sürer ve birlikte başlar, bu yüzden aynı çevrim hızında çalınıp devre ve gaza göre birbirine karışır.
 * 0 minibüs (sıra altı), 1 tanker (V8), 2 vinç (altı silindirli dizel).
 */
namespace { constexpr float MotorRpm[7][4] = { { 700.f, 1300.f, 2200.f, 3400.f }, { 600.f, 1150.f, 2000.f, 3000.f }, { 600.f, 1000.f, 1500.f, 2100.f }, { 620.f, 1250.f, 2100.f, 3200.f }, { 650.f, 1100.f, 1650.f, 2200.f }, { 850.f, 1700.f, 2900.f, 4500.f }, { 550.f, 1050.f, 1650.f, 2300.f } }; }   // 3: kamyonetin V8 motoru (Tools/a9_v8_ses.py)

/** Öz test: park yerindeki her araç hiçbir şeye değmez ve üç metre ileri gidebilir. (Kamyonet bir kez duvara değerek park edilmişti ve kıpırdamıyordu.) */
int32 A9Base::RideBy(double X, double Y, double Reach, FVector& Cap)
{
	int32 Best = -1;
	for (int32 i = 0; i < RideN; ++i)
	{
		const FVector V = InRideFrame(i, FVector(X, Y, 0.0));
		// Deponun ağzı: pompaya bakan yanda, arka dingilin biraz önünde.
		const FVector C(FMath::Clamp(V.X, -Rides[i].Base * 0.95, -Rides[i].Base * 0.55), (V.Y > 0.0 ? 1.0 : -1.0) * (Rides[i].Half + 0.02), i == 0 || i == 3 ? 0.86 : 1.02);
		const double D = FVector2D::Distance(FVector2D(V), FVector2D(C));
		if (D < Reach) { Reach = D; Best = i; const FVector P = RideAt[i] + FRotator(0.0, RideYaw[i], 0.0).RotateVector(C); Cap = FVector(P.X, P.Y, C.Z + LandUp(P.X, P.Y)); }
	}
	return Best;
}

/** Araç tablosu yeni açık dünyaya da hizmet eder (Florida/A9Car.h). */
bool A9Base::RideData(int32 i, FA9RideData& Out)
{
	if (i < 0 || i >= RideN) { return false; }
	const FRideSpec& R = Rides[i];
	Out.Mesh = FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + R.Mesh; Out.Base = R.Base; Out.Mass = R.Mass; Out.Power = R.Power; for (int32 k = 0; k < 4; ++k) { Out.Pull[k] = R.Pull[k]; }
	Out.Drag = R.Drag; Out.Grip = R.Grip; Out.Lock = R.Lock; Out.Nose = R.Nose; Out.Tail = R.Tail; Out.Half = R.Half; Out.Eye = R.Eye; Out.Door = R.Door;
	Out.Shift = RideShift[i]; Out.Gearing = RideGearing[i]; Out.Low = RideLow[i]; Out.High = RideHigh[i]; Out.Motor = RideMotor[i]; Out.bAir = RideAir[i];
	Out.Cab[0] = R.Cab; Out.Cab[1] = R.Wheel; Out.Cab[2] = R.Lever; Out.CabAt[1] = R.WheelAt; Out.CabAt[2] = R.LeverAt; Out.Rake = RideRake[i]; Out.Dash = RideDash[i]; Out.Top = R.Top;
	for (int32 k = 0; k < 5; ++k) { Out.Dial[k] = static_cast<int32>(R.Dial[k]); Out.DialAt[k] = R.DialAt[k]; Out.DialSize[k] = R.DialSize[k]; Out.Sweep[k] = R.Sweep[k]; }
	return true;
}

double A9Base::RideTank(int32 i, double Add, double* Full) { if (i < 0 || i >= RideN) { return 0.0; } if (Full) { *Full = TankFull[i]; } return Tank[i] = FMath::Clamp(Tank[i] + Add, 0.0, TankFull[i]); }

FString A9Base::StuckRides()
{
	FString Bad;
	for (int32 i = 0; i < RideN; ++i)
	{
		const FRideSpec& R = Rides[i];
		bool bHit = false;
		for (double Go = 0.0; Go <= 3.0; Go += 0.5)
		{
			for (const FVector2D& K : { FVector2D(R.Nose, R.Half), FVector2D(R.Nose, -R.Half), FVector2D(R.Nose, 0.0), FVector2D((R.Nose - R.Tail) * 0.5, R.Half), FVector2D((R.Nose - R.Tail) * 0.5, -R.Half), FVector2D(-R.Tail, R.Half), FVector2D(-R.Tail, -R.Half), FVector2D(-R.Tail, 0.0) })
			{
				const FVector P = RidePark[i] + FRotator(0.0, RideParkYaw[i], 0.0).RotateVector(FVector(K.X + Go, K.Y, 0.0));
				if (bHit) { continue; }
				// Sınır yalnız üs içinde InYard'dır; çiftlik ve kasaba kendi yürüme haritasını kullanır.
				const bool bBase = InYard(RidePark[i]), bEdge = bBase && !InYard(P), bCar = HitsCar(P, 0.0);
				bHit = bEdge || bCar || Hits(P, 0.0);
				if (bHit) { Bad += FString::Printf(TEXT("%.1f m, %.1f %.1f %s "), Go, P.X, P.Y, bEdge ? TEXT("sinir") : bCar ? TEXT("araba") : TEXT("engel")); }
			}
		}
		if (bHit) { Bad += FString::Printf(TEXT("%s "), R.Mesh); }
	}
	return Bad;
}

FVector A9Base::VanSpot() { return VanAt; }

void AA9ExpeditionController::StartMotor(int32 Which)
{
	StopMotor(false);
	MotorKind = Which; MotorLoad = 0.f;
	for (int32 i = 0; i < 8; ++i) { Motor[i] = AddLoop(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M%d_%d_%s"), Which, i / 2, i % 2 ? TEXT("Y") : TEXT("B"))); }
	Motor[8] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yol"));
	PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M%d_Mars"), Which), 1.f);
}

void AA9ExpeditionController::StopMotor(bool bRunDown)
{
	if (bRunDown && Motor[0]) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M%d_Dur"), MotorKind), 1.f); }
	for (TObjectPtr<UAudioComponent>& C : Motor) { if (C) { C->Stop(); C->DestroyComponent(); C = nullptr; } }
	if (CarSet) { CarSet->SetOn(false); }
	for (TObjectPtr<UAudioComponent>& C : RoadLoop) { if (C) { C->Stop(); C->DestroyComponent(); C = nullptr; } }
}

/** Aracın kapısı: kol, sac, sonra kapanış. Tools/a9_arac_ses.py; 0 minibüs, 1 tanker, 2 otobüs. */
void AA9ExpeditionController::DoorSound()
{
	const int32 Kind = RideVoice[RideNow];
	if (Kind == 5)
	{
		const bool bWasOpen = A9Base::MayDoorOpen();
		if (!bWasOpen) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_KapiAc"), 0.8f); }
		FTimerHandle Close;
		GetWorldTimerManager().SetTimer(Close, FTimerDelegate::CreateWeakLambda(this, [this]() { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_KapiKapa"), 0.95f); }), bWasOpen ? 0.45f : 0.95f, false);
		return;
	}
	if (Kind == 3) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_2"), 0.35f, 0.8f); return; }      // yaylı oturak
	PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_KapiAc_%d"), Kind == 4 ? 0 : Kind), 0.7f);
	FTimerHandle Shut;
	GetWorldTimerManager().SetTimer(Shut, FTimerDelegate::CreateWeakLambda(this, [this, Kind]() { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_KapiKapa_%d"), Kind == 4 ? 0 : Kind), 0.9f); }), 0.78f, false);
}

/**
 * Motor dışındaki araç sesleri, hepsi sürüşün o anki değerlerinden: zemin (asfalt, toprak, ıslak), fren, tutunmanın sınırındaki lastik, düz dişli birinci ve geri vitesin uğultusu, gevşek parçalar.
 * Slip: yanal ivme / lastiğin tuttuğu ivme.
 */
void AA9ExpeditionController::TickRoadSound(float V, float Brake, float Slip, bool bHand, bool bRoad, float Rough, float Load, float Dt)
{
	if (!Motor[0]) { return; }
	static const TCHAR* const Names[] = { TEXT("Asfalt"), TEXT("Toprak"), TEXT("Islak"), TEXT("Fren"), TEXT("Lastik"), TEXT("Disli"), TEXT("Tikirti") };
	static_assert(UE_ARRAY_COUNT(Names) == RoadLoops, "ses sayısı");
	if (!RoadLoop[0]) { for (int32 i = 0; i < RoadLoops; ++i) { RoadLoop[i] = AddLoop(*(FString(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_")) + Names[i])); RoadLevel[i] = 0.f; } }
	const float Roll = FMath::Clamp(V / 13.f, 0.f, 1.2f);
	const bool bWet = RainLoop && RainLoop->VolumeMultiplier > 0.03f;
	const float Slide = bRoad ? FMath::Max(FMath::Clamp((Slip - 0.80f) / 0.20f, 0.f, 1.f) * FMath::Clamp((V - 3.5f) / 3.f, 0.f, 1.f), bHand ? FMath::Clamp((V - 2.f) / 3.f, 0.f, 1.f) : 0.f) : 0.f;
	const float Whine = DriveGear < 0 ? 0.34f : (DriveGear == 1 ? 0.16f : (DriveGear == 2 ? 0.07f : 0.03f));
	const float Want[RoadLoops] = {
		bRoad ? FMath::Pow(Roll, 1.2f) * (bWet ? 0.30f : 0.55f) : 0.f,
		bRoad ? 0.f : FMath::Pow(Roll, 0.8f) * 0.95f,
		bRoad && bWet ? FMath::Pow(Roll, 0.9f) * 0.75f : 0.f,
		Brake * FMath::SmoothStep(0.3f, 2.2f, V) * (1.f - 0.55f * FMath::Min(Roll, 1.f)) * (bWet ? 0.22f : 0.36f),
		Slide * (bWet ? 0.25f : 0.60f),
		Whine * FMath::Clamp(V / 2.f, 0.f, 1.f) * (0.45f + 0.55f * Load),
		FMath::Clamp(Rough * 0.55f + 0.02f, 0.f, 0.6f) * FMath::Clamp(V, 0.f, 1.f) };
	const float Pitch[RoadLoops] = { 0.80f + 0.35f * Roll, 0.75f + 0.45f * Roll, 0.85f + 0.25f * Roll, 0.86f + 0.10f * FMath::Min(V / 5.f, 1.f), 0.90f + 0.14f * Slide, FMath::Clamp(V * (DriveGear < 0 ? 0.42f : (DriveGear == 1 ? 0.30f : 0.17f)), 0.2f, 2.5f), 0.92f + 0.12f * Roll };
	for (int32 i = 0; i < RoadLoops; ++i)
	{
		if (!RoadLoop[i]) { continue; }
		RoadLevel[i] = FMath::FInterpTo(RoadLevel[i], Want[i], Dt, Want[i] > RoadLevel[i] ? 9.f : 6.f);
		RoadLoop[i]->SetVolumeMultiplier(FMath::Max(RoadLevel[i], 0.001f));
		RoadLoop[i]->SetPitchMultiplier(Pitch[i]);
	}
}

/**
 * Soğuyan metal. Egzozun sıcaklığı motor çalışırken yüke göre yükselir, kapanınca Newton soğumasıyla düşer. Büzülen parçalar aniden kayar:
 * tıkların sıklığı soğuma hızıyla orantılıdır (Poisson). Çok sürülen araç uzun, az sürülen kısa tıklar. MAY'ınki en belirgindir.
 */
void AA9ExpeditionController::TickCooling(float Dt)
{
	const bool bRun = bDriving && DriveStart > 1.1f && Tank[RideNow] > 0.0;
	const FVector Me = bDriving ? VanAt : ToTunnel(WalkAt);
	for (int32 i = 0; i < RideN; ++i)
	{
		const bool bThis = bRun && i == RideNow;
		const float Was = MetalHeat[i], Want = bThis ? 170.f + 390.f * MotorLoad : 0.f;
		MetalHeat[i] += (Want - Was) * FMath::Min(Dt / (bThis ? 70.f : i == May && A9Base::MayHoodOpen() ? 105.f : 165.f), 1.f);
		if (bThis || MetalHeat[i] < 6.f || !bWalk || WhichRoom() >= 0) { continue; }
		const double Far = FVector::Dist2D(Me, bDriving && i == RideNow ? VanAt : RideAt[i] + FRotator(0.0, RideYaw[i], 0.0).RotateVector(FVector(-0.4, 0.0, 0.0)));
		if (Far > 16.0) { continue; }
		const float Rate = (Was - MetalHeat[i]) / FMath::Max(Dt, 0.0001f) * (i == May ? 0.85f : 0.45f);
		if (FMath::FRand() > Rate * Dt) { continue; }
		const float Loud = static_cast<float>((i == May ? (A9Base::MayHoodOpen() ? 0.85 : 0.62) : 0.40) / (1.0 + Far * Far / 14.0)) * FMath::FRandRange(0.45f, 1.f);
		const FString Tick = FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Tik_%d"), FMath::RandRange(1, 8));
		const float Tone = FMath::FRandRange(0.88f, 1.10f);
		PlayOne(*Tick, Loud, Tone);
		if (A9Base::InMayGarage(Me.X, Me.Y))      // beton duvarlar: 6 m karşıdan 35 ms sonra döner
		{
			FTimerHandle Back;
			GetWorldTimerManager().SetTimer(Back, FTimerDelegate::CreateWeakLambda(this, [this, Tick, Loud, Tone]() { PlayOne(*Tick, Loud * 0.30f, Tone * 0.985f); }), 0.037f, false);
		}
		++CoolTicks;
	}
}

/**
 * Tankın içindeki sıvı. Serbest yüzeyin ilk kipi: w² = g·pi/L · tanh(pi·h/L). Dalgakıran perdeler tankı 2,2 m'lik bölmelere ayırır, sıvı 0,75 m derindir.
 * Ses de aynı salınımdan çıkar: dalga büyüdükçe duyulur, araç durduktan sonra kendi kendine söner.
 */
void AA9ExpeditionController::TickMay(float Dt)
{
	static const double W2 = 9.81 * UE_DOUBLE_PI / 2.2 * FMath::Tanh(UE_DOUBLE_PI * 0.75 / 2.2);
	const bool bIn = bDriving && RideNow >= May;
	if (!bIn) { MayAcc = 0.0; }
	for (float Left = FMath::Min(Dt, 0.1f); Left > 0.f; Left -= 0.01f)
	{
		const double H = FMath::Min(Left, 0.01f);
		MaySloshV += (-W2 * MaySlosh - 2.0 * 0.055 * FMath::Sqrt(W2) * MaySloshV - W2 * 0.9 * MayAcc) * H;
		MaySlosh += MaySloshV * H;
	}
	const double Swing = FMath::Sqrt(MaySlosh * MaySlosh + MaySloshV * MaySloshV / W2);
	const FVector Me = bDriving ? VanAt : ToTunnel(WalkAt);
	const double Far = bIn ? 0.0 : FVector::Dist2D(Me, RideAt[May]);
	const float Near = !bWalk || WhichRoom() >= 0 ? 0.f : bIn ? 0.55f : static_cast<float>(1.0 / (1.0 + Far * Far / 30.0));
	const float Want[2] = { static_cast<float>(FMath::Clamp((Swing - 0.25) / 2.2, 0.0, 1.0)) * Near, bIn && bMayPump && DriveRpm > 350.0 ? 0.42f : 0.f };
	static const TCHAR* const Name[2] = { TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Calkanti"), TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Dolum") };
	for (int32 i = 0; i < 2; ++i)
	{
		if (Want[i] > 0.01f && !MayLoop[i]) { MayLoop[i] = AddLoop(Name[i]); }
		if (!MayLoop[i]) { continue; }
		MayLoop[i]->SetVolumeMultiplier(FMath::Max(Want[i], 0.001f));
		if (i == 1) { MayLoop[i]->SetPitchMultiplier(static_cast<float>(FMath::Clamp(DriveRpm / 750.0, 0.7, 2.0))); }
		if (Want[i] <= 0.f && Swing < 0.05 && !bIn) { MayLoop[i]->Stop(); MayLoop[i]->DestroyComponent(); MayLoop[i] = nullptr; }
	}
}

/** Marştan sonra motor bir an yükselir, sonra rölantiye oturur; marş kaydındaki eğrinin aynısı. */
double AA9ExpeditionController::MotorIdle(float Since) const
{
	const double U = (Since - 1.05 - 0.42) / 0.34;
	return MotorRpm[MotorKind][0] * (1.0 + 0.95 * FMath::Exp(-U * U));
}

void AA9ExpeditionController::TickMotor(float Since, float Rpm, float Load, float Speed, bool bRoad, float Dt)
{
	if (!Motor[0]) { return; }
	MotorLoad = FMath::FInterpTo(MotorLoad, FMath::Clamp(Load, 0.f, 1.f), Dt, 9.f);
	// Soğuk dizel düzensiz döner: ısındıkça rölanti oturur (EngineHeat 0,12 soğuk, 0,5 sıcak).
	if (MotorKind == 6) { const float Cold = FMath::Clamp((0.5f - EngineHeat) / 0.38f, 0.f, 1.f), T = GetWorld()->GetTimeSeconds(); Rpm *= 1.f + Cold * FMath::Clamp((1100.f - Rpm) / 500.f, 0.f, 1.f) * (0.055f * FMath::PerlinNoise1D(T * 1.9f) + 0.035f * FMath::PerlinNoise1D(T * 6.3f)); }
	const float (&At)[4] = MotorRpm[MotorKind];
	int32 K = 0;
	while (K < 2 && Rpm > At[K + 1]) { ++K; }
	const float Mix = FMath::Clamp((Rpm - At[K]) / (At[K + 1] - At[K]), 0.f, 1.f), In = FMath::SmoothStep(1.7f, 2.3f, Since);
	for (int32 i = 0; i < 8; ++i)
	{
		const float Station = i / 2 == K ? 1.f - Mix : (i / 2 == K + 1 ? Mix : 0.f);
		Motor[i]->SetPitchMultiplier(FMath::Clamp(Rpm / At[i / 2], 0.15f, 6.f));   // duyulmayan döngüler de aynı çevrimde kalır
		Motor[i]->SetVolumeMultiplier(FMath::Max(In * Station * (i % 2 ? MotorLoad : 1.f - MotorLoad), 0.001f));
	}
	const float Roll = FMath::Clamp(Speed / 18.f, 0.f, 1.f);
	Motor[8]->SetPitchMultiplier(0.75f + 0.45f * Roll);
	Motor[8]->SetVolumeMultiplier(FMath::Max(FMath::Pow(Roll, 1.3f) * (bRoad ? 1.f : 1.5f), 0.001f));
}

/**
 * Aracı oyuncu sürer; sayılar Rides tablosundadır (aşağıdakiler minibüsün). Bisiklet modeli: ön teker açısı ve dingil arası (2,67 m) dönüşü verir; yanal ivme lastiğin tuttuğu 4,5 m/s2 ile sınırlıdır.
 * 1900 kg, 75 kW, üç ileri bir geri vites; debriyajı oyun basar. Hava direnci 0,87 v2, yuvarlanma asfaltta 0,015, çimende 0,07.
 */
/** Kapıya yaklaşınca kabinin modeli ve dokuları okunur: binildiğinde takılma ve bulanık göğüs olmaz. */
void AA9ExpeditionController::WarmCab(int32 Which)
{
	if (Which < 0 || Which >= RideCount || CabWarm == Which) { return; }
	CabWarm = Which; CabKept.Reset();
	for (const TCHAR* Part : { Rides[Which].Cab, Rides[Which].Wheel, Rides[Which].Lever })
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_%s.SM_DV_%s"), Part, Part), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { continue; }
		CabKept.Add(M);
		for (const FStaticMaterial& S : M->GetStaticMaterials()) { if (S.MaterialInterface) { S.MaterialInterface->SetForceMipLevelsToBeResident(false, false, 40.f, 0, true); } }
	}
}

void AA9ExpeditionController::EnterVan(int32 Which)
{
	CabWarm = -1; WarmCab(Which);
	if (bDriving || Which < 0 || Which >= RideCount || !RideMesh[Which]) { return; }
	RideNow = Which; Van = RideMesh[Which]; VanAt = RideAt[Which]; VanYaw = RideYaw[Which];
	bDriving = true; DriveV = DriveSteer = DriveGas = 0.0; DriveGear = 1; DriveShift = 0.f; DriveStart = -1.25f; DriveAcc = 0.0; bWasHand = bWasBrake = false;      // önce kapı kapanır, sonra marş
	WalkSpeed = FVector::ZeroVector; WalkYaw = 0.f; WalkPitch = -7.f;
	const FRideSpec& R = Rides[Which];
	for (int32 i = 0; i < 8; ++i)
	{
		if (Cab[i]) { continue; }
		const TCHAR* const Part = i == 0 ? R.Cab : (i == 1 ? R.Wheel : (i == 2 ? R.Lever : TEXT("Ibre")));
		const FVector At = i == 0 ? FVector::ZeroVector : (i == 1 ? R.WheelAt : (i == 2 ? R.LeverAt : R.DialAt[i - 3]));
		Cab[i] = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_")) + Part, Van, FTransform(FRotator::ZeroRotator, Out(At) * 100.0, FVector(i > 2 ? R.DialSize[i - 3] : 1.0)), false);
	}
	for (int32 i = 0; i < 5; ++i) { Needle[i] = R.Dial[i] == DialSpeed || R.Dial[i] == DialRpm ? -135.f : -60.f; }
	Van->SetVisibility(false, false);
	DoorSound();
	if (RideVoice[Which] == 3) { if (CarSet) { CarSet->SetOn(false); } UE_LOG(LogA9Walk, Display, TEXT("[A9] ARAC %d bindi"), Which); return; }
	// Göğüsteki radyo: o yılların araç radyosu yalnız AM alır, iki hazır düğmesi vardır. Kontakla açılır, son istasyonda kalır.
	if (!CarSet)
	{
		CarSet = NewObject<UA9MediaSet>(this);
		CarSet->SetupAttachment(Van);
		CarSet->RegisterComponent();
		CarSet->Build(false, false, 1240.0, 0, 1.f);
	}
	CarSet->AttachToComponent(Van, FAttachmentTransformRules::KeepRelativeTransform);
	CarSet->SetRelativeLocation(Out(FVector(R.WheelAt.X, 0.0, R.WheelAt.Z)) * 100.0);
	UE_LOG(LogA9Walk, Display, TEXT("[A9] ARAC %d bindi"), Which);
}

void AA9ExpeditionController::LeaveVan()
{
	if (!bDriving) { return; }
	bDriving = false; DriveV = 0.0;
	if (CarSet && RideVoice[RideNow] != 3) { bCarSet = CarSet->IsOn(); CarSet->SetOn(false); }
	RideAt[RideNow] = VanAt; RideYaw[RideNow] = VanYaw;
	for (TObjectPtr<UStaticMeshComponent>& C : Cab) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (Van) { Van->SetVisibility(true, false); }
	StopMotor(true);
	DoorSound();
	if (RideNow == May) { LeaveMayDoor(); }
	const FRideSpec& R = Rides[RideNow];
	for (const FVector& Side : { FVector(R.Eye.X, R.Door * (R.Half + 0.78), 0.0), FVector(R.Eye.X, -R.Door * (R.Half + 0.78), 0.0), FVector(R.Nose + 0.9, 0.0, 0.0), FVector(-R.Tail - 0.95, 0.0, 0.0) })
	{
		WalkAt = FromTunnel(VanAt + FRotator(0.0, VanYaw, 0.0).RotateVector(Side)); WalkAt.Z = Mouth.Z + GroundAt(WalkAt);
		if (Allowed(WalkAt, LiftSide) && !HitsCrane(ToTunnel(WalkAt), 0.3)) { break; }
	}
	WalkYaw = FRotator::NormalizeAxis(260.0 - VanYaw); WalkPitch = 0.f;
	UE_LOG(LogA9Walk, Display, TEXT("[A9] ARAC %d indi: %.1f %.1f"), RideNow, VanAt.X, VanAt.Y);
}

void AA9ExpeditionController::TickDrive(float Dt, float Gas, float Turn, bool bHand)
{
	const FRideSpec& R = Rides[RideNow];
	const double Base = R.Base, Mass = R.Mass, Power = R.Power;
	DriveStart += Dt;
	if (DriveStart >= 0.f && !Motor[0]) { StartMotor(RideMotor[RideNow]); if (CarSet && bCarSet && RideVoice[RideNow] != 3) { CarSet->SetOn(true); } }
	if (DriveTest > 0.f) { DriveTest -= Dt; Gas = DriveTestGas; Turn = DriveTestTurn; }
	if (DriveStart < 1.1f) { Gas = 0.f; }                                      // marş
	if (Tank[RideNow] <= 0.0) { Gas = FMath::Min(Gas, 0.f); if (DriveStart > 0.6f) { StopMotor(true); DriveStart = 0.6f; UE_LOG(LogA9Walk, Display, TEXT("[A9] BENZIN bitti, arac %d"), RideNow); } DriveStart = FMath::Min(DriveStart, 0.6f); }      // ibre dipte, motor susar
	const double V = FMath::Abs(DriveV);
	const bool bRoad = OnRoad(VanAt);
	const double Sh = RideShift[RideNow];
	// Geri vites ancak araç durunca girer; vites değişirken güç 0,35 sn kesilir.
	const int32 Want = DriveV < -0.05 || (V < 0.25 && Gas < 0.f) ? -1 : (V > 10.0 * Sh || (DriveGear == 3 && V > 8.2 * Sh) ? 3 : (V > 5.0 * Sh || (DriveGear == 2 && V > 3.8 * Sh) ? 2 : 1));
	if (Want != DriveGear) { DriveGear = Want; DriveShift = 0.22f; if (DriveStart > 1.1f) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Vites_%d"), FMath::RandRange(1, 3)), 0.55f, !RideAir[RideNow] ? 1.f : 0.82f); } }
	DriveShift = FMath::Max(DriveShift - Dt, 0.f);
	const bool bBrake = (Gas < 0.f && DriveV > 0.25) || (Gas > 0.f && DriveV < -0.25);
	const double (&Pull)[4] = R.Pull;
	// Tankerin ve otobüsün freni havalıdır: kompresör 120 psi'ye doldurur, her fren biraz harcar; 60 psi altında yaylı fren kendiliğinden tutar.
	if (RideAir[RideNow])
	{
		DriveAir = FMath::Clamp(DriveAir + Dt * (DriveRpm > 400.0 ? 1.2f + 2.4f * static_cast<float>(DriveRpm / 3000.0) : 0.f) - Dt * (bBrake ? 7.f * FMath::Abs(Gas) : 0.f), 0.f, 120.f);
		if (DriveAir < 60.f) { bHand = true; }
		if (RideNow == May)
		{
			// Regülatör: 120 psi'de boşaltır, 105'in altında yeniden doldurur; doldururken kompresör duyulur.
			if (bMayPump && DriveAir >= 119.5f) { bMayPump = false; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Regulator"), 0.6f, FMath::FRandRange(0.97f, 1.03f)); }
			else if (!bMayPump && DriveAir < 105.f) { bMayPump = true; }
		}
	}
	if (bHand != bWasHand) { PlayOne(RideNow >= May ? TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Birak") : RideAir[RideNow] ? TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Hava") : (bHand ? TEXT("/Game/Aether9/Expedition/Audio/SW_DV_ElFren_Cek") : TEXT("/Game/Aether9/Expedition/Audio/SW_DV_ElFren_Birak")), 0.55f); }
	if (RideAir[RideNow] && bWasBrake && !bBrake) { if (RideNow >= May) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Birak"), 0.62f, FMath::FRandRange(0.96f, 1.06f)); } else { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Hava"), 0.38f, 1.12f); } }      // pedal kalkınca körüklerin havası boşalır
	bWasHand = bHand; bWasBrake = bBrake;
	const double Drive = bBrake || DriveShift > 0.f || bHand ? 0.0 : Gas * FMath::Min(Pull[FMath::Max(DriveGear, 0)], Power * 0.8 / FMath::Max(V, 1.0));
	const double Governor = RideNow == 4 ? FMath::Clamp((5.7 - V) / 0.5, 0.0, 1.0) : RideNow == Tug ? FMath::Clamp(((bCartOn || A9Yard::Towed() ? 4.6 : 7.0) - V) / 0.5, 0.0, 1.0) : RideNow == Fork ? FMath::Clamp(((A9Cargo::Held() >= 0 ? 2.2 : 3.8) - V) / 0.4, 0.0, 1.0) : 1.0;      // traktörün regülatörü
	double Acc = Drive * Governor / Mass;
	const double Resist = (R.Drag * V * V) / Mass + 9.81 * (bRoad ? 0.015 : 0.07) + (FMath::Abs(Gas) < 0.05 ? 0.35 : 0.0) + (bBrake ? 6.5 * FMath::Abs(Gas) : 0.0) + (bHand ? 5.0 : 0.0);
	const double Before = DriveV;
	DriveV += Acc * Dt;
	DriveV = FMath::Sign(DriveV) * FMath::Max(FMath::Abs(DriveV) - Resist * Dt, 0.0);
	if (RideNow == May)
	{
		// Yarı dolu tank: dalganın itişi yalnız fren tutmuyorsa aracı oynatır; durmuş aracı el freni tutar.
		if (!bHand && FMath::Abs(DriveV) > 0.15) { DriveV += MaySlosh * 0.22 * Dt; }
		MayAcc = Dt > 0.f ? FMath::Clamp((DriveV - Before) / Dt, -8.0, 8.0) : 0.0;
	}
	if (DriveGear < 0) { DriveV = FMath::Max(DriveV, -4.0); }
	// Direksiyon: en çok 32 derece; hızlandıkça lastiğin tuttuğu kadar.
	const double Lock = FMath::Min(FMath::DegreesToRadians(R.Lock), FMath::Atan(Base * R.Grip / FMath::Max(V * V, 0.5)));
	DriveSteer = FMath::FInterpConstantTo(static_cast<float>(DriveSteer), static_cast<float>(-Turn * Lock), Dt, FMath::Abs(Turn) > 0.05f ? 1.15f : 1.7f);
	// Arka dingil izlediği yolda gider; araç onun çevresinde döner.
	const FVector Rear = VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * Base;
	const double NewYaw = VanYaw + FMath::RadiansToDegrees(DriveV * FMath::Tan(DriveSteer) / Base * Dt);
	FVector NewAt = Rear + FRotator(0.0, (VanYaw + NewYaw) * 0.5, 0.0).Vector() * DriveV * Dt + FRotator(0.0, NewYaw, 0.0).Vector() * Base;
	if (RideNow == Fork) { NewAt = VanAt + FRotator(0.0, (VanYaw + NewYaw) * 0.5, 0.0).Vector() * DriveV * Dt; }      // forklift ön dingilinin çevresinde döner: dönen tekerler arkadadır
	bool bHit = false;
	const double Mid = (R.Nose - R.Tail) * 0.5, H = R.Half;
	for (const FVector2D& K : { FVector2D(R.Nose, H), FVector2D(R.Nose, -H), FVector2D(R.Nose, 0.0), FVector2D(Mid, H), FVector2D(Mid, -H), FVector2D(-R.Tail, H), FVector2D(-R.Tail, -H), FVector2D(-R.Tail, 0.0) })
	{
		const FVector P = NewAt + FRotator(0.0, NewYaw, 0.0).RotateVector(FVector(K.X, K.Y, 0.0));
		const bool bLane = P.X >= 135.0 && P.X < 190.0 && P.Y > -3.6 && P.Y < 4.9;
		if (!(InYard(P) || bLane || (A9Base::InField(P.X, P.Y) && A9Base::FieldFree(P.X, P.Y, 0.0)) || (A9Base::InHome(P.X, P.Y) && A9Base::HomeFree(P.X, P.Y, 0.0))) || Hits(P, 0.0) || A9Base::HitsCar(P, 0.0) || InAnyRide(P, 0.0, RideNow) || HitsCrane(P, 0.0)) { bHit = true; break; }
	}
	// Trafik: çarpan durur, zaten iç içeyse (sedan üstüne geldiyse) çıkışa izin vardır.
	if (!bHit && TownMove.Num())
	{
		const int32 Car = TrafficHit(NewAt, NewYaw, R.Nose, R.Tail, R.Half);
		if (Car != INDEX_NONE && TrafficHit(VanAt, VanYaw, R.Nose, R.Tail, R.Half) == INDEX_NONE) { bHit = true; if (V > 0.4) { BumpTraffic(Car, V); } }
	}
	if (!bHit && RideNow == Fork && A9Cargo::Held() >= 0 && A9Cargo::Blocked(NewAt + FRotator(0.0, NewYaw, 0.0).RotateVector(A9Cargo::Offset()))) { bHit = true; }
	if (bHit)
	{
		if (V > 1.2) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Carpma"), FMath::Clamp(static_cast<float>(V) / 8.f, 0.25f, 1.f), !RideAir[RideNow] ? 1.f : 0.85f); DriveJolt = FMath::Min(static_cast<float>(V) * 0.5f, 3.f); }
		DriveV = 0.0;
	}
	else { VanAt = NewAt; VanYaw = NewYaw; }
	if (RideNow == Tug) { VanAt.Z = FMath::FInterpTo(static_cast<float>(VanAt.Z), static_cast<float>(ApronUp(VanAt)), Dt, 6.f); PoseCart(); }
	if (RideNow == Fork) { VanAt.Z = FMath::FInterpTo(static_cast<float>(VanAt.Z), static_cast<float>(ApronUp(VanAt)), Dt, 6.f); }
	int32 Down = 0;
	for (int32 i = 0; i < 4; ++i) { if (InPothole(VanAt + FRotator(0.0, VanYaw, 0.0).RotateVector(FVector(i < 2 ? 0.0 : -Base, (i % 2 ? 0.80 : -0.80) * H, 0.0)))) { Down |= 1 << i; } }
	if ((Down & ~DriveHoles) && V > 0.8)
	{
		const float Hard = FMath::Clamp(static_cast<float>(V) / 9.f, 0.15f, 1.f);
		DriveJolt = 2.4f * Hard; DriveV *= 1.0 - 0.06 * Hard;
		PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_%d"), FMath::RandRange(1, 3)), 0.30f + 0.65f * Hard, !RideAir[RideNow] ? 1.f : 0.80f);
		UE_LOG(LogA9Walk, Display, TEXT("[A9] CUKUR tekerlek %d, %.1f m/s"), Down, V);
	}
	DriveHoles = Down;
	DriveJolt = FMath::FInterpTo(DriveJolt, 0.f, Dt, 5.f);
	DriveAcc = FMath::FInterpTo(static_cast<float>(DriveAcc), static_cast<float>((DriveV - Before) / FMath::Max(Dt, 0.001f)), Dt, 4.f);
	static const double Ratio[] = { 620.0, 600.0, 330.0, 205.0 };
	const double Rpm = DriveStart < 1.05f ? 0.0 : FMath::Clamp(FMath::Max(V * Ratio[FMath::Max(DriveGear, 0)] * RideGearing[RideNow], MotorIdle(DriveStart) + RideBlip[RideNow] * FMath::Max(Gas, 0.f) * (V < 1.5 ? 1.0 : 0.0)), RideLow[RideNow], RideHigh[RideNow]);
	// Yakıt: tekerdeki iş yüzde 22 verimle karşılanır (benzin 32 MJ/L); rölanti saatte 1,2-3 litre.
	if (Rpm > 0.0) { Tank[RideNow] = FMath::Max(Tank[RideNow] - Dt * (FMath::Abs(Drive * V) / (0.22 * 32.0e6) + (RideAir[RideNow] ? 3.0 : RideMotor[RideNow] == 1 ? 2.2 : 1.2) / 3600.0), 0.0); }
	DriveRpm = FMath::FInterpTo(static_cast<float>(DriveRpm), static_cast<float>(Rpm), Dt, 7.f);
	TickMotor(DriveStart, static_cast<float>(DriveRpm), Drive != 0.0 ? FMath::Abs(Gas) : (V < 0.3 ? FMath::Max(Gas, 0.f) : 0.f), static_cast<float>(V), bRoad, Dt);

	const double Side = DriveV * DriveV * FMath::Tan(DriveSteer) / Base;      // yanal ivme, sola artı
	const float Rough = static_cast<float>(FMath::Min(V / 8.0, 1.0)) * (bRoad ? 0.22f : 1.f);
	TickRoadSound(static_cast<float>(V), bBrake ? static_cast<float>(FMath::Abs(Gas)) : 0.f, static_cast<float>(FMath::Abs(Side) / FMath::Max(R.Grip, 0.1)), bHand, bRoad, Rough, Drive != 0.0 ? FMath::Abs(Gas) : 0.f, Dt);
	// Araç araziye oturur: ön ve arka dingilin altındaki zemin yüksekliği ve eğimi verir; yokuş aşağı çeker.
	const FVector Back = VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * Base;
	const double HereUp = LandUp(VanAt.X, VanAt.Y), Climb = (HereUp - LandUp(Back.X, Back.Y)) / Base;
	if (!bHit && !bHand && V > 0.02) { DriveV -= 9.81 * Climb * Dt; }
	const FRotator Lean(FMath::RadiansToDegrees(FMath::Atan(Climb)) - 0.45 * DriveAcc - DriveJolt + 0.5 * Rough * FMath::PerlinNoise1D(Clock * 5.3f), -VanYaw, 0.55 * Side + 0.6 * Rough * FMath::PerlinNoise1D(Clock * 4.1f + 7.f));
	if (Van) { Van->SetRelativeLocationAndRotation(Out(VanAt + FVector(0.0, 0.0, HereUp + 0.012 * Rough * FMath::PerlinNoise1D(Clock * 7.f + 3.f))) * 100.0, Lean); }
	if (RideNow == Tug && V < 0.3 && HitchAsked) { HitchAsked = false; Hitch(); }
	HitchAsked = false;
	if (RideNow == 4) { TractorRoll = FMath::Fmod(TractorRoll + DriveV * Dt / 0.356, UE_DOUBLE_TWO_PI); PoseTractor(DriveSteer); }
	if (Cab[1]) { Cab[1]->SetRelativeRotation((FRotator(-RideRake[RideNow], 0.0, 0.0).Quaternion() * FRotator(0.0, 0.0, -FMath::RadiansToDegrees(DriveSteer) * 14.0).Quaternion()).Rotator()); }
	if (Cab[2])
	{
		static const FVector2D Slot[] = { FVector2D(-7, -9), FVector2D(8, -4), FVector2D(-8, -4), FVector2D(8, 5) };
		const FVector2D S = DriveShift > 0.15f ? FVector2D::ZeroVector : Slot[FMath::Max(DriveGear, 0)];
		LeverAt = FMath::Vector2DInterpTo(LeverAt, S, Dt, 9.f);
		Cab[2]->SetRelativeRotation(FRotator(-LeverAt.X, 0.0, LeverAt.Y));
	}
	const float On = DriveStart > 0.3f ? 1.f : 0.f;
	EngineHeat = FMath::Min(EngineHeat + Dt / 240.f * On, 0.5f);
	auto Shown = [&](EDial D) -> float
	{
		switch (D)
		{
		case DialSpeed: return static_cast<float>(-135.0 + 270.0 * FMath::Min(V * 2.23694 / R.Top, 1.0));
		case DialRpm: return static_cast<float>(-135.0 + 270.0 * FMath::Clamp(DriveRpm / (RideNow == 4 ? 3000.0 : 4000.0), 0.0, 1.0));
		case DialAir: return -60.f + 120.f * DriveAir / 150.f;
		case DialFuel: return -60.f + 120.f * static_cast<float>(Tank[RideNow] / TankFull[RideNow]) * On;
		case DialHeat: return -60.f + 120.f * EngineHeat;
		case DialOil: return -60.f + 120.f * (DriveRpm > 400.0 ? 0.45f + 0.1f * static_cast<float>(DriveRpm / 3000.0) : 0.f);
		default: return -60.f + 120.f * (0.5f * On + (DriveRpm > 400.0 ? 0.08f : -0.18f * On));
		}
	};
	for (int32 i = 0; i < 5; ++i) { Needle[i] = FMath::FInterpTo(Needle[i], Shown(R.Dial[i]) * R.Sweep[i], Dt, 6.f); if (Cab[3 + i]) { Cab[3 + i]->SetRelativeRotation((FRotator(-RideDash[RideNow], 0.0, 0.0).Quaternion() * FRotator(0.0, 0.0, Needle[i]).Quaternion()).Rotator()); } }

	WalkAt = FromTunnel(VanAt); WalkAt.Z = Mouth.Z + GroundAt(WalkAt);
	if (Van)
	{
		// Göz araca bağlıdır: yalpa ve silkinme aynı anda gelir.
		const FTransform T = Van->GetComponentTransform();
		Camera->SetWorldLocationAndRotation(T.TransformPosition(Out(R.Eye) * 100.0), T.TransformRotation(FRotator(WalkPitch, WalkYaw, 0.f).Quaternion()));
	}
	Camera->SetFieldOfView(82.f);
}

double A9Base::Doppler(double Closing) { return 343.0 / (343.0 - FMath::Clamp(Closing, -60.0, 60.0)); }

void AA9ExpeditionController::StopPassing()
{
	for (TObjectPtr<UAudioComponent>& C : Pass) { if (C) { C->Stop(); C->DestroyComponent(); C = nullptr; } }
	PassHeld = 0.f; PassHorns = 0;
}

void AA9ExpeditionController::TickPassing(bool bBlocked, float Dt)
{
	if (!Camera || !Patrol || Dt <= 0.f) { return; }
	static const TCHAR* const Names[4] = { TEXT("M0_1_B"), TEXT("M0_1_Y"), TEXT("Asfalt"), TEXT("Korna_0") };
	const FVector Ear = Camera->GetComponentLocation(), Car = Patrol->GetComponentLocation() + FVector(0.0, 0.0, 60.0);
	const double Far = FVector::Dist(Ear, Car) / 100.0;
	if (!Pass[0])
	{
		if (Far > 95.0) { return; }                 // uzaktayken ses kanalı tutulmaz
		for (int32 i = 0; i < 4; ++i)
		{
			USoundWave* W = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_%s.SW_DV_%s"), Names[i], Names[i]), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!W) { UE_LOG(LogA9Walk, Error, TEXT("[A9] EKSIK SES: SW_DV_%s"), Names[i]); }
			UAudioComponent* C = Pass[i] = NewObject<UAudioComponent>(this);
			if (W) { if (i < 3) { W->bLooping = true; } C->SetSound(W); }
			C->SetupAttachment(Patrol);
			C->SetRelativeLocation(FVector(i == 2 ? -150.0 : 20.0, 0.0, 50.0));
			C->bAllowSpatialization = true; C->bOverrideAttenuation = true; C->bAutoDestroy = false; C->bAutoActivate = false;
			C->AttenuationOverrides.bAttenuate = false; C->AttenuationOverrides.bSpatialize = true;
			C->RegisterComponent();
			C->SetVolumeMultiplier(0.001f);
			if (i < 3) { C->Play(); }
		}
		PassFar = -1.0;
	}
	if (Far > 110.0) { StopPassing(); return; }
	// Motor: iki vites; kalkarken ve yokuşta yük, yavaşlarken kesik gaz.
	const float Acc = (PatrolV - PassWas) / Dt; PassWas = PatrolV;
	if (PassGear == 1 && PatrolV > 3.9f) { PassGear = 2; } else if (PassGear == 2 && PatrolV < 2.7f) { PassGear = 1; }
	PassRpm = FMath::FInterpTo(PassRpm, FMath::Max(720.f, PatrolV * (PassGear == 1 ? 470.f : 270.f)), Dt, 5.f);
	PassLoad = FMath::FInterpTo(PassLoad, FMath::Clamp(0.25f + Acc * 0.6f, 0.f, 1.f), Dt, 5.f);
	// Yaklaşma hızı kulağa olan uzaklığın değişiminden gelir; ışınlanma (yeni oda, araca binme) sayılmaz.
	double Closing = PassFar < 0.0 ? 0.0 : (PassFar - Far) / Dt; PassFar = Far;
	if (FMath::Abs(Closing) > 45.0) { Closing = 0.0; }
	const float Shift = static_cast<float>(A9Base::Doppler(Closing));
	const bool bWall = IsIndoors() || A9Base::Indoors();
	const float Near = static_cast<float>(FMath::Min(1.0, 3.5 / FMath::Max(Far, 0.1)) * (1.0 - FMath::SmoothStep(70.0, 95.0, Far))) * (bWall ? 0.22f : (bDriving ? 0.45f : 1.f));
	const float Dull = bWall ? 420.f : (bDriving ? 1500.f : FMath::GetMappedRangeValueClamped(FVector2f(6.f, 90.f), FVector2f(16000.f, 3200.f), static_cast<float>(Far)));
	const float Roll = FMath::Clamp(PatrolV / 13.f, 0.f, 1.2f);
	const float Loud[4] = { 0.62f * (1.f - PassLoad), 0.62f * PassLoad, FMath::Pow(Roll, 1.2f) * 0.85f, 0.75f };
	const float Tone[4] = { PassRpm / MotorRpm[0][1], PassRpm / MotorRpm[0][1], 0.80f + 0.35f * Roll, 0.94f };
	for (int32 i = 0; i < 4; ++i)
	{
		if (!Pass[i]) { continue; }
		Pass[i]->SetVolumeMultiplier(FMath::Max(Loud[i] * Near, 0.001f));
		Pass[i]->SetPitchMultiplier(FMath::Clamp(Tone[i] * Shift, 0.2f, 3.f));
		Pass[i]->SetLowPassFilterEnabled(true); Pass[i]->SetLowPassFilterFrequency(Dull);
	}
	// Yolunu kesene önce sabreder, sonra kısa bir korna çalar; ısrar edilirse daha seyrek.
	PassHeld = bBlocked && PatrolV < 0.4f ? PassHeld + Dt : 0.f;
	if (PassHeld <= 0.f) { PassHorns = 0; }
	else if (PassHeld > 3.5f + 8.f * PassHorns && Pass[3]) { ++PassHorns; Pass[3]->Play(); UE_LOG(LogA9Walk, Display, TEXT("[A9] GECEN ARABA korna %d, uzaklık %.1f m"), PassHorns, Far); }
	if ((PassSay -= Dt) <= 0.f && Far < 60.0) { PassSay = 1.f; UE_LOG(LogA9Walk, Verbose, TEXT("[A9] GECEN ARABA %.1f m, yaklaşma %.1f m/s, oran %.4f, devir %.0f, ses %.3f"), Far, Closing, Shift, PassRpm, Near); }
}

float AA9ExpeditionController::BeamCandela() { return CVarBeam.GetValueOnGameThread(); }

USpotLightComponent* AA9ExpeditionController::AddBeam(USceneComponent* On, const FVector& At)
{
	USpotLightComponent* L = NewObject<USpotLightComponent>(this);
	L->SetMobility(EComponentMobility::Movable);
	L->SetupAttachment(On);
	L->SetRelativeLocationAndRotation(Out(At + FVector(0.0, 0.0, 0.45)) * 100.0, FRotator(-5.5, 0.0, 0.0));      // lambanın biraz üstünden: yolun sıyırma açısı büyür, asfalt okunur
	L->SetIntensityUnits(ELightUnits::Candelas);
	L->SetIntensity(0.f);
	L->SetLightColor(FLinearColor(1.f, 0.84f, 0.60f));       // 1960'ların akkor sızdırmaz farı, yaklaşık 3000 K
	L->SetAttenuationRadius(5200.f);
	L->SetOuterConeAngle(34.f);
	L->SetInnerConeAngle(9.f);
	L->SetSourceRadius(12.f);
	L->SetCastShadows(false);                                   // dört GB'lik kart: gölgesiz
	L->RegisterComponent();
	return L;
}

void AA9ExpeditionController::TickLamps(float Dt)
{
	const float Full = CVarBeam.GetValueOnGameThread();
	const bool bDark = Dawn > 0.35f;
	if (!bHeadlightsAsked) { bHeadlights = bDark; }
	// Sürülen araç: kontakla yanar, L ile söner; telin ısınması 0,15 sn sürer.
	LampHot = FMath::FInterpTo(LampHot, bDriving && bHeadlights && DriveStart > 0.3f ? 1.f : 0.f, Dt, 9.f);
	if (LampHot > 0.004f && Van)
	{
		if (!DriveBeam || BeamOn != RideNow)
		{
			if (DriveBeam) { DriveBeam->DestroyComponent(); }
			BeamOn = RideNow;
			DriveBeam = AddBeam(Van, FVector(Rides[RideNow].Nose + 0.12, 0.0, RideNow == 1 || RideNow == 2 ? 1.0 : 0.78));
		}
		// Gösterge aydınlatması: gölgeliğin altındaki küçük lamba, farla birlikte yanar.
		if (!DashGlow)
		{
			DashGlow = NewObject<UPointLightComponent>(this);
			DashGlow->SetMobility(EComponentMobility::Movable);
			DashGlow->SetupAttachment(Van);
			DashGlow->SetIntensityUnits(ELightUnits::Candelas);
			DashGlow->SetLightColor(FLinearColor(1.f, 0.88f, 0.58f));
			DashGlow->SetAttenuationRadius(95.f);
			DashGlow->SetSourceRadius(4.f);
			DashGlow->SetCastShadows(false);
			DashGlow->SetLightingChannels(true, true, false);
			DashGlow->RegisterComponent();
		}
		DashGlow->SetRelativeLocation(Out(Rides[RideNow].DialAt[0] + FVector(-0.15, 0.0, 0.13)) * 100.0);
		DashGlow->SetIntensity(CVarDash.GetValueOnGameThread() * LampHot * LampHot * FMath::Clamp((Dawn - 0.2f) * 2.f, 0.f, 1.f));
		DriveBeam->SetIntensity(Full * LampHot * LampHot);
	}
	else if (DriveBeam) { DriveBeam->DestroyComponent(); DriveBeam = nullptr; BeamOn = -1; if (DashGlow) { DashGlow->DestroyComponent(); DashGlow = nullptr; } }
	// Yoldan geçen araba
	if (!Patrol) { return; }
	const bool bNear = Camera && FVector::Dist(Camera->GetComponentLocation(), Patrol->GetComponentLocation()) < 12000.0;
	if (bDark && bNear && !PassLamp[0])
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const bool bRear = i > 1; const double Y = i % 2 ? 0.70 : -0.70;
			PassLamp[i] = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Pilot"), Patrol, FTransform(FRotator(0.0, bRear ? 90.0 : -90.0, 0.0), Out(FVector(bRear ? -4.10 : 0.72, Y, bRear ? 0.72 : 0.70)) * 100.0, FVector(bRear ? 1.6 : 2.6)), false);
			if (!PassLamp[i]) { continue; }
			PassLamp[i]->SetCustomPrimitiveDataFloat(0, 1.f);
			const FLinearColor C = bRear ? FLinearColor(1.1f, 0.04f, 0.02f) : FLinearColor(9.f, 7.2f, 4.6f);
			PassLamp[i]->SetCustomPrimitiveDataFloat(1, C.R); PassLamp[i]->SetCustomPrimitiveDataFloat(2, C.G); PassLamp[i]->SetCustomPrimitiveDataFloat(3, C.B);
		}
	}
	else if (!bDark && PassLamp[0]) { for (TObjectPtr<UStaticMeshComponent>& C : PassLamp) { if (C) { C->DestroyComponent(); C = nullptr; } } }
	if (bDark && bNear) { if (!PassBeam) { PassBeam = AddBeam(Patrol, FVector(0.95, 0.0, 0.70)); } PassBeam->SetIntensity(Full); }
	else if (PassBeam) { PassBeam->DestroyComponent(); PassBeam = nullptr; }
	const bool bStop = PatrolV < PassWas - 0.2f * Dt || PatrolV < 0.3f;
	for (int32 i = 2; i < 4; ++i) { if (PassLamp[i]) { PassLamp[i]->SetCustomPrimitiveDataFloat(1, bStop ? 5.5f : 1.1f); PassLamp[i]->SetCustomPrimitiveDataFloat(2, bStop ? 0.20f : 0.04f); } }
}

/** Üs çalışıyor: bir araba izleme istasyonu, ana yol, cadde ve hava alanı arasında döner. Hız sınırına uyar, dönüşte yavaşlar, önüne çıkana yol verir. */
void AA9ExpeditionController::TickTraffic(float Dt)
{
	if (!Patrol) { return; }
	static TArray<FVector2D> Path; static TArray<double> Mile;
	if (Path.Num() == 0)
	{
		Path = { FVector2D(45.6, -50.6), FVector2D(100.5, -50.6), FVector2D(100.5, 2.3), FVector2D(48.9, 2.3), FVector2D(48.9, 123), FVector2D(122, 123), FVector2D(127, 118.4), FVector2D(133, 120), FVector2D(134.6, 124.5), FVector2D(133, 129), FVector2D(127, 130.6), FVector2D(122, 126), FVector2D(45.6, 126) };
		for (const double Cut : { 5.0, 2.0, 0.9, 0.4 })
		{
			TArray<FVector2D> Soft;
			for (int32 i = 0; i < Path.Num(); ++i) { const FVector2D A = Path[i], B = Path[(i + 1) % Path.Num()], D = (B - A).GetSafeNormal() * FMath::Min(Cut, (B - A).Size() * 0.25); Soft.Add(A + D); Soft.Add(B - D); }
			Path = MoveTemp(Soft);
		}
		double Sum = 0.0;
		for (int32 i = 0; i < Path.Num(); ++i) { Mile.Add(Sum); Sum += FVector2D::Distance(Path[i], Path[(i + 1) % Path.Num()]); }
		Mile.Add(Sum);
	}
	const double Lap = Mile.Last();
	auto At = [&](double S) { S = FMath::Fmod(S + Lap * 2.0, Lap); int32 i = FMath::Clamp(Algo::UpperBound(Mile, S) - 1, 0, Path.Num() - 1); return FMath::Lerp(Path[i], Path[(i + 1) % Path.Num()], (S - Mile[i]) / FMath::Max(Mile[i + 1] - Mile[i], 1e-6)); };
	const FVector2D Front = At(PatrolAt), Rear = At(PatrolAt - 2.98), Ahead = At(PatrolAt + 7.0);
	const FVector2D Way = (Front - Rear).GetSafeNormal();
	const double Bend = FMath::Acos(FMath::Clamp(FVector2D::DotProduct(Way, (Ahead - Front).GetSafeNormal()), -1.0, 1.0));
	double Want = FMath::Lerp(6.7, 2.6, FMath::Clamp(Bend / 0.7, 0.0, 1.0));
	const double Free = Want;
	auto Yield = [&](const FVector& L, double Wide) { const FVector2D D = FVector2D(L.X, L.Y) - Front; const double F = FVector2D::DotProduct(D, Way), S = FMath::Abs(FVector2D::CrossProduct(Way, D)); if (F > -0.5 && F < 15.0 && S < Wide) { Want = FMath::Min(Want, FMath::Sqrt(FMath::Max(2.0 * 2.6 * (F - 4.0), 0.0))); } };
	if (bWalk && LiftSide < -1) { Yield(ToTunnel(WalkAt), 1.9); Yield(VanAt, 2.3); for (int32 i = 0; i < RideCount; ++i) { if (!bDriving || i != RideNow) { Yield(RideAt[i], 2.3); } } }
	PatrolV = FMath::FInterpConstantTo(PatrolV, static_cast<float>(Want), Dt, Want < PatrolV ? 4.5f : 1.3f);
	PatrolAt = FMath::Fmod(PatrolAt + PatrolV * Dt, Lap);
	const FVector2D P = FVector2D(57.0, 325.0) + FVector2D(Front.X, -Front.Y).GetRotated(260.0);
	Patrol->SetRelativeLocationAndRotation(FVector(P.X, P.Y, 0.145 + A9Base::GroundUp(Front.X, Front.Y)) * 100.0, FRotator(0.0, 260.0 - FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)), 0.0));
	TickLamps(Dt);
	TickStreet();
	TickPump(Dt);
	TickCompany(Dt);
	TickBowser(Dt);
	TickPassing(Want < Free * 0.5, Dt);
}

bool AA9ExpeditionController::UnderRoof() const
{
	if (!bWalk) { return false; }
	if (bAboard || IsIndoors() || (LiftSide > 0 && ToArm(WalkAt).X > 9.45)) { return true; }
	if (LiftSide >= -1) { return false; }
	const FVector L = ToTunnel(bDriving ? FromTunnel(VanAt) : WalkAt);
	return A9Base::FutureRoof(L.X, L.Y) || A9Base::InMayGarage(L.X, L.Y) || A9Base::InGarage(L.X, L.Y) || A9Base::InSilo(L.X, L.Y) || (L.X > -62.0 && L.X < 0.5 && FMath::Abs(L.Y) < 6.0) || In(L, 101.0, 139.0, 11.5, 57.0);      // garaj, SILO-4 (yerin altı), çıkış tüneli ve brifing odası, Hangar B
}

/** Ön tekerler: yolla döner, direksiyonla kırılır (Steer: radyan, sola artı). */
/** Çatal: tut kalkar, tut iner; bırakınca durduğu yerde kalır. Yük sahibinin düğmesiyle değil, çatal altına girip kalkınca biner, bir şeye değince iner. */
void AA9ExpeditionController::TickFork(float Dt, float Lift)
{
	A9Cargo::FForkIn In;
	if (ForkTestFor > 0.f) { ForkTestFor -= Dt; Lift = ForkTest; }
	In.At = VanAt; In.Yaw = VanYaw; In.Lift = DriveStart > 1.0f ? Lift : 0.f; In.Speed = DriveV;
	WorkFork(In, Dt);
}

/** Araba okunun gözü çekicinin kancasını izler: tek noktadan çekilen römork gibi, geri giderken makaslar. */
void AA9ExpeditionController::PoseCart()
{
	if (bCartOn)
	{
		const FVector Hook = VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * TugHook;
		FVector2D To(Hook.X - CartAt.X, Hook.Y - CartAt.Y);
		To = To.GetSafeNormal();
		if (To.IsNearlyZero()) { To = FVector2D(1.0, 0.0); }
		const double Bend = FMath::FindDeltaAngleDegrees(VanYaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
		if (FMath::Abs(Bend) > 78.0) { const double A = FMath::DegreesToRadians(VanYaw + FMath::Sign(Bend) * 78.0); To = FVector2D(FMath::Cos(A), FMath::Sin(A)); }      // ok tampona dayanır
		CartAt = FVector(Hook.X - To.X * CartReach, Hook.Y - To.Y * CartReach, CartAt.Z);
		CartAt.Z = FMath::FInterpTo(static_cast<float>(CartAt.Z), static_cast<float>(ApronUp(CartAt)), GetWorld()->GetDeltaSeconds(), 6.f);
		CartYaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
	}
	if (A9Yard::Towed()) { const FVector G = A9Yard::OnGen(FVector::ZeroVector); A9Yard::Follow(VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * TugHook, VanYaw, ApronUp(G), GetWorld()->GetDeltaSeconds()); }
	if (TugCart) { TugCart->SetRelativeLocationAndRotation(Out(CartAt + FVector(0.0, 0.0, LandUp(CartAt.X, CartAt.Y))) * 100.0, FRotator(0.0, -CartYaw, 0.0)); }
}

bool AA9ExpeditionController::CanHitch() const
{
	const FVector Hook = VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * TugHook, Eye = CartAt + FRotator(0.0, CartYaw, 0.0).Vector() * CartReach;
	return RideNow == Tug && (bCartOn || A9Yard::Towed() || FVector::Dist2D(Hook, Eye) < 0.55 || FVector::Dist2D(Hook, A9Yard::OnGen(FVector(1.86, 0.0, 0.0))) < 0.60);
}

const TCHAR* AA9ExpeditionController::HitchHint() const
{
	if (bCartOn) { return TEXT("Unhook the cart"); }
	if (A9Yard::Towed()) { return TEXT("Unhook the generator"); }
	const FVector Hook = VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * TugHook;
	if (FVector::Dist2D(Hook, A9Yard::OnGen(FVector(1.86, 0.0, 0.0))) < 0.60) { return A9Weld::Mended() ? TEXT("Hook up the generator") : TEXT("The drawbar is cracked"); }
	return TEXT("Hook up the cart");
}

void AA9ExpeditionController::Hitch()
{
	if (!CanHitch()) { return; }
	const FVector Hook = VanAt - FRotator(0.0, VanYaw, 0.0).Vector() * TugHook;
	if (!bCartOn && (A9Yard::Towed() || FVector::Dist2D(Hook, A9Yard::OnGen(FVector(1.86, 0.0, 0.0))) < 0.60))
	{
		if (!A9Weld::Mended()) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.7f, 0.6f); UE_LOG(LogA9Walk, Display, TEXT("[A9] CEKICI jenerator takilmadi: ok catlak")); return; }
		A9Yard::Tow(!A9Yard::Towed());
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyZincir"), 0.8f, A9Yard::Towed() ? 0.8f : 1.05f);
		UE_LOG(LogA9Walk, Display, TEXT("[A9] CEKICI jenerator %s"), A9Yard::Towed() ? TEXT("takildi") : TEXT("ayrildi"));
		return;
	}
	bCartOn = !bCartOn;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyZincir"), 0.8f, bCartOn ? 0.85f : 1.1f);
	UE_LOG(LogA9Walk, Display, TEXT("[A9] CEKICI araba %s"), bCartOn ? TEXT("takildi") : TEXT("ayrildi"));
}

void AA9ExpeditionController::PoseTractor(double Steer)
{
	for (int32 i = 0; i < 2; ++i)
	{
		if (!TractorWheel[i]) { continue; }
		const FQuat Turn(FVector::UpVector, -Steer), Roll = FRotator(-FMath::RadiansToDegrees(TractorRoll), 0.0, 0.0).Quaternion(), Flip(FVector::UpVector, i ? UE_DOUBLE_PI : 0.0);
		TractorWheel[i]->SetRelativeLocationAndRotation(FVector(0.0, i ? 76.0 : -76.0, 35.6), Turn * Roll * Flip);
	}
}

bool AA9ExpeditionController::WalkFree(const FVector& P) const { return Allowed(P, LiftSide); }
bool AA9ExpeditionController::AtVan() const { return bWalk && LiftSide < -1 && !bDriving && RideDoor(ToTunnel(WalkAt)) == 0; }
bool AA9ExpeditionController::NearBike() const { return bWalk && LiftSide < -1 && !bDriving && !bCrane && AtBike(ToTunnel(WalkAt)); }
bool AA9ExpeditionController::BikeFits(const FVector& L) const { if (A9Base::Walled(L.X, L.Y, 0.20) && !A9Base::Walled(BikeNow.X, BikeNow.Y, 0.20) && !A9Base::Walled(MotoNow.X, MotoNow.Y, 0.20)) { return false; } if (A9Base::InHome(L.X, L.Y)) { return A9Base::HomeFree(L.X, L.Y, 0.25) && !InAnyRide(L, 0.22) && TrafficAt(L, 0.20) == INDEX_NONE; } if (A9Base::InTrail(L.X, L.Y)) { return A9Base::TrailFree(L.X, L.Y, 0.25); } if (A9Base::InRail(L.X, L.Y)) { return A9Base::RailFree(L.X, L.Y, 0.25); } if (A9Base::InSilo(L.X, L.Y)) { return A9Base::SiloFree(L.X, L.Y, 0.25) && A9Base::SiloUp(L.X, L.Y) < A9Base::SiloFloor + 0.12; } return (L.X > 1.2 || A9Base::InField(L.X, L.Y)) && (InYard(L) || (A9Base::InField(L.X, L.Y) && A9Base::FieldFree(L.X, L.Y, 0.25)) || (LakeWalk(L) && !A9Base::OnDock(L.X, L.Y) && A9Base::Shore(L.X, L.Y) > 0.3) || (L.X < 5.0 && L.Y > -1.9 && L.Y < 3.6)) && !Hits(L, 0.22) && !A9Base::HitsCar(L, 0.22) && !InAnyRide(L, 0.22) && !HitsCrane(L, 0.22); }
FVector AA9ExpeditionController::InTunnelFrame(const FVector& P) const { return ToTunnel(P); }
FVector AA9ExpeditionController::FromTunnelFrame(const FVector& L) { return FromTunnel(L); }
FVector AA9ExpeditionController::AtTunnel(const FVector& L) const { FVector P = FromTunnel(L); P.Z = Mouth.Z + GroundAt(P); return P; }
/** Boş duran bir aracı bir yere koyar. */
void AA9ExpeditionController::ParkRide(int32 Which, const FVector& At, double Yaw)
{
	if (Which < 0 || Which >= RideN || (bDriving && RideNow == Which)) { return; }
	RideAt[Which] = At; RideYaw[Which] = Yaw;
	if (RideNow == Which) { VanAt = At; VanYaw = Yaw; }
	if (RideMesh[Which]) { RideMesh[Which]->SetRelativeLocationAndRotation(Out(At) * 100.0, FRotator(0.0, -Yaw, 0.0)); }
}

void AA9ExpeditionController::PutWalker(const FVector& L) { WalkAt = AtTunnel(L); }
bool AA9ExpeditionController::WalkerFits() const { return Allowed(WalkAt, LiftSide) && !HitsCrane(ToTunnel(WalkAt), 0.3); }
bool AA9ExpeditionController::NearCrane() const { return bWalk && LiftSide < -1 && !bDriving && AtCrane(ToTunnel(WalkAt)); }
bool AA9ExpeditionController::AtTruck() const { return bWalk && LiftSide < -1 && !bDriving && RideDoor(ToTunnel(WalkAt)) == 1; }
bool AA9ExpeditionController::AtPickup() const { return bWalk && LiftSide < -1 && !bDriving && RideDoor(ToTunnel(WalkAt)) == 3; }
bool AA9ExpeditionController::AtBus() const { return bWalk && LiftSide < -1 && !bDriving && RideDoor(ToTunnel(WalkAt)) == 2; }

float AA9ExpeditionController::InTunnel() const { return bWalk && LiftSide < -1 ? static_cast<float>(UnderWay(ToTunnel(WalkAt)) < HallEnd ? 1.4 : FMath::Clamp(-UnderWay(ToTunnel(WalkAt)) / 12.0, 0.0, 1.0)) : 0.f; }

A9Acoustics::ERoom AA9ExpeditionController::WalkRoom() const
{
	using A9Acoustics::ERoom;
	if (!bWalk) { return ERoom::None; }
	if (LiftSide > 0) { return ToArm(WalkAt).X > 9.7 ? ERoom::WhiteRoom : ERoom::None; }
	if (LiftSide > -2) { return ERoom::None; }
	const FVector L = ToTunnel(WalkAt);
	if (A9Base::Indoors()) { return A9Base::IndoorRoom(); }
	if (A9Base::InSilo(L.X, L.Y)) { return ERoom::Silo; }
	if (UnderWay(L) > 5.0) { return A9Base::InGarage(L.X, L.Y) ? ERoom::Tunnel : In(L, 105.5, 134.5, 13.5, 53.6) ? ERoom::Hangar : ERoom::None; }
	if (L.X < -52.4) { return ERoom::Briefing; }
	if (L.X < -34.3) { return ERoom::Hall; }
	if (L.X < -1.0) { return ERoom::Tunnel; }
	if (A9Base::InGarage(L.X, L.Y)) { return ERoom::Tunnel; }                   // garaj: sac duvar, sert zemin; tünele yakın çınlar
	return In(L, 105.5, 134.5, 13.5, 53.6) ? ERoom::Hangar : ERoom::None;
}

void AA9ExpeditionController::EnterTunnel()
{
	if (!Tunnel)
	{
		Tunnel = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Tunel"), Site);
		if (Tunnel) { Tunnel->SetRelativeLocationAndRotation(Out(Mouth) * 100.0, FRotator(0.0, -MouthYaw, 0.0)); }
	}
	if (Tunnel && !Hall[0])
	{
		static const TCHAR* const Names[] = { TEXT("Koridor"), TEXT("Kanat"), TEXT("Akrep"), TEXT("Yelkovan"), TEXT("Saniye") };
		for (int32 i = 0; i < 5; ++i)
		{
			Hall[i] = AddMesh(FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_%s"), Names[i]), Tunnel, FTransform::Identity, i < 2);
			if (Hall[i] && i) { Hall[i]->SetRelativeLocation(Out(i == 1 ? FVector(-34.22, 0.566, 0.0) : FVector(-44.6, -0.08, 2.16)) * 100.0); }
		}
		PlaqueWall = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_MD_Plaka"), Tunnel, FTransform::Identity, false);      // beş uçuş ve boş bir plaka (Tools/a9_md_plaka.py)
		if (PlaqueWall) { PlaqueWall->SetCustomPrimitiveDataFloat(0, 0.50f); }
		else { UE_LOG(LogA9Walk, Error, TEXT("[A9] EKSIK MODEL: SM_MD_Plaka")); }
		// Rampaya götüren minibüs ağzın önünde bekler: ona varınca ekran kararır, güvertede açılır.
		Yard = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Saha"), Tunnel);   // Kapı 3 kulübesi, tel örgü, projektör kulesi, oksijen küresi
		Street = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Sokak"), Tunnel);  // kaldırım, telefon kulübesi, bank, varil, sandık, lambalar
		BuildStreet(Tunnel);
		Press = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Basin"), Tunnel);   // geri sayım saati, tribün, film kameraları, içecek otomatı, bisiklet parkı
		CountClock = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Saat"), Tunnel, FTransform::Identity, false);
		CountShown = MAX_int32;
		Motes = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Toz"), Tunnel, FTransform::Identity, false);
		Bike = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Bisiklet"), Tunnel, FTransform(FRotator(0.0, 90.0, 0.0), Out(FVector(16.42, 8.25, 0.0)) * 100.0), false);   // bisiklet parkında
		for (int32 i = 0; i < RideCount; ++i) { RideMesh[i] = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + Rides[i].Mesh, Tunnel, FTransform(FRotator(0.0, -RideYaw[i], 0.0), Out(RideAt[i] + FVector(0.0, 0.0, A9Base::GroundUp(RideAt[i].X, RideAt[i].Y))) * 100.0)); }
		BuildCompany();
		for (int32 i = 0; i < 2 && RideMesh[4]; ++i) { TractorWheel[i] = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_OnTeker5"), RideMesh[4], FTransform::Identity, false); }
		PoseTractor(0.0);
		CartAt = CartPark; CartYaw = CartParkYaw; bCartOn = true;
		TugCart = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_MkAzot"), Tunnel, FTransform(FRotator(0.0, -CartYaw, 0.0), Out(CartAt) * 100.0));
		BuildCargo(Tunnel, RideMesh[Fork]);
		BuildYard(Tunnel);
		BuildChain(Tunnel);
		BuildWeld(Tunnel);
		Van = RideMesh[0];
		CraneSlew = 200.0; CraneLuff = 52.0; CraneRope = 9.0; CraneHeld = -1; CraneDone = 0; bCrane = false; CraneRate = CraneHookV = FVector::ZeroVector; CraneHook = CraneTip();
		BuildCrane(Tunnel);
		BuildBike(Tunnel);
		BuildMoto(Tunnel);
		BuildHeli(Tunnel);
		BuildLake();
		Grass = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Cim"), Tunnel, FTransform::Identity, false);
		// Yangın dolabı: sağ duvarda, E ile açılıp kapanır.
		for (int32 i = 0; i < 2; ++i)
		{
			Cabinet[i] = AddMesh(i ? TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_DolapKapak") : TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_Dolap"), Tunnel, FTransform::Identity, false);
			if (Cabinet[i]) { Cabinet[i]->SetRelativeLocation(Out(CabinetAt + (i ? FVector(-0.25, 0.20, 0.0) : FVector::ZeroVector)) * 100.0); }
		}
		bCabinet = false; CabinetTurn = 0.f;
		for (int32 i = 0; i < 2; ++i)
		{
			Room[i] = AddMesh(i ? TEXT("/Game/Aether9/EarthSide/Meshes/SM_BR_Kanat") : TEXT("/Game/Aether9/EarthSide/Meshes/SM_BR_Oda"), Tunnel, FTransform::Identity, false);
			if (Room[i] && i) { Room[i]->SetRelativeLocation(Out(FVector(-52.1, 0.566, 0.0)) * 100.0); }
		}
		RoomDoor = 0.f; HallDoor = 0.f; Adapt = 1.f;
	}
	if (!BirdLoop) { BirdLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Kus")); }
	if (!TunnelHum) { TunnelHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Ugultu")); }
	LiftSide = -2; TunnelOut = -1.f;
	ClearRoute();
	VanAt = VanPark; VanYaw = VanParkYaw; bDriving = false; RideNow = 0; DriveAir = 95.f;
	for (int32 i = 0; i < RideCount; ++i) { RideAt[i] = RidePark[i]; RideYaw[i] = RideParkYaw[i]; }
	WalkAt = FromTunnel(FVector(HallStart, 0.7, 0.0));
	WalkYaw = static_cast<float>(FRotator::NormalizeAxis(-MouthYaw)); WalkPitch = 2.f;
	WalkSpeed = FVector::ZeroVector;
}

void AA9ExpeditionController::LeaveTunnel()
{
	if (LiftSide >= -1) { return; }
	LiftSide = -1; TunnelOut = -1.f;
	ClearRoute();
	Camera->PostProcessSettings.AutoExposureBias = 0.f;
	ClearCrane();
	ClearMoto();
	ClearHeli();
	ClearBike();
	ClearLake();
	ClearHoist();
	ClearSilo();
	ClearIndoor();
	ClearTrail();
	ClearRail();
	ClearStaff();
	ClearSky();
	if (Tunnel) { Tunnel->DestroyComponent(); Tunnel = nullptr; }
	for (TObjectPtr<UStaticMeshComponent>& C : Cabinet) { if (C) { C->DestroyComponent(); C = nullptr; } }
	for (TObjectPtr<UStaticMeshComponent>& C : Room) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (Grass) { Grass->DestroyComponent(); Grass = nullptr; }
	ClearLawn();
	if (BirdLoop) { BirdLoop->Stop(); BirdLoop->DestroyComponent(); BirdLoop = nullptr; }
	if (Yard) { Yard->DestroyComponent(); Yard = nullptr; }
	if (Street) { Street->DestroyComponent(); Street = nullptr; }
	ClearStreet();
	ClearPump();
	ClearBowser();
	ClearCompany();
	if (Press) { Press->DestroyComponent(); Press = nullptr; }
	if (CountClock) { CountClock->DestroyComponent(); CountClock = nullptr; }
	if (Motes) { Motes->DestroyComponent(); Motes = nullptr; }
	if (Bike) { Bike->DestroyComponent(); Bike = nullptr; }
	bDriving = false;
	for (TObjectPtr<UStaticMeshComponent>& C : Cab) { if (C) { C->DestroyComponent(); C = nullptr; } }
	StopMotor(false);
	for (TObjectPtr<UStaticMeshComponent>& Wheel : TractorWheel) { if (Wheel) { Wheel->DestroyComponent(); Wheel = nullptr; } }
	for (TObjectPtr<UStaticMeshComponent>& Ride : RideMesh) { if (Ride) { Ride->DestroyComponent(); Ride = nullptr; } }
	Van = nullptr;
	ClosePaint();
	for (TObjectPtr<UStaticMeshComponent>& C : Hall) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (TunnelHum) { TunnelHum->Stop(); TunnelHum->DestroyComponent(); TunnelHum = nullptr; }
	WalkAt = FVector(-9.2, -19.6, Deck);
	WalkYaw = -48.f; WalkPitch = 34.f;            // güvertede ilk bakış: roket boydan boya
	WalkSpeed = FVector::ZeroVector;
}

void AA9ExpeditionController::UseCabinet()
{
	if (!Cabinet[1]) { return; }
	bCabinet = !bCabinet;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.20f, bCabinet ? 1.75f : 1.45f);
}

void AA9ExpeditionController::TickTunnel(float Dt)
{
	if (LiftSide >= -1) { return; }
	if (TunnelHum) { TunnelHum->SetVolumeMultiplier(FMath::Max((Silo.Num() ? 0.12f : 0.30f) * InTunnel(), 0.001f)); }
	if (bHeli) { TickStaff(Dt); TickSkyShow(Dt); TickLawn(); TickMusic(); if (BirdLoop) { BirdLoop->SetVolumeMultiplier(0.001f); } Camera->PostProcessSettings.AutoExposureBias = 0.9f * Dawn; return; }      // havada yalnız dünya sürer
	const double Along = UnderWay(ToTunnel(WalkAt));
	TickLake(Dt);
	TickLakeFriend(Dt);
	TickSilo(Dt);
	TickIndoor(Dt);
	TickHoist(Dt);
	TickTrail(Dt);
	TickRail(Dt);
	TickHome(Dt);
	TickStaff(Dt);
	TickSkyShow(Dt);
	TickLawn();
	TickMusic();
	// Kuşlar yalnız gündüz öter; kapalı kapının ardında duyulmaz, tünelde uzaktan gelir.
	if (BirdLoop) { const float Out01 = static_cast<float>(FMath::GetMappedRangeValueClamped(FVector2D(-34.0, 1.0), FVector2D(0.04, 1.0), Along)); BirdLoop->SetVolumeMultiplier(FMath::Max((IsIndoors() ? 0.03f : 0.34f) * (1.f - Dawn) * Out01 * (Along < HallEnd ? HallDoor : 1.f), 0.001f)); }
	// Kapı itince açılır, arkadan kendi kapanır. Oyuncu ancak kanat yeterince açıkken geçer.
	const float Was = HallDoor;
	HallDoor = FMath::Clamp(HallDoor + (Along > -35.9 && Along < -32.6 ? 1.15f : -0.55f) * Dt, 0.f, 1.f);
	if (Was <= 0.f && HallDoor > 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.34f, 1.25f); }
	if (Was > 0.f && HallDoor <= 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.42f, 0.70f); }
	if (Hall[1] && Was != HallDoor) { Hall[1]->SetRelativeRotation(FRotator(0.0, 98.0 * FMath::SmoothStep(0.f, 1.f, HallDoor), 0.0)); }
	// Brifing odasının kapısı aynı kurala uyar.
	const float RoomWas = RoomDoor;
	RoomDoor = FMath::Clamp(RoomDoor + (Along > -53.6 && Along < -50.5 ? 1.15f : -0.55f) * Dt, 0.f, 1.f);
	if (RoomWas <= 0.f && RoomDoor > 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.34f, 1.25f); }
	if (RoomWas > 0.f && RoomDoor <= 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.42f, 0.70f); }
	if (Room[1] && RoomWas != RoomDoor) { Room[1]->SetRelativeRotation(FRotator(0.0, 98.0 * FMath::SmoothStep(0.f, 1.f, RoomDoor), 0.0)); }
	// Göz karanlığa alışkındır: içeride dışarısı parlak görünür, ağza yaklaşınca yatışır. İç malzemeler Ac'a bölünür, iç parlaklık değişmez.
	const float Deep = static_cast<float>(1.0 - FMath::SmoothStep(-15.0, -0.5, Along));   // SILO-4 de (x < -90) karanlıktır
	Adapt = FMath::FInterpTo(Adapt, Deep, Dt, Deep > Adapt ? 0.6f : 1.1f);
	// Şafaktan önce açık havada da göz alışır: yol, kaldırım ve ağaçlar seçilir; odaların kendi ışığı ayrıdır.
	const float Stops = Adapt * FMath::Lerp(1.25f, 0.45f, Dawn) + (IsIndoors() ? 0.f : (1.f - Adapt) * 0.9f * Dawn);
	Camera->PostProcessSettings.AutoExposureBias = Stops;
	for (UStaticMeshComponent* C : { Tunnel.Get(), Hall[0].Get(), Hall[1].Get(), Hall[2].Get(), Hall[3].Get(), Hall[4].Get(), Cabinet[0].Get(), Cabinet[1].Get(), Room[0].Get(), Room[1].Get(), Motes.Get() })
	{
		if (C) { C->SetCustomPrimitiveDataFloat(0, FMath::Pow(2.f, Stops)); C->SetCustomPrimitiveDataFloat(1, FMath::Lerp(0.85f, 0.10f, Dawn)); C->SetCustomPrimitiveDataFloat(2, 1.f - Dawn); }
	}
	CabinetTurn = FMath::FInterpTo(CabinetTurn, bCabinet ? 1.f : 0.f, Dt, bCabinet ? 4.2f : 6.f);
	if (Cabinet[1]) { Cabinet[1]->SetRelativeRotation(FRotator(0.0, -118.0 * CabinetTurn, 0.0)); }
	// Duvar saati sabahın saatini gösterir: şafak kalkışı 05:40, gündüz kalkışı 09:20; yürüyüş boyunca ilerler.
	const double Clock12 = WorldSky() && !InOpening() ? DayTime() * 3600.0 : (Dawn < 0.5f ? 33600.0 : 20400.0) + WalkTime;
	const double Turn[3] = { Clock12 / 43200.0, FMath::Fmod(Clock12, 3600.0) / 3600.0, FMath::FloorToDouble(FMath::Fmod(Clock12, 60.0)) / 60.0 };
	for (int32 i = 0; i < 3; ++i) { if (Hall[2 + i]) { Hall[2 + i]->SetRelativeRotation(FQuat(FVector::ForwardVector, -Turn[i] * UE_DOUBLE_TWO_PI)); } }
	// Minibüsü rampaya oyuncu sürer; yolun sonunda ekran kararır, güvertede açılır.
	if (TunnelOut < 0.f) { if (bDriving && bOnDuty && PadFar(VanAt) < 62.0) { TunnelOut = 0.f; Fade(0.f, 1.f, 0.9f); } return; }
	TunnelOut += Dt;
	if (TunnelOut > 1.1f) { LeaveTunnel(); Fade(1.f, 0.f, 1.2f); UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA tünelden güverteye, %.0f sn"), WalkTime); }
}

/** Alıcının başında: sol sağ kadran (televizyonda kanal), yukarı aşağı ses, Q bant, E aç kapa; B elini çeker. Bakış serbesttir. false: eller boşaldı. */
bool AA9ExpeditionController::HandSets(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	UA9MediaSet* S = Sets.IsValidIndex(Tuning) ? Sets[Tuning].Get() : nullptr;
	if (!S || !PC || LiftSide >= -1) { Tuning = -1; return false; }
	const bool bFree = !IsMenuUp();
	auto Hit = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (bFree && PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (bFree && PC->IsInputKeyDown(K)) { return true; } } return false; };
	const TCHAR* const Tick = S->IsTape() ? TEXT("/Game/Aether9/Expedition/Audio/SW_BT_Tus") : TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik");
	if (S->IsTv())
	{
		const int32 Hop = (Hit({ EKeys::D, EKeys::Right, EKeys::Gamepad_DPad_Right }) ? 1 : 0) - (Hit({ EKeys::A, EKeys::Left, EKeys::Gamepad_DPad_Left }) ? 1 : 0);
		if (Hop) { S->Turn(static_cast<float>(Hop), Dt); PlayOne(Tick, 0.8f, 0.7f); }
	}
	else
	{
		const float Stick = bFree ? PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX) : 0.f;
		const float Way = FMath::Clamp((Held({ EKeys::D, EKeys::Right, EKeys::Gamepad_DPad_Right }) ? 1.f : 0.f) - (Held({ EKeys::A, EKeys::Left, EKeys::Gamepad_DPad_Left }) ? 1.f : 0.f) + (FMath::Abs(Stick) > 0.12f ? Stick : 0.f), -1.f, 1.f);
		if (Way != 0.f) { S->Turn(Way, Dt); }
		if (Hit({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) { S->NextBand(); PlayOne(Tick, 0.8f); }
	}
	const int32 Loud = (Hit({ EKeys::W, EKeys::Up, EKeys::Gamepad_DPad_Up }) ? 1 : 0) - (Hit({ EKeys::S, EKeys::Down, EKeys::Gamepad_DPad_Down }) ? 1 : 0);
	if (Loud) { S->Louder(Loud); PlayOne(Tick, 0.25f, 1.5f); }
	if (Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left })) { S->Toggle(); PlayOne(Tick, 0.9f, 0.85f); }
	if (Hit({ EKeys::Q, EKeys::B, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { Tuning = -1; return false; }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, S->IsTape() ? TEXT("Tape recorder") : S->IsTv() ? TEXT("Television") : TEXT("Radio set"), {
			{ { EKeys::Gamepad_LeftX, EKeys::Gamepad_DPad_Right }, TEXT("A / D"), S->IsTape() ? TEXT("Rewind or wind on") : S->IsTv() ? TEXT("Change the channel") : TEXT("Turn the dial"), true },
			{ { EKeys::Gamepad_FaceButton_Top }, TEXT("R"), S->IsTape() ? TEXT("Next tape") : S->IsTv() ? TEXT("") : TEXT("AM or shortwave") },
			{ { EKeys::Gamepad_DPad_Up }, TEXT("W / S"), TEXT("Volume") },
			{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), S->IsTape() ? (S->IsOn() ? TEXT("Stop the tape") : TEXT("Play the tape")) : S->IsOn() ? TEXT("Switch off") : TEXT("Switch on") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Step back") } }, 2);
	}
	return true;
}

void AA9ExpeditionController::BeginWalk(bool bForce)
{
	bFed = bCalled = false;
	if (bWalk || Phase != EA9ExPhase::Preflight || (!bForce && (CVarWalk.GetValueOnGameThread() == 0 || TestPilot())) || !WalkParts[0] || !Pilot.IsValid()) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	bWalk = true;
	A9MoonMaps::Hold(false);                      // yeryüzünde Ay'ın dokuları (85 MB) tutulmaz; Ay'a dönerken SetPhase geri ister
	WalkAt = FVector(-9.2, -19.6, Deck);
	WalkYaw = -48.f; WalkPitch = 34.f;            // ilk bakış: roket boydan boya
	WalkSpeed = FVector::ZeroVector;
	WalkTime = WalkStep = WalkStill = 0.f;
	WalkDuck = WalkFall = 0.f;
	if (UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>()) { ShockHandle = Burst->OnShock.AddUObject(this, &AA9ExpeditionController::WalkShock); }
	LiftAt = Deck; LiftV = 0.0; LiftSide = -1; WalkEnd = -1.f;
	EnterTunnel();
	if (A9Base::FloorUp(HangarStart.X, HangarStart.Y) > -2.0 && Allowed(FromTunnel(HangarStart), LiftSide))
	{
		// Sefer Hangar B'de, yük asansörünün önünde başlar: açık kapıdan güneş girer, dışarısı üssün şehridir (sahibin isteği, 25 Aralık). Koridor yerinde durur, yürüyerek gidilir.
		WalkAt = FromTunnel(HangarStart);
		WalkYaw = 170.f; WalkPitch = 3.f;
	}
	bOnDuty = bForce; bMorning = false;
	MapGo = -1; MapFirst = -1.f;
	const FString Arrive = ArriveAt; ArriveAt.Reset();
	const int32 ArrivePin = Arrive.IsEmpty() ? -1 : UA9MapTable::Pins().IndexOfByPredicate([&Arrive](const UA9MapTable::FPin& P) { return P.Id == (Arrive == TEXT("rampa") ? FString(TEXT("us")) : Arrive); });
	if (ArrivePin >= 0) { StartAtHome(); GoToPin(ArrivePin); if (Arrive == TEXT("rampa")) { bOnDuty = true; } }      // yeni Dünya haritasından gelindi: hangarın önü, oradan rokete yürünür
	else if (!bForce && !bTookOver) { StartAtHome(); MapFirst = 3.f; TryOpening(); }
	const int32 Force = CVarLastLine.GetValueOnGameThread();
	bClearDawn = Force > 0 || (Force == 0 && !bForce && A9FlightLog::GetStat(TEXT("Launches")) >= 5.f && A9FlightLog::GetStat(TEXT("AirBurst")) < 1.f);
	BurstIn = bClearDawn ? 9.f : -1.f;
	Pilot->DisableInput(PC);
	SetCinematicView(true);
	Camera->SetFieldOfView(78.f);
	AlarmDown = false; AlarmTurn = 0.f; AlarmBack = -1.f;
	for (int32 i = 0; i < 2; ++i)
	{
		UStaticMeshComponent* C = AddMesh(i ? TEXT("/Game/Aether9/Expedition/Meshes/SM_PS_AlarmKol") : TEXT("/Game/Aether9/Expedition/Meshes/SM_PS_Alarm"), Site);
		if (!C) { continue; }
		// Yüzü yürüyüş yoluna bakar; kolun menteşesi kutunun önündedir.
		C->SetRelativeLocationAndRotation(Out(AlarmPost + (i ? FVector(0.0, 0.113, 1.25) : FVector::ZeroVector)) * 100.0, FRotator(0.0, -90.0, 0.0));
		Alarm[i] = C;
	}
	if (!LiftLoop) { LiftLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Asansor")); }
	// Yalnız oyuncunun yakınındaki lambalar gerçek ışık verir; gölge yoktur.
	static const FVector Lamp[] = { FVector(-9.6, -17.9, 31.3), FVector(-0.2, -20.6, 31.3), FVector(8.2, -17.6, 31.3), FVector(0, 0, 0), FVector(14.5, -9.5, 126.9), FVector(9.9, -7.0, 126.7), FVector(3.2, -5.4, 126.6), FVector(0.4, -4.6, 126.6) };
	for (int32 i = 0; i < UE_ARRAY_COUNT(Lamp); ++i)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(i == 3 ? static_cast<USceneComponent*>(WalkParts[1].Get()) : static_cast<USceneComponent*>(Site.Get()));
		L->SetRelativeLocation(i == 3 ? FVector(30.0, 30.0, 215.0) : Out(Lamp[i]) * 100.0);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(i >= 6 ? 9000.f : (i == 3 ? 30000.f : 90000.f));
		L->SetLightColor(i >= 6 ? FLinearColor(0.92f, 0.97f, 1.f) : FLinearColor(1.f, 0.78f, 0.50f));
		L->SetAttenuationRadius(i >= 6 ? 620.f : 900.f);
		L->SetSourceRadius(6.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		WalkLights.Add(L);
	}
	{
		// Alarm kutusunun kendi başlığı: levhayı ve kolu her havada, her saatte okutur.
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Site.Get());
		L->SetRelativeLocation(Out(AlarmPost + FVector(0.0, 0.30, 1.60)) * 100.0);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(2600.f);
		L->SetLightColor(FLinearColor(1.f, 0.78f, 0.50f));
		L->SetAttenuationRadius(130.f);
		L->SetSourceRadius(4.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		WalkLights.Add(L);
	}
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA yürüyüşü başladı, hava %s %.2f"), bSnow ? TEXT("kar") : TEXT("yağmur"), Wet);
}

/** Güverteden üsse dönüş: görev bırakılır, kaybolmaz; kapıda yeniden yazılınca sürer. */
void AA9ExpeditionController::BackToBase()
{
	bOnDuty = false;
	EnterTunnel();
	RideAt[0] = VanAt = FVector(150.0, 2.4, 0.02); RideYaw[0] = VanYaw = 180.0;
	if (RideMesh[0]) { RideMesh[0]->SetRelativeLocationAndRotation(Out(VanAt) * 100.0, FRotator(0.0, -VanYaw, 0.0)); }
	EnterVan(0);
	Fade(1.f, 0.f, 1.2f);
	UE_LOG(LogA9Walk, Display, TEXT("[A9] SERBEST: güverteden üsse dönüldü"));
}

void AA9ExpeditionController::EndWalk()
{
	if (!bWalk) { return; }
	OpenMap(false);
	LeaveTunnel();
	bWalk = false;
	ClearRoom();
	if (UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>()) { Burst->OnShock.Remove(ShockHandle); }
	for (UPointLightComponent* L : WalkLights) { if (L) { L->DestroyComponent(); } }
	WalkLights.Reset();
	for (TObjectPtr<UStaticMeshComponent>& C : Alarm) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (Siren && !AlarmDown) { Siren->Stop(); }
	if (LiftLoop) { LiftLoop->Stop(); LiftLoop->DestroyComponent(); LiftLoop = nullptr; }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && Pilot.IsValid()) { Pilot->EnableInput(PC); }
	SetCinematicView(false);
	Fade(1.f, 0.f, 1.4f);
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA yürüyüşü bitti: %.0f sn"), WalkTime);
}

FString AA9ExpeditionController::WalkDebug(const FString& Command, float A, float B, float C)
{
	if (InOpening() && Command != TEXT("acilis") && Command != TEXT("bak") && Command != TEXT("git")) { EndOpening(); if (IsIndoors()) { PassIndoor(-1); } Fade(1.f, 0.f, 0.1f); }      // sınama komutu açılışı keser
	if (Command == TEXT("sirket")) { return CompanyText(FMath::RoundToInt32(A), B, C); }
	if (Command == TEXT("metal")) { if (B > 0.f) { MetalHeat[FMath::Clamp(FMath::RoundToInt32(A), 0, RideN - 1)] = B; CoolTicks = 0; } return FString::Printf(TEXT("METAL arac %d: %.0f C ustu, tik %d, dalga %.2f"), FMath::RoundToInt32(A), MetalHeat[FMath::Clamp(FMath::RoundToInt32(A), 0, RideN - 1)], CoolTicks, MaySlosh); }
	if (Command == TEXT("acilis")) { const int32 K = FMath::RoundToInt32(A); if (K == 0) { return OpenText(); } if (K == 20) { UseOpen(); } else if (K == 21) { WalkYaw = B; WalkPitch = C; } else if (K == 22) { Op.Beat = FMath::RoundToInt32(B); Op.For = C; } else if (K == 23) { PutWalker(FVector(47.25 - C, 2318.5 + B, 0.0)); } else { if (K > 1 && K < 8) { Fade(1.f, 0.f, 0.5f); } OpenStep(static_cast<EOpen>(FMath::Clamp(K, 1, 9))); } return OpenText(); }
	if (Command != TEXT("harita")) { MapFirst = -1.f; OpenMap(false); }      // sınama komutu haritayı kapatır
	if (Command == TEXT("yuru")) { BeginWalk(true); }
	else if (Command == TEXT("git")) { GoTo = FVector2D(A, B); GoFor = 40.f; }
	else if (Command == TEXT("harita")) { return MapTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("dolap")) { UseCabinet(); }
	else if (Command == TEXT("tunel")) { if (bWalk) { EnterTunnel(); WalkAt = FromTunnel(FVector(A, B, 0.0)); } }
	else if (Command == TEXT("yer")) { LeaveTunnel(); WalkAt.X = A; WalkAt.Y = B; if (C > 0.f) { LiftAt = WalkAt.Z = C > 60.f ? Upper : Deck; LiftSide = C > 60.f ? 1 : -1; LiftV = 0.0; } }
	else if (Command == TEXT("bin")) { EnterVan(FMath::RoundToInt(A)); }
	else if (Command == TEXT("in")) { LeaveVan(); }
	else if (Command == TEXT("radyo") && CarSet) { if (A == 2.f) { CarSet->NextPreset(); } else { CarSet->SetOn(A > 0.f); } return CarSet->State(); }
	else if (Command == TEXT("van")) { VanAt.X = A; VanAt.Y = B; VanYaw = C; RideAt[RideNow] = VanAt; RideYaw[RideNow] = C; DriveV = 0.0; if (Van) { Van->SetRelativeLocationAndRotation(Out(VanAt) * 100.0, FRotator(0.0, -VanYaw, 0.0)); } }
	else if (Command == TEXT("catal")) { ForkTest = A; ForkTestFor = B; }
	else if (Command == TEXT("saha")) { if (A > 0.f) { YardTest = A; } else if (A < 0.f) { UseYard(); } return YardText(); }
	else if (Command == TEXT("merkez")) { return MissionTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("yaz")) { return TypeTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("binis")) { BoardTrain(A > 0.f); if (B != 0.0) { WalkYaw = static_cast<float>(B); } return RailText(0.f); }
	else if (Command == TEXT("tren")) { return RailText(A); }
	else if (Command == TEXT("hat")) { PutOnRail(A, B, false); return RailText(0.f); }
	else if (Command == TEXT("yakit")) { return BowserText(A); }
	else if (Command == TEXT("boya")) { if (B > 0.f) { PaintTest(FMath::RoundToInt32(A), B); } return PaintText(); }
	else if (Command == TEXT("kaynak")) { if (A > 0.f) { UseWeld(); } return WeldText(); }
	else if (Command == TEXT("zincir")) { if (A > 0.f) { ChainTest = A; } return ChainText(); }
	else if (Command == TEXT("sandik")) { return CargoText(); }
	else if (Command == TEXT("sur")) { DriveTestGas = A; DriveTestTurn = B; DriveTest = C; }
	else if (Command == TEXT("huey")) { return HeliTest_(FMath::RoundToInt32(A), B, C); }
	else if (Command == TEXT("moto")) { return MotoTest(FMath::RoundToInt32(A), B, C); }
	else if (Command == TEXT("bisiklet"))
	{
		// 1 bin, 2 in, 3 pedal dönüş (8 sn), 4 x y yön(yalnız iki sayı: 4 x y), 5 yön hız, 6 fren (4 sn)
		if (A == 1.f) { EnterBike(); } else if (A == 2.f) { LeaveBike(); } else if (A == 3.f) { BikeTestIn = FVector(B, C, 0.0); BikeTest = 8.f; }
		else if (A == 4.f) { BikeNow.X = B; BikeNow.Y = C; BikeNow.bReady = false; PoseBike(0.f); } else if (A == 5.f) { BikeNow.Yaw = FMath::DegreesToRadians(static_cast<double>(B)); BikeNow.V = C; BikeNow.Lean = BikeNow.Steer = 0.0; BikeNow.bReady = false; BikeHits = 0; BikeWorst = 0.f; }
		else if (A == 6.f) { BikeTestIn = FVector(0.0, 0.0, 1.0); BikeTest = 4.f; }
		return BikeText();
	}
	else if (Command == TEXT("yan")) { return StaffBeside(FMath::RoundToInt(A), B); }
	else if (Command == TEXT("kadro")) { if (A > 0.f) { StaffBell = A; } return StaffText(); }
	else if (Command == TEXT("ev")) { if (A != 0.f || B != 0.f) { PutAtHome(A, B); } return HomeText(); }
	else if (Command == TEXT("gok")) { return SkyTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("polis")) { return MeetPatrol(A == 0.f ? 14.f : A, B); }
	else if (Command == TEXT("kasaba")) { if (A != 0.f || B != 0.f) { PutInTown(A, B); } return TownText(); }
	else if (Command == TEXT("orman")) { if (A > 0.f) { PutOnTrail(A, B); } return TrailText(); }
	else if (Command == TEXT("asansor")) { if (A > 0.f) { PressHoist(); } return HoistText(); }
	else if (Command == TEXT("ic")) { return IndoorTest(FMath::RoundToInt32(A), B, C); }
	else if (Command == TEXT("alet")) { return SiloToolsTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("pompa")) { PumpTest = A > 0.f ? 1 : 0; return PumpText(); }
	else if (Command == TEXT("uyan")) { return WakeTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("silo")) { return SiloTest(FMath::RoundToInt32(A)); }
	else if (Command == TEXT("salter")) { const bool bNear = NearSiloSwitch(); PullSiloSwitch(); return FString::Printf(TEXT("SALTER yakin %d guc %.2f"), bNear ? 1 : 0, SiloPower); }
	else if (Command == TEXT("gol"))
	{
		// 1 otur, 2 kalk, 3 balık şimdi sıçrasın, 4 radyo, 5 istasyon <yön>, 6 kitap aç ya da kapat, 7 sayfa <yön>, 8 bakış <yön> <yukarı>
		if (A == 1.f) { SitDown(); } else if (A == 2.f) { StandUp(); } else if (A == 3.f) { FishIn = 0.f; } else if (A == 4.f) { LakeRadio(0); } else if (A == 5.f) { LakeRadio(B < 0.f ? -1 : 1); }
		else if (A == 6.f) { LakeRead(0); } else if (A == 7.f) { LakeRead(B < 0.f ? -1 : 1); } else if (A == 8.f) { WalkYaw = B; WalkPitch = C; } else if (A == 9.f) { FriendStill = 60.f; }
		return LakeText();
	}
	else if (Command == TEXT("olta")) { return RodTest(FMath::RoundToInt32(A), B); }
	else if (Command == TEXT("vinc"))
	{
		// vinc bin | in | kol <dönüş> <bom> <halat> 6 sn | tak: 1 bin, 2 in, 3 tak ya da bırak, 4 kolları bırak; 10: konum (dönüş, bom)
		if (A == 1.f) { EnterCrane(); } else if (A == 2.f) { LeaveCrane(); } else if (A == 3.f) { RigCrane(); } else if (A == 4.f) { CraneInput = FVector::ZeroVector; CraneTest = 0.f; }
		else if (A == 5.f) { CraneInput = FVector(B, C, 0.0); CraneTest = 60.f; } else if (A == 6.f) { CraneInput = FVector(0.0, 0.0, B); CraneTest = 60.f; } else if (A == 10.f) { CraneSlew = B; CraneLuff = C; CraneHook = CraneTip(); CraneHookV = CraneRate = FVector::ZeroVector; }
		return CraneText();
	}
	else if (Command == TEXT("comel")) { WalkDuck = 1.f; WalkFall = -A; }
	else if (Command == TEXT("bak")) { WalkYaw = A; WalkPitch = B; }
	else if (Command == TEXT("alarm")) { PullAlarm(); }
	const FVector2D Q = ToArm(WalkAt);
	if (bDriving) { return FString::Printf(TEXT("ARAC %d yer %.2f %.2f yön %.1f hız %.2f m/s vites %d devir %.0f, yolda %d hava %.0f"), RideNow, VanAt.X, VanAt.Y, VanYaw, DriveV, DriveGear, DriveRpm, OnRoad(VanAt) ? 1 : 0, DriveAir); }
	return FString::Printf(TEXT("RAMPA %d yer %.2f %.2f %.2f, kol %.2f %.2f, asansör %.1f (%d), izinli %d"), bWalk ? 1 : 0, WalkAt.X, WalkAt.Y, WalkAt.Z, Q.X, Q.Y, LiftAt, LiftSide, Allowed(WalkAt, LiftSide) ? 1 : 0);
}

void AA9ExpeditionController::PullAlarm()
{
	if (AlarmDown) { return; }
	AlarmDown = true;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.55f, 1.5f);
	UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>();
	const bool bReal = Burst && Burst->IsWaiting();
	const double Left = bReal ? Burst->ShockIn() : 0.0;
	if (!Siren)
	{
		// Siren rampanın dışındaki kulededir: uzaktan, bir yönden gelir.
		Siren = NewObject<UAudioComponent>(this);
		Siren->SetupAttachment(Site);
		Siren->SetSound(LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_PS_Siren.SW_PS_Siren"), nullptr, LOAD_NoWarn | LOAD_Quiet));
		Siren->bAllowSpatialization = true;
		Siren->bOverrideAttenuation = true;
		Siren->AttenuationOverrides.bAttenuate = false;
		Siren->AttenuationOverrides.bSpatialize = true;
		Siren->bAutoActivate = false;
		Siren->SetRelativeLocation(Out(FVector(-60.0, -75.0, 40.0)) * 100.0);
		Siren->RegisterComponent();
	}
	Siren->SetVolumeMultiplier(0.55f);
	Siren->Play();
	if (bReal)
	{
		// Camlardan uzaklaşmak zaman ister: yirmi saniyeden azı herkese yetmez.
		Burst->SetEnd(Left >= 20.0 ? TEXT("PS_Safe") : TEXT("PS_Late"));
		A9FlightLog::AddStat(Left >= 20.0 ? TEXT("AlarmInTime") : TEXT("AlarmLate"));
	}
	else { AlarmBack = 4.f; Say(TEXT("PS_False")); }
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA alarm: %s, dalgaya %.0f s"), bReal ? TEXT("gerçek") : TEXT("boş"), Left);
}

void AA9ExpeditionController::WalkShock(const FVector& Way, double KPa)
{
	if (!bWalk) { return; }
	// Dalganın arkasındaki rüzgâr: u = 5 dp / (7 p0) x ses hızı; 5 kPa'da yaklaşık 12 m/s.
	const double Wind = 5.0 * KPa / (7.0 * 101.3) * 340.0;
	const bool bShelter = UnderRoof() || InCage(WalkAt), bLow = WalkDuck > 0.6f;
	if (!bShelter) { WalkSpeed += Out(Way) * Wind * (bLow ? 0.03 : 0.20); }
	if (!bShelter && !bLow && Wind > 6.0) { WalkFall = 3.6f; }
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA dalga: rüzgâr %.0f m/s, %s"), Wind, bShelter ? TEXT("korunaklı") : (bLow ? TEXT("çömelmiş, ayakta kaldı") : TEXT("düştü")));
}

void AA9ExpeditionController::TickWalk(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	WalkTime += Dt;
	{
		// Batı kırından SILO-4'ün üstüne yürüyen, silonun içinde sayılmaz; siloya ancak bir yerden varılarak girilir.
		static FVector2D Was(0.0, 0.0);
		const FVector2D Now(ToTunnel(WalkAt));
		if (FVector2D::Distance(Was, Now) > 12.0) { A9Base::OverSilo() = false; }
		if (LiftSide < -1 && !A9Base::InSilo(Now.X, Now.Y) && A9Base::InField(Now.X, Now.Y)) { A9Base::OverSilo() = Now.X < -72.0; }
		Was = Now;
	}
	BareTown(Dt);
	TickCargo(Dt);
	TickChain(Dt, LiftSide < -1 && !IsMenuUp() && NearChain() && NearYard() < 0 && (PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom)));
	TickWeld(Dt);
	TickMayDoors(Dt);
	TickPaint(Dt);
	TickCooling(Dt);
	TickMay(Dt);
	TickOpening(Dt);
	TickYard(Dt, LiftSide < -1 && !IsMenuUp() && NearYard() == 1 && (PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom)));
	if (bRelief) { TickRelief(Dt); if (IsActorBeingDestroyed()) { return; } }
	if (WalkEnd >= 0.f) { WalkEnd += Dt; if (WalkEnd > 0.75f) { EndWalk(); } return; }
	if (MapFirst > 0.f && !IsMenuUp()) { MapFirst -= Dt; if (MapFirst <= 0.f) { OpenMap(true); } }      // yeni oyun haritayla açılır: ilk karar oyuncunundur
	if (TickMap(Dt)) { if (IsActorBeingDestroyed()) { return; } TickTunnel(Dt); return; }
	const bool bFree = !IsMenuUp();
	if (BurstIn > 0.f && bFree && LiftSide > -2)
	{
		BurstIn -= Dt;
		if (BurstIn <= 0.f)
		{
			UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>();
			if (Burst && Burst->Begin(4.0, 24.0, 35.0)) { Burst->SetEnd(TEXT("PS_Hurt")); A9FlightLog::AddStat(TEXT("AirBurst")); }
		}
	}
	auto Hit = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (bFree && PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (bFree && PC->IsInputKeyDown(K)) { return true; } } return false; };
	auto Axis = [&](const FKey& K) { const float V = bFree ? PC->GetInputAnalogKeyState(K) : 0.f; return FMath::Abs(V) > 0.12f ? V : 0.f; };
	auto Leave = [&]() { WalkEnd = 0.f; Fade(0.f, 1.f, 0.7f); };
	// Yeryüzünden kokpite sıçrama yoktur (sahibin kararı, 27 Aralık 01:45): kapsüle yürüyerek girilir. Eskiden Enter ve Basit düzeyde E de yürüyüşü bitiriyordu.
	bProceed = false;

	float MX = 0.f, MY = 0.f;
	if (bFree) { PC->GetInputMouseDelta(MX, MY); }
	WalkYaw = FRotator::NormalizeAxis(WalkYaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * (70.f + 90.f * FMath::Abs(Axis(EKeys::Gamepad_RightX))) * Dt);      // yarım çubuk ince ayar, tam çubuk hızlı dönüş
	WalkPitch = FMath::Clamp(WalkPitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 70.f * Dt, -75.f, 86.f);
	float Ahead = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) - (Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftY), -1.f, 1.f);
	const float Side = FMath::Clamp((Held({ EKeys::D, EKeys::Right }) ? 1.f : 0.f) - (Held({ EKeys::A, EKeys::Left }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
	if (GoFor > 0.f)      // a9.Sefer git: sınamada oyuncu gibi yürür (bakışı hedefe çevirir, çubuğu iter); duvarlardan geçemez
	{
		GoFor -= Dt;
		const FVector At = ToTunnel(WalkAt);
		const FVector2D To = (A9Base::InHome(At.X, At.Y) ? FVector2D(47.25 - GoTo.Y, 2318.5 + GoTo.X) : GoTo) - FVector2D(At);
		if (To.Size() < 0.16 || GoFor <= 0.f || bDriving) { UE_LOG(LogA9Walk, Display, TEXT("[A9] GIT %s, kalan %.2f m"), To.Size() < 0.16 ? TEXT("vardi") : TEXT("VARAMADI"), To.Size()); GoFor = 0.f; }
		else { WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)))); WalkPitch = -4.f; Ahead = To.Size() < 0.5 ? 0.45f : 1.f; }
	}
	TickCrane(Dt);
	if (bCrane)
	{
		// Vinç: A D kule, W S bom, Q Z ya da tetikler halat; boşluk ya da A takar ve bırakır, E ya da X kabinden iner.
		WalkYaw = FMath::Clamp(WalkYaw, -110.f, 110.f);
		const float Haul = FMath::Clamp((Held({ EKeys::Q, EKeys::PageUp }) ? 1.f : 0.f) - (Held({ EKeys::Z, EKeys::PageDown }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis), -1.f, 1.f);
		if (CraneTest > 0.f) { CraneTest -= Dt; if (CraneTest <= 0.f) { CraneInput = FVector::ZeroVector; } }
		else { CraneInput = FVector(-Side, Ahead, Haul); }
		if (Hit({ EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom })) { RigCrane(); }
		if (Hit({ EKeys::E, EKeys::F, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Right })) { LeaveCrane(); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Crane"), {
				{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Turn the crane and raise the boom") },
				{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("Q / Z"), TEXT("Cable up / down") },
				{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("SPACE"), CraneHeld >= 0 ? TEXT("Unhook the load") : TEXT("Hook on the load"), CraneHeld < 0 },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), TEXT("Climb down") } }, 2);
		}
		TickTunnel(Dt);
		return;
	}
	if (bHeli)
	{
		// Huey: W A S D ya da sol çubuk eğim, boşluk ve C ya da tetikler yükselme ve alçalma, Q ve E ya da X ve B kuyruk, yerde duruyorken E ya da X iner (her araçta aynı tuş; eski F ve Y de iner). Uzay aracıyla aynı mantık.
		WalkYaw = FMath::Clamp(WalkYaw, -135.f, 135.f);
		const float Rise = FMath::Clamp((Held({ EKeys::SpaceBar }) ? 1.f : 0.f) - (Held({ EKeys::C, EKeys::LeftControl }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis), -1.f, 1.f);
		const float Tail = (Held({ EKeys::Q, EKeys::Gamepad_FaceButton_Left }) ? 1.f : 0.f) - (Held({ EKeys::E, EKeys::Gamepad_FaceButton_Right }) ? 1.f : 0.f);
		if (RescueHaulFor > 0.f) { RescueHaulFor -= Dt; }
		TickRescue(Dt, RescueHaulFor > 0.f ? RescueHaul : bHoist ? Rise : 0.f, bHoist ? FVector2D(-Side, -Ahead) : FVector2D::ZeroVector);
		TickHeli(Dt, Rise, Ahead, -Side, HeliSince > 0.6f && HeliRest <= 0.8f ? Tail : 0.f);
		const bool bDown = HeliNow.Skids > 2 && A9Heli::Air(HeliNow) < 0.4;
		HeliRest = bDown && Rise <= 0.05f ? HeliRest + Dt : 0.f;                 // yeni indiyse kuyruk tuşu kapıyı açmasın
		const bool bStep = HeliRest > 0.8f;
		if (bHeli && bDown && HeliSince > 0.8f && (Hit({ EKeys::F, EKeys::Gamepad_FaceButton_Top }) || (bStep && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left })))) { LeaveHeli(); }
		if (UA9PadGuide::Wants(this))
		{
			if (bHoist) { UA9PadGuide::Offer(this, TEXT("Rescue hoist"), {
				{ { EKeys::Gamepad_LeftTriggerAxis }, TEXT("C"), Rescue.bLoaded ? TEXT("") : TEXT("Net down"), !Rescue.bLoaded },
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("SPACE"), TEXT("Net up"), Rescue.bLoaded },
				{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Tell the pilot where to move") } }, 2); }
			else { UA9PadGuide::Offer(this, TEXT("Helicopter"), {
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("SPACE"), HeliNow.Rotor < 0.9 ? TEXT("Wait: the rotor is coming up to speed") : TEXT("Climb"), bDown },
				{ { EKeys::Gamepad_LeftTriggerAxis }, TEXT("C"), TEXT("Descend") },
				{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Lean: fly that way") },
				{ { EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Right }, TEXT("Q / E"), bStep ? TEXT("") : TEXT("Turn the tail") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), bStep ? TEXT("Get out") : TEXT("") } }, 2); }
		}
		TickTunnel(Dt);
		return;
	}
	if (bMoto)
	{
		// Motosiklet: W ya da sağ tetik gaz, S ya da sol tetik fren (dururken geri iter), boşluk ya da B arka fren, Z X ya da omuz tuşları vites (kendi haline bırakılırsa ayak kendisi değiştirir), L far, H korna, E iner.
		WalkYaw = FMath::Clamp(WalkYaw, -125.f, 125.f);
		const float Gas = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_RightTriggerAxis), 0.f, 1.f), Stop = FMath::Clamp((Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftTriggerAxis), 0.f, 1.f);
		if (Hit({ EKeys::L, EKeys::Gamepad_DPad_Up })) { bHeadlights = !bHeadlights; bHeadlightsAsked = true; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.8f, 0.7f); }
		if (Hit({ EKeys::H, EKeys::Gamepad_LeftThumbstick })) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Korna_0"), 0.7f, 1.22f); }
		TickMoto(Dt, Gas, Stop, Held({ EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Right }) ? 1.f : 0.f, Side, Hit({ EKeys::X, EKeys::Gamepad_RightShoulder }) ? 1 : Hit({ EKeys::Z, EKeys::Gamepad_LeftShoulder }) ? -1 : 0);
		if (bMoto && MotoFall <= 0.f && FMath::Abs(MotoNow.U) < 1.0 && BikeSince > 0.8f && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left })) { LeaveMoto(); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Motorcycle"), {
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("W"), TEXT("Throttle"), MotoNow.U < 0.6 },
				{ { EKeys::Gamepad_LeftTriggerAxis }, TEXT("S"), TEXT("Brake") },
				{ { EKeys::Gamepad_LeftX }, TEXT("A / D"), TEXT("Steer") },
				{ { EKeys::Gamepad_FaceButton_Right }, TEXT("SPACE"), TEXT("Rear brake") },
				{ { EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }, TEXT("Z / X"), TEXT("Gear down / up") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), FMath::Abs(MotoNow.U) < 1.0 ? TEXT("Get off") : TEXT("") } }, 2);
		}
		TickTunnel(Dt);
		return;
	}
	if (bBike)
	{
		// Bisiklet: W ya da sağ tetik pedal, S ya da sol tetik fren (dururken geri iter), Shift ya da A asılma, H zil, E iner.
		WalkYaw = FMath::Clamp(WalkYaw, -125.f, 125.f);
		const float Push = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_RightTriggerAxis), 0.f, 1.f), Stop = FMath::Clamp((Held({ EKeys::S, EKeys::Down, EKeys::SpaceBar }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftTriggerAxis), 0.f, 1.f);
		if (Hit({ EKeys::H, EKeys::Gamepad_LeftThumbstick })) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Zil"), 0.7f); StaffBell = 0.6f; }
		TickBike(Dt, Push, Stop, Side, Held({ EKeys::LeftShift, EKeys::Gamepad_FaceButton_Bottom }));
		if (BikeNow.V < 1.2 && BikeSince > 0.8f && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left })) { LeaveBike(); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Bicycle"), {
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("W"), TEXT("Pedal"), BikeNow.V < 0.6 },
				{ { EKeys::Gamepad_LeftTriggerAxis }, TEXT("S"), TEXT("Brake") },
				{ { EKeys::Gamepad_LeftX }, TEXT("A / D"), TEXT("Steer") },
				{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("SHIFT"), TEXT("Pedal hard") },
				{ { EKeys::Gamepad_LeftThumbstick }, TEXT("H"), TEXT("Ring the bell") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), BikeNow.V < 1.2 ? TEXT("Get off") : TEXT("") } }, 2);
		}
		TickTunnel(Dt);
		return;
	}
	if (bSeated)
	{
		// Göl: R ya da Y radyo, sol sağ istasyon; B ya da sağ omuz kitap, içindeyken sol sağ sayfa, yukarı aşağı başka kitap; E kalkar.
		if (IsLakeReading())
		{
			WalkYaw -= MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 95.f * Dt; WalkPitch -= MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 70.f * Dt;
			if (Hit({ EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_RightShoulder })) { LakeRead(1); }
			if (Hit({ EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftShoulder })) { LakeRead(-1); }
			if (Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up })) { LakeRead(-2); }
			if (Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down })) { LakeRead(2); }
			if (Hit({ EKeys::Q, EKeys::B, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { LakeRead(0); }
			if (UA9PadGuide::Wants(this))
			{
				UA9PadGuide::Offer(this, TEXT("Book"), {
					{ { EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }, TEXT("A / D"), TEXT("Turn the page") },
					{ { EKeys::Gamepad_DPad_Up }, TEXT("W"), TEXT("Other book") },
					{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Close the book") } }, 2);
			}
		}
		else
		{
			if (Hit({ EKeys::F, EKeys::Gamepad_FaceButton_Bottom })) { TakeRod(!HoldsRod()); }
			if (HoldsRod()) { TickRod(Dt, Held({ EKeys::LeftMouseButton, EKeys::SpaceBar, EKeys::Gamepad_RightTrigger }), Hit({ EKeys::LeftMouseButton, EKeys::SpaceBar, EKeys::Gamepad_RightTrigger }), Held({ EKeys::RightMouseButton, EKeys::Gamepad_LeftTrigger })); }
			if (Hit({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) { LakeRadio(0); }
			if (Hit({ EKeys::Right, EKeys::Gamepad_DPad_Right })) { LakeRadio(1); }
			if (Hit({ EKeys::Left, EKeys::Gamepad_DPad_Left })) { LakeRadio(-1); }
			if (Hit({ EKeys::B, EKeys::Gamepad_RightShoulder })) { TakeRod(false); LakeRead(0); }
			if (SeatFor > 0.8f && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left })) { StandUp(); TickTunnel(Dt); return; }
			if (UA9PadGuide::Wants(this) && HoldsRod())
			{
				const int32 D = Rod.Do;
				UA9PadGuide::Offer(this, D == 6 ? TEXT("RodFish") : D == 7 ? TEXT("RodShow") : D == 4 ? TEXT("RodWait") : TEXT("Rod"), {
					{ { EKeys::Gamepad_RightTrigger }, TEXT("Left mouse"), D == 6 ? TEXT("Reel in, let go when it runs") : D == 7 ? TEXT("Let it go") : D == 4 ? TEXT("Strike when the float goes under") : TEXT("Hold and release to cast") },
					{ { EKeys::Gamepad_LeftTrigger }, TEXT("Right mouse"), D == 6 ? TEXT("Lift the rod") : TEXT("") },
					{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("F"), D == 6 ? TEXT("") : TEXT("Put the rod down") } }, 2);
			}
			else if (UA9PadGuide::Wants(this))
			{
				UA9PadGuide::Offer(this, TEXT("Lake"), {
					{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("F"), TEXT("Fishing rod") },
					{ { EKeys::Gamepad_FaceButton_Top }, TEXT("R"), TEXT("Radio") },
					{ { EKeys::Gamepad_DPad_Right }, TEXT("Right"), TEXT("Next station") },
					{ { EKeys::Gamepad_RightShoulder }, TEXT("B"), TEXT("Read a book") },
					{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), TEXT("Stand up") },
					{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") } }, 2);
			}
		}
		TickSeat(Dt);
		TickTunnel(Dt);
		return;
	}
	if (bDriving)
	{
		WalkYaw = FMath::Clamp(WalkYaw, -160.f, 160.f);
		static bool bGetOut = false;      // giderken E: ayak frende durur, araç durunca inilir; gaza basınca vazgeçilir
		float Pedal = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) - (Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis), -1.f, 1.f);
		if (bGetOut && (FMath::Abs(Pedal) > 0.1f || DriveStart < 0.8f)) { bGetOut = false; }
		if (bGetOut) { Pedal = DriveV > 0.0 ? -0.75f : 0.75f; }
		TickDrive(Dt, Pedal, Side, Held({ EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Right }));
		if (CarSet && RideVoice[RideNow] != 3 && DriveStart > 0.f && Hit({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) { CarSet->Toggle(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.7f); }
		if (CarSet && CarSet->IsOn() && Hit({ EKeys::T, EKeys::Gamepad_DPad_Right })) { CarSet->NextPreset(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.8f, 0.8f); }
		if (Hit({ EKeys::L, EKeys::Gamepad_DPad_Up })) { bHeadlights = !bHeadlights; bHeadlightsAsked = true; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.8f, 0.7f); }
		if (RideNow == Tug && Hit({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) { HitchAsked = true; }
		if (RideNow == Fork) { TickFork(Dt, (Held({ EKeys::R, EKeys::PageUp, EKeys::Gamepad_RightShoulder }) ? 1.f : 0.f) - (Held({ EKeys::F, EKeys::PageDown, EKeys::Gamepad_LeftShoulder }) ? 1.f : 0.f)); }
		if (RideVoice[RideNow] == 4) { if (Hit({ EKeys::H, EKeys::Gamepad_LeftThumbstick }) && Clock > ChimeUntil) { ChimeUntil = Clock + 9.2f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Korna_4"), 0.75f); } }
		else if (RideVoice[RideNow] == 5) { if (Hit({ EKeys::H, EKeys::Gamepad_LeftThumbstick })) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Korna"), 0.9f); DriveAir = FMath::Max(DriveAir - 2.5f, 0.f); } }
		else if (RideVoice[RideNow] != 3 && Hit({ EKeys::H, EKeys::Gamepad_LeftThumbstick })) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Korna_%d"), RideVoice[RideNow]), 0.8f); }
		// Rampaya araçla da yürüyerek de serbestçe çıkılır; sefer kulenin dibinde, oyuncu araçtan inip E ile yazılınca başlar.
		const bool bOutKey = DriveStart > 0.8f && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left });
		if (bOutKey && FMath::Abs(DriveV) >= 0.4) { bGetOut = true; }
		if (FMath::Abs(DriveV) < 0.4 && (bOutKey || bGetOut)) { bGetOut = false; LeaveVan(); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Van"), {
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("W"), TEXT("Drive"), FMath::Abs(DriveV) < 0.4 && DriveStart > 1.5f },
				{ { EKeys::Gamepad_LeftTriggerAxis }, TEXT("S"), TEXT("Brake and reverse") },
				{ { EKeys::Gamepad_LeftX }, TEXT("A / D"), TEXT("Steer") },
				{ { EKeys::Gamepad_FaceButton_Right }, TEXT("SPACE"), TEXT("Handbrake") },
				{ { EKeys::Gamepad_RightShoulder }, TEXT("R"), RideNow == Fork ? TEXT("Forks up") : TEXT(""), RideNow == Fork && A9Cargo::Ready() },
				{ { EKeys::Gamepad_LeftShoulder }, TEXT("F"), RideNow == Fork ? TEXT("Forks down") : TEXT("") },
				{ { EKeys::Gamepad_LeftThumbstick }, TEXT("H"), RideVoice[RideNow] == 3 ? TEXT("") : TEXT("Horn") },
				{ { EKeys::Gamepad_DPad_Up }, TEXT("L"), TEXT("Lights") },
				{ { EKeys::Gamepad_FaceButton_Top }, TEXT("R"), RideNow == Tug ? (FMath::Abs(DriveV) < 0.3 && CanHitch() ? HitchHint() : TEXT("")) : RideVoice[RideNow] == 3 ? TEXT("") : TEXT("Radio") },
				{ { EKeys::Gamepad_DPad_Right }, TEXT("T"), CarSet && CarSet->IsOn() ? TEXT("Next station") : TEXT("") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), FMath::Abs(DriveV) < 0.4 ? TEXT("Get out") : TEXT("") } }, 2);
		}
		TickTunnel(Dt);
		return;
	}
	if (IsReplyOpen())
	{
		if (Hit({ EKeys::E, EKeys::Q, EKeys::Escape, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Bottom })) { ReadReply(false); }
		TickTunnel(Dt); return;
	}
	if (bChair || bAboard) { TickTunnel(Dt); return; }
	if (bTyping) { TickTunnel(Dt); TickTypewriter(Dt); return; }
	if (IsPaperOpen())
	{
		// Gazete elde: sol sağ sayfa, Q ya da B bırakır.
		const int32 Leaf = (Hit({ EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_RightShoulder }) ? 1 : 0) - (Hit({ EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftShoulder }) ? 1 : 0);
		if (Leaf && PaperReader->Turn(Leaf)) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.12f); }
		if (Hit({ EKeys::Q, EKeys::B, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { ReadPaper(-1); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Newspaper"), {
				{ { EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }, TEXT("A / D"), TEXT("Turn the page") },
				{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Put the paper down") } }, 2);
		}
		Camera->SetWorldRotation(FRotator(WalkPitch, WalkYaw, 0.f));
		WalkSpeed = FVector::ZeroVector;
		TickTunnel(Dt);
		TickRoom(Dt);
		return;
	}
	if (Tuning >= 0 && HandSets(Dt))
	{
		Camera->SetWorldRotation(FRotator(WalkPitch, WalkYaw, 0.f));
		WalkSpeed = FVector::ZeroVector;
		TickTunnel(Dt);
		TickRoom(Dt);
		return;
	}
	if (InOpening() && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && UseOpen()) { return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearPaper() >= 0) { ReadPaper(NearPaper()); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearSet() >= 0)
	{
		Tuning = NearSet();
		if (!Sets[Tuning]->IsOn() && !Sets[Tuning]->IsTape()) { Sets[Tuning]->SetOn(true); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.9f); }
		return;
	}
	if (UA9PadGuide::Wants(this))
	{
		// Yanında durulan şey: kullanma kodunun kendi sorularıyla.
		FString Use;
		if (LiftSide < -1)
		{
			const FVector At = ToTunnel(WalkAt);
			const FVector Box = FromTunnel(CabinetAt) - WalkAt;
			if (const FString Own = OpenUse(); !Own.IsEmpty()) { Use = Own; }
			else if (const FString Can = PaintUse(); !Can.IsEmpty()) { Use = Can; }
			else if (const FString Hood = MayHoodUse(); !Hood.IsEmpty()) { Use = Hood; }
			else if (const FString Fuel = BowserUse(); !Fuel.IsEmpty()) { Use = Fuel; }
			else if (NearBook() >= 0) { Use = TEXT("Read the company book"); }
			else if (TunnelOut < 0.f && !A9Base::Indoors() && A9Base::InField(At.X, At.Y) && FVector2D::Distance(FVector2D(At), FVector2D(330.0, 0.0)) < 78.0) { Use = TEXT("Report for the launch"); }
			else if (NearWeld() >= 0) { Use = WeldHint(); }
			else if (NearPump()) { Use = A9Base::ClientStock(5) > 1.0 ? TEXT("Hold: fill the tank") : TEXT("The pump is dry. The tanker has not come yet."); }
			else if (RideDoor(At) >= 0) { WarmCab(RideDoor(At)); Use = RideDoor(At) == 0 ? TEXT("Drive the van") : RideDoor(At) == 1 ? TEXT("Drive the truck") : RideDoor(At) == 2 ? TEXT("Drive the bus") : RideDoor(At) == 3 ? TEXT("Drive the pickup") : RideDoor(At) == 4 ? TEXT("Drive the tractor") : RideDoor(At) == Tug ? TEXT("Drive the tow tug") : RideDoor(At) == Fork ? TEXT("Drive the forklift") : RideDoor(At) == May ? TEXT("Drive MAY") : RideDoor(At) > May ? TEXT("Drive the company tanker") : TEXT("Drive İsmænd"); }
			else if (AtMoto(At)) { Use = MotoFall > 0.f ? TEXT("Lift the motorcycle") : TEXT("Ride the motorcycle"); }
			else if (AtHeli(At)) { Use = TEXT("Fly the helicopter"); }
			else if (AtBike(At)) { Use = TEXT("Ride the bicycle"); }
			else if (NearSiloSwitch()) { Use = TEXT("Main lights"); }
			else if (const TCHAR* Woke = WakeHint()) { Use = Woke; }
			else if (NearSiloHatch()) { Use = SiloPower < 5.f ? TEXT("Roof hatch (no power)") : TEXT("Roof hatch"); }
			else if (NearPaper() >= 0) { Use = A9Papers::All()[PaperIs[NearPaper()]].bFile ? TEXT("Read the file") : TEXT("Read the newspaper"); }
			else if (NearSet() >= 0) { Use = Sets[NearSet()]->IsTv() ? TEXT("Use the television") : Sets[NearSet()]->IsTape() ? TEXT("Use the tape recorder") : TEXT("Use the radio"); }
			else if (NearPoll()) { Use = TEXT("Call the poll"); }
			else if (NearFood()) { Use = TEXT("Ask for breakfast"); }
			else if (NearBar()) { Use = TEXT("Ask for the usual"); }
			else if (NearJuke()) { Use = JukeVoice ? TEXT("Stop the record") : TEXT("Play a record"); }
			else if (NearScope()) { Use = TEXT("Move the probe"); }
			else if (NearCallbox()) { Use = TEXT("Push to talk"); }
			else if (const int32 L = NearLab()) { Use = L == 2 ? (bLabTap ? TEXT("Turn off the tap") : TEXT("Turn on the tap")) : LabWeights >= 5 ? TEXT("Take the weights off") : TEXT("Put on a weight"); }
			else if (NearYard() >= 0) { Use = YardHint(); }
			else if (NearChain()) { Use = ChainHint(); }
			else if (NearCrate() >= 0) { Use = A9Cargo::IsOpen(NearCrate()) ? TEXT("Close the crate") : TEXT("Open the crate"); }
			else if (NearChair()) { Use = TEXT("Sit at the console"); }
			else if (NearCoach()) { Use = TEXT("Board the train"); }
			else if (NearReply()) { Use = TEXT("Read the letter"); }
			else if (NearTypewriter()) { Use = TEXT("Write a letter"); }
			else if (NearPhone()) { Use = TEXT("Call home"); }
			else if (NearFountain()) { Use = TEXT("Hold: drink"); }
			else if (const TCHAR* Lift = HoistHint()) { Use = FString(Lift).StartsWith(TEXT("E: ")) ? FString(Lift).Mid(3) : FString(); }
			else if (NearSeat()) { Use = TEXT("Sit down"); }
			else if (AtCrane(At)) { Use = TEXT("Climb into the crane"); }
			else if (Box.Size2D() < 1.6) { Use = TEXT("Open the cabinet"); }
		}
		else if (LiftSide == -1 && FVector::Dist2D(WalkAt, AlarmPost) < 1.7) { Use = TEXT("Pull the alarm"); }
		else if (LiftSide == -1 && FVector::Dist2D(WalkAt, FVector(-9.2, -19.6, Deck)) < 1.6) { Use = TEXT("Drive back to the base"); }
		UA9PadGuide::Offer(this, TEXT("Walk"), {
			{ { EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left }, TEXT("E"), Use, true },
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Walk"), Use.IsEmpty() && WalkStill > 6.f },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_LeftThumbstick }, TEXT("SHIFT"), LiftSide < -1 ? TEXT("Run") : TEXT("") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("C"), TEXT("Crouch") },
			{ { EKeys::Gamepad_DPad_Down }, TEXT("M"), TEXT("Map") },
			{ { EKeys::Gamepad_DPad_Up }, TEXT("G"), LiftSide < -1 && !AtHome() && !AtTown() ? (bOnDuty ? TEXT("Hide the way to the launch pad") : TEXT("Show the way to the launch pad")) : TEXT("") } }, 2);
		if (Hit({ EKeys::G, EKeys::Gamepad_DPad_Up }) && LiftSide < -1) { bOnDuty = !bOnDuty; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.6f); }
	}
	if (LiftSide == -1 && WalkFall == 0.f && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && FVector::Dist2D(WalkAt, AlarmPost) >= 1.7 && FVector::Dist2D(WalkAt, FVector(-9.2, -19.6, Deck)) < 1.6) { BackToBase(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && !PaintUse().IsEmpty() && UsePaint()) { bPaintHeld = PaintAim() >= 0; return; }
	// Rampanın dibi: yürüyerek gelen de kapıdaki araç gibi sefere yazılır, asansör yukarı çıkarır.
	const FVector AtFoot = ToTunnel(WalkAt);
	const bool bAtTower = LiftSide < -1 && TunnelOut < 0.f && !A9Base::Indoors() && A9Base::InField(AtFoot.X, AtFoot.Y) && FVector2D::Distance(FVector2D(AtFoot), FVector2D(330.0, 0.0)) < 78.0;
	if (bAtTower && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom })) { bOnDuty = true; TunnelOut = 0.f; Fade(0.f, 1.f, 0.9f); UE_LOG(LogA9Walk, Display, TEXT("[A9] SERBEST: oyuncu rampaya yürüyerek geldi")); return; }
	if (LiftSide < -1 && NearBook() >= 0 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom })) { OpenBook(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearWeld() >= 0) { UseWeld(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && UseMayHood()) { return; }
	if (LiftSide < -1 && NearBowser() && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && UseBowser()) { return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && !NearPump() && RideDoor(ToTunnel(WalkAt)) >= 0) { if (RideDoor(ToTunnel(WalkAt)) == May) { OpenMayDoor(); } else { EnterVan(RideDoor(ToTunnel(WalkAt))); } return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && AtMoto(ToTunnel(WalkAt))) { EnterMoto(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && AtBike(ToTunnel(WalkAt))) { EnterBike(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && AtHeli(ToTunnel(WalkAt))) { EnterHeli(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearSiloSwitch()) { PullSiloSwitch(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearSiloHatch()) { TurnSiloHatch(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && UseWake()) { }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearPoll()) { CallPoll(); }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearFood()) { AskFood(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearBar()) { AskMilk(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearJuke()) { AskJuke(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearScope()) { MoveProbe(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearCallbox()) { PushToTalk(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearLab()) { UseLab(); }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearReply()) { ReadReply(true); return; }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearTypewriter()) { SitToType(); return; }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearChair()) { SitInChair(true); return; }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearCoach()) { BoardTrain(true); return; }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearPhone()) { CallHome(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearYard() >= 0) { UseYard(); }
	else if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && !NearChain() && NearCrate() >= 0) { UseCrate(); }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && PressHoist()) { return; }
	if (LiftSide < -1 && Silo.Num()) { HandSiloTools(); }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && NearSeat()) { SitDown(); return; }
	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && AtCrane(ToTunnel(WalkAt))) { EnterCrane(); return; }
	// Çömelme: C ya da B basılı tutulur. Düşen birkaç saniyede kalkar. (WalkFall < 0: sınamada çömelik tutar.)
	WalkFall = WalkFall > 0.f ? FMath::Max(WalkFall - Dt, 0.f) : FMath::Min(WalkFall + Dt, 0.f);
	if (Hit({ EKeys::Gamepad_LeftThumbstick })) { bRunOn = !bRunOn; }
	if (FMath::Abs(Axis(EKeys::Gamepad_LeftX)) + FMath::Abs(Axis(EKeys::Gamepad_LeftY)) < 0.25f) { bRunOn = false; }      // kolda: bir basış koşturur, çubuk bırakılınca biter
	const bool bDown = WalkFall != 0.f || Held({ EKeys::C, EKeys::LeftControl, EKeys::Gamepad_FaceButton_Right });
	WalkDuck = FMath::FInterpTo(WalkDuck, bDown ? 1.f : 0.f, Dt, WalkFall > 0.f ? 9.f : 4.5f);
	// Giysiyle yürüyüş: ağır kalkar, ağır durur. 1 g.
	const FVector Want = FRotator(0.f, WalkYaw, 0.f).RotateVector(FVector(Ahead, Side, 0.f)).GetClampedToMaxSize(1.0) * (WalkFall > 0.f ? 0.0 : (LiftSide < -1 && (UnderWay(ToTunnel(WalkAt)) > 0.0 || A9Base::InSilo(ToTunnel(WalkAt).X, ToTunnel(WalkAt).Y)) && (bRunOn || Held({ EKeys::LeftShift })) ? (A9Base::Indoors() ? 3.4 : 5.2) : LiftSide < -1 ? (A9Base::Indoors() ? 1.9 : 2.2) : 1.75) * (1.0 - 0.65 * WalkDuck));   // açıkta Shift: koşar adım
	// Yerde oyuncu gömleklidir: hemen kalkar, hemen durur. Ağır giysinin ataleti yalnız rampadadır (sahibin bulduğu hantallık, 27 Aralık 2026).
	WalkSpeed = FMath::Lerp(WalkSpeed, Out(Want), 1.0 - FMath::Exp(-Dt * (LiftSide < -1 ? (Want.IsNearlyZero() ? 18.0 : 13.0) : 5.0)));
	const FVector Was = WalkAt;
	const bool bMoving = LiftSide == 0;
	const bool bInCar = LiftSide < -1 && TrafficAt(ToTunnel(WalkAt), 0.28) != INDEX_NONE;
	const bool bStuck = LiftSide >= -1 || A9Base::Indoors() || A9Base::Walled(ToTunnel(WalkAt).X, ToTunnel(WalkAt).Y, 0.22);      // katı karenin içinde uyanan dışarı yürüyebilir
	auto Fits = [&](const FVector& N) { if (!bStuck && A9Base::Walled(ToTunnel(N).X, ToTunnel(N).Y, 0.22)) { return false; } if (LiftSide < -1 && !bInCar && TrafficAt(ToTunnel(N), 0.28) != INDEX_NONE) { return false; } const double Gate = LiftSide < -1 ? ToTunnel(N).X : 0.0; const bool bShut = (HallDoor < 0.6f && Gate > -34.85 && Gate < -33.35) || (RoomDoor < 0.6f && Gate > -52.75 && Gate < -51.25) || (LiftSide < -1 && HoistBlocks(ToTunnel(N))); if (bMoving ? InCage(N) : Allowed(N, LiftSide) && !(LiftSide < -1 && HitsCrane(ToTunnel(N), 0.3)) && !bShut) { return true; } return false; };
	auto Try = [&](const FVector& N) { if (!Fits(N)) { return false; } WalkAt = N; return true; };
	const FVector Go = WalkSpeed * Dt;
	if (!Try(WalkAt + Go))
	{
		const FVector Old = WalkAt;
		const bool bSlid = Try(WalkAt + FVector(Go.X, 0, 0)) || Try(WalkAt + FVector(0, Go.Y, 0));
		// Kapının pervazına, bir köşeye omuz değince insan yana kayar. 45 cm içinde geçit varsa gövde ona doğru kayar; yoksa duvar duvardır.
		bool bAside = false;
		const double Pushed = Go.Size2D();
		if (Pushed > 1.0e-4 && FVector::Dist2D(WalkAt, Old) < Pushed * 0.5)
		{
			const FVector Fwd = Go.GetSafeNormal2D(), Perp(-Fwd.Y, Fwd.X, 0.0);
			for (double D = 0.05; D < 0.46 && !bAside; D += 0.05)
			{
				for (const double S : { 1.0, -1.0 }) { if (Fits(WalkAt + Perp * S * D) && Fits(WalkAt + Perp * S * D + Fwd * 0.18)) { bAside = Try(WalkAt + Perp * S * FMath::Min(D, Pushed * 0.8)); if (bAside) { break; } } }
			}
		}
		if (!bSlid && !bAside) { WalkSpeed = FVector::ZeroVector; }
	}

	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }))
	{
		const FVector To = FromTunnel(CabinetAt) - WalkAt;
		if (To.Size2D() < 1.6 && FVector::DotProduct(Out(To).GetSafeNormal2D(), FRotator(0.f, WalkYaw, 0.f).Vector()) > 0.6) { UseCabinet(); }
	}
	// Alarm kolu: önünde durup bakınca E ya da X.
	if (LiftSide == -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom }) && FVector::Dist2D(WalkAt, AlarmPost) < 1.7)
	{
		const FVector To = Out(AlarmPost - WalkAt).GetSafeNormal2D();
		if (FVector::DotProduct(To, FRotator(0.f, WalkYaw, 0.f).Vector()) > 0.6) { PullAlarm(); }
	}
	if (AlarmBack > 0.f) { AlarmBack -= Dt; if (AlarmBack <= 0.f) { AlarmDown = false; if (Siren) { Siren->FadeOut(3.f, 0.f); } } }
	AlarmTurn = FMath::FInterpConstantTo(AlarmTurn, AlarmDown ? 130.f : 0.f, Dt, AlarmDown ? 520.f : 90.f);
	if (Alarm[1]) { Alarm[1]->SetRelativeRotation(FQuat(FRotator(0.0, -90.0, 0.0)) * FQuat(FRotator(155.0 - AlarmTurn, 0.0, 0.0))); }

	TickTunnel(Dt);
	TickRoom(Dt);
	// Asansör: içeride bir an durunca kendiliğinden kalkar.
	if (LiftSide == -1)
	{
		WalkStill = InCage(WalkAt) ? WalkStill + Dt : 0.f;
		if (WalkStill > 1.1f) { LiftSide = 0; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.7f); }
	}
	else if (LiftSide == 0)
	{
		const double Left = Upper - LiftAt;
		LiftV = FMath::Min3(LiftV + 0.9 * Dt, LiftSpeed, FMath::Sqrt(FMath::Max(2.0 * 0.8 * Left, 0.0)) + 0.05);
		LiftAt = FMath::Min(LiftAt + LiftV * Dt, Upper);
		if (LiftAt >= Upper - 0.002) { LiftAt = Upper; LiftV = 0.0; LiftSide = 1; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.6f, 0.92f); }
	}
	if (LiftLoop) { LiftLoop->SetVolumeMultiplier(FMath::Max(0.55f * static_cast<float>(LiftV / LiftSpeed), 0.001f)); LiftLoop->SetPitchMultiplier(0.72f + 0.28f * static_cast<float>(LiftV / LiftSpeed)); }
	WalkAt.Z = LiftSide < -1 ? Mouth.Z + GroundAt(WalkAt) : (LiftSide < 0 ? Deck : LiftAt);
	if (WalkParts[1]) { WalkParts[1]->SetRelativeLocation(Out(FVector(CageX, CageY, LiftAt - 0.06)) * 100.0); }

	const double Moved = FVector::Dist2D(WalkAt, Was);
	WalkStep += static_cast<float>(Moved);
	// Adım boyu hızla uzar: yürürken 0,95 m, koşarken 1,4 m (saniyede 1,8 ve 2,6 basış). Ses gerçek kayıttır ve basılan yüzeyindir (Tools/a9_adim_ses.py).
	const float Pace = static_cast<float>(WalkSpeed.Size2D()), Stride = 0.62f + 0.21f * FMath::Min(Pace, 4.5f);
	if (WalkStep > Stride)
	{
		WalkStep = 0.f;
		static int32 LastStep = 0;
		LastStep = (LastStep + FMath::RandRange(1, 4)) % 5;
		const FVector At = ToTunnel(WalkAt);
		const bool bRunning = Pace > 2.6f, bEcho = LiftSide < -1 && !A9Base::Indoors() && In(At, -60.0, 12.0, -4.0, 4.0);
		if (LiftSide >= -1) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Izgara_%d"), 1 + LastStep % 4), 0.42f, FMath::FRandRange(0.90f, 1.05f)); }      // rampanın ızgarası
		else
		{
			int32 Kind = 0;
			if (!A9Base::Indoors() && At.X > -90.0) { A9Base::BikeRoad(At.X, At.Y, Kind); }
			const TCHAR* Floor = A9Base::Indoors() || A9Base::OnDock(At.X, At.Y) ? TEXT("Tahta") : Kind == A9Bike::Grass ? TEXT("Cim") : Kind == A9Bike::Gravel || Kind == A9Bike::Sand ? TEXT("Cakil") : TEXT("Asfalt");
			PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_AD_%s_%s_%d"), Floor, bRunning ? TEXT("k") : TEXT("y"), 1 + LastStep), (bRunning ? 0.50f : 0.34f) * FMath::FRandRange(0.85f, 1.f) * (1.f - 0.5f * WalkDuck), FMath::FRandRange(0.95f, 1.05f));
			if (bEcho) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Adim_%d"), 1 + LastStep % 4), 0.10f, FMath::FRandRange(0.92f, 1.04f)); }      // tünelin yankısı
		}
	}

	const FVector2D Spot = ToArm(WalkAt);
	if (LiftSide > 0 && FMath::Abs(Spot.X - HatchS) < 0.62 && Spot.Y * HatchSide > 0.92) { Leave(); return; }

	// Göz: adımla iner kalkar, asansörde halat titrer.
	const float Bob = FMath::Sin(WalkStep / Stride * UE_PI) * 0.022f * FMath::Min(static_cast<float>(WalkSpeed.Size2D()) / 1.5f, 1.f), Hum = static_cast<float>(LiftV / LiftSpeed);
	const FVector Eye = WalkAt + FVector(0.006 * Hum * FMath::PerlinNoise1D(Clock * 5.f), 0.006 * Hum * FMath::PerlinNoise1D(Clock * 6.f + 9.f), EyeUp - (WalkFall > 0.f ? 1.25 : 0.78) * WalkDuck + Bob + 0.007 * Hum * FMath::PerlinNoise1D(Clock * 9.f + 4.f));
	Camera->SetWorldLocationAndRotation(Site->GetComponentLocation() + Out(Eye) * 100.0, FRotator(WalkPitch, WalkYaw, 0.25f * Hum * FMath::PerlinNoise1D(Clock * 3.f)));
	Camera->SetFieldOfView(InOpening() ? FMath::Lerp(78.f, 34.f, FMath::SmoothStep(0.f, 1.f, OpenFocus)) : 78.f);
}
