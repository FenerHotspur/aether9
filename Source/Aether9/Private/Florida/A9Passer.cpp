#include "Florida/A9Passer.h"

#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9Birds.h"
#include "Florida/A9Car.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Pass, Log, All);

AA9Passer::AA9Passer()
{
	PrimaryActorTick.bCanEverTick = true; Skin = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Sac")); RootComponent = Skin; Skin->SetMobility(EComponentMobility::Movable); Skin->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Hull = CreateDefaultSubobject<UBoxComponent>(TEXT("Govde")); Hull->SetupAttachment(Skin); Hull->SetCollisionProfileName(TEXT("BlockAllDynamic")); Hull->CanCharacterStepUpOn = ECB_No;
}

double AA9Passer::Floor(const FVector2D& P, double From) const
{
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Gecen), false, this); if (const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(Me); }
	return GetWorld()->LineTraceSingleByChannel(H, FVector(P.X, P.Y, From / 100.0 + 2.5) * 100.0, FVector(P.X, P.Y, From / 100.0 - 6.0) * 100.0, ECC_WorldStatic, Q) ? H.ImpactPoint.Z : From;
}

void AA9Passer::Go(int32 Ride, const TArray<FVector2D>& Metres, double Kmh)
{
	FA9RideData R; if (Ride == 8 || Metres.Num() < 2 || !A9Base::RideData(Ride, R)) { Destroy(); return; } UStaticMesh* M = Ride == 0 ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/Araclar/SM_FL_Minibus"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr; if (!M) { M = LoadObject<UStaticMesh>(nullptr, *R.Mesh); }
	if (!M) { UE_LOG(LogA9Pass, Error, TEXT("[A9] EKSIK MODEL: %s"), *R.Mesh); bDone = true; return; }
	const bool bAgain = Hum != nullptr || Tyre != nullptr; const FVector Stood = GetActorLocation(); const double WasYaw = Yaw; bDone = false; SetActorTickEnabled(true);
	Skin->SetStaticMesh(M); { const FBox X = M->GetBoundingBox(); const FVector E = X.GetExtent(); Hull->SetBoxExtent(FVector(E.X * 0.97, E.Y * 0.90, FMath::Max(E.Z - 18.0, 20.0))); Hull->SetRelativeLocation(X.GetCenter() + FVector(0, 0, 16.0)); Front = X.Max.X * 0.01; Back = X.Min.X * 0.01; Half = E.Y * 0.01; }
	Way = Metres; At = 1; Base = R.Base; Motor = FMath::Clamp(R.Motor, 0, 5); Top = Kmh / 3.6; V = Top * 0.8; const FVector2D D = Way[1] - Way[0]; Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); SetActorLocationAndRotation(FVector(Way[0].X * 100.0, Way[0].Y * 100.0, 400.0), FRotator(0.0, Yaw, 0.0)); Z = 400.0;
	if (bAgain)      // duraktan kalkan araç: olduğu yerden, durduğu yönden, durgun başlar
	{
		Way[0] = FVector2D(Stood) * 0.01; Yaw = WasYaw; V = 0.0; Z = Stood.Z; SetActorLocationAndRotation(Stood, FRotator(0.0, Yaw, 0.0)); for (UAudioComponent* C : { Hum.Get(), Tyre.Get() }) { if (C) { C->SetVolumeMultiplier(0.001f); C->FadeIn(0.8f, 1.f); } }
		UE_LOG(LogA9Pass, Display, TEXT("[A9] GECEN arac %d yeniden yolda, %d nokta"), Ride, Way.Num()); return;
	}
	auto Loop = [this](const FString& N, float Full, float Fall) -> UAudioComponent*
	{
		USoundBase* S = LoadObject<USoundBase>(nullptr, *N, nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { UE_LOG(LogA9Pass, Warning, TEXT("[A9] EKSIK SES: %s"), *N); return nullptr; }
		UAudioComponent* C = NewObject<UAudioComponent>(this); C->SetSound(S); C->bAllowSpatialization = true; C->bOverrideAttenuation = true; FSoundAttenuationSettings& A = C->AttenuationOverrides; A.bAttenuate = true; A.bSpatialize = true; A.AttenuationShapeExtents = FVector(Full); A.FalloffDistance = Fall; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.bAttenuateWithLPF = true; A.LPFRadiusMin = 1500.f; A.LPFRadiusMax = Fall; C->SetupAttachment(Skin); C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play(); return C;
	};
	Hum = Loop(FString::Printf(TEXT("/Game/Florida/Araclar/Ses/SW_FL_M%d_1_Y"), Motor), 450.f, 14000.f); Tyre = Loop(TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_YolG_1"), 350.f, 9000.f);
	UE_LOG(LogA9Pass, Display, TEXT("[A9] GECEN arac %d, %d nokta, %.0f km/sa"), Ride, Way.Num(), Kmh);
}

void AA9Passer::Tick(float Dt)
{
	Super::Tick(Dt); if (Way.Num() < 2) { Destroy(); return; } if (bDone) { SetActorTickEnabled(false); Lights(0.0); if (Hum) { Hum->FadeOut(0.8f, 0.f); } if (Tyre) { Tyre->FadeOut(0.3f, 0.f); } return; } Dt = FMath::Min(Dt, 0.05f); Age += Dt; HornIn -= Dt;
	FVector2D Here = FVector2D(GetActorLocation()) * 0.01; const FVector2D Nose(FMath::Cos(FMath::DegreesToRadians(Yaw)), FMath::Sin(FMath::DegreesToRadians(Yaw)));
	while (At < Way.Num() - 1 && FVector2D::Distance(Here, Way[At]) < 5.0 + V * 0.35) { ++At; } const FVector2D To = Way[At] - Here; const double Left = To.Size(); if (At == Way.Num() - 1) { Top = FMath::Min(Top, FMath::Max(FMath::Sqrt(2.0 * 1.3 * FMath::Max(Left - 0.8, 0.0)), 0.5)); if (Left < 1.6) { bDone = true; UE_LOG(LogA9Pass, Display, TEXT("[A9] GECEN evine vardi")); return; } }
	const double Err = FMath::FindDeltaAngleDegrees(Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
	// Dönüşe yaklaşırken yavaşlar.
	double Want = Top; if (At < Way.Num() - 1) { const FVector2D N = (Way[At + 1] - Way[At]).GetSafeNormal(); const double Bend = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector2D::DotProduct(N, To.GetSafeNormal()), -1.0, 1.0))); if (Bend > 12.0) { Want = FMath::Min(Want, FMath::Sqrt(FMath::Square(FMath::Lerp(9.0, 4.5, FMath::Min(Bend / 90.0, 1.0))) + 2.0 * 1.6 * FMath::Max(Left - 7.0, 0.0))); } }
	if (FMath::Abs(Err) > 10.0) { Want = FMath::Min(Want, 6.0); }
	// Önünde oyuncu varsa durur; şeridin yanındaysa yalnız yavaşlar.
	if (const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0))
	{
		const FVector2D D = FVector2D(Me->GetActorLocation()) * 0.01 - Here; const double Fwd = FVector2D::DotProduct(D, Nose), Side = FMath::Abs(D.X * Nose.Y - D.Y * Nose.X);
		if (Fwd > 0.0 && Fwd < 55.0 && Side < Half + 0.75) { const double MeV = FVector2D::DotProduct(FVector2D(Me->GetVelocity()) * 0.01, Nose); Want = FMath::Min(Want, FMath::Max(MeV, 0.0) + FMath::Sqrt(2.0 * 2.4 * FMath::Max(Fwd - Front - 3.0, 0.0))); if (Fwd < 24.0 && HornIn <= 0.f) { HornIn = 7.f; if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Korna_0"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, GetActorLocation() + FVector(0, 0, 80), 0.8f, 1.f, 1.f); } } AA9Birds::Scare(this, GetActorLocation(), 6000.f); } }
		else if (Fwd > 0.0 && Fwd < 30.0 && Side < 4.0) { Want = FMath::Min(Want, Top * 0.7); }
	}
	const double Was = V; V += FMath::Clamp(Want - V, -4.5 * Dt, 1.7 * Dt); V = FMath::Max(V, 0.0); const double Acc = (V - Was) / Dt;
	// Son güvence: gövde bu karede oyuncunun üstüne gelecekse araç olduğu yerde durur. Hiçbir araç kimsenin içinden geçmez.
	if (V > 0.05)
	{
		const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); const FVector2D N2 = Here + Nose * (V * Dt + 0.25); const FTransform X(FRotator(0.0, Yaw, 0.0), FVector(N2.X * 100.0, N2.Y * 100.0, Z)); const FVector E = Hull->GetUnscaledBoxExtent();
		if (Me) { const FVector L = X.InverseTransformPosition(Me->GetActorLocation()) - Hull->GetRelativeLocation(); if (FMath::Abs(L.X) < E.X + 90.0 && FMath::Abs(L.Y) < E.Y + 38.0 && FMath::Abs(L.Z) < E.Z + 120.0 && L.X > 0.0) { if (V > 0.5) { UE_LOG(LogA9Pass, Display, TEXT("[A9] GECEN oyuncunun onunde durdu, bosluk %.0f cm"), L.X - E.X); } V = 0.0; } }
	}
	const double Turn = FMath::Clamp(Err * 1.6, -V * 9.0, V * 9.0); Yaw += Turn * Dt; const FVector2D Dir(FMath::Cos(FMath::DegreesToRadians(Yaw)), FMath::Sin(FMath::DegreesToRadians(Yaw))); Here += Dir * V * Dt;
	const double F = Floor(Here, Z), B = Floor(Here - Dir * Base, Z); Z = bSet ? FMath::FInterpTo(Z, F, static_cast<double>(Dt), 16.0) : F; bSet = true;
	Tilt = FMath::FInterpTo(Tilt, FMath::RadiansToDegrees(FMath::Atan2(F - B, Base * 100.0)), static_cast<double>(Dt), 10.0); Nod = FMath::FInterpTo(Nod, Acc * 0.55, static_cast<double>(Dt), 4.0); Lean = FMath::FInterpTo(Lean, FMath::DegreesToRadians(Turn) * V * 0.45, static_cast<double>(Dt), 4.0);
	const double Hum_ = V * 0.05 * FMath::Sin(Age * 23.0) + V * 0.03 * FMath::Sin(Age * 14.3 + 1.0); SetActorLocationAndRotation(FVector(Here.X * 100.0, Here.Y * 100.0, Z + Hum_ * 0.4), FRotator(Tilt + Nod, Yaw, -Lean), false, nullptr, ETeleportType::TeleportPhysics);
	Lights(Acc);
	if (Hum) { Hum->SetVolumeMultiplier(0.35f + 0.35f * static_cast<float>(FMath::Clamp(Acc / 1.5, 0.0, 1.0)) + 0.012f * static_cast<float>(V)); Hum->SetPitchMultiplier(0.62f + 0.034f * static_cast<float>(V)); }
	if (Tyre) { Tyre->SetVolumeMultiplier(0.02f + 0.045f * static_cast<float>(V)); Tyre->SetPitchMultiplier(0.75f + 0.022f * static_cast<float>(V)); }
}

