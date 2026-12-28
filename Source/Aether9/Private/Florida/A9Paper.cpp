#include "Florida/A9Paper.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Walker.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"
#include "UObject/ConstructorHelpers.h"

AA9Paper::AA9Paper()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bStartWithTickEnabled = false;
	Sheet = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Kagit")); RootComponent = Sheet; Sheet->SetMobility(EComponentMobility::Movable);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube")); if (Cube.Succeeded()) { Sheet->SetStaticMesh(Cube.Object); }
	Sheet->SetCollisionProfileName(TEXT("BlockAllDynamic")); Sheet->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); Sheet->bReceivesDecals = false;
}

void AA9Paper::BeginPlay()
{
	Super::BeginPlay();
	if (Face) { Sheet->SetMaterial(0, Face); }
	Nail = GetActorTransform();
}

void AA9Paper::Rustle(float Volume, float Pitch) const
{
	USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Espri/Ses/SW_ESP_Kagit_%d"), FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, GetActorLocation(), Volume, Pitch, 0.f); }
}

void AA9Paper::Use(AA9Walker* Who)
{
	if (bFixed || !Who) { return; }
	const bool bTake = !Reader.IsValid(); if (bTake) { SetActorHiddenInGame(false); } Reader = bTake ? Who : nullptr; SetActorTickEnabled(true);
	Sheet->SetCollisionEnabled(bTake ? ECollisionEnabled::QueryOnly : ECollisionEnabled::QueryAndPhysics); Sheet->SetCastShadow(!bTake); Rustle(bTake ? 0.7f : 0.5f, FMath::FRandRange(0.95f, 1.06f));
}

void AA9Paper::Tick(float Dt)
{
	Super::Tick(Dt);
	const AA9Walker* W = Reader.Get(); const UCameraComponent* Eye = W ? W->FindComponentByClass<UCameraComponent>() : nullptr;
	if (W && FVector::Dist(W->GetActorLocation(), Nail.GetLocation()) > 330.0) { Reader = nullptr; Rustle(0.5f, 1.f); Eye = nullptr; }
	Held = FMath::FInterpConstantTo(Held, Eye ? 1.f : 0.f, Dt, 2.6f); Sway += Dt;
	FTransform To = Nail;
	if (Eye)
	{
		// Kâğıt göz hizasının biraz altında, okunacak uzaklıkta tutulur; el hafifçe oynar.
		const FQuat Q = Eye->GetComponentQuat(); const double Far = 10.0 + Size.Y * 0.95;
		const FVector P = Eye->GetComponentLocation() + Q.RotateVector(FVector(Far, FMath::Sin(Sway * 0.9) * 0.12, -1.2 + FMath::Sin(Sway * 1.4) * 0.10));
		To = FTransform(Q * FRotator(-7.0, 180.0, FMath::Sin(Sway * 0.7) * 0.5).Quaternion(), P, Nail.GetScale3D());
	}
	const float K = FMath::SmoothStep(0.f, 1.f, Held);
	if (Eye) { SetActorLocationAndRotation(FMath::Lerp(Nail.GetLocation(), To.GetLocation(), K), FQuat::Slerp(Nail.GetRotation(), To.GetRotation(), K)); }
	else { SetActorLocationAndRotation(FMath::Lerp(GetActorLocation(), Nail.GetLocation(), 1.f - K), FQuat::Slerp(GetActorQuat(), Nail.GetRotation(), 1.f - K)); if (Held <= 0.f) { SetActorTransform(Nail); SetActorTickEnabled(false); if (bTube) { SetActorHiddenInGame(true); Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision); } } }
}
