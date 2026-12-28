#include "Florida/A9Siren.h"
#include "Florida/A9Birds.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Sky.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Siren, Log, All);

namespace A9Siren
{
	constexpr double Step = 0.05;          // s, geçmişin adımı
	constexpr float Around = 360.f / 25.f; // derece/s: baş bir turu 25 saniyede atar
}

AA9Siren::AA9Siren()
{
	PrimaryActorTick.bCanEverTick = true;
	Pole = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Direk")); RootComponent = Pole; Pole->SetMobility(EComponentMobility::Movable);
	Head = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Bas")); Head->SetupAttachment(Pole); Head->SetRelativeLocation(FVector(0, 0, 1220)); Head->SetMobility(EComponentMobility::Movable);
}

void AA9Siren::BeginPlay()
{
	Super::BeginPlay();
	const TCHAR* Root = TEXT("/Game/Florida/Siren/");
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Root) + TEXT("SM_SR_Govde")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Pole->SetStaticMesh(M); Pole->SetCollisionProfileName(TEXT("BlockAll")); }
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Root) + TEXT("SM_SR_Bas")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Head->SetStaticMesh(M); Head->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
	if (USoundWave* S = LoadObject<USoundWave>(nullptr, *(FString(Root) + TEXT("SW_SR_Dongu")), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		S->bLooping = true; Voice = NewObject<UAudioComponent>(this); Voice->SetupAttachment(Head); Voice->SetRelativeLocation(FVector(100, 0, 62)); Voice->SetSound(S); Voice->bAutoActivate = false;
		FSoundAttenuationSettings A; A.bAttenuate = true; A.bSpatialize = true; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -42.f;
		A.AttenuationShape = EAttenuationShape::Sphere; A.AttenuationShapeExtents = FVector(900.f); A.FalloffDistance = 260000.f;
		A.bAttenuateWithLPF = true; A.LPFRadiusMin = 8000.f; A.LPFRadiusMax = 180000.f; A.LPFFrequencyAtMin = 16000.f; A.LPFFrequencyAtMax = 1100.f;      // havanın yuttuğu tiz
		Voice->bOverrideAttenuation = true; Voice->AttenuationOverrides = A; Voice->RegisterComponent();
	}
	Yaw = 40.f;
}

void AA9Siren::Tick(float Dt)
{
	Super::Tick(Dt);
	if (const AA9Sky* Sky = AA9Sky::Get(GetWorld()))
	{
		const bool bMonday = FDateTime::Validate(Sky->Year, Sky->Month, Sky->Day, 0, 0, 0, 0) && FDateTime(Sky->Year, Sky->Month, Sky->Day).GetDayOfWeek() == EDayOfWeek::Monday;
		if (bMonday && LastHour >= 0.0 && LastHour < 12.0 && Sky->Hour >= 12.0 && Sky->Hour < 12.5) { Run(38.f); UE_LOG(LogA9Siren, Display, TEXT("[A9] SIREN: pazartesi denemesi")); }
		LastHour = Sky->Hour;
	}
	const bool bOn = Left > 0.f; Left = FMath::Max(0.f, Left - Dt);
	if (!bOn && W <= 0.0 && Pace <= 0.f && !(Voice && Voice->IsPlaying())) { return; }
	// Çarkın denklemi (Tools/a9_siren_ses.py ile aynı): motorun torku, havanın yükü, yatak. 1 = tam devir.
	for (double T = FMath::Min(Dt, 0.25f); T > 0.0; T -= 0.01) { const double H = FMath::Min(T, 0.01); W = FMath::Max(0.0, W + H * ((bOn ? 0.115 * (1.45 - 0.45 * W) - 0.115 * W * W : -0.050 * W * W) - (W > 0.0 ? 0.012 : 0.0))); }
	Pace = FMath::FInterpConstantTo(Pace, bOn ? A9Siren::Around : 0.f, Dt, 6.f); Yaw = FMath::Fmod(Yaw + Pace * Dt, 360.f); Head->SetRelativeRotation(FRotator(0.f, Yaw, 0.f));
	for (Clock += Dt; Mark + A9Siren::Step <= Clock; Mark += A9Siren::Step) { Now = (Now + 1) % Keep; Past[Now] = { static_cast<float>(W), Yaw }; }
	const APlayerController* P = GetWorld()->GetFirstPlayerController(); if (!Voice || !P || !P->PlayerCameraManager) { return; }
	const FVector To = P->PlayerCameraManager->GetCameraLocation() - Head->GetComponentLocation();
	const FPast& Heard = Past[(Now - FMath::Clamp(FMath::RoundToInt32(To.Size() / 34300.0 / A9Siren::Step), 0, Keep - 2) + Keep) % Keep];
	if (const bool bLoud = W > 0.35; bLoud != bScared) { bScared = bLoud; if (bLoud) { AA9Birds::Scare(this, GetActorLocation(), 250000.f); } }      // siren bütün kıyıyı kaldırır
	if (Heard.W < 0.04f) { if (Voice->IsPlaying() && W < 0.04) { Voice->Stop(); } else { Voice->SetVolumeMultiplier(0.0001f); } return; }
	const double Face = FMath::Cos(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw + Heard.Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)))));
	const float Beam = static_cast<float>(0.32 + 0.68 * FMath::Pow(0.5 + 0.5 * Face, 1.6));      // huninin önü yüksek, arkası kısık: baş dönerken ses dalgalanır
	if (!Voice->IsPlaying()) { Voice->Play(FMath::FRandRange(0.f, 3.f)); }
	Voice->SetPitchMultiplier(FMath::Clamp(Heard.W, 0.05f, 1.05f)); Voice->SetVolumeMultiplier(1.6f * Beam * FMath::Pow(FMath::Clamp(Heard.W, 0.f, 1.f), 1.8f));
}

FString AA9Siren::Report() const { return FString::Printf(TEXT("SIREN devir %.2f kalan %.1f yon %.0f ses %d"), W, Left, Yaw, Voice && Voice->IsPlaying() ? 1 : 0); }

static FAutoConsoleCommandWithWorldAndArgs GSiren(TEXT("a9.Siren"), TEXT("Siren: a9.Siren <saniye>, bos: durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	for (TActorIterator<AA9Siren> It(W); It; ++It) { if (A.Num()) { It->Run(FCString::Atof(*A[0])); } UE_LOG(LogA9Siren, Display, TEXT("[A9] %s"), *It->Report()); }
}));
