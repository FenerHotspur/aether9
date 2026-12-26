// A9ExpeditionRod.cpp : balık tutma. İskeledeki sandalyede oturan oltayı eline alır, savurur, şamandırayı bekler, takar, yorar, kıyıya alır ve bırakır (Tools/a9_bl_takim.py, a9_bl_ses.py).
// Fizik: şamandıra sürtünmeli balistikle uçar. Misina ile bambu olta tek yaydır (45 N/m); balık gövde kuvvetiyle çeker, suyun direnci hızın karesiyledir, yoruldukça kuvveti azalır.
// Makaranın freni 17 N'de kayar. Balık kaçarken sarmak freni parmakla sıkmaktır: düğüm 30 N'de kopar. Misina gevşek kalırsa iğne düşer. Kaybın her zaman bir sebebi ve bir belirtisi vardır.
// Eksen: tünel ekseni, metre. Zorluk fiziği değiştirmez.

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Gamepad/A9Gamepad.h"
#include "Materials/MaterialInterface.h"
#include "Player/A9HandSubsystem.h"
#include "Talk/A9TomVoice.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Rod, Log, All);

namespace
{
	const FVector RodSeat(66.55, -105.05, 0.18), RodEye(66.531, -105.107, 1.34), BoatAt(63.35, -107.30, 0.0);
	constexpr double RodLong = 2.045, RodFirst = 0.24, RodG = 9.81;
	constexpr double LineK = 45.0, DragAt = 17.0, KnotAt = 30.0;                 // N/m, N, N
	constexpr int32 AirSegs = 16, GuideCount = 6;
	const double GuideAt[GuideCount] = { 0.62, 0.98, 1.30, 1.58, 1.82, 2.045 };
	struct FKind { const TCHAR* Name; double Long, Mass, Force, Swim, Odds; };        // boy m, kütle kg, en çok çekiş N, en yüksek hız m/s
	const FKind Kinds[4] = { { TEXT("levrek (largemouth bass)"), 0.46, 1.5, 27.0, 2.6, 0.34 }, { TEXT("mavi solungac (bluegill)"), 0.21, 0.20, 5.0, 1.5, 0.36 }, { TEXT("kanal yayini (channel catfish)"), 0.55, 1.7, 25.0, 1.9, 0.19 }, { TEXT("kizil balik (redfish)"), 0.71, 3.6, 46.0, 3.0, 0.11 } };
	enum ERod { Away, Ready, Wind, Throw, Wait, Home, Fight, Show, LetGo };
	FVector RodUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	double Bow(double X) { return FMath::Pow(FMath::Clamp((X - RodFirst) / (RodLong - RodFirst), 0.0, 1.0), 2.2); }
	FA9HandPose RodGrip(bool bCrank)
	{
		FA9HandPose P;
		const float B[15] = { 62, 74, 42,  64, 76, 44,  66, 78, 44,  64, 76, 42,  20, 40, 36 }, C[15] = { 50, 58, 30,  60, 66, 36,  68, 74, 40,  70, 76, 42,  26, 30, 22 };
		for (int32 i = 0; i < 15; ++i) { P.Bend[i] = bCrank ? C[i] : B[i]; }
		P.Oppose = bCrank ? 34.f : 26.f;
		return P;
	}
}

