#include "Spacecraft/A9EnginePlume.h"

#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/HitResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "UObject/ConstructorHelpers.h"

AA9EnginePlume::AA9EnginePlume()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	PlumeMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PlumeMesh"));
	PlumeMesh->SetupAttachment(RootComponent);
	PlumeMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	PlumeMesh->SetCastShadow(false);
	PlumeMesh->SetReceivesDecals(false);
	PlumeMesh->bVisibleInReflectionCaptures = false;
	PlumeMesh->SetHiddenInGame(true);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cone(TEXT("/Engine/BasicShapes/Cone.Cone"));
	if (Cone.Succeeded())
	{
		PlumeMesh->SetStaticMesh(Cone.Object);
	}

	GlowLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("GlowLight"));
	GlowLight->SetupAttachment(RootComponent);
	GlowLight->SetRelativeLocation(FVector(0.f, 0.f, -120.f));
	GlowLight->SetIntensityUnits(ELightUnits::Candelas);
	GlowLight->SetIntensity(0.f);
	GlowLight->SetAttenuationRadius(1600.f);
	GlowLight->SetCastShadows(false);
	GlowLight->SetLightColor(FLinearColor(1.0f, 0.72f, 0.42f));
	GlowLight->SetVisibility(false);
}

void AA9EnginePlume::BeginPlay()
{
	Super::BeginPlay();
	if (AActor* Parent = GetAttachParentActor())
	{
		Flight = Parent->FindComponentByClass<USpacecraftFlightComponent>();
	}
	if (PlumeMesh && PlumeMesh->GetMaterial(0))
	{
		MID = PlumeMesh->CreateDynamicMaterialInstance(0);
	}
}

void AA9EnginePlume::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;

	float T = 0.f;
	if (TestThrottle >= 0.f)
	{
		T = TestThrottle;
	}
	else if (USpacecraftFlightComponent* F = Flight.Get())
	{
		T = F->GetActualThrottle() * F->GetThrustScale();
	}
	Level = FMath::FInterpTo(Level, FMath::Clamp(T, 0.f, 1.f), DeltaSeconds, 8.f);

	const bool bOn = Level > 0.02f;
	PlumeMesh->SetHiddenInGame(!bOn);
	// Işık 16 m'ye ulaşır. Kokpitten bakarken ve zemin uzaktayken görünecek bir yeri yoktur; gövdenin içine sızar ve kareyi pahalılaştırır.
	bool bSeen = bOn;
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); bOn && PC && PC->PlayerCameraManager && GetAttachParentActor())
	{
		FHitResult Hit;
		const FVector From = GetActorLocation();
		FCollisionQueryParams Q(NAME_None, false, GetAttachParentActor());
		Q.AddIgnoredActor(this);
		const bool bInside = FVector::Dist(PC->PlayerCameraManager->GetCameraLocation(), GetAttachParentActor()->GetActorLocation()) < 620.0;
		bSeen = !bInside || GetWorld()->LineTraceSingleByChannel(Hit, From, From - FVector(0, 0, 3000.0), ECC_Visibility, Q);
	}
	GlowLight->SetVisibility(bSeen);
	if (!bOn)
	{
		return;
	}

	// Vakumda tuy neredeyse gorunmez; "fragman" icin hafif, titreyen sicak bir koni.
	const float Flicker = 1.f + 0.07f * FMath::Sin(Clock * 37.f) + 0.04f * FMath::Sin(Clock * 91.f + 1.3f);
	const float Len = LengthCm * (0.55f + 0.45f * Level);
	const float Rad = SpreadRadiusCm * (0.70f + 0.30f * Level);
	// /Engine/BasicShapes/Cone: 100 cm boy, 50 cm taban yaricapi, pivot ortada, uc +Z'de -> uc nozula, taban asagi.
	PlumeMesh->SetRelativeLocation(FVector(0.f, 0.f, -Len * 0.5f));
	PlumeMesh->SetRelativeScale3D(FVector(Rad / 50.f, Rad / 50.f, Len / 100.f));
	if (MID)
	{
		MID->SetScalarParameterValue(TEXT("Yogunluk"), Level * MaxGlow * Flicker);
	}
	GlowLight->SetIntensity(Level * MaxLightCandela * Flicker);
}
