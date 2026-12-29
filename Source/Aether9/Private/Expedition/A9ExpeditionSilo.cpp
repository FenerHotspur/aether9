// A9ExpeditionSilo.cpp : SILO-4, üssün yeraltındaki uzay aracı deposu. Yamaçtaki kapıdan yürüyerek ya da bisikletle girilir; raylı tünel kubbeye çıkar.
// Yalnız oyuncu içindeyken vardır: kapıda ekran kararırken kurulur, çıkarken silinir (4 GB kart). Kabuğun ışığı önceden hesaplıdır (Tools/a9_sl_pisir.py).
// Eksen: silonun kendisi, metre, sağ elli; sıfır kubbenin altı, +X tünel. Model: Tools/a9_sl_silo.py, örtüler: a9_sl_ortu.py.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Environment/A9Touch.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Media/A9Papers.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Silo, Log, All);

namespace
{
	const FVector SiloAt(-190.0, 150.0, A9Base::SiloFloor);                    // tünel ekseninde kubbenin ortası
	const FVector GateAt(150.0, 96.0, 0.0);                                    // yamaçtaki ağız, -X'e bakar
	constexpr double TubeX = 24.67, TubeLong = 70.0;                           // rayların başladığı yer ve tünelin boyu
	const FVector LanderAt(-1.8, 4.0, 1.15), CapsuleAt(-1.8, -5.2, 1.21);
	constexpr double LanderYaw = 200.0;
	/** Ana şalter: kapı boğazının sağ duvarında, tünelden çıkarken. Lambalar oyuncuya yakından uzağa yanar. */
	const FVector SiloSwitchAt(23.3, 3.79, 1.35);
	constexpr double SiloSwitchReach = 1.7;
	/** Tepe kapağı: iki yarım, her biri 5,35 m kayar. Kolu ikinci balkonun ucunda, kuzey duvarında. */
	constexpr double HatchZ = 23.37, HatchSlide = 5.35, HatchArmA = 165.0, HatchTime = 15.0;
	const FVector HatchArmAt(21.9 * -0.9659258, 21.9 * 0.2588190, 9.0 + 1.35);
	/** Balkonlar ve merdivenler (Tools/a9_sl_silo.py: Z1, Z2, sahan, merd). İki yan aynadır. */
	constexpr double Deck1 = 4.3, Deck2 = 9.0;
	struct FFlight { double A0, R0, Z0, A1, R1, Z1; };
	const FFlight Flights[] = { { 52.0, 19.0, 0.0, 35.146, 19.85, Deck1 }, { 56.4, 19.85, Deck1, 70.0, 19.85, Deck2 } };
	double SiloHighNow = 0.0;
	/** (L, W) noktasındaki yüzeyler; Grow kadar içeride. */
	int32 Decks(double L, double W, double Grow, double (&Z)[6])
	{
		int32 N = 0;
		W = FMath::Abs(W);
		const double R = FMath::Sqrt(L * L + W * W), A = FMath::RadiansToDegrees(FMath::Atan2(W, L)), G = FMath::RadiansToDegrees(Grow / 20.0);
		for (const FFlight& F : Flights)
		{
			const double A0 = FMath::DegreesToRadians(F.A0), A1 = FMath::DegreesToRadians(F.A1);
			const FVector2D P(F.R0 * FMath::Cos(A0), F.R0 * FMath::Sin(A0)), Q(F.R1 * FMath::Cos(A1), F.R1 * FMath::Sin(A1)), U = (Q - P).GetSafeNormal();
			const double Long = (Q - P).Size(), T = (L - P.X) * U.X + (W - P.Y) * U.Y, Side = FMath::Abs((L - P.X) * U.Y - (W - P.Y) * U.X);
			if (T > -0.5 && T < Long + 0.5 && Side < 0.60 - Grow) { Z[N++] = FMath::Lerp(F.Z0, F.Z1, FMath::Clamp(T / Long, 0.0, 1.0)); }
		}
		const bool bWall = R > 20.3 + Grow && R < 22.0 - Grow, bLanding = R > 18.9 + Grow && R < 20.95;
		if ((bWall && A > 33.0 && A < 178.5 - G) || (R > 18.9 + Grow && R < 22.0 - Grow && A > 29.5 + G && A < 34.4) || (bLanding && A > 53.0 + G && A < 56.7)) { Z[N++] = Deck1; }
		if ((bWall && A > 46.0 + G && A < 178.5 - G) || (bLanding && A > 69.7 && A < 73.5 - G)) { Z[N++] = Deck2; }
		return N;
	}
	/** Basılabilen en yüksek yüzey: bir adımdan (0,45 m) yukarıda olmayan. */
	bool DeckUnder(double L, double W, double Grow, double& Up)
	{
		double Z[6]; const int32 N = Decks(L, W, Grow, Z);
		bool bAny = false;
		for (int32 i = 0; i < N; ++i) { if (Z[i] < SiloHighNow + 0.45 && Z[i] > SiloHighNow - 0.45 && (!bAny || Z[i] > Up)) { Up = Z[i]; bAny = true; } }
		return bAny;
	}
	/** Sayım tezgâhı duvar dibinde, yüzü kubbenin ortasına; sandık tünelin sonunda, sağda. */
	const FVector SiloBenchAt(16.4, 11.0, 0.0), SiloCrateAt(31.7, 2.36, 0.0);
	constexpr double SiloBenchYaw = 213.0, SiloBoardX = -0.33;
	struct FSiloTool { const TCHAR* Mesh; FVector At; FRotator Turn; double BoardY, BoardZ, BoardOut; };      // yer: silo ekseni m; pano: tezgâh ekseni
	/** Panodaki sıra: anahtar, tornavida, çekiç, yağdanlık, fener. Sonrakiler sayıma girmez. Yatan aletin boyu yere paraleldir. */
	const FSiloTool SiloTools[] = {
		{ TEXT("SM_SL_Anahtar"), FVector(1.3, -2.5, 1.165), FRotator(0.0, 35.0, 90.0), -0.60, 1.50, 0.028 },
		{ TEXT("SM_SL_Tornavida"), FVector(0.7, -6.3, 1.175), FRotator(0.0, -20.0, 90.0), -0.32, 1.49, 0.035 },
		{ TEXT("SM_SL_Cekic"), FVector(12.02, -13.3, 1.03), FRotator(0.0, 70.0, 90.0), -0.02, 1.49, 0.037 },
		{ TEXT("SM_SL_Yagdanlik"), FVector(-13.05, 7.45, 1.17), FRotator(0.0, 25.0, 0.0), 0.32, 1.385, 0.075 },
		{ TEXT("SM_SL_Fener"), SiloCrateAt + FVector(0.0, -0.06, 0.548), FRotator(0.0, 172.0, 0.0), 0.62, 1.42, 0.06 },
		{ TEXT("SM_SL_Baret"), FVector(), FRotator(0.0, 20.0, 0.0), 0.45, 0.988, 0.45 },
		{ TEXT("SM_SL_Kupa"), FVector(), FRotator(0.0, 60.0, 0.0), -0.20, 0.959, 0.43 } };
	constexpr int32 SiloCounted = 5, SiloTorchItem = 4;
	constexpr float TorchCandela = 15000.f;
	FVector OnBench(double X, double Y, double Z) { return SiloBenchAt + FRotator(0.0, SiloBenchYaw, 0.0).RotateVector(FVector(X, Y, 0.0)) + FVector(0.0, 0.0, Z); }
	const float SiloLampOn[] = { 1.0f, 1.9f, 2.75f, 3.6f, 4.6f };
	const FVector SiloLampAt[] = { FVector(5.4, 5.6, 11.9), FVector(5.4, -5.6, 11.9), FVector(-6.5, 7.2, 11.1), FVector(-6.5, -7.2, 11.1), FVector(-14.5, 0.0, 12.3) };
	constexpr float SiloCandela = 62000.f, SiloStandBy = 0.07f;
	/** Cıva buharlı lamba: vurur, titrer, yarım saniyede oturur. */
	float SiloLampLevel(float Since)
	{
		if (Since <= 0.f) { return 0.f; }
		if (Since > 0.9f) { return 1.f; }
		return FMath::Clamp(0.35f + 0.65f * Since / 0.9f, 0.f, 1.f) * (FMath::Frac(Since * 7.3f) < 0.32f * (1.f - Since) ? 0.15f : 1.f);
	}
	FVector SiloUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	struct FRound { double X, Y, R; };
	/** Yolu kesen yuvarlaklar: araç gövdesi ve ayakları, kapsül, arabalar, variller. */
	const FRound Rounds[] = { { -1.8, 4.0, 2.5 }, { -6.6, 2.3, 0.6 }, { 0.0, -0.8, 0.6 }, { 3.0, 5.7, 0.6 }, { -3.5, 8.8, 0.6 }, { -1.8, -5.2, 2.1 }, { -5.4, 1.1, 0.8 }, { 1.6, 6.9, 0.8 }, { -0.2, -1.1, 0.8 },
		{ -13.0, -9.2, 0.6 }, { -9.5, 14.2, 0.6 }, { -3.0, -15.8, 0.6 }, { 9.5, -14.6, 0.6 }, { -16.6, 8.6, 0.6 }, { -13.6, 7.6, 0.85 }, { -18.3, 8.6, 0.8 }, { -18.9, -6.4, 0.4 }, { 12.9, 14.3, 0.8 }, { 13.0, -12.8, 1.2 }, { 16.4, 11.0, 0.95 }, { 10.4, 6.4, 0.55 }, { 9.2, 4.0, 0.30 }, { 18.87, -7.62, 0.12 } };
}

