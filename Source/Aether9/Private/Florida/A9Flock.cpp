#include "Florida/A9Flock.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Flock, Log, All);

namespace A9Flock_
{
	// Tools/a9_cv_canli.py -> tavuk.json: boyun ekseni ve kalça yüksekliği (cm)
	const FVector NeckAt[2] = { FVector(10.07, 0.0, 30.08), FVector(11.34, 0.0, 32.99) }; constexpr double Hip[2] = { 7.95, 9.40 }, Wide[2] = { 3.6, 4.1 };
	constexpr int32 Hens = 6; constexpr double Stride = 17.0;      // bir çift adımda alınan yol
}

AA9Flock::AA9Flock()
{
	PrimaryActorTick.bCanEverTick = true; SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Kok")));
}

void AA9Flock::BeginPlay()
{
	Super::BeginPlay();
	const TCHAR* const N[6] = { TEXT("SM_CV_Tavuk"), TEXT("SM_CV_TavukBoyun"), TEXT("SM_CV_TavukBacak"), TEXT("SM_CV_Horoz"), TEXT("SM_CV_HorozBoyun"), TEXT("SM_CV_HorozBacak") };
	for (int32 k = 0; k < 6; ++k)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/Kasaba/Ciftlik/%s.%s"), N[k], N[k]), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Flock, Error, TEXT("[A9] EKSIK MODEL: %s"), N[k]); SetActorTickEnabled(false); return; }
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCullDistances(6000, 7500); C->RegisterComponent(); Mesh[k] = C;
		const int32 Many = (k < 3 ? A9Flock_::Hens : 1) * (k % 3 == 2 ? 2 : 1); for (int32 i = 0; i < Many; ++i) { C->AddInstance(FTransform::Identity); }
	}
	FRandomStream R(1969);
	for (int32 k = 0; k <= A9Flock_::Hens; ++k)
	{
		FBird B; B.At = B.To = FVector2D(R.FRandRange(Run.Min.X, Run.Max.X), R.FRandRange(Run.Min.Y, Run.Max.Y)); B.Yaw = R.FRandRange(-180.f, 180.f); B.bCock = k == A9Flock_::Hens; B.Tall = B.bCock ? 1.0 : R.FRandRange(0.92f, 1.06f); B.Left = R.FRandRange(0.5f, 3.f); B.Say = R.FRandRange(2.f, 14.f); Birds.Add(B);
	}
}

void AA9Flock::Grain(const FVector2D& Local) { Seed = Local; Food = FMath::Min(Food + 22.f, 66.f); for (FBird& B : Birds) { B.Left = FMath::FRandRange(0.05f, 0.7f); } }

void AA9Flock::Cluck(const TCHAR* Kind, int32 Takes, const FBird& B, float Level) const
{
	const FString N = FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_%s_%d"), Kind, FMath::RandRange(1, Takes));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *N, nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, World(B.At, B.Z + 35.0), Level, FMath::FRandRange(0.96f, 1.05f)); } }
}

void AA9Flock::Choose(FBird& B, int32 k)
{
	B.T = 0.f;
	if (Food > 0.f)
	{
		const double A = k * 2.399 + 0.4; const FVector2D Spot = Seed + FVector2D(FMath::Cos(A), FMath::Sin(A)) * (22.0 + 7.0 * k);      // herkes kendi yanından sokulur
		if (FVector2D::Distance(B.At, Spot) > 16.0) { B.To = Spot; B.Do = EDo::Rush; B.Left = 6.f; } else { B.Do = EDo::Peck; B.Left = FMath::FRandRange(2.f, 4.5f); } return;
	}
	const float D = FMath::FRand();
	if (D < 0.40f) { B.Do = EDo::Peck; B.Left = FMath::FRandRange(1.6f, 4.5f); } else if (D < 0.72f) { B.Do = EDo::Walk; B.To = FVector2D(FMath::FRandRange(Run.Min.X, Run.Max.X), FMath::FRandRange(Run.Min.Y, Run.Max.Y)); B.Left = FMath::FRandRange(2.f, 5.f); }
	else if (D < 0.80f) { B.Do = EDo::Preen; B.Left = FMath::FRandRange(2.f, 4.f); } else { B.Do = EDo::Stand; B.Left = FMath::FRandRange(1.f, 3.5f); }
}

