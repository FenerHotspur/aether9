// A9Birds.cpp : bkz. A9Birds.h
#include "Florida/A9Birds.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Car.h"
#include "Florida/A9Ears.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Birds, Log, All);

namespace A9Bird
{
	/** Pelikan ve martı: seyir hızı (m/s), çırpış (Hz), süzülme payı, ürkme uzaklığı (m, araç). Değerler türün bilinen aralığından, KABUL. */
	struct FKind { double Speed, Hz, Glide, Shy, Turn; }; const FKind Kinds[2] = { { 10.5, 1.9, 0.62, 13.0, 0.55 }, { 9.0, 3.1, 0.40, 9.0, 1.1 } };
	const TCHAR* const Names[2] = { TEXT("Pelikan"), TEXT("Marti") };
}

AA9Birds::AA9Birds() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Kok")); }

void AA9Birds::BeginPlay()
{
	Super::BeginPlay();
	for (int32 k = 0; k < 2; ++k) { for (const TCHAR* S : { TEXT("Konuk"), TEXT("Ucan") }) { UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/Kuslar/SM_KS2_%s_%s"), A9Bird::Names[k], S), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Birds, Warning, TEXT("[A9] EKSIK MODEL: SM_KS2_%s_%s"), A9Bird::Names[k], S); } Shape.Add(M); } }
	for (int32 k = 0; k < 6; ++k) { Rise.Add(LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Kuslar/Ses/SW_KS_Kalkis_%s_%d"), A9Bird::Names[k / 3], k % 3 + 1), nullptr, LOAD_NoWarn | LOAD_Quiet)); }
	const int32 N = Pelicans + Gulls;
	for (int32 i = 0; i < N; ++i)
	{
		FA9Bird B; B.Kind = i < Pelicans ? 0 : 1; if (!Shape[B.Kind * 2] || !Shape[B.Kind * 2 + 1]) { continue; }
		B.Perch = Free(B.Kind, Water + FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0.0) * 4000.0); B.Yaw = B.YawTo = FMath::FRandRange(0.f, 360.f); B.Next = FMath::FRandRange(0.5f, 6.f); B.Nerve = FMath::FRandRange(0.75f, 1.3f); B.Beat = FMath::FRandRange(0.f, 6.f);
		auto Make = [this](UStaticMesh* M) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); C->SetupAttachment(RootComponent); C->SetCullDistance(60000.f); C->RegisterComponent(); const double S = FMath::FRandRange(0.94, 1.05); C->SetWorldScale3D(FVector(S)); return C; };
		B.Sit = Make(Shape[B.Kind * 2]); B.Fly = Make(Shape[B.Kind * 2 + 1]);
		if (B.Perch >= 0) { B.P = FVector(Perches[B.Perch]); B.State = 0; } else { B.P = Water + FVector(FMath::FRandRange(-3000.f, 3000.f), FMath::FRandRange(-3000.f, 3000.f), 900.0); B.V = FMath::VRand().GetSafeNormal2D() * 900.0; B.State = 1; B.Air = FMath::FRandRange(10.f, 60.f); }
		B.Sit->SetVisibility(B.State == 0); B.Fly->SetVisibility(B.State != 0);
		Flock.Add(B);
	}
	UE_LOG(LogA9Birds, Display, TEXT("[A9] KUSLAR %d, konacak yer %d"), Flock.Num(), Perches.Num());
}

int32 AA9Birds::Free(int32 Kind, const FVector& Near) const
{
	int32 Best = -1; double Good = 1e18;
	for (int32 i = 0; i < Perches.Num(); ++i)
	{
		if (Perches[i].W < 1.5 && FMath::RoundToInt32(Perches[i].W) != Kind) { continue; }
		bool bTaken = false; for (const FA9Bird& B : Flock) { bTaken |= B.Perch == i; } if (bTaken) { continue; }
		const double D = FVector::DistSquared(FVector(Perches[i]), Near) * FMath::FRandRange(0.6, 1.4); if (D < Good) { Good = D; Best = i; }
	}
	return Best;
}

void AA9Birds::Up(FA9Bird& B, const FVector& From)
{
	if (B.State == 0)
	{
		++Flushed; const double T = GetWorld()->GetTimeSeconds();
		if (T - LastRise > 0.09) { LastRise = T; if (USoundBase* S = Rise[B.Kind * 3 + FMath::RandHelper(3)]) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, B.P, B.Kind ? 0.35f : 0.55f, FMath::FRandRange(0.93f, 1.07f), 0.15f); } } }
	}
	const FVector Away = (B.P - From).GetSafeNormal2D(); const FVector ToSea = (Water - B.P).GetSafeNormal2D(); FVector Go = Away * 0.8 + ToSea * 0.9; if (Go.IsNearlyZero()) { Go = ToSea; }
	if (B.State == 0) { B.V = (Go.GetSafeNormal2D() + FVector(0, 0, 0.75)) * 420.0; }
	B.State = 1; B.Perch = -1; B.Air = FMath::FRandRange(28.f, 75.f); B.Next = 0.f;
}