namespace A9Base
{
	double& SiloHigh() { return SiloHighNow; }
	/** Oyuncu SILO-4'ün üstündeki kırda mı: silo yerin 23,5 m altındadır, aynı X ve Y iki katta da vardır. */
	bool& OverSilo() { static bool bOver = false; return bOver; }
	bool InSilo(double X, double Y) { if (OverSilo()) { return false; } const double L = X - SiloAt.X, W = Y - SiloAt.Y; return L > -23.0 && L < TubeX + TubeLong + 2.0 && FMath::Abs(W) < 23.0; }
	double SiloUp(double X, double Y)
	{
		const double L = X - SiloAt.X, W = FMath::Abs(Y - SiloAt.Y);
		double Up = 0.0;
		if (DeckUnder(L, Y - SiloAt.Y, 0.0, Up)) { return SiloFloor + Up; }
		Up = 0.0;
		if (L > -8.2 && L < 4.6 && W < 9.0) { Up = 1.15; }
		else if (L >= 4.6 && L < 6.35 && W < 0.8) { Up = 1.15 * (1.0 - (L - 4.6) / 1.75); }
		return SiloFloor + Up;
	}
	bool SiloFree(double X, double Y, double Grow)
	{
		const double L = X - SiloAt.X, W = Y - SiloAt.Y, A = FMath::Abs(W);
		if (double Up = 0.0; DeckUnder(L, W, FMath::Min(Grow, 0.30), Up)) { return true; }
		if (SiloHighNow > 1.6) { return false; }                                       // balkonda korkuluk
		if (double Z[6]; L < TubeX)      // merdivenin altı: başın sığdığı yere kadar
		{
			const int32 N = Decks(L, W, 0.0, Z);
			for (int32 i = 0; i < N; ++i) { if (Z[i] > 0.30 && Z[i] < 1.95) { return false; } }
		}
		if (FMath::Abs(L - SiloCrateAt.X) < 0.40 + Grow && FMath::Abs(W - SiloCrateAt.Y) < 0.25 + Grow) { return false; }       // sandık
		if (L > TubeX - 0.2) { return L < TubeX + TubeLong - 0.2 && A < 2.75 - Grow; }
		if (const FVector H = HoistLocal(1, FVector(X, Y, SiloFloor)); H.X < 1.6 && H.X > -3.0 + Grow && FMath::Abs(H.Y) < 1.58 - Grow) { return true; }      // yük asansörü
		if (L > 20.6 && A < 3.55 - Grow) { return true; }                            // kapı boğazı
		if (L * L + W * W > FMath::Square(20.9 - Grow)) { return false; }
		const bool bDeck = L > -8.0 + Grow && L < 4.4 - Grow && A < 8.8 - Grow, bSteps = L >= 4.4 - Grow && L < 6.5 && A < 0.75 - 0.5 * Grow;
		if (!bDeck && !bSteps && L > -9.0 - Grow && L < 5.5 + Grow && A < 9.8 + Grow) { return false; }       // çukur
		if (!bSteps && L >= 5.4 && L < 6.4 + Grow && A < 0.85 + Grow) { return false; }                       // basamağın yanı
		for (const FRound& R : Rounds) { if (FMath::Square(L - R.X) + FMath::Square(W - R.Y) < FMath::Square(R.R + Grow)) { return false; } }
		return true;
	}
}

