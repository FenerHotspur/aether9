// A9Grains.cpp

#include "Mars/A9Grains.h"

#include "Engine/StaticMesh.h"

UA9Grains* UA9Grains::Make(AActor* Owner, USceneComponent* Parent, UMaterialInterface* Skin, double Gravity, double Drag)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (!Owner || !M) { return nullptr; }
	UA9Grains* C = NewObject<UA9Grains>(Owner);
	C->SetStaticMesh(M);
	if (Skin) { C->SetMaterial(0, Skin); }
	C->SetMobility(EComponentMobility::Movable);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	C->SetLightingChannels(true, true, false);
	C->SetupAttachment(Parent);
	C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
	C->RegisterComponent();
	C->Pull = Gravity * 100.0;
	C->Slow = Drag;
	C->G.SetNum(140);
	for (int32 i = 0; i < C->G.Num(); ++i) { C->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), true); }
	C->SetVisibility(false);
	return C;
}

void UA9Grains::Emit(const FVector& At, const FVector& Vel, double Spread, int32 Count, double FloorZ)
{
	for (int32 i = 0; i < Count; ++i)
	{
		FGrain& X = G[Next];
		Next = (Next + 1) % G.Num();
		Alive += X.bOn ? 0 : 1;
		X.bOn = true;
		X.P = At + FVector(FMath::FRandRange(-22.0, 22.0), FMath::FRandRange(-22.0, 22.0), FMath::FRandRange(-10.0, 10.0));
		X.V = Vel + FMath::VRand() * FMath::FRandRange(0.0, Spread);
		X.Size = static_cast<float>(FMath::FRandRange(0.008, 0.035));
		X.Floor = FloorZ;
		X.Rest = 1.6f;
	}
}

void UA9Grains::Advance(float Dt)
{
	if (Alive == 0) { if (IsVisible()) { SetVisibility(false); } return; }
	if (!IsVisible()) { SetVisibility(true); }
	for (int32 i = 0; i < G.Num(); ++i)
	{
		FGrain& X = G[i];
		if (!X.bOn) { continue; }
		if (X.P.Z > X.Floor) { X.V.Z -= Pull * Dt; X.V -= X.V * FMath::Min(1.0, Slow * Dt); X.P += X.V * Dt; if (X.P.Z <= X.Floor) { X.P.Z = X.Floor; } }
		else { X.Rest -= Dt; if (X.Rest <= 0.f) { X.bOn = false; --Alive; } }
		const double S = X.bOn ? X.Size : 0.0;
		UpdateInstanceTransform(i, FTransform(FRotator(i * 37.0, i * 71.0, i * 13.0), X.P, FVector(S)), true, false, true);
	}
	MarkRenderStateDirty();
}