void AA9Birds::Scare(const UObject* C, const FVector& At, float ReachCm)
{
	const UWorld* W = C ? C->GetWorld() : nullptr; if (!W) { return; }
	for (TActorIterator<AA9Birds> It(W); It; ++It) { if (FVector::Dist(It->Water, At) < ReachCm + It->Reach + 10000.f) { It->Calls.Add({ At, ReachCm, 0.f }); } }
}

void AA9Birds::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f);
	const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Me || !Flock.Num() || FVector::Dist2D(Me->GetActorLocation(), Water) > 90000.0) { return; }
	const double T = GetWorld()->GetTimeSeconds();
	for (int32 i = Calls.Num() - 1; i >= 0; --i)
	{
		FCall& C = Calls[i]; C.Age += Dt; const double Front = C.Age * 34300.0;      // sesin varışı ve kuşun kendi tepkisi
		for (FA9Bird& B : Flock) { const double D = FVector::Dist(B.P, C.At); if (B.State != 1 && D < C.Reach * B.Nerve && Front > D + 34300.0 * 0.16 * B.Nerve) { Up(B, C.At); } }
		if (C.Age > 3.f) { Calls.RemoveAt(i); }
	}
	const AA9Car* Car = Cast<AA9Car>(Me); const FVector MeAt = Me->GetActorLocation(); const double MeV = Me->GetVelocity().Size2D() * 0.01;
	for (int32 i = 0; i < Flock.Num(); ++i)
	{
		FA9Bird& B = Flock[i]; const A9Bird::FKind& K = A9Bird::Kinds[B.Kind];
		if (B.State == 0)
		{
			const double D = FVector::Dist(MeAt, B.P) * 0.01, Shy = (Car ? K.Shy : 5.0) * B.Nerve * FMath::Clamp(MeV / 3.0, 0.25, 1.8); if (D < Shy) { Up(B, MeAt); continue; }
			if ((B.Next -= Dt) <= 0.f) { B.Next = FMath::FRandRange(1.2f, 7.f); B.YawTo = D < Shy * 2.4 ? (MeAt - B.P).Rotation().Yaw + FMath::FRandRange(-35.f, 35.f) : B.YawTo + FMath::FRandRange(-70.f, 70.f); }      // yaklaşan varsa ona bakar
			B.Yaw = FMath::FixedTurn(B.Yaw, B.YawTo, 160.f * Dt); const double Bob = 0.6 * FMath::Sin(T * 1.6 + B.Beat);
			B.Sit->SetWorldLocationAndRotation(B.P, FRotator(Bob, B.Yaw, 0.0)); if (!B.Sit->IsVisible()) { B.Sit->SetVisibility(true); B.Fly->SetVisibility(false); }
			continue;
		}
		B.Air -= Dt;
		if (B.State == 1 && B.Air <= 0.f) { const int32 P = Free(B.Kind, B.P); if (P >= 0 && FVector::Dist2D(FVector(Perches[P]), MeAt) * 0.01 > K.Shy * 1.6) { B.Perch = P; B.State = 2; } else { B.Air = 9.f; } }
		FVector Sep = FVector::ZeroVector, Ali = FVector::ZeroVector, Coh = FVector::ZeroVector; int32 N = 0;
		for (int32 j = 0; j < Flock.Num(); ++j) { const FA9Bird& O = Flock[j]; if (j == i || O.State == 0 || O.Kind != B.Kind) { continue; } const FVector To = O.P - B.P; const double D = To.Size(); if (D < 260.0) { Sep -= To / FMath::Max(D * D, 900.0) * 26000.0; } if (D < 3000.0) { Ali += O.V; Coh += O.P; ++N; } }
		FVector Want; const double Cruise = K.Speed * 100.0;
		if (B.State == 2)
		{
			const FVector Goal(Perches[B.Perch]); const FVector To = Goal - B.P; const double D = To.Size(); Want = (To + FVector(0, 0, FMath::Min(D * 0.22, 700.0))).GetSafeNormal() * FMath::Clamp(D * 0.85, 130.0, Cruise);
			if (D < 26.0) { B.State = 0; B.P = Goal; B.V = FVector::ZeroVector; B.Yaw = B.YawTo = B.Fly->GetComponentRotation().Yaw; B.Next = 2.f; continue; }
			B.V = FMath::VInterpTo(B.V, Want, Dt, D < 900.0 ? 2.6f : 1.1f);
		}
		else
		{
			// Pelikan suyun hemen üstünde, martı yüksekte dolanır.
			const FVector R = B.P - Water; const double Far = R.Size2D(), High = B.Kind == 0 ? 260.0 + 420.0 * (0.5 + 0.5 * FMath::Sin(T * 0.11 + i)) : 900.0 + 600.0 * FMath::Sin(T * 0.17 + i * 1.7); const FVector Round = FVector(-R.Y, R.X, 0.0).GetSafeNormal() * (i % 2 && B.Kind ? -1.0 : 1.0), In = -R.GetSafeNormal2D() * FMath::Clamp((Far - Reach * 0.55) / (Reach * 0.4), -0.7, 1.6);
			Want = (Round + In).GetSafeNormal2D() * Cruise; if (N) { Want += (Ali / N - B.V) * 0.35 + (Coh / N - B.P).GetClampedToMaxSize(900.0) * 0.32; } Want += Sep; Want.Z = FMath::Clamp((Water.Z + High - B.P.Z) * 0.6, -260.0, 330.0);
			B.V = FMath::VInterpTo(B.V, Want.GetClampedToMaxSize(Cruise * 1.35), Dt, static_cast<float>(K.Turn));
		}
		const FVector Was = B.V; B.P += B.V * Dt; B.P.Z = FMath::Max(B.P.Z, Water.Z + 45.0);
		const FRotator F = B.V.Rotation(); const double Turn = FMath::FindDeltaAngleDegrees(B.Yaw, F.Yaw) / FMath::Max(Dt, 0.004f); B.Yaw = F.Yaw; B.Bank = FMath::FInterpTo(B.Bank, static_cast<float>(FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(FMath::DegreesToRadians(Turn) * Was.Size() / 981.0)), -48.0, 48.0)), Dt, 3.f);
		// Tırmanırken ve konarken çırpar, düz giderken süzülür.
		const double Work = FMath::Clamp(B.V.Z / 180.0 + (B.State == 2 && B.V.Size() < Cruise * 0.7 ? 0.9 : 0.0), 0.0, 1.0), Cycle = FMath::Frac(T * 0.13 + i * 0.37) > K.Glide ? 0.75 : 0.08; B.Flap = FMath::FInterpTo(B.Flap, static_cast<float>(FMath::Max(Work, Cycle)), Dt, 2.2f); B.Beat += Dt * static_cast<float>(K.Hz * UE_TWO_PI * (0.75 + 0.45 * Work));
		B.Fly->SetWorldLocationAndRotation(B.P, FRotator(FMath::Clamp(F.Pitch, -30.0, 32.0) + (B.State == 2 && B.V.Size() < 500.0 ? 18.0 : 0.0), F.Yaw, B.Bank)); B.Fly->SetCustomPrimitiveDataFloat(0, FMath::Fmod(B.Beat, UE_TWO_PI)); B.Fly->SetCustomPrimitiveDataFloat(1, B.Flap); if (!B.Fly->IsVisible()) { B.Fly->SetVisibility(true); B.Sit->SetVisibility(false); }
	}
}