void AA9ExpeditionController::BuildSilo()
{
	if (Silo.Num() || !Tunnel) { return; }
	auto Add = [&](const FString& Path, const FVector& At, double Yaw)
	{
		UStaticMeshComponent* C = AddMesh(Path, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), SiloUe(SiloAt + At)), false);
		// Kendi malzemelerinin sayıları: 0 ışığın payı, 1-3 lamba camının rengi
		if (C && Path.Contains(TEXT("SM_SL_"))) { const float V[] = { 1.f, 5.5f, 4.4f, 2.9f }; for (int32 i = 0; i < 4; ++i) { C->SetCustomPrimitiveDataFloat(i, V[i]); } C->SetLightingChannels(false, true, false); }      // kabuk kendi pişmiş ışığıyla görünür, yalnız el feneri vurur
		Silo.Add(C);
		return C;
	};
	A9Base::SiloHigh() = 0.0;
	const FString Dir = TEXT("/Game/Aether9/EarthSide/Meshes/");
	SiloLit.Add(Add(Dir + TEXT("SM_SL_Kabuk"), FVector::ZeroVector, 0.0));
	SiloLit.Add(Add(Dir + TEXT("SM_SL_Demir"), FVector::ZeroVector, 0.0));
	for (int32 i = 0; i < 5; ++i) { Add(Dir + TEXT("SM_SL_Tunel"), FVector(TubeX + 14.0 * i, 0.0, 0.0), 0.0); }
	Add(Dir + TEXT("SM_SL_Son"), FVector(TubeX + TubeLong, 0.0, 0.0), 0.0);
	// Depodaki araçlar oyunun gerçek araçlarıdır; onları yalnız kendi kanalındaki iki lamba aydınlatır, dışarının güneşi girmez.
	TArray<UStaticMeshComponent*> Craft2;
	Craft2.Add(Add(TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_LM_Cikis"), LanderAt, LanderYaw));
	Craft2.Add(Add(TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_LM_Alt"), LanderAt, LanderYaw));
	for (const TCHAR* L : { TEXT("On"), TEXT("Arka"), TEXT("Sol"), TEXT("Sag") }) { Craft2.Add(Add(FString(TEXT("/Game/_Project/Exterior/LM/SM_A9_LM_Bacak_")) + L, LanderAt, LanderYaw)); }
	Craft2.Add(Add(TEXT("/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_Kapsul"), CapsuleAt, 0.0));
	for (UStaticMeshComponent* C : Craft2) { C->SetLightingChannels(false, false, true); C->SetCastShadow(true); }
	// Tepe kapağı, üstündeki gök, içeri inen gün huzmesi ve kolu
	for (int32 i = 0; i < 2; ++i) { SiloLeaf[i] = Add(Dir + TEXT("SM_SL_Kapak"), FVector(0.0, 0.0, HatchZ), i * 180.0); SiloLit.Add(SiloLeaf[i]); }
	SiloSky = Add(Dir + TEXT("SM_SL_Gok"), FVector(0.0, 0.0, HatchZ + 6.0), 0.0);
	SiloRay = Add(Dir + TEXT("SM_SL_Gunes"), FVector(0.0, 0.0, HatchZ - 0.4), 0.0);
	for (UStaticMeshComponent* C : { SiloSky.Get(), SiloRay.Get() }) { if (C) { C->SetCastShadow(false); C->SetVisibility(false); } }
	SiloLit.Add(Add(Dir + TEXT("SM_SL_Salter"), HatchArmAt, HatchArmA - 90.0));
	SiloLever = Add(Dir + TEXT("SM_SL_Kol"), HatchArmAt + FRotator(0.0, HatchArmA - 90.0, 0.0).RotateVector(FVector(0.0, -0.20, 0.0)), HatchArmA - 90.0);
	SiloLit.Add(SiloLever);
	SiloLit.Add(Add(Dir + TEXT("SM_SL_Levha"), HatchArmAt + FRotator(0.0, HatchArmA - 90.0, 0.0).RotateVector(FVector(-0.75, 0.0, 0.42)), HatchArmA - 90.0));
	SiloDay = NewObject<USpotLightComponent>(this);
	SiloDay->SetMobility(EComponentMobility::Movable);
	SiloDay->SetupAttachment(Tunnel);
	SiloDay->SetRelativeLocationAndRotation(SiloUe(SiloAt + FVector(0.0, 0.0, HatchZ - 1.0)), FRotator(-90.0, 0.0, 0.0));
	SiloDay->SetIntensityUnits(ELightUnits::Candelas);
	SiloDay->SetIntensity(0.f);
	SiloDay->SetLightColor(FLinearColor(0.62f, 0.80f, 1.f));
	SiloDay->SetAttenuationRadius(3400.f);
	SiloDay->SetOuterConeAngle(60.f);
	SiloDay->SetInnerConeAngle(20.f);
	SiloDay->SetSourceRadius(220.f);
	SiloDay->SetCastShadows(false);
	SiloDay->LightingChannels.bChannel0 = false;
	SiloDay->LightingChannels.bChannel2 = true;
	SiloDay->RegisterComponent();
	SiloLamp.Add(SiloDay);
	// Beton duvarlardan ve zeminden dönen ışık: araçların metali yalnız bunlarla görünür (büyük, gölgesiz, zayıf).
	for (const FVector& At : { FVector(9.0, 0.0, 3.4), FVector(-13.0, 0.0, 4.2), FVector(-1.8, 15.0, 3.6), FVector(-1.8, -15.0, 3.6) })
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocation(SiloUe(SiloAt + At));
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(FLinearColor(1.f, 0.84f, 0.66f));
		L->SetAttenuationRadius(2000.f);
		L->SetSourceRadius(260.f);
		L->SetSoftSourceRadius(300.f);
		L->SetCastShadows(false);
		L->LightingChannels.bChannel0 = false;
		L->LightingChannels.bChannel2 = true;
		L->RegisterComponent();
		SiloBounce.Add(L);
	}
	SiloLit.Add(Add(Dir + TEXT("SM_SL_Salter"), SiloSwitchAt, 0.0));
	SiloArm = Add(Dir + TEXT("SM_SL_Kol"), SiloSwitchAt + FVector(0.0, -0.20, 0.0), 0.0);
	SiloLit.Add(SiloArm);
	UStaticMeshComponent* RedLamp = Add(Dir + TEXT("SM_SL_Pilot"), SiloSwitchAt + FVector(0.0, -0.05, 0.62), 0.0);
	RedLamp->SetCustomPrimitiveDataFloat(1, 2.2f); RedLamp->SetCustomPrimitiveDataFloat(2, 0.08f); RedLamp->SetCustomPrimitiveDataFloat(3, 0.03f); RedLamp->SetCustomPrimitiveDataFloat(0, 1.f);
	for (int32 i = 0; i < UE_ARRAY_COUNT(SiloLampAt); ++i)
	{
		USpotLightComponent* L = NewObject<USpotLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocationAndRotation(SiloUe(SiloAt + SiloLampAt[i]), FRotator(-90.0, 0.0, 0.0));
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(FLinearColor(1.f, 0.78f, 0.52f));
		L->SetAttenuationRadius(2200.f);
		L->SetOuterConeAngle(78.f);
		L->SetInnerConeAngle(30.f);
		L->SetSourceRadius(30.f);
		L->SetCastShadows(i < 2);
		L->LightingChannels.bChannel0 = false;
		L->LightingChannels.bChannel2 = true;
		L->RegisterComponent();
		SiloLamp.Add(L);
		if (UStaticMeshComponent* B = Add(Dir + TEXT("SM_SL_Huzme"), SiloLampAt[i], 0.0)) { B->SetCastShadow(false); SiloBeam.Add(B); }
	}
	BuildSiloTools();
	BuildHoistEnd(1);
	BuildWake();
	LightSilo();
	SiloTurn = 0;
	TickSiloHatch(0.f);
	if (!SiloLoop) { SiloLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kubbe")); }
	UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO kuruldu, %d parça"), Silo.Num());
}

/** Şalterin çekilişinden bu yana geçen süreye göre lambalar, önceden hesaplı ışığın payı, huzmeler ve kol. Kapalıyken yalnız tünelden sızan ışık kalır. */
void AA9ExpeditionController::LightSilo()
{
	float All = 0.f;
	for (int32 i = 0; i < UE_ARRAY_COUNT(SiloLampAt); ++i)
	{
		const float On = SiloPower < 0.f ? 0.f : i < 2 ? SiloLampLevel(SiloPower - SiloLampOn[i]) : SiloLampLevel(WakeLamps() - 0.9f * (i - 2));      // uzaktaki üç lamba yükseltecin panosundan beslenir
		All += On / UE_ARRAY_COUNT(SiloLampAt);
		if (SiloLamp.IsValidIndex(i) && SiloLamp[i]) { SiloLamp[i]->SetIntensity(SiloCandela * FMath::Max(On, 0.012f)); }
		if (SiloBeam.IsValidIndex(i) && SiloBeam[i]) { SiloBeam[i]->SetCustomPrimitiveDataFloat(0, On); }
	}
	SiloAll = All;
	for (int32 i = 0; i < SiloLit.Num(); ++i) { const float Rest = i < 2 ? SiloStandBy : 0.22f; if (SiloLit[i]) { SiloLit[i]->SetCustomPrimitiveDataFloat(0, Rest + (1.f - Rest) * All); } }   // şalteri pilot lambası aydınlatır
	// Kol 0,30 saniyede iner: yukarıdan (boşta) aşağı (kapalı devre).
	const float Pull = SiloPower < 0.f ? 0.f : FMath::Square(FMath::Clamp(SiloPower / 0.30f, 0.f, 1.f));
	if (SiloArm) { SiloArm->SetRelativeRotation(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-24.0 - 128.0 * Pull))); }
}

bool AA9ExpeditionController::NearSiloSwitch() const { return Silo.Num() && SiloPower < 0.f && !bBike && bWalk && FVector::Dist2D(InTunnelFrame(WalkAt), SiloAt + SiloSwitchAt) < SiloSwitchReach; }

void AA9ExpeditionController::PullSiloSwitch()
{
	if (!Silo.Num() || SiloPower >= 0.f) { return; }
	SiloPower = 0.f;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kol"), 0.9f);
	UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO ana salter cekildi"));
}

bool AA9ExpeditionController::NearSiloHatch() const
{
	return Silo.Num() && !bBike && bWalk && A9Base::SiloHigh() > Deck2 - 1.0 && FVector::Dist2D(InTunnelFrame(WalkAt), SiloAt + HatchArmAt) < SiloSwitchReach;
}

void AA9ExpeditionController::TurnSiloHatch()
{
	if (!Silo.Num()) { return; }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kol"), 0.8f, 1.1f);
	if (SiloPower < SiloLampOn[4]) { UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO kapak: ana salter kapali, motor calismaz")); return; }
	SiloTurn = SiloTurn ? -SiloTurn : (SiloOpen > 0.5f ? -1 : 1);
	UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO kapak %s, aciklik %.2f"), SiloTurn > 0 ? TEXT("aciliyor") : TEXT("kapaniyor"), SiloOpen);
}

/** Kapağın yarımları, gökten gelen ışık (önceden hesaplı ikinci pay), huzme, dışarının sesi. Yağmurda güneş yoktur, gök kalır. */
void AA9ExpeditionController::TickSiloHatch(float Dt)
{
	if (SiloTurn)
	{
		if (!SiloGrind) { SiloGrind = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kapak")); }
		SiloOpen = FMath::Clamp(SiloOpen + SiloTurn * Dt / static_cast<float>(HatchTime), 0.f, 1.f);
		if (SiloOpen <= 0.f || SiloOpen >= 1.f)
		{
			SiloTurn = 0;
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_KapakSon"), 0.9f, SiloOpen > 0.5f ? 1.f : 0.9f);
			UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO kapak durdu, aciklik %.0f"), SiloOpen);
		}
	}
	if (SiloGrind) { SiloGrind->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(SiloGrind->VolumeMultiplier, SiloTurn ? 0.75f : 0.001f, Dt, SiloTurn ? 3.f : 8.f), 0.001f)); }
	// Yarımlar ağır kalkar, yumuşak durur.
	const float Slide = FMath::SmoothStep(0.f, 1.f, SiloOpen);
	const float Sun = 1.f - FMath::Clamp(RainNow * 2.f, 0.f, 1.f), Sky = Slide * (0.45f + 0.55f * Sun);
	for (int32 i = 0; i < 2; ++i) { if (SiloLeaf[i]) { SiloLeaf[i]->SetRelativeLocation(SiloUe(SiloAt + FVector(0.0, (i ? -1.0 : 1.0) * HatchSlide * Slide, HatchZ))); } }
	for (int32 i = 0; i < 2 && i < SiloLit.Num(); ++i) { if (SiloLit[i]) { SiloLit[i]->SetCustomPrimitiveDataFloat(4, Slide); SiloLit[i]->SetCustomPrimitiveDataFloat(5, Sun); SiloLit[i]->SetCustomPrimitiveDataFloat(6, Sky); } }
	if (SiloSky) { SiloSky->SetVisibility(Slide > 0.f); SiloSky->SetCustomPrimitiveDataFloat(4, 0.45f + 0.55f * Sun); SiloSky->SetCustomPrimitiveDataFloat(5, Sun); }
	if (SiloRay) { SiloRay->SetVisibility(Slide > 0.02f && Sun > 0.05f); SiloRay->SetCustomPrimitiveDataFloat(4, Slide); SiloRay->SetCustomPrimitiveDataFloat(5, Sun); }
	// Kalıp deliklerinin ve derzlerin derinliği (7): a9.Kabarti. POM oyunda yalnız burada, eski üssün SILO-4'ünde vardır (sahip, 29 Aralık 2026 05:16)
	static TAutoConsoleVariable<float> Relief(TEXT("a9.Kabarti"), 1.f, TEXT("SILO-4 duvarlarinin ve zemininin derinligi: 0 duz, 1 olagan"));
	for (UStaticMeshComponent* C : Silo) { if (C) { C->SetCustomPrimitiveDataFloat(7, Relief.GetValueOnGameThread()); } }
	if (SiloDay) { SiloDay->SetIntensity(90000.f * Sky); }
	for (UPointLightComponent* L : SiloBounce) { if (L) { L->SetIntensity(85000.f * (0.02f + SiloAll) + 70000.f * Sky); } }
	if (SiloLever) { SiloLever->SetRelativeRotation(FRotator(0.0, -(HatchArmA - 90.0), 0.0).Quaternion() * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-24.0 - 128.0 * (SiloTurn > 0 || (SiloTurn == 0 && SiloOpen > 0.5f) ? 1.0 : 0.0)))); }
	if (Slide > 0.f && !SiloBirds) { SiloBirds = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Kus")); }
	if (SiloBirds) { SiloBirds->SetVolumeMultiplier(FMath::Max(0.20f * Slide * Sun, 0.001f)); SiloBirds->SetPitchMultiplier(0.97f); }
}