void AA9ExpeditionController::BuildRod()
{
	if (!Tunnel || RodMesh) { return; }
	auto Mesh = [](const TCHAR* N) { return FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_BL_")) + N; };
	RodKit = AddMesh(Mesh(TEXT("Takim")), Tunnel, FTransform(RodUe(RodSeat)), true);
	RodBoat = AddMesh(Mesh(TEXT("Tekne")), Tunnel, FTransform(RodUe(BoatAt + FVector(0.0, 0.0, A9Base::LakeZ))), true);
	for (UStaticMeshComponent* C : { RodKit.Get(), RodBoat.Get() }) { if (C) { C->SetCullDistance(9000.f); } else { UE_LOG(LogA9Rod, Error, TEXT("[A9] EKSIK MODEL: SM_BL_Takim ya da SM_BL_Tekne")); } }
	RodMesh = AddMesh(Mesh(TEXT("Olta")), Tunnel, FTransform::Identity, true);
	if (!RodMesh) { UE_LOG(LogA9Rod, Error, TEXT("[A9] EKSIK MODEL: SM_BL_Olta")); return; }
	RodMesh->SetBoundsScale(3.f);
	RodCrank = AddMesh(Mesh(TEXT("Kol")), RodMesh, FTransform(FVector(1.5, -1.6, -7.5)), false);
	RodFloat = AddMesh(Mesh(TEXT("Samandira")), Tunnel, FTransform::Identity, false);
	for (int32 i = 0; i < 4; ++i) { RodFish[i] = AddMesh(Mesh(*FString::Printf(TEXT("Balik%d"), i)), Tunnel, FTransform::Identity, true); if (RodFish[i]) { RodFish[i]->SetVisibility(false); RodFish[i]->SetBoundsScale(1.4f); } }
	if (UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")))
	{
		RodLine = NewObject<UInstancedStaticMeshComponent>(this);
		RodLine->SetMobility(EComponentMobility::Movable);
		RodLine->SetStaticMesh(Cube);
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_BL_Misina.M_BL_Misina"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { RodLine->SetMaterial(0, M); }
		RodLine->SetupAttachment(Tunnel);
		RodLine->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		RodLine->SetCastShadow(false);
		RodLine->RegisterComponent();
		for (int32 i = 0; i < AirSegs + GuideCount; ++i) { RodLine->AddInstance(FTransform::Identity); }
	}
	Rod = FA9Rod();
	ShowRod(false);
}

void AA9ExpeditionController::ShowRod(bool bShow)
{
	// Boştayken olta sandalyenin solunda babaya yaslı durur; misinası sarılıdır.
	if (RodMesh && !bShow) { RodMesh->SetRelativeLocationAndRotation(RodUe(FVector(67.05, -104.12, 0.40)), FRotator(76.0, -62.0, 0.0)); RodMesh->SetCustomPrimitiveDataVector2(0, FVector2D::ZeroVector); }
	if (RodFloat) { RodFloat->SetVisibility(bShow); }
	if (RodLine) { RodLine->SetVisibility(bShow); }
	for (UStaticMeshComponent* F : { RodFish[0].Get(), RodFish[1].Get(), RodFish[2].Get(), RodFish[3].Get() }) { if (F) { F->SetVisibility(false); } }
	if (!bShow)
	{
		for (TObjectPtr<UPoseableMeshComponent>& H : RodHand) { if (H) { H->DestroyComponent(); H = nullptr; } }
		for (TObjectPtr<UAudioComponent>& L : RodLoop) { if (L) { L->Stop(); L->DestroyComponent(); L = nullptr; } }
		return;
	}
	RodLoop[0] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Makara"));
	RodLoop[1] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Fren"));
	for (int32 s = 0; s < 2; ++s)
	{
		if (RodHand[s]) { continue; }
		const FString N = FString::Printf(TEXT("SK_HD_Ic_%s"), s ? TEXT("Sol") : TEXT("Sag"));
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Hands/Meshes/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Rod, Warning, TEXT("[A9] El modeli yok: %s"), *N); break; }
		UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(this);
		C->SetupAttachment(Tunnel);
		C->SetSkinnedAssetAndUpdate(M);
		if (UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_HD_Surucu.M_HD_Surucu"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { for (int32 i = 0; i < C->GetNumMaterials(); ++i) { C->SetMaterial(i, Mat); } }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetBoundsScale(2.f);
		C->RegisterComponent();
		RodHand[s] = C;
		FTransform D[FA9HandRig::Bones];
		FA9HandRig::Solve(RodGrip(s == 1), s == 1, D);
		FTransform Rest[FA9HandRig::Bones];      // önce hepsi okunur: üst boğum dönünce alttakinin yeri de değişir, sırayla okunursa parmak iki kez bükülür
		for (int32 i = 0; i < FA9HandRig::Bones; ++i) { Rest[i] = C->GetBoneTransformByName(FA9HandRig::BoneName(i), EBoneSpaces::ComponentSpace); }
		for (int32 i = 1; i < FA9HandRig::Bones; ++i) { C->SetBoneTransformByName(FA9HandRig::BoneName(i), Rest[i] * D[i], EBoneSpaces::ComponentSpace); }
	}
}

void AA9ExpeditionController::ClearRod()
{
	if (RodMesh) { ShowRod(false); }
	for (TObjectPtr<UStaticMeshComponent>* C : { &RodCrank, &RodMesh, &RodFloat, &RodKit, &RodBoat, &RodFish[0], &RodFish[1], &RodFish[2], &RodFish[3] }) { if (*C) { (*C)->DestroyComponent(); *C = nullptr; } }
	if (RodLine) { RodLine->DestroyComponent(); RodLine = nullptr; }
	Rod = FA9Rod();
}

bool AA9ExpeditionController::HoldsRod() const { return Rod.Do != Away; }

void AA9ExpeditionController::TakeRod(bool bTake)
{
	if (!RodMesh || bTake == HoldsRod()) { return; }
	const int32 Kept = Rod.Caught; const float Best = Rod.Best;
	Rod = FA9Rod(); Rod.Caught = Kept; Rod.Best = Best;
	Rod.Do = bTake ? Ready : Away;
	Rod.Yaw = FMath::DegreesToRadians(260.0 - WalkYaw);
	Rod.Pitch = 70.0;
	ShowRod(bTake);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Tik"), 0.22f, bTake ? 1.f : 0.85f);
	UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA %s"), bTake ? TEXT("elde") : TEXT("birakildi"));
}

/** Kıyıdan uzak, akşama yakın atış daha çok ve daha iri balık getirir. */
void AA9ExpeditionController::NextBite(float Least)
{
	const double Out = FMath::Clamp((-A9Base::Shore(Rod.Float.X, Rod.Float.Y) - 1.0) / 9.0, 0.0, 1.0), Dusk = 1.0 - 0.4 * FMath::Clamp(static_cast<double>(Dawn), 0.0, 1.0);
	Rod.Bite = Least + static_cast<float>(-FMath::Loge(FMath::FRandRange(0.06, 1.0)) * 17.0 * Dusk * (1.4 - 0.6 * Out));
	double Odds[4], Sum = 0.0;
	for (int32 i = 0; i < 4; ++i) { Odds[i] = Kinds[i].Odds * (i == 1 ? 1.5 - Out : 0.35 + Out); Sum += Odds[i]; }
	double Pick = FMath::FRand() * Sum;
	Rod.Kind = 0;
	for (int32 i = 0; i < 4; ++i) { if (Pick < Odds[i]) { Rod.Kind = i; break; } Pick -= Odds[i]; }
	Rod.Size = FMath::FRandRange(0.74, 1.16);
	Rod.Taps = FMath::RandRange(1, 3); Rod.TapFor = 0.f; Rod.Taken = 0.f;
}

void AA9ExpeditionController::TickRod(float Dt, bool bReel, bool bReelHit, bool bUp)
{
	if (RodBoat)
	{
		// Bağlı tekne: dalgacıkla iner kalkar, halatı kadar döner.
		const double T = WalkTime;
		RodBoat->SetRelativeLocationAndRotation(RodUe(BoatAt + FVector(0.03 * FMath::Sin(T * 0.31), 0.04 * FMath::Sin(T * 0.23 + 1.0), A9Base::LakeZ + 0.010 * FMath::Sin(T * 1.12) + 0.006 * FMath::Sin(T * 1.9 + 0.7))), FRotator(0.45 * FMath::Sin(T * 0.97), -4.0 + 1.3 * FMath::Sin(T * 0.21), 0.9 * FMath::Sin(T * 1.31 + 0.4)));
	}
	if (Rod.Do == Away || !RodMesh || Dt <= 0.f) { return; }
	Dt = FMath::Min(Dt, 0.05f);
	Rod.For += Dt;
	auto Next = [this](int32 To) { Rod.Do = To; Rod.For = 0.f; };
	if (Rod.Bot)
	{
		// Sınama oyuncusu: atar, bekler, takar, kaçarken bırakır, dinlenirken sarar.
		const bool bWas = Rod.bBotHeld;
		bReel = Rod.Do == Ready ? Rod.For > 1.2f : Rod.Do == Wind ? Rod.Power < 0.75f : Rod.Do == Wait ? Rod.Taken > 0.25f : Rod.Do == Fight ? Rod.Pull < 12.0 : Rod.Do == Show ? Rod.For > 5.f : false;
		bUp = Rod.Do == Fight && Rod.Pull < 9.0;
		bReelHit = bReel && !bWas; Rod.bBotHeld = bReel;
	}

	// ---- duruş
	const double Look = FMath::DegreesToRadians(260.0 - WalkYaw), Aim = Rod.Do == Fight ? FMath::Atan2(Rod.Prey.Y - RodEye.Y, Rod.Prey.X - RodEye.X) : Look;
	Rod.Yaw += FMath::FindDeltaAngleRadians(Rod.Yaw, Rod.Do == Fight ? Look + 0.55 * FMath::FindDeltaAngleRadians(Look, Aim) : Aim) * FMath::Min(Dt * 7.0, 1.0);
	double To = 36.0, Fast = 5.0;
	if (Rod.Do == Wind) { To = 40.0 + 74.0 * Rod.Power; Fast = 9.0; }
	else if (Rod.Do == Throw) { To = 24.0; Fast = Rod.For < 0.35f ? 15.0 : 4.0; }
	else if (Rod.Do == Wait) { To = 27.0; }
	else if (Rod.Do == Fight) { To = bUp ? 74.0 : 47.0; Fast = 3.2; }
	else if (Rod.Do == Show || Rod.Do == LetGo) { To = 66.0; Fast = 3.0; }
	Rod.Pitch += (To - Rod.Pitch) * FMath::Min(Dt * Fast, 1.0);
	const double P = FMath::DegreesToRadians(Rod.Pitch + 0.35 * FMath::Sin(WalkTime * 1.5)), CY = FMath::Cos(Rod.Yaw), SY = FMath::Sin(Rod.Yaw), CP = FMath::Cos(P), SP = FMath::Sin(P);
	const FVector Fwd(CY, SY, 0.0), Right(SY, -CY, 0.0), Along(CP * CY, CP * SY, SP), Over(-SP * CY, -SP * SY, CP);
	const FVector Grip = RodEye + Fwd * 0.47 + Right * 0.13 - FVector(0.0, 0.0, 0.27);
	auto At = [&](double X) { const double B = Bow(X); return Grip + Along * (X - 0.22 * Rod.Bend.Size() * B) + (Right * Rod.Bend.X + Over * Rod.Bend.Y) * B; };
	FVector Tip = At(RodLong);

	// ---- olta ne yapıyor
	double Turned = 0.0, Slip = 0.0;
	const double Wave = 0.010 * FMath::Sin(WalkTime * 1.7 + Rod.Float.X) + 0.005 * FMath::Sin(WalkTime * 3.1);
	bool bHung = false;
	switch (Rod.Do)
	{
	case Ready:
	case Wind:
	{
		// Şamandıra ucun altında sarkar: yarım metrelik sarkaç.
		bHung = true;
		const FVector Rest = Tip - FVector(0.0, 0.0, 0.42);
		Rod.FloatV += ((Rest - Rod.Float) * 90.0 - Rod.FloatV * 5.0) * Dt; Rod.Float += Rod.FloatV * Dt;
		if ((Rod.Float - Rest).Size() > 0.5) { Rod.Float = Rest + (Rod.Float - Rest).GetSafeNormal() * 0.5; }
		Rod.Pull = 0.18;
		if (Rod.Do == Ready && bReelHit && Rod.For > 0.4f) { Next(Wind); Rod.Power = 0.f; }
		else if (Rod.Do == Wind)
		{
			if (bReel) { Rod.Power = FMath::Min(Rod.Power + Dt / 1.15f, 1.f); }
			else { Next(Throw); Rod.bFree = false; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Savur"), 0.25f + 0.35f * Rod.Power, 0.9f + 0.25f * Rod.Power); }
		}
		break;
	}
	case Throw:
		if (!Rod.bFree)
		{
			Rod.Float = Tip - Along * 0.30; Rod.Pull = 9.0 * Rod.Power;
			if (Rod.Pitch < 64.0 || Rod.For > 0.6f)
			{
				const double V = 6.0 + 11.5 * Rod.Power, E = FMath::DegreesToRadians(33.0);
				Rod.bFree = true; Rod.Float = Tip; Rod.FloatV = FVector(CY * FMath::Cos(E), SY * FMath::Cos(E), FMath::Sin(E)) * V; Rod.Pull = 0.4;
			}
			break;
		}
		Rod.FloatV += (FVector(0.0, 0.0, -RodG) - Rod.FloatV * Rod.FloatV.Size() * 0.016) * Dt;
		Rod.Float += Rod.FloatV * Dt;
		Slip = 0.25 * FMath::Min(Rod.FloatV.Size() / 12.0, 1.0);                                       // boşalan makara
		if (Rod.Float.Z <= FMath::Max(A9Base::LakeZ, A9Base::GroundUp(Rod.Float.X, Rod.Float.Y)) && Rod.FloatV.Z < 0.0)
		{
			const bool bWater = A9Base::Shore(Rod.Float.X, Rod.Float.Y) < -0.35;
			UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA dustu: %s, uzaklik %.1f m, guc %.2f"), bWater ? TEXT("su") : TEXT("kara"), FVector::Dist2D(Rod.Float, Tip), Rod.Power);
			if (bWater) { Rod.Float.Z = A9Base::LakeZ; Splash(Rod.Float, 0.42f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Plop"), 0.34f, FMath::FRandRange(0.95f, 1.08f)); NextBite(4.f); Next(Wait); }
			else { Next(Home); }
		}
		break;
	case Wait:
	{
		double Sink = 0.0;
		Rod.Pull = 0.25;
		if (Rod.Taken > 0.f)
		{
			// Şamandıra dalmıştır: iğneyi takmanın anı.
			Rod.Taken += Dt; Sink = 0.22 * FMath::Min(Rod.Taken / 0.35f, 1.f); Rod.Pull = 1.6;
			const FVector Out = (Rod.Float - Tip).GetSafeNormal2D();
			Rod.Float += Out * 0.45 * Dt;
			if (bReelHit || bUp)
			{
				const FKind& K = Kinds[Rod.Kind];
				Rod.Prey = Rod.Float - FVector(0.0, 0.0, 0.5); Rod.Line = FVector::Dist(Tip, Rod.Prey); Rod.Out = 0.4; Rod.Stamina = 1.0; Rod.Surge = 1.0; Rod.SurgeFor = 1.4f; Rod.Slack = Rod.Strain = 0.f; Rod.Leap = -1.f; Rod.Side = FMath::RandBool() ? 1.0 : -1.0;
				PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Tik"), 0.3f, 0.7f); Splash(Rod.Float, 0.5f); A9Gamepad::SetHum(this, 0.6f);
				UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA takti: %s, %.2f kg, uzaklik %.1f"), K.Name, K.Mass * Rod.Size * Rod.Size * Rod.Size, Rod.Line);
				Next(Fight); break;
			}
			if (Rod.Taken > 1.9f) { UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA kacti: gec kalindi")); NextBite(7.f); }
		}
		else
		{
			Rod.Bite -= Dt;
			if (Rod.For > 9.f && !Rod.bMused) { Rod.bMused = true; UA9TomVoice::Say(this, FName(TEXT("fishwait"))); }
			if (Rod.TapFor > 0.f) { Rod.TapFor -= Dt; Sink = 0.028 * FMath::Sin(UE_DOUBLE_PI * FMath::Clamp(Rod.TapFor / 0.22, 0.0, 1.0)); }
			if (Rod.Bite <= 0.f)
			{
				if (Rod.Taps-- > 0) { Rod.TapFor = 0.22f; Rod.Bite = FMath::FRandRange(0.5f, 1.7f); Splash(Rod.Float, 0.13f); A9Gamepad::SetHum(this, 0.12f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Plop"), 0.05f, 1.5f); }
				else { Rod.Taken = 0.01f; Splash(Rod.Float, 0.3f); A9Gamepad::SetHum(this, 0.35f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Plop"), 0.22f, 0.85f); }
			}
			else if (bReelHit && Rod.Taps < 3 && Rod.TapFor > 0.f) { NextBite(9.f); }                      // erken çekiş balığı ürkütür
			if (bReel && Rod.For > 0.5f)
			{
				const FVector Back = (Tip - Rod.Float).GetSafeNormal2D();
				Rod.Float += Back * 0.85 * Dt; Turned = 0.85; Rod.Pull = 0.9;
				if (FVector::Dist2D(Tip, Rod.Float) < 1.1) { Next(Home); break; }
			}
		}
		Rod.Float.Z = A9Base::LakeZ + Wave - Sink;
		break;
	}
	case Home:
	{
		const FVector Rest = Tip - FVector(0.0, 0.0, 0.42), Way = Rest - Rod.Float;
		const double Gain = FMath::Min(Way.Size(), (1.6 + 5.0 * FMath::Min(Rod.For, 1.f)) * Dt);
		Rod.Float += Way.GetSafeNormal() * Gain; Rod.FloatV = FVector::ZeroVector; Turned = 1.4; Rod.Pull = 1.0;
		if (Way.Size() < 0.06) { Next(Ready); }
		break;
	}
	case Fight:
	{
		const FKind& K = Kinds[Rod.Kind];
		const double M = K.Mass * Rod.Size * Rod.Size * Rod.Size, Force = K.Force * Rod.Size * Rod.Size, Water = Force / (K.Swim * K.Swim);
		Rod.SurgeFor -= Dt;
		const double Near = FVector::Dist2D(Tip, Rod.Prey);
		if (Rod.SurgeFor <= 0.f)
		{
			const bool bRun = Rod.Surge < 0.5;
			Rod.Surge = bRun ? FMath::FRandRange(0.75, 1.0) : FMath::FRandRange(0.10, 0.28); Rod.SurgeFor = bRun ? FMath::FRandRange(1.0f, 2.6f) : FMath::FRandRange(1.4f, 3.4f);
			if (bRun && FMath::RandBool()) { Rod.Side = -Rod.Side; }
			if (bRun && Rod.Kind == 0 && Rod.Leap < 0.f && Rod.Stamina > 0.35 && FMath::FRand() < 0.5f) { Rod.Leap = 0.f; Splash(Rod.Prey, 0.9f); }
		}
		if (Near < 2.2 && Rod.Stamina > 0.42 && Rod.Surge < 0.5) { Rod.Surge = 0.95; Rod.SurgeFor = 1.5f; }        // iskeleyi görünce son bir hamle
		const double Hold = DragAt + (bReel ? 15.0 : 0.0);
		double Peak = 0.0;
		const int32 Steps = 10; const double H = Dt / Steps;
		FVector Flat = (Rod.Prey - Tip).GetSafeNormal2D();
		if (Flat.IsNearlyZero()) { Flat = Fwd; }
		for (int32 i = 0; i < Steps; ++i)
		{
			const double Dist = FVector::Dist(Tip, Rod.Prey), T = LineK * FMath::Max(Dist - Rod.Line, 0.0), Level = FVector::Dist2D(Tip, Rod.Prey) / FMath::Max(Dist, 0.01);
			Peak = FMath::Max(Peak, T);
			Rod.Out += (Force * Rod.Stamina * Rod.Surge - T * Level - Water * Rod.Out * FMath::Abs(Rod.Out)) / (1.25 * M + 0.15) * H;
			Rod.Out = FMath::Clamp(Rod.Out, -3.0, 3.5);
			Rod.Prey += Flat * Rod.Out * H;
			if (T > Hold) { const double Give = (T - Hold) / LineK * FMath::Min(H * 22.0, 1.0); Rod.Line += Give; Slip += Give / Dt; }
			if (bReel) { const double In = 0.72 * FMath::Max(1.0 - T / 24.0, 0.0); Rod.Line = FMath::Max(Rod.Line - In * H, 0.6); Turned += In / Steps; }
		}
		Rod.Pull = Peak;
		Rod.Stamina = FMath::Max(Rod.Stamina - Dt * (0.012 + Peak / (Force * 15.0)), 0.10);
		const FVector Across(-Flat.Y, Flat.X, 0.0), Ahead = Rod.Prey + Across * Rod.Side * 1.2;
		if (A9Base::Shore(Ahead.X, Ahead.Y) > -1.0 || FMath::Abs(FMath::FindDeltaAngleRadians(0.38, FMath::Atan2(Flat.Y, Flat.X))) > 1.15) { Rod.Side = -Rod.Side; }
		else { Rod.Prey += Across * Rod.Side * K.Swim * 0.42 * Rod.Surge * Rod.Stamina * Dt; }
		const double Deep = -FMath::Clamp(0.16 * -A9Base::Shore(Rod.Prey.X, Rod.Prey.Y), 0.15, 0.30 + 0.45 * Rod.Stamina);
		if (Rod.Leap >= 0.f)
		{
			Rod.Leap += Dt; Rod.Prey.Z = A9Base::LakeZ + 3.0 * Rod.Leap - 0.5 * RodG * Rod.Leap * Rod.Leap;
			if (Rod.Prey.Z < A9Base::LakeZ - 0.05 && Rod.Leap > 0.2f) { Rod.Leap = -1.f; Splash(Rod.Prey, 1.1f); }
		}
		else { Rod.Prey.Z += (A9Base::LakeZ + Deep - Rod.Prey.Z) * FMath::Min(Dt * 3.0, 1.0); }
		if (Rod.Surge > 0.6 && FMath::FRand() < Dt * 0.8f && Deep > -0.45) { Splash(Rod.Prey, 0.4f); }
		Rod.Float = Rod.Prey + (Tip - Rod.Prey).GetSafeNormal() * 0.55;
		Rod.Slack = Peak < 0.35 ? Rod.Slack + Dt : 0.f;
		Rod.Strain = Peak > KnotAt ? Rod.Strain + Dt : 0.f;
		A9Gamepad::SetHum(this, static_cast<float>(FMath::Clamp(Peak / KnotAt, 0.0, 1.0)) * (0.35f + 0.25f * static_cast<float>(FMath::Sin(Rod.For * 23.0))));
		if (Rod.Strain > 0.10f)
		{
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Kopma"), 0.55f); UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA misina koptu: %.0f N (dugum %.0f), %.1f sn"), Peak, KnotAt, Rod.For);
			Rod.Float = Tip - FVector(0.0, 0.0, 0.42); Rod.FloatV = Along * 2.0; UA9TomVoice::Say(this, FName(TEXT("fishlost"))); Next(Ready); break;
		}
		if (Rod.Slack > 2.4f && Rod.For > 1.5f) { UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA igne dustu: misina gevsek kaldi, %.1f sn"), Rod.For); UA9TomVoice::Say(this, FName(TEXT("fishlost"))); Next(Home); break; }
		if (Near < 2.1 && Rod.Stamina <= 0.42)
		{
			++Rod.Caught; Rod.Best = FMath::Max(Rod.Best, static_cast<float>(M));
			UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA tuttu: %s, %.2f kg, %.0f cm, %.1f sn, toplam %d"), K.Name, M, K.Long * Rod.Size * 100.0, Rod.For, Rod.Caught);
			Splash(Rod.Prey, 0.8f); Rod.From = Rod.Prey; Next(Show);
		}
		break;
	}
	case Show:
	{
		// Balık misinanın ucunda, göz hizasının biraz altında döner; su damlar.
		bHung = true;
		const double L = Kinds[Rod.Kind].Long * Rod.Size, In = FMath::SmoothStep(0.0, 1.3, static_cast<double>(Rod.For));
		const FVector Rest = RodEye + Fwd * (0.62 + 0.55 * L) - Right * 0.16 + FVector(0.0, 0.0, 0.5 * L - 0.12);
		Rod.Prey = FMath::Lerp(Rod.From, Rest, In) + FVector(0.0, 0.0, 0.35 * FMath::Sin(UE_DOUBLE_PI * In)) + Right * 0.02 * FMath::Sin(Rod.For * 2.3f);
		Rod.Pull = 0.6 * Kinds[Rod.Kind].Mass * RodG * In; Rod.Float = Rod.Prey + (Tip - Rod.Prey).GetSafeNormal() * 0.16;
		if (Rod.For > 2.2f && !Rod.bSaid) { Rod.bSaid = true; UA9TomVoice::Say(this, Kinds[Rod.Kind].Mass * Rod.Size > 1.0 ? FName(TEXT("fishbig")) : FName(TEXT("fishsmall"))); }
		Rod.Drip -= Dt;
		if (Rod.Drip <= 0.f && Rod.For > 1.f && Rod.For < 9.f) { Rod.Drip = FMath::FRandRange(0.25f, 0.9f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Plop"), 0.025f, FMath::FRandRange(1.6f, 2.2f)); }
		if (bReelHit && Rod.For > 1.2f) { Rod.FloatV = Fwd * 2.6 + FVector(0.0, 0.0, 1.0); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BL_Tik"), 0.2f, 1.2f); Rod.bSaid = false; Next(LetGo); }
		break;
	}
	case LetGo:
		bHung = true;
		Rod.FloatV.Z -= RodG * Dt; Rod.Prey += Rod.FloatV * Dt; Rod.Pull = 0.18;
		Rod.Float += (Tip - FVector(0.0, 0.0, 0.42) - Rod.Float) * FMath::Min(Dt * 6.0, 1.0);
		if (Rod.Prey.Z < A9Base::LakeZ - 0.05 || Rod.For > 2.f) { Splash(Rod.Prey, 1.f); UE_LOG(LogA9Rod, Display, TEXT("[A9] OLTA balik goluyle bulustu")); Rod.FloatV = FVector::ZeroVector; Next(Ready); }
		break;
	default: break;
	}

	// ---- oltanın yayı: ucu çekişin yönüne eğilir
	{
		const FVector Way = ((Rod.Do == Fight || Rod.Do == Show ? Rod.Prey : Rod.Float) - Tip).GetSafeNormal();
		const double Most = 0.95 * (1.0 - FMath::Exp(-Rod.Pull / 17.0));
		const FVector2D Want(FVector::DotProduct(Way, Right) * Most, FVector::DotProduct(Way, Over) * Most);
		Rod.BendV += ((Want - Rod.Bend) * 260.0 - Rod.BendV * 13.0) * Dt; Rod.Bend += Rod.BendV * Dt;           // yaylanan bambu
		if (Rod.Bend.Size() > 1.05) { Rod.Bend = Rod.Bend.GetSafeNormal() * 1.05; }
		Tip = At(RodLong);
	}
	RodMesh->SetRelativeLocationAndRotation(RodUe(Grip), FRotator(FMath::RadiansToDegrees(P), -FMath::RadiansToDegrees(Rod.Yaw), 0.0));
	RodMesh->SetCustomPrimitiveDataVector2(0, FVector2D(Rod.Bend.X, Rod.Bend.Y) * 100.0);
	Rod.Crank = FMath::Fmod(Rod.Crank + Turned * 400.0 * Dt, 360.0);                                               // bir tur 0,9 m sarar
	RodCrank->SetRelativeRotation(FRotator(-Rod.Crank, 0.0, 0.0));
	RodFloat->SetRelativeLocationAndRotation(RodUe(Rod.Float), bHung || Rod.Do == Fight ? FRotator::ZeroRotator : FRotator(9.0 * FMath::Sin(WalkTime * 1.9), 20.0, 7.0 * FMath::Sin(WalkTime * 1.4 + 1.0)));

	// ---- eller
	const FQuat RodQ = FRotator(FMath::RadiansToDegrees(P), -FMath::RadiansToDegrees(Rod.Yaw), 0.0).Quaternion();
	auto Place = [&](int32 s, const FQuat& Q, const FVector& Where) { if (RodHand[s]) { RodHand[s]->SetRelativeTransform(FTransform(Q, Where - Q.RotateVector(FVector(8.6, 0.0, -3.1)))); } };
	{
		// Sağ el sapı makaranın ayağından kavrar: başparmak uca bakar, elin sırtı sağdadır.
		const FVector Bar = RodQ.RotateVector(FVector(0.86, 0.0, 0.50)), Y = -Bar, Side = RodQ.RotateVector(FVector::RightVector);
		const FVector X = FVector::CrossProduct(Y, Side).GetSafeNormal();
		Place(0, FRotationMatrix::MakeFromXY(X, Y).ToQuat(), RodUe(Grip) + RodQ.RotateVector(FVector(-3.0, 0.0, 0.0)));
	}
	{
		const FQuat C = FRotator(-Rod.Crank, 0.0, 0.0).Quaternion();
		const FVector Knob = FVector(1.5, -1.6, -7.5) + C.RotateVector(FVector(0.0, -4.6, -5.0));
		Place(1, FRotator(FMath::RadiansToDegrees(P) * 0.35 - 14.0, -FMath::RadiansToDegrees(Rod.Yaw) + 16.0, -12.0).Quaternion(), RodUe(Grip) + RodQ.RotateVector(Knob));
	}

	// ---- misina
	if (RodLine)
	{
		const FVector Eye = RodEye;
		int32 n = 0;
		auto Seg = [&](const FVector& A, const FVector& B)
		{
			const FVector Mid = (A + B) * 0.5, D = RodUe(B) - RodUe(A);
			const double Thick = FMath::Max(0.0006, FVector::Dist(Mid, Eye) * 0.00062);
			RodLine->UpdateInstanceTransform(n, FTransform(D.ToOrientationQuat(), RodUe(Mid), FVector(FMath::Max(D.Size(), 0.01) * 0.01, Thick, Thick)), false, n == AirSegs + GuideCount - 1, true);
			++n;
		};
		FVector Last = Grip + Along * 0.06 - Over * 0.075;
		for (double G : GuideAt) { const FVector Q = At(G) - Over * 0.012; Seg(Last, Q); Last = Q; }
		const FVector End = Rod.Do == Show ? Rod.Prey + FVector(0.0, 0.0, 0.0) : Rod.Do == Fight ? Rod.Prey : Rod.Float + FVector(0.0, 0.0, 0.03);
		const double Span = FVector::Dist(Last, End), Sag = bHung ? 0.0 : Span * 0.10 * FMath::Exp(-Rod.Pull / 2.2);
		const FVector From = Last;
		for (int32 i = 1; i <= AirSegs; ++i)
		{
			const double U = static_cast<double>(i) / AirSegs;
			FVector Q = FMath::Lerp(From, End, U); Q.Z -= 4.0 * Sag * U * (1.0 - U);
			if (Rod.Do == Wait || Rod.Do == Throw) { Q.Z = FMath::Max(Q.Z, A9Base::LakeZ + 0.004); }
			Seg(Last, Q); Last = Q;
		}
	}

	// ---- balık
	for (int32 i = 0; i < 4; ++i)
	{
		if (!RodFish[i]) { continue; }
		const bool bSeen = i == Rod.Kind && (Rod.Do == Show || Rod.Do == LetGo || (Rod.Do == Fight && (Rod.Leap >= 0.f || FVector::Dist2D(Tip, Rod.Prey) < 6.0)));
		RodFish[i]->SetVisibility(bSeen);
		if (!bSeen) { continue; }
		const double L = Kinds[i].Long * Rod.Size;
		const double Beat = Rod.Do == Show ? 0.10 * FMath::Exp(-Rod.For * 0.30f) * (FMath::Sin(Rod.For * 1.3f) > -0.2f ? 1.0 : 0.25) : 0.09;
		RodFish[i]->SetCustomPrimitiveDataVector2(0, FVector2D(Beat * L * 100.0, L * 50.0));
		if (Rod.Do == Show) { RodFish[i]->SetRelativeTransform(FTransform(FRotator(88.0, -FMath::RadiansToDegrees(Rod.Yaw), 0.0).Quaternion() * FRotator(0.0, 0.0, 82.0 + 24.0 * FMath::Sin(Rod.For * 0.8f)).Quaternion(), RodUe(Rod.Prey - FVector(0.0, 0.0, 0.5 * L)), FVector(Rod.Size))); }
		else
		{
			const FVector Head = Rod.Do == LetGo ? Rod.FloatV : Rod.Leap >= 0.f ? FVector(Rod.Side * 0.5, 0.6, 3.0 - RodG * Rod.Leap) : (Rod.Prey - Tip).GetSafeNormal2D() * (Rod.Surge > 0.5 ? 1.0 : -0.6) + FVector(-CY * 0.0, 0.4 * Rod.Side, 0.0);
			RodFish[i]->SetRelativeTransform(FTransform(RodUe(Head).ToOrientationRotator(), RodUe(Rod.Prey), FVector(Rod.Size)));
		}
	}

	// ---- sesler: mandal sarım hızıyla, fren kayan misinayla
	if (RodLoop[0]) { RodLoop[0]->SetVolumeMultiplier(Turned > 0.02 ? 0.16f : 0.001f); RodLoop[0]->SetPitchMultiplier(static_cast<float>(FMath::Clamp(0.55 + 0.75 * Turned, 0.5, 1.8))); }
	if (RodLoop[1]) { RodLoop[1]->SetVolumeMultiplier(static_cast<float>(FMath::Clamp(Slip * 0.55, 0.0, 0.42)) + 0.001f); RodLoop[1]->SetPitchMultiplier(static_cast<float>(FMath::Clamp(0.7 + 0.35 * Slip, 0.7, 1.7))); }
}

FString AA9ExpeditionController::RodTest(int32 What, float B)
{
	// 1 al, 2 bırak, 3 sınama oyuncusu <0/1>, 4 balık hemen vursun <tür 0-3>, 0 durum
	if (What == 1) { SitDown(); TakeRod(true); } else if (What == 2) { TakeRod(false); } else if (What == 3) { Rod.Bot = B > 0.f; }
	else if (What == 4 && Rod.Do == Wait) { Rod.Kind = FMath::Clamp(FMath::RoundToInt32(B), 0, 3); Rod.Bite = 0.1f; Rod.Taps = 1; }
	return FString::Printf(TEXT("OLTA durum %d sn %.1f cekis %.1f N misina %.1f m dayanim %.2f tur %d boy %.2f isirik %.1f egilme %.2f egim %.0f tutulan %d en iri %.2f kg"), Rod.Do, Rod.For, Rod.Pull, Rod.Line, Rod.Stamina, Rod.Kind, Rod.Size, Rod.Bite, Rod.Bend.Size(), Rod.Pitch, Rod.Caught, Rod.Best);
}