void AA9Flock::Move(FBird& B, int32 k, float Dt)
{
	B.T += Dt; if ((B.Left -= Dt) <= 0.f) { Choose(B, k); }
	double Want = 0.0; float Bow = 0.f, NeckTo = 0.f, NeckSide = 0.f, Push = 0.f;
	if (B.Do == EDo::Walk || B.Do == EDo::Rush)
	{
		const FVector2D D = B.To - B.At; if (D.Size() < 9.0) { B.Left = 0.f; }
		const double Need = FMath::FindDeltaAngleDegrees(B.Yaw, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); B.Yaw += FMath::Clamp(Need, -(B.Do == EDo::Rush ? 420.0 : 170.0) * Dt, (B.Do == EDo::Rush ? 420.0 : 170.0) * Dt); Want = (B.Do == EDo::Rush ? 165.0 : 27.0) * FMath::Clamp(1.2 - FMath::Abs(Need) / 70.0, 0.1, 1.0);
		if (B.Do == EDo::Rush) { Bow = -10.f; NeckTo = -24.f; }
	}
	else if (B.Do == EDo::Peck)
	{
		// Gaga yere iner: hızlı iniş, kısa duruş, geri kalkış. Her üç vuruşta bir başını kaldırıp bakar.
		const float C = FMath::Fmod(B.T * 1.7f, 4.f), U = C < 3.f ? FMath::Frac(C) : 0.f; const float Down = C < 3.f ? FMath::SmoothStep(0.f, 0.22f, U) * (1.f - 0.45f * FMath::SmoothStep(0.45f, 0.9f, U)) : 0.f; Bow = -24.f * FMath::Min(1.f, B.T * 3.f) * (C < 3.f ? 1.f : 0.3f); NeckTo = -92.f * Down;
	}
	else if (B.Do == EDo::Preen) { NeckSide = 105.f * FMath::SmoothStep(0.f, 0.5f, B.T); NeckTo = -34.f + 9.f * FMath::Sin(B.T * 15.f); }
	else if (B.Do == EDo::Crow) { const float U = B.T / 2.4f; const float Up = FMath::SmoothStep(0.f, 0.15f, U) * (1.f - FMath::SmoothStep(0.82f, 1.f, U)); Bow = 15.f * Up; NeckTo = 24.f * Up; Push = 2.4f * Up; }
	// Başka tavuğun üstüne basmaz.
	for (const FBird& O : Birds) { if (&O != &B) { const FVector2D D = B.At - O.At; const double L = D.Size(); if (L < 24.0 && L > 0.1) { B.At += D / L * (24.0 - L) * FMath::Min(1.0, 5.0 * Dt); } } }
	// Oyuncu yaklaşınca yol açar; koşarak gelinirse ürker.
	if (const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0))
	{
		const FVector L = GetActorTransform().InverseTransformPosition(Me->GetActorLocation()); const FVector2D D = B.At - FVector2D(L); const double Near = D.Size(), V = Me->GetVelocity().Size2D(); const double Shy = Food > 0.f ? 45.0 : 85.0 + 0.35 * V;
		if (Near < Shy && Near > 1.0 && FMath::Abs(L.Z - B.Z) < 260.0 && B.Do != EDo::Rush) { B.To = B.At + D / Near * 130.0; B.To.X = FMath::Clamp(B.To.X, Run.Min.X, Run.Max.X); B.To.Y = FMath::Clamp(B.To.Y, Run.Min.Y, Run.Max.Y); B.Do = V > 260.0 || Near < 35.0 ? EDo::Rush : EDo::Walk; B.Left = 1.6f; B.T = 0.f; if (B.Do == EDo::Rush && B.Say < 20.f) { B.Say = 24.f; Cluck(TEXT("CvTavukUrk"), 3, B, 0.7f); } }
	}
	B.Pace = FMath::FInterpTo(B.Pace, Want, static_cast<double>(Dt), 7.0); const FVector2D Way(FMath::Cos(FMath::DegreesToRadians(B.Yaw)), FMath::Sin(FMath::DegreesToRadians(B.Yaw))); B.At += Way * B.Pace * Dt; B.At.X = FMath::Clamp(B.At.X, Run.Min.X, Run.Max.X); B.At.Y = FMath::Clamp(B.At.Y, Run.Min.Y, Run.Max.Y); B.Step += B.Pace * Dt / (A9Flock_::Stride * (B.Pace > 80.0 ? 2.1 : 1.0)) * 2.0 * UE_DOUBLE_PI;
	// Yürürken baş: adımın dörtte üçünde yerinde durur (gövdeye göre geriler), sonra öne atılır.
	if (B.Pace > 6.0 && B.Pace < 90.0) { const float U = FMath::Frac(static_cast<float>(B.Step / UE_DOUBLE_PI)); Push = U < 0.72f ? FMath::Lerp(3.2f, -3.2f, U / 0.72f) : FMath::Lerp(-3.2f, 3.2f, FMath::SmoothStep(0.f, 1.f, (U - 0.72f) / 0.28f)); }
	if (B.Do == EDo::Stand || B.Do == EDo::Walk) { if ((B.LookIn -= Dt) < 0.f) { B.LookIn = FMath::FRandRange(0.4f, 1.8f); B.Look = FMath::FRandRange(-46.f, 46.f); } NeckSide = B.Look * (B.Do == EDo::Walk ? 0.4f : 1.f); }      // tavuk gözünü değil başını oynatır: kısa, ani
	const float Snap = B.Do == EDo::Peck ? 26.f : 13.f; B.Pitch = FMath::FInterpTo(B.Pitch, Bow, Dt, 8.f); B.Neck = FMath::FInterpTo(B.Neck, NeckTo, Dt, Snap); B.NeckYaw = FMath::FInterpTo(B.NeckYaw, NeckSide, Dt, 18.f); B.Thrust = FMath::FInterpTo(B.Thrust, Push, Dt, 30.f);
	if ((B.ZIn -= Dt) < 0.f) { B.ZIn = B.Pace > 3.0 ? 0.06f : 0.8f; FHitResult Hit; FCollisionQueryParams Q; Q.AddIgnoredActor(this); if (const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(Me); } if (GetWorld()->LineTraceSingleByChannel(Hit, World(B.At, 40.0), World(B.At, -220.0), ECC_WorldStatic, Q)) { B.Z = GetActorTransform().InverseTransformPosition(Hit.ImpactPoint).Z; bSeen = true; } }
	if ((B.Say -= Dt) < 0.f) { B.Say = FMath::FRandRange(9.f, 30.f) * (Food > 0.f ? 0.45f : 1.f); if (!B.bCock) { Cluck(TEXT("CvTavuk"), 6, B, 0.45f); } }
}