FString AA9ExpeditionController::SiloTest(int32 K)
{
	if (!Silo.Num()) { return TEXT("SILO yok"); }
	if (K >= 0 && K <= 2) { A9Base::SiloHigh() = K == 0 ? 0.0 : (K == 1 ? Deck1 : Deck2); }
	else if (K == 5) { TurnSiloHatch(); }
	else if (K == 6) { SiloOpen = 1.f; SiloTurn = 0; }
	const FVector P = InTunnelFrame(WalkAt) - SiloAt;
	return FString::Printf(TEXT("SILO yuksek %.2f, yer %.1f %.1f, kapak %.2f, kol yakin %d"), A9Base::SiloHigh(), P.X, P.Y, SiloOpen, NearSiloHatch() ? 1 : 0);
}

void AA9ExpeditionController::ClearSilo()
{
	if (SiloTouch) { SiloTouch->Remember(); for (int32 i = 0; i < SiloTouch->Num(); ++i) { if (UStaticMeshComponent* C = SiloTouch->Body(i)) { C->DestroyComponent(); } } SiloTouch->ClearSolids(); SiloTouch->DestroyComponent(); SiloTouch = nullptr; }
	if (Torch) { Torch->DestroyComponent(); Torch = nullptr; }
	if (SiloEye) { SiloEye->Destroy(); SiloEye = nullptr; }
	if (const int32 K = SiloBook ? Papers.IndexOfByKey(SiloBook) : INDEX_NONE; K != INDEX_NONE) { if (IsPaperOpen()) { ReadPaper(-1); } Papers.RemoveAt(K); PaperIs.RemoveAt(K); }
	SiloBench = SiloCrate = SiloCount = SiloBook = nullptr;
	ClearWake();
	for (UStaticMeshComponent* C : Silo) { if (C) { C->DestroyComponent(); } }
	Silo.Reset();
	HoistLeaf[2] = HoistLeaf[3] = nullptr;
	for (USpotLightComponent* L : SiloLamp) { if (L) { L->DestroyComponent(); } }
	SiloLamp.Reset();
	for (UPointLightComponent* L : SiloBounce) { if (L) { L->DestroyComponent(); } }
	SiloBounce.Reset();
	SiloLit.Reset();
	SiloBeam.Reset();
	SiloArm = SiloLever = SiloRay = SiloSky = nullptr; SiloLeaf[0] = SiloLeaf[1] = nullptr; SiloDay = nullptr;
	for (TObjectPtr<UAudioComponent>* C : { &SiloGrind, &SiloBirds }) { if (*C) { (*C)->Stop(); (*C)->DestroyComponent(); *C = nullptr; } }
	if (SiloLoop) { SiloLoop->Stop(); SiloLoop->DestroyComponent(); SiloLoop = nullptr; }
	SiloMove = 0.f;
}