void AA9Passer::Lights(double Acc)
{
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float Night = Sky ? FMath::Clamp(static_cast<float>(1.0 - (Sky->SunHeight() + 2.0) / 10.0), 0.f, 1.f) : 0.f; const bool bOn = Night > 0.25f;
	if (bOn && !Head.Num())
	{
		for (int32 i = 0; i < 2; ++i)
		{
			const double S = i ? 1.0 : -1.0; USpotLightComponent* L = NewObject<USpotLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(Skin); L->SetRelativeLocationAndRotation(FVector(Front * 100.0 + 4.0, S * Half * 74.0, 72.0), FRotator(-3.0, S * 1.5, 0.0));
			L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetAttenuationRadius(9000.f); L->SetInnerConeAngle(9.f); L->SetOuterConeAngle(30.f); L->SetLightColor(FLinearColor(1.f, 0.84f, 0.60f)); L->SetCastShadows(false); L->SetVolumetricScatteringIntensity(0.f); L->RegisterComponent(); Head.Add(L);
			UPointLightComponent* R = NewObject<UPointLightComponent>(this); R->SetMobility(EComponentMobility::Movable); R->SetupAttachment(Skin); R->SetRelativeLocation(FVector(Back * 100.0 - 14.0, S * Half * 78.0, 78.0));
			R->SetIntensityUnits(ELightUnits::Candelas); R->SetIntensity(0.f); R->SetAttenuationRadius(420.f); R->SetLightColor(FLinearColor(1.f, 0.045f, 0.02f)); R->SetCastShadows(false); R->RegisterComponent(); Rear.Add(R);
		}
	}
	// 1960'ların mühürlü farı kısa huzmede 20 bin kandeladır; gece pozlamasıyla aynı oranda büyür (A9MotorPool08::Lamps). Kuyruk lambası 2, stop 80 kandela.
	const float Gain = FMath::Pow(230.f, Night);
	for (USpotLightComponent* L : Head) { if (L->IsVisible() != bOn) { L->SetVisibility(bOn); } if (bOn) { L->SetIntensity(20000.f * Gain); } }
	for (UPointLightComponent* R : Rear) { if (R->IsVisible() != bOn) { R->SetVisibility(bOn); } if (bOn) { R->SetIntensity((Acc < -0.35 || V < 0.05 ? 80.f : 8.f) * Gain); } }
}

