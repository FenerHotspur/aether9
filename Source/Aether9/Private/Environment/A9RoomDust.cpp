// A9RoomDust.cpp

#include "Environment/A9RoomDust.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Itv/A9ItvOrbit.h"
#include "Materials/MaterialInterface.h"
#include "Operations/A9OpsRoom.h"
#include "Station/A9OrbitalStation.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9RoomDust, Log, All);

namespace
{
	TAutoConsoleVariable<float> CVarRoomDust(TEXT("a9.OdaToz"), 1.f, TEXT("Odalarda havada asılı toz: 0 = yok, 1 = olağan, 2 = yoğun."));
	constexpr int32 GrainCount = 1300;
	const FVector Half(160.0, 160.0, 130.0);      // kameranın çevresindeki kutu, cm
}

bool UA9RoomDust::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}
TStatId UA9RoomDust::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9RoomDust, STATGROUP_Tickables); }

bool UA9RoomDust::Build()
{
	UStaticMesh* Quad = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_OdaToz.M_EX_OdaToz"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	Holder = Quad && Mat ? GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP) : nullptr;
	if (!Holder) { bFailed = true; UE_LOG(LogA9RoomDust, Warning, TEXT("[A9] Oda tozu varlığı yok")); return false; }
	Cloud = NewObject<UInstancedStaticMeshComponent>(Holder, TEXT("OdaTozu"));
	Holder->SetRootComponent(Cloud);
	Cloud->SetMobility(EComponentMobility::Movable);
	Cloud->SetStaticMesh(Quad);
	Cloud->SetMaterial(0, Mat);
	Cloud->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Cloud->SetCastShadow(false);
	Cloud->bReceivesDecals = false;
	Cloud->NumCustomDataFloats = 1;
	Cloud->RegisterComponent();
	FRandomStream Rng(2001);
	Grains.SetNum(GrainCount);
	for (FGrain& P : Grains)
	{
		P.Pos = FVector(Rng.FRandRange(-Half.X, Half.X), Rng.FRandRange(-Half.Y, Half.Y), Rng.FRandRange(-Half.Z, Half.Z));
		P.Size = 0.10f + 0.42f * FMath::Pow(Rng.FRand(), 5.f);       // çoğu ince, birkaçı tiftik
		P.Phase = Rng.FRandRange(0.f, 6.28f);
	}
	Pose.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), GrainCount);
	Cloud->AddInstances(Pose, false, false);
	return true;
}

int32 UA9RoomDust::Room()
{
	for (const TWeakObjectPtr<AActor>& W : Rooms)
	{
		Inside = W;
		if (const AA9OrbitalStation* S = Cast<AA9OrbitalStation>(W.Get()); S && S->IsInside()) { return S->IsGazing() ? 0 : 1; }   // camda taneler gece Dünya'nın önünde yıldız gibi görünüyordu
		if (const AA9ItvOrbit* I = Cast<AA9ItvOrbit>(W.Get()); I && I->IsInside()) { return I->IsAway() ? 0 : 1; }
		if (const AA9OpsRoom* O = Cast<AA9OpsRoom>(W.Get()); O && O->IsInside()) { return 2; }
	}
	return 0;
}

