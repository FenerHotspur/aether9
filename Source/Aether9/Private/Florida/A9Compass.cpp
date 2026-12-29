// A9Compass.cpp : ölçüler Tools/defter/pusula.py ile aynıdır (gövde 5 cm, menteşe y = 2,74, z = 0,86). Basitleştirmeler: Documentation/REALISM_REGISTER.md, "Cep pusulası".

#include "Florida/A9Compass.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9PaperRound.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Compass, Log, All);

namespace A9Needle
{
	const TCHAR* Home = TEXT("/Game/Florida/Defter/");
	enum { Case, Dial, Needle, Ring, Cover, Glass, Num };
	const TCHAR* const Names[Num] = { TEXT("SM_PS_Govde"), TEXT("SM_PS_Kadran"), TEXT("SM_PS_Igne"), TEXT("SM_PS_Bilezik"), TEXT("SM_PS_Kapak"), TEXT("SM_PS_Cam") };
	double Wrap(double A) { return FMath::FindDeltaAngleDegrees(0.0, A); }
	/** Sayfada saat yönünde dönüş (x sağ, y aşağı, z göze). */
	FQuat Clock(double Deg) { return FQuat(FVector::UnitZ(), FMath::DegreesToRadians(Deg)); }
	double Azimuth(double East, double South) { return FMath::RadiansToDegrees(FMath::Atan2(East, -South)); }      // harita: x doğu, y güney
}

AA9Compass::AA9Compass()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Base = CreateDefaultSubobject<USceneComponent>(TEXT("Base")); RootComponent = Base; Turn = CreateDefaultSubobject<USceneComponent>(TEXT("Turn")); Turn->SetupAttachment(Base);
	for (int32 i = 0; i < A9Needle::Num; ++i)
	{
		UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Part%d"), i)); C->SetupAttachment(Turn); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->SetCanEverAffectNavigation(false);
		C->SetCastShadow(false); C->SetVisibility(false); Part.Add(C);
	}
	Torch = CreateDefaultSubobject<USpotLightComponent>(TEXT("Torch")); Torch->SetupAttachment(Base); Torch->SetMobility(EComponentMobility::Movable); Torch->SetIntensityUnits(ELightUnits::Candelas); Torch->SetIntensity(0.f); Torch->SetAttenuationRadius(60.f); Torch->SetInnerConeAngle(10.f); Torch->SetOuterConeAngle(34.f); Torch->SetLightColor(FLinearColor(1.f, 0.80f, 0.55f)); Torch->SetCastShadows(false); Torch->SetVisibility(false);
}

AA9Compass* AA9Compass::Get(UWorld* World, bool bMake)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9Compass> It(World); It; ++It) { return *It; }
	return bMake ? World->SpawnActor<AA9Compass>() : nullptr;
}

bool AA9Compass::Ready()
{
	if (bReady) { return true; }
	for (int32 i = 0; i < A9Needle::Num; ++i)
	{
		const FString N = FString::Printf(TEXT("%s%s.%s"), A9Needle::Home, A9Needle::Names[i], A9Needle::Names[i]); UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *N, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Compass, Warning, TEXT("[A9] PUSULA modeli yok: %s"), A9Needle::Names[i]); return false; }
		Part[i]->SetStaticMesh(M); if (UMaterialInstanceDynamic* D = Part[i]->CreateDynamicMaterialInstance(0)) { Skins.Add(D); }
	}
	bReady = true; return true;
}

void AA9Compass::Foley(const TCHAR* What, float Volume, float Pitch) const
{
	const FString N = FString::Printf(TEXT("SW_DF_%s_%d"), What, FMath::RandRange(1, 3));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s%s.%s"), A9Needle::Home, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch * FMath::FRandRange(0.97f, 1.03f)); }
	else { UE_LOG(LogA9Compass, Warning, TEXT("[A9] PUSULA sesi yok: %s"), *N); }
}

bool AA9Compass::Goal(FVector& Out) const
{
	if (const UA9PaperRound* P = UA9PaperRound::Get(this)) { if (P->Running() && P->Where(Out)) { return true; } }
	if (const UA9Recovery* G = UA9Recovery::Get(this)) { if (G->Running()) { Out = G->Waits(); return !Out.IsNearlyZero(); } }
	return false;
}

void AA9Compass::Toggle()
{
	if (!Ready()) { return; }
	bUp = !bUp; Heard = 0; if (bUp && Lift <= 0.f) { bFresh = true; bSet = false; Steady = 0.f; RoofIn = 0.f; }
}

FString AA9Compass::Report() const
{
	FVector G = FVector::ZeroVector; const bool bHas = Goal(G);
	return FString::Printf(TEXT("hazir %d, kalkis %.2f, kapak %.0f, bakis %.0f, govdenin kuzeyi %.1f, igne %.1f, isaret %.1f, hedef %d kerteriz %.1f (%.0f %.0f), cati %.0f, kuculme %.2f"), bReady ? 1 : 0, Lift, Lid, Heading, CaseAz, NeedleAz, A9Needle::Wrap(CaseAz + Bezel), bHas ? 1 : 0, Want, G.X * 0.01, G.Y * 0.01, Roof, Shrink);
}