// a9.Gecen dur|karsi <ileride m> [arac] | temizle      Sınama: bisikletin önüne duran ya da üstüne gelen araç.
static FAutoConsoleCommandWithWorldAndArgs GA9GecenCmd(TEXT("a9.Gecen"), TEXT("Gecen arac sinamasi: dur|karsi <m> [arac] | temizle"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	const APawn* Me = W ? UGameplayStatics::GetPlayerPawn(W, 0) : nullptr; if (!Me || !A.Num()) { return; }
	if (A[0] == TEXT("temizle")) { for (TActorIterator<AA9Passer> It(W); It; ++It) { It->Destroy(); } return; }
	const double M = A.Num() > 1 ? FCString::Atod(*A[1]) : 25.0; const int32 Ride = A.Num() > 2 ? FCString::Atoi(*A[2]) : 0; const FVector2D P = FVector2D(Me->GetActorLocation()) * 0.01, F = FVector2D(Me->GetActorForwardVector()).GetSafeNormal();
	AA9Passer* G = W->SpawnActor<AA9Passer>(); if (!G) { return; }
	if (A[0] == TEXT("dur")) { G->Go(Ride, { P + F * M, P + F * (M + 9.0) }, 12.0); } else { G->Go(Ride, { P + F * M, P - F * 60.0 }, 40.0); }
}));