/** Kapıdan geçiş: kararır, silo kurulur ya da silinir, oyuncu (bisikletteyse bisikletiyle) öbür tarafta belirir. */
void AA9ExpeditionController::PassSilo(bool bDown)
{
	if (bDown) { BuildSilo(); } else { ClearSilo(); }
	const FVector At = bDown ? SiloAt + FVector(TubeX + TubeLong - 2.6, 0.0, 0.0) : GateAt + FVector(-3.4, 0.0, 0.0);
	if (bBike)
	{
		BikeNow.X = At.X + (bDown ? -1.2 : -0.9); BikeNow.Y = At.Y; BikeNow.Yaw = UE_DOUBLE_PI; BikeNow.Lean = BikeNow.Steer = BikeNow.LeanRate = BikeNow.SteerRate = 0.0; BikeNow.bReady = false;
		PoseBike(0.f);
	}
	else
	{
		PutWalker(At);
		WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - 180.0));
		WalkPitch = 0.f;
		WalkSpeed = FVector::ZeroVector;
	}
	// Bisiklet yeraltında güneş almaz: yalnız silonun lambalarının kanalında kalır.
	if (Cycle.Frame)
	{
		TArray<USceneComponent*> Parts;
		Cycle.Frame->GetChildrenComponents(true, Parts);
		Parts.Add(Cycle.Frame);
		for (USceneComponent* C : Parts) { if (UPrimitiveComponent* M = Cast<UPrimitiveComponent>(C)) { M->SetLightingChannels(!bDown, !bDown, bDown); } }
	}
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kapi"), 0.55f, bDown ? 1.f : 1.12f);
	UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO %s, bisiklet %d"), bDown ? TEXT("içeri") : TEXT("dışarı"), bBike ? 1 : 0);
}