void AA9Compass::Tick(float Dt)
{
	Super::Tick(Dt);
	const float D = FMath::Min(Dt, 0.05f); if (!bReady) { return; }
	auto Once = [this](int32 Bit, bool bNow) { if (!bNow || (Heard & Bit)) { return false; } Heard |= Bit; return true; };
	// Kapak: mandal bırakınca yayla açılır, sona hafifçe çarpar; kapanınca önce kapak, sonra cep.
	if (bUp) { Lift = FMath::Min(Lift + D * 2.6f, 1.f); }
	const float LidTo = bUp && Lift > 0.55f ? 174.f : 0.f; LidRate += ((LidTo - Lid) * 90.f - LidRate * 13.f) * D; Lid += LidRate * D; if (Lid > 178.f) { Lid = 178.f; LidRate *= -0.25f; } if (Lid < 0.f) { Lid = 0.f; LidRate = 0.f; }
	if (!bUp && Lid < 6.f) { Lift = FMath::Max(Lift - D * 3.2f, 0.f); }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const bool bSee = Lift > 0.f && PC && PC->PlayerCameraManager;
	for (UStaticMeshComponent* C : Part) { if (C->GetVisibleFlag() != bSee) { C->SetVisibility(bSee); } }
	if (!bSee) { if (Torch->GetVisibleFlag()) { Torch->SetVisibility(false); } return; }
	if (bUp) { if (Once(1, Lift > 0.f)) { Foley(TEXT("Cep"), 0.35f, 1.12f); } if (Once(2, Lid > 4.f)) { Foley(TEXT("Ac_Metal"), 0.42f, 1.42f); } if (Once(4, Lid > 168.f)) { Foley(TEXT("Tik"), 0.30f, 0.62f); } }
	else { if (Once(8, Lid < 10.f)) { Foley(TEXT("Kapa_Metal"), 0.45f, 1.38f); } if (Once(16, Lift < 0.6f)) { Foley(TEXT("Cep"), 0.30f, 1.0f); } }

	FVector Eye; FRotator View; PC->PlayerCameraManager->GetCameraViewPoint(Eye, View); const FQuat Q = View.Quaternion(); if (bFresh) { Lag = Q; }
	Lag = FQuat::Slerp(Lag, Q, FMath::Min(D * 14.f, 1.f)).GetNormalized();
	const FVector F = Lag.GetForwardVector(), Rt = Lag.GetRightVector(), Up = Lag.GetUpVector(); Heading = A9Needle::Azimuth(Rt.Y, -Rt.X);      // sağdan bulunur: dimdik aşağı bakınca da doğrudur
	if (bFresh) { CaseAz = Heading; CaseRate = 0.0; NeedleAz = A9Needle::Wrap(CaseAz + FMath::FRandRange(-75.f, 75.f)); NeedleRate = 0.0; bFresh = false; }

	// Pusula elde döner: iğne N'nin üstüne gelsin. İğne: mıknatıs kuzeye çeker, mil sürtünmesi söndürür (salınım 1,25 sn, sönüm 0,16). Kapak kapalıyken iğne kilitlidir.
	const double Old = CaseAz; const bool bFree = Lid > 45.f; const double Turned = bUp && Lid > 150.f ? -A9Needle::Wrap(CaseAz) : 0.0;
	CaseRate += (FMath::Clamp(Turned * 3.2, -150.0, 150.0) - CaseRate) * FMath::Min(D * 7.0, 1.0); CaseAz = A9Needle::Wrap(CaseAz + CaseRate * D); const double Swept = A9Needle::Wrap(CaseAz - Old);
	if (bFree) { for (int32 i = 0; i < 4; ++i) { const double H = D * 0.25; NeedleRate += (-25.3 * FMath::RadiansToDegrees(FMath::Sin(FMath::DegreesToRadians(NeedleAz))) - 1.6 * (NeedleRate - Swept / FMath::Max(D, 1.0e-4f))) * H; NeedleAz = A9Needle::Wrap(NeedleAz + NeedleRate * H); } }
	else { NeedleAz = A9Needle::Wrap(NeedleAz + Swept); NeedleRate = 0.0; }
	Steady = FMath::Abs(A9Needle::Wrap(CaseAz)) < 6.0 && FMath::Abs(NeedleAz) < 14.0 ? Steady + D : 0.f;

	// Bilezik: pusula durulunca işaret kerterize çevrilir; yürüdükçe kerteriz 4 dereceden çok değişirse yeniden ayarlanır.
	FVector To; bGoal = Goal(To); if (bGoal) { const FVector Me = PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : Eye; Want = A9Needle::Azimuth(To.X - Me.X, To.Y - Me.Y); } else { Want = Bezel; }
	const double Rest = A9Needle::Wrap(Want - Bezel); if (Steady > 0.35f && FMath::Abs(Rest) > 4.0) { bSet = true; } if (!bUp || FMath::Abs(Rest) < 0.4) { bSet = false; }
	if (bSet) { const double Step = FMath::Clamp(Rest * 4.0, -130.0, 130.0) * D; Bezel = A9Needle::Wrap(Bezel + Step); Ticked += FMath::Abs(Step); if (Ticked > 10.0) { Ticked = 0.0; Foley(TEXT("Tik"), 0.20f, 1.25f); } }

	if ((RoofIn -= D) <= 0.f)
	{
		RoofIn = 0.25f; FHitResult H; FCollisionQueryParams P(SCENE_QUERY_STAT(A9Pusula), true, this); if (const APawn* Me = PC->GetPawn()) { P.AddIgnoredActor(Me); }
		Roof = GetWorld()->LineTraceSingleByChannel(H, Eye, Eye + FVector(0, 0, 2500.0), ECC_Visibility, P) ? 1.f : 0.f;
		const FVector End = Eye + Q.RotateVector(FVector(30.0, 0.0, -11.0)); Shrink = GetWorld()->LineTraceSingleByChannel(H, Eye, End, ECC_Visibility, P) ? FMath::Clamp(static_cast<float>(H.Distance / 32.0) * 0.9f, 0.22f, 1.f) : 1.f;
	}
	RoofNow = FMath::FInterpTo(RoofNow, Roof, D, 5.f);
	// Duruş: görüşün altında, göze 45 derece yatık (düz tutulsa kadran okunmaz).
	const double Now = GetWorld()->GetTimeSeconds(), Ease = FMath::InterpEaseOut(0.0, 1.0, static_cast<double>(Lift), 2.4), HalfV = FMath::Tan(FMath::DegreesToRadians(PC->PlayerCameraManager->GetFOVAngle() * 0.5)) * 9.0 / 16.0, Far = 7.6 / HalfV * 0.98 + 4.0, Lean = FMath::DegreesToRadians(47.0 + FMath::Sin(Now * 1.1) * 0.5);
	const FVector PageUp = Up * FMath::Cos(Lean) + F * FMath::Sin(Lean), Out = FVector::CrossProduct(Rt, -PageUp);
	const FVector At = Eye + (F * Far - Up * (HalfV * Far * 0.44 + (1.0 - Ease) * 15.0 + FMath::Sin(Now * 1.35) * 0.05) + Rt * FMath::Sin(Now * 0.7) * 0.04) * Shrink;
	SetActorLocationAndRotation(At, FMatrix(Rt, -PageUp, Out, FVector::ZeroVector).ToQuat(), false, nullptr, ETeleportType::TeleportPhysics); SetActorScale3D(FVector(Shrink));
	Turn->SetRelativeRotation(A9Needle::Clock(A9Needle::Wrap(CaseAz - Heading)));
	Part[A9Needle::Needle]->SetRelativeRotation(A9Needle::Clock(A9Needle::Wrap(NeedleAz - CaseAz))); Part[A9Needle::Ring]->SetRelativeRotation(A9Needle::Clock(Bezel));
	Part[A9Needle::Cover]->SetRelativeLocationAndRotation(FVector(0.0, -2.74, 0.86), FQuat(FVector::UnitX(), -FMath::DegreesToRadians(static_cast<double>(Lid))));

	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float Dark = Sky ? FMath::Clamp(Sky->Night() * 1.4f, 0.f, 1.f) : 0.f, Glow = Dark * static_cast<float>(Ease) * 260.f; if (Torch->GetVisibleFlag() != (Glow > 1.f)) { Torch->SetVisibility(Glow > 1.f); }
	if (Glow > 1.f) { Torch->SetIntensity(Glow * Shrink * Shrink); const FVector From(-7.0, 6.0, 15.0), Aim(0.0, 0.0, 0.0); Torch->SetRelativeLocationAndRotation(From, (Aim - From).Rotation()); }
	for (UMaterialInstanceDynamic* M : Skins) { M->SetScalarParameterValue(TEXT("Kapali"), RoofNow); }
}

static FAutoConsoleCommandWithWorldAndArgs GCompass(TEXT("a9.Pusula"), TEXT("Cep pusulası: a9.Pusula [ac|kapat|durum]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	const FString K = A.Num() ? A[0] : TEXT("durum"); AA9Compass* C = AA9Compass::Get(W, K != TEXT("durum")); if (!C) { UE_LOG(LogA9Compass, Display, TEXT("[A9] PUSULA yok")); return; }
	if ((K == TEXT("ac") && !C->IsOpen()) || (K == TEXT("kapat") && C->IsOpen())) { C->Toggle(); }
	UE_LOG(LogA9Compass, Display, TEXT("[A9] PUSULA %s"), *C->Report());
}));
