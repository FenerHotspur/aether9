// A9Planting.cpp : bkz. A9Planting.h.

#include "Florida/A9Planting.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Dikim, Log, All);

AA9Planting::AA9Planting()
{
	PrimaryActorTick.bCanEverTick = false;
	Many = CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Dikim")); RootComponent = Many;
	Many->SetMobility(EComponentMobility::Movable);
	Many->SetCollisionProfileName(TEXT("NoCollision")); Many->SetGenerateOverlapEvents(false);
	Many->SetCanEverAffectNavigation(false); Many->bReceivesDecals = false;
}

void AA9Planting::BeginPlay()
{
	Super::BeginPlay();
	if (!Mesh) { UE_LOG(LogA9Dikim, Error, TEXT("[A9] DIKIM: modeli yok, %s"), *GetName()); return; }
	Many->SetStaticMesh(Mesh); Many->SetCastShadow(bShadow); Many->SetCullDistances(FadeFrom, FadeTo);
	TArray<FTransform> T; T.Reserve(Spots.Num());
	for (const FVector4& S : Spots)
	{
		const double Turn = FMath::FloorToDouble(S.W), Size = 0.5 + (S.W - Turn);
		T.Add(FTransform(FRotator(0.0, Turn, 0.0), FVector(S.X, S.Y, S.Z), FVector(Size)));
	}
	Many->AddInstances(T, false, true);
	UE_LOG(LogA9Dikim, Display, TEXT("[A9] DIKIM %s: %d"), *Mesh->GetName(), T.Num());
}