void AA9ExpeditionController::TickSilo(float Dt)
{
	if (SiloLoop) { SiloLoop->SetVolumeMultiplier(0.55f); }
	if (Silo.Num())
	{
		if (SiloPower >= 0.f && SiloPower < 7.f)
		{
			const float Was = SiloPower;
			SiloPower += Dt;
			for (int32 i = 0; i < 2; ++i) { if (Was < SiloLampOn[i] && SiloPower >= SiloLampOn[i]) { PlayOne(i % 2 ? TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_2") : TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_1"), 0.95f - 0.10f * i, 1.04f - 0.035f * i); } }
			LightSilo();
		}
		TickSiloTools(Dt);
		TickSiloHatch(Dt);
		TickWake(Dt);
		if (const FVector At = InTunnelFrame(WalkAt); !bBike && A9Base::InSilo(At.X, At.Y)) { double Up = 0.0; A9Base::SiloHigh() = DeckUnder(At.X - SiloAt.X, At.Y - SiloAt.Y, 0.0, Up) ? Up : (A9Base::SiloHigh() < 1.6 ? 0.0 : A9Base::SiloHigh()); }
		else { A9Base::SiloHigh() = 0.0; }
		// Isınıp soğuyan çelik: ara sıra, uzakta
		SiloCreak -= Dt;
		if (SiloCreak <= 0.f) { SiloCreak = FMath::FRandRange(28.f, 70.f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Gicirti"), FMath::FRandRange(0.25f, 0.5f), FMath::FRandRange(0.8f, 1.15f)); }
	}
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	if (SiloMove > 0.f)
	{
		SiloMove -= Dt;
		if (SiloMove <= 0.f) { SiloMove = 0.f; PassSilo(bSiloDown); Fade(1.f, 0.f, 1.4f); }
		return;
	}
	if (bDriving || bCrane) { return; }
	const bool bGate = FMath::Abs(Me.Y - GateAt.Y) < 1.6 && Me.X > GateAt.X + 0.35 && Me.X < GateAt.X + 2.4;
	const bool bEnd = A9Base::InSilo(Me.X, Me.Y) && Me.X - SiloAt.X > TubeX + TubeLong - 1.15;
	if (!bGate && !bEnd) { return; }
	bSiloDown = bGate;
	SiloMove = 0.75f;
	Fade(0.f, 1.f, 0.6f);
}

// ---------------------------------------------------------------- dokunulan aletler
/** Beş alet siloya dağılmıştır; panodaki boyalı gölgeler hangisinin eksik olduğunu söyler. Hepsi yerine asılınca sayım lambası yeşile döner. */
void AA9ExpeditionController::BuildSiloTools()
{
	const FString Dir = TEXT("/Game/Aether9/EarthSide/Meshes/");
	auto Set = [&](const TCHAR* Name, const FVector& At, double Yaw)
	{
		UStaticMeshComponent* C = AddMesh(Dir + Name, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), SiloUe(SiloAt + At)), false);
		if (C) { C->SetLightingChannels(false, true, true); C->SetCastShadow(true); }
		Silo.Add(C);
		return C;
	};
	SiloBench = Set(TEXT("SM_SL_Tezgah"), SiloBenchAt, SiloBenchYaw);
	SiloCrate = Set(TEXT("SM_SL_Sandik"), SiloCrateAt, 0.0);
	// Yere değen eşyanın temas gölgesi: gölgesiz sandık havada duruyor gibi görünüyordu.
	struct FContact { FVector At; double Yaw, L, W; };
	for (const FContact& K : { FContact{ SiloCrateAt, 0.0, 1.20, 0.86 }, FContact{ SiloBenchAt, SiloBenchYaw, 2.70, 1.35 } })
	{
		UStaticMeshComponent* C = AddMesh(TEXT("/Engine/BasicShapes/Plane"), Tunnel, FTransform(FRotator(0.0, -K.Yaw, 0.0), SiloUe(SiloAt + K.At + FVector(0.0, 0.0, 0.02)), FVector(K.L, K.W, 1.0)), false);
		UMaterialInterface* Y = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_TN_Temas.M_TN_Temas"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (C && Y) { C->SetMaterial(0, Y); C->SetCastShadow(false); } else if (C) { C->SetVisibility(false); }
		Silo.Add(C);
	}
	// Gece bekçisinin defteri: tezgâhın üstünde, okunur (Content/Data/Media/dosya.txt, F_Keeper).
	if (const int32 N = A9Papers::Find(TEXT("F_Keeper")); N >= 0)
	{
		SiloBook = Set(*FPaths::GetBaseFilename(A9Papers::MeshPath(A9Papers::All()[N])), OnBench(0.12, -0.62, 0.917), SiloBenchYaw + 8.0);
		if (SiloBook) { SiloBook->SetLightingChannels(false, true, false); SiloBook->SetCustomPrimitiveDataFloat(0, 0.9f); Papers.Add(SiloBook); PaperIs.Add(N); }
		else { UE_LOG(LogA9Silo, Error, TEXT("[A9] EKSIK MODEL: bekçinin defteri")); }
	}
	SiloCount = Set(TEXT("SM_SL_Pilot"), OnBench(SiloBoardX + 0.05, 0.0, 1.99), SiloBenchYaw);
	if (SiloCount) { SiloCount->SetLightingChannels(false, true, false); }

	SiloTouch = NewObject<UA9Touch>(this);
	SiloTouch->Gravity = 981.f;
	SiloTouch->Range = 16000.0;
	SiloTouch->Bottom = -45.0;                          // çukura düşen alet yerine döner: sayım hiç kilitlenmez
	SiloTouch->Throw = 620.0;
	SiloTouch->Room = TEXT("Silo4");
	SiloTouch->SetupAttachment(Tunnel);
	SiloTouch->SetRelativeLocation(SiloUe(SiloAt));
	SiloTouch->RegisterComponent();
	auto Box = [this](double X0, double X1, double Y0, double Y1, double Z0, double Z1) { SiloTouch->Solid(FBox(FVector(X0, -Y1, Z0) * 100.0, FVector(X1, -Y0, Z1) * 100.0)); };
	auto Turned = [this](const FVector& C, const FVector& Half, double Yaw) { SiloTouch->Solid(FBox(SiloUe(C) - Half * 100.0, SiloUe(C) + Half * 100.0), -Yaw); };
	Box(5.5, 25.0, -22.0, 22.0, -0.4, 0.0); Box(-22.0, -9.0, -22.0, 22.0, -0.4, 0.0); Box(-9.0, 5.5, 9.8, 22.0, -0.4, 0.0); Box(-9.0, 5.5, -22.0, -9.8, -0.4, 0.0);
	Box(25.0, TubeX + TubeLong + 1.0, -3.4, 3.4, -0.4, 0.0);
	for (const double S : { -1.0, 1.0 }) { Box(20.9, TubeX + TubeLong, S > 0 ? 2.85 : -3.35, S > 0 ? 3.35 : -2.85, 0.0, 4.0); }
	Box(-8.2, 4.6, -9.0, 9.0, 0.85, 1.15);                                                        // tabla
	for (int32 i = 0; i < 5; ++i) { Box(4.6 + 0.35 * i, 4.95 + 0.35 * i, -0.75, 0.75, -0.2, 1.15 - 0.23 * i); }    // basamaklar
	for (int32 i = 0; i < 24; ++i) { const double A = 15.0 * i; if (i == 0) { continue; } Turned(FVector(21.6 * FMath::Cos(FMath::DegreesToRadians(A)), 21.6 * FMath::Sin(FMath::DegreesToRadians(A)), 5.0), FVector(0.4, 3.0, 5.0), A); }
	for (int32 i = 3; i < 22; ++i) { const double A = 15.0 * i; if (FMath::Abs(180.0 - A) > 134.0) { continue; } const FVector C(21.15 * FMath::Cos(FMath::DegreesToRadians(A)), 21.15 * FMath::Sin(FMath::DegreesToRadians(A)), 0.0); Turned(C + FVector(0.0, 0.0, Deck1 - 0.03), FVector(0.85, 2.85, 0.03), A); Turned(C + FVector(0.0, 0.0, Deck2 - 0.03), FVector(0.85, 2.85, 0.03), A); }      // balkonlar
	Turned(LanderAt + FVector(0.0, 0.0, 1.8), FVector(1.7, 1.7, 1.0), LanderYaw);
	Turned(CapsuleAt + FVector(0.0, 0.0, 1.2), FVector(1.5, 1.5, 1.2), 0.0);
	Turned(OnBench(0.0, 0.0, 0.70), FVector(0.37, 0.86, 0.215), SiloBenchYaw);                    // tezgâhın üstü
	Turned(OnBench(SiloBoardX - 0.01, 0.0, 1.51), FVector(0.02, 0.80, 0.40), SiloBenchYaw);
	Turned(SiloCrateAt + FVector(0.0, 0.0, 0.223), FVector(0.39, 0.235, 0.223), 0.0);
	Turned(FVector(12.4, -13.2, 0.5), FVector(0.6, 0.6, 0.5), 0.0); Turned(FVector(13.7, -12.3, 0.5), FVector(0.6, 0.6, 0.5), 0.0); Turned(FVector(12.9, -12.9, 1.5), FVector(0.6, 0.6, 0.5), 0.0);
	Turned(FVector(-13.6, 7.6, 0.55), FVector(0.75, 0.4, 0.545), 0.0);
	for (const FVector4& C : { FVector4(-13.0, -9.2, 0.5, 0), FVector4(-9.5, 14.2, 2.7, 0), FVector4(-3.0, -15.8, 0.1, 0), FVector4(9.5, -14.6, 1.2, 0), FVector4(-16.6, 8.6, 1.0, 0) }) { Turned(FVector(C.X, C.Y, 0.44), FVector(0.55, 0.31, 0.445), FMath::RadiansToDegrees(C.Z)); }

	for (int32 i = 0; i < UE_ARRAY_COUNT(SiloTools); ++i)
	{
		const FSiloTool& T = SiloTools[i];
		const FString Path = Dir + T.Mesh + TEXT(".") + T.Mesh;
		const FVector At = i < SiloCounted ? T.At : OnBench(SiloBoardX + T.BoardOut, T.BoardY, T.BoardZ);
		const int32 Item = SiloTouch->Put(*Path, SiloUe(At), T.Turn);
		if (i < SiloCounted) { SiloTouch->Socket(SiloUe(OnBench(SiloBoardX + T.BoardOut, T.BoardY, T.BoardZ)), FRotator(0.0, -(SiloBenchYaw + 90.0), 0.0), T.Mesh); }
		if (UStaticMeshComponent* C = SiloTouch->Body(Item)) { C->SetLightingChannels(false, true, true); C->SetCastShadow(true); }
	}
	SiloTouch->Recall();
	SiloTouch->OnSocket = [this](int32, int32) { int32 N = 0; for (int32 s = 0; s < SiloCounted; ++s) { N += SiloTouch->InSocket(s) >= 0 ? 1 : 0; } if (N == SiloCounted) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_1"), 0.35f, 1.5f); } UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO sayim %d / %d"), N, SiloCounted); };
	SiloEye = GetWorld()->SpawnActor<ACameraActor>();
	if (UStaticMeshComponent* Body = SiloTouch->Body(SiloTorchItem))
	{
		Body->SetCastShadow(false);                    // kendi gövdesi ışığını kesmesin
		Torch = NewObject<USpotLightComponent>(this);
		Torch->SetMobility(EComponentMobility::Movable);
		Torch->SetupAttachment(Body);
		Torch->SetRelativeLocation(FVector(6.0, 0.0, 7.8));
		Torch->SetIntensityUnits(ELightUnits::Candelas);
		Torch->SetLightColor(FLinearColor(1.f, 0.80f, 0.52f));
		Torch->SetAttenuationRadius(3200.f);
		Torch->SetOuterConeAngle(21.f);
		Torch->SetInnerConeAngle(4.f);
		Torch->SetSourceRadius(1.5f);
		Torch->SetCastShadows(true);
		Torch->LightingChannels.bChannel0 = false;
		Torch->LightingChannels.bChannel1 = true;
		Torch->LightingChannels.bChannel2 = true;
		Torch->RegisterComponent();
	}
}