void AA9Flock::Draw()
{
	for (int32 k = 0; k < Birds.Num(); ++k)
	{
		const FBird& B = Birds[k]; const int32 c = B.bCock ? 1 : 0, i = B.bCock ? 0 : k; const double Hop = B.Pace > 2.0 ? FMath::Abs(FMath::Sin(B.Step)) * FMath::Min(B.Pace * 0.012, 1.3) : 0.0;
		const FTransform Foot(FRotator(0.0, B.Yaw, 0.0), FVector(B.At.X, B.At.Y, B.Z), FVector(B.Tall)); const FVector H(0.0, 0.0, A9Flock_::Hip[c] + 5.0);
		// Gövde kalçanın üstünde eğilir: kuyruk kalkar, göğüs iner.
		const FTransform Tilt = FTransform(-H) * FTransform(FRotator(B.Pitch, 0.0, 1.6 * FMath::Sin(B.Step) * FMath::Min(B.Pace / 25.0, 1.0))) * FTransform(H + FVector(0.0, 0.0, Hop)); const FTransform Trunk = Tilt * Foot;
		Mesh[c * 3]->UpdateInstanceTransform(i, Trunk, false, false, true);
		Mesh[c * 3 + 1]->UpdateInstanceTransform(i, FTransform(FRotator(B.Neck, B.NeckYaw, 0.0), A9Flock_::NeckAt[c] + FVector(B.Thrust, 0.0, 0.0)) * Trunk, false, false, true);
		for (int32 s = 0; s < 2; ++s)
		{
			// Adım: basan ayak yerde kalır, kalkan ayak öne geçer. Eşelenirken sırayla geri çeker.
			const double P = B.Step + s * UE_DOUBLE_PI, Go = FMath::Min(B.Pace / 14.0, 1.0); double Swing = 27.0 * FMath::Sin(P) * Go, Rise = FMath::Max(0.0, FMath::Cos(P)) * 2.6 * Go;
			Mesh[c * 3 + 2]->UpdateInstanceTransform(i * 2 + s, FTransform(FRotator(-Swing, 0.0, 0.0), FVector(0.0, (s ? 1.0 : -1.0) * A9Flock_::Wide[c], A9Flock_::Hip[c] + Rise)) * Foot, false, false, true);
		}
	}
	for (UInstancedStaticMeshComponent* C : Mesh) { if (C) { C->MarkRenderStateDirty(); } }
}

void AA9Flock::Tick(float Dt)
{
	Super::Tick(Dt); const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Me) { return; } const double Far = FVector::Dist(Me->GetActorLocation(), World(Run.GetCenter(), 0.0));
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const double Hour = Sky ? Sky->Hour : 9.0; const bool bDay = Hour > 6.2 && Hour < 20.3;
	// Horoz: sabahın ilk saatinde sık, gün içinde seyrek öter; uzaktan da duyulur. Gece kümestedirler.
	if (bDay && Birds.Num() > 0 && (CrowIn -= Dt) < 0.f && Far < 26000.0) { CrowIn = Hour < 8.0 ? FMath::FRandRange(22.f, 55.f) : FMath::FRandRange(110.f, 260.f); FBird& B = Birds.Last(); B.Do = EDo::Crow; B.T = 0.f; B.Left = 2.4f; Cluck(TEXT("CvHoroz"), 3, B, 1.1f); }
	SetActorHiddenInGame(!bDay); if (Far > 9000.0 || !bDay) { return; }
	if (Food > 0.f) { Food -= Dt; }
	for (int32 k = 0; k < Birds.Num(); ++k) { Move(Birds[k], k, FMath::Min(Dt, 0.05f)); } Draw();
}

FString AA9Flock::Report() const { FString S = FString::Printf(TEXT("[A9] TAVUK %d kus, zemin %d, yem %.0f sn |"), Birds.Num(), bSeen ? 1 : 0, Food); for (const FBird& B : Birds) { S += FString::Printf(TEXT(" (%.0f %.0f %.0f d%d)"), B.At.X, B.At.Y, B.Z, static_cast<int32>(B.Do)); } return S; }