FString AA9Birds::State() const { int32 A = 0, L = 0; for (const FA9Bird& B : Flock) { A += B.State == 1; L += B.State == 2; } return FString::Printf(TEXT("KUSLAR %d: konuk %d, havada %d, konuyor %d, kalkan toplam %d"), Flock.Num(), Flock.Num() - A - L, A, L, Flushed); }

static FAutoConsoleCommandWithWorldAndArgs GBirds(TEXT("a9.Kus"), TEXT("Kuslar: a9.Kus durum | urkut"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	for (TActorIterator<AA9Birds> It(W); It; ++It) { if (A.Num() && A[0] == TEXT("urkut")) { AA9Birds::Scare(*It, It->Water, 30000.f); } UE_LOG(LogA9Birds, Display, TEXT("[A9] %s"), *It->State()); }
}));

// Resim denemesi: gözü dünyada verilen yere koyar (metre). a9.Goz x y z hx hy hz [aci]; a9.Goz tek başına oyuncuya döner.
static FAutoConsoleCommandWithWorldAndArgs GLook(TEXT("a9.Goz"), TEXT("Deneme gozu: a9.Goz x y z hx hy hz [aci] (metre) | a9.Goz"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr; if (!PC) { return; }
	if (A.Num() < 6) { PC->SetViewTargetWithBlend(PC->GetPawn(), 0.f); return; }
	double N[7] = { 0, 0, 0, 0, 0, 0, 70 }; for (int32 i = 0; i < FMath::Min(7, A.Num()); ++i) { N[i] = FCString::Atod(*A[i]); }
	static TWeakObjectPtr<ACameraActor> Lens; if (!Lens.IsValid()) { Lens = W->SpawnActor<ACameraActor>(); } if (!Lens.IsValid()) { return; }
	UCameraComponent* C = Lens->GetCameraComponent(); C->SetConstraintAspectRatio(false); C->SetFieldOfView(static_cast<float>(N[6]));
	if (const APawn* Me = PC->GetPawn()) { if (const UCameraComponent* Mine = Me->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Mine->PostProcessSettings; C->PostProcessBlendWeight = Mine->PostProcessBlendWeight; } }
	const FVector E(N[0] * 100.0, N[1] * 100.0, N[2] * 100.0), H(N[3] * 100.0, N[4] * 100.0, N[5] * 100.0); Lens->SetActorLocationAndRotation(E, (H - E).Rotation()); PC->SetViewTargetWithBlend(Lens.Get(), 0.f);
}));