void AA9ExpeditionController::TickSiloTools(float Dt)
{
	if (!SiloTouch || !SiloEye || !Camera) { return; }
	SiloEye->SetActorLocationAndRotation(Camera->GetComponentLocation(), Camera->GetComponentRotation());
	SiloTouch->Work(Dt, SiloEye);
	if (Torch) { Torch->SetIntensity(bTorchOn ? TorchCandela : 0.f); }
	// Çevre ışığı: tünelde duvar lambaları, kubbede ana lambaların payı
	const FTransform SiloFrame = SiloTouch->GetComponentTransform();
	auto Shade = [&](UStaticMeshComponent* C, bool bTorchBody)
	{
		if (!C) { return; }
		const double X = SiloFrame.InverseTransformPosition(C->GetComponentLocation()).X * 0.01;
		C->SetCustomPrimitiveDataFloat(0, FMath::Lerp(0.05f + 0.75f * SiloAll, 1.f, static_cast<float>(FMath::Clamp((X - TubeX) / 2.5, 0.0, 1.0))));
		C->SetCustomPrimitiveDataFloat(1, bTorchBody && bTorchOn ? 1.f : 0.f);
	};
	for (int32 i = 0; i < SiloTouch->Num(); ++i) { Shade(SiloTouch->Body(i), i == SiloTorchItem); }
	Shade(SiloBench, false);
	Shade(SiloCrate, false);
	int32 N = 0;
	for (int32 s = 0; s < SiloCounted; ++s) { N += SiloTouch->InSocket(s) >= 0 ? 1 : 0; }
	if (SiloCount)
	{
		const bool bAll = N == SiloCounted;
		SiloCount->SetCustomPrimitiveDataFloat(0, 1.f);
		SiloCount->SetCustomPrimitiveDataFloat(1, bAll ? 0.10f : 2.2f);
		SiloCount->SetCustomPrimitiveDataFloat(2, bAll ? 1.7f : 0.08f);
		SiloCount->SetCustomPrimitiveDataFloat(3, bAll ? 0.24f : 0.03f);
	}
}