void UA9RoomDust::Tick(float Dt)
{
	Super::Tick(Dt);
	if (bFailed) { return; }
	Clock += Dt;
	Look -= Dt;
	if (Look <= 0.f)
	{
		Look = 1.5f;
		Rooms.Reset();
		for (TActorIterator<AActor> It(GetWorld()); It; ++It) { if (It->IsA<AA9OrbitalStation>() || It->IsA<AA9ItvOrbit>() || It->IsA<AA9OpsRoom>()) { Rooms.Add(*It); } }
	}
	const float Amount = CVarRoomDust.GetValueOnGameThread();
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const int32 Kind = PC && PC->PlayerCameraManager && Amount > 0.01f && !(Menu && Menu->IsMenuOpen()) ? Room() : 0;
	if (Kind == 0) { if (Cloud && Cloud->IsVisible()) { Cloud->SetVisibility(false); } return; }
	if (!Cloud && !Build()) { return; }
	if (!Cloud->IsVisible()) { Cloud->SetVisibility(true); }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
	// Toz yalnız ışığın değdiği yerde görünür: odanın en yakın lambaları. Lambaya doğru bakınca parlar (öne saçılma).
	TArray<FVector, TInlineAllocator<8>> Lamps;
	if (const AActor* A = Inside.Get())
	{
		TInlineComponentArray<UPointLightComponent*> Found(A);
		for (const UPointLightComponent* L : Found) { if (Lamps.Num() < 8 && L->IsVisible() && L->Intensity > 0.f && FVector::Dist(L->GetComponentLocation(), Eye) < 600.0) { Lamps.Add(L->GetComponentLocation()); } }
	}
	const int32 Count = FMath::RoundToInt(GrainCount * FMath::Clamp(Amount, 0.f, 1.f));
	for (int32 i = 0; i < Grains.Num(); ++i)
	{
		FGrain& P = Grains[i];
		// Havalandırmanın çok yavaş akımı (1 cm/s). Ay'da ince toz ağır ağır iner, vantilatör yeniden kaldırır.
		const FVector Air(0.9 * FMath::Sin(Clock * 0.13 + P.Phase), 0.8 * FMath::Cos(Clock * 0.11 + P.Phase * 1.7), 0.5 * FMath::Sin(Clock * 0.17 + P.Phase * 2.3) - (Kind == 2 ? 0.35 : 0.0));
		P.Pos += Air * Dt;
		// Kutu kamerayla gelir, tanecik dünyada yerinde kalır: çıkan öbür yandan girer.
		FVector Rel = P.Pos - Eye;
		for (int32 k = 0; k < 3; ++k) { Rel[k] -= 2.0 * Half[k] * FMath::RoundToDouble(Rel[k] / (2.0 * Half[k])); }
		P.Pos = Eye + Rel;
		const double Dist = Rel.Size(), Edge = FMath::Max3(FMath::Abs(Rel.X) / Half.X, FMath::Abs(Rel.Y) / Half.Y, FMath::Abs(Rel.Z) / Half.Z);
		// Bir pikselin altına inip titremesin; göze çok yakın olan odak dışında kalır, büyük ve soluk olur.
		const double Draw = FMath::Max3(static_cast<double>(P.Size), Dist * 0.0025, 0.75 * FMath::Square(FMath::Clamp((70.0 - Dist) / 70.0, 0.0, 1.0)));
		double Lit = Lamps.Num() > 0 ? 0.16 : 0.75;
		for (const FVector& L : Lamps)
		{
			const FVector To = L - P.Pos;
			const double D2 = To.SizeSquared(), Fwd = FMath::Max(0.0, FVector::DotProduct(Rel.GetSafeNormal(), To.GetSafeNormal()));
			Lit += 1.5 / (1.0 + D2 / (95.0 * 95.0)) * (0.45 + 1.3 * Fwd * Fwd * Fwd);
		}
		const float Fade = static_cast<float>(FMath::Clamp((Dist - 12.0) / 12.0, 0.0, 1.0) * FMath::Clamp((1.0 - Edge) * 5.0, 0.0, 1.0) * FMath::Pow(P.Size / Draw, 0.45) * FMath::Min(Lit, 1.9));
		const float Glint = 0.70f + 0.30f * FMath::Sin(Clock * (0.7f + P.Size * 6.f) + P.Phase * 3.f);
		const float Bright = i < Count ? Fade * Glint * FMath::Max(Amount, 1.f) : 0.f;
		Pose[i] = FTransform(FRotationMatrix::MakeFromZ(-Rel).ToQuat(), P.Pos, Bright > 0.004f ? FVector(Draw * 2.0 / 100.0) : FVector::ZeroVector);
		Cloud->SetCustomDataValue(i, 0, Bright, false);
	}
	Cloud->BatchUpdateInstancesTransforms(0, Pose, true, true, true);
}