void AA9ExpeditionController::HandSiloTools()
{
	if (!SiloTouch || !SiloEye || bBike) { return; }
	auto Struck = [this](std::initializer_list<FKey> Keys) { const APlayerController* Hands = GetWorld()->GetFirstPlayerController(); for (const FKey& K : Keys) { if (Hands && Hands->WasInputKeyJustPressed(K)) { return true; } } return false; };
	if (Struck({ EKeys::LeftMouseButton, EKeys::Gamepad_RightTrigger })) { SiloTouch->Grab(SiloEye); }
	const bool bTorchHeld = SiloTouch->HeldItem() == SiloTorchItem;
	if (bTorchHeld && Struck({ EKeys::F, EKeys::Gamepad_LeftShoulder })) { bTorchOn = !bTorchOn; PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.35f, 1.3f); }
}

FString AA9ExpeditionController::SiloToolsHint() const
{
	if (!SiloTouch || !SiloEye) { return FString(); }
	if (SiloTouch->HeldItem() == SiloTorchItem) { return TEXT("F: TORCH ON OR OFF     CLICK: LET GO"); }
	if (SiloTouch->IsHolding()) { return TEXT("CLICK: LET GO"); }
	return SiloTouch->Aim(SiloEye) != INDEX_NONE ? TEXT("CLICK: PICK UP") : TEXT("");
}

FString AA9ExpeditionController::SiloToolsText() const
{
	if (!SiloTouch) { return TEXT("ALET yok"); }
	FString X = FString::Printf(TEXT("ALET elde %d, fener %d |"), SiloTouch->HeldItem(), bTorchOn ? 1 : 0);
	if (Torch) { const FVector P = SiloTouch->GetComponentTransform().InverseTransformPosition(Torch->GetComponentLocation()) * 0.01; X += FString::Printf(TEXT(" isik %.0f cd %d%d%d %.2f %.2f %.2f yon %s |"), Torch->Intensity, Torch->LightingChannels.bChannel0 ? 1 : 0, Torch->LightingChannels.bChannel1 ? 1 : 0, Torch->LightingChannels.bChannel2 ? 1 : 0, P.X, -P.Y, P.Z, *Torch->GetForwardVector().ToCompactString()); }
	for (int32 i = 0; i < SiloTouch->Num(); ++i) { const FVector P = SiloTouch->GetComponentTransform().InverseTransformPosition(SiloTouch->Where(i)) * 0.01; X += FString::Printf(TEXT(" %s %.2f %.2f %.2f%s"), *SiloTouch->Name(i).RightChop(6), P.X, -P.Y, P.Z, i < SiloCounted && SiloTouch->InSocket(i) == i ? TEXT(" asili") : TEXT("")); }
	return X;
}

FString AA9ExpeditionController::SiloToolsTest(int32 K)
{
	if (SiloTouch)
	{
		if (K == 99) { bTorchOn = !bTorchOn; }
		else if (K >= 11 && K <= 10 + SiloCounted) { SiloTouch->Seat(K - 11, K - 11); }
		else if (K >= 1 && K <= SiloTouch->Num()) { SiloTouch->Hand(K - 1, SiloEye); }
		else if (K < 0) { SiloTouch->Release(FVector::ZeroVector, SiloEye); }
	}
	return SiloToolsText();
}
