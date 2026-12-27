#include "Florida/A9PlantField.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshResources.h"

AA9PlantField::AA9PlantField()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent->SetMobility(EComponentMobility::Static);
}

FIntPoint AA9PlantField::Absorb(AActor* Source, bool bSolid, const TArray<FVector4>& NoGo)
{
	FIntPoint Count(0, 0);
	if (!Source) { return Count; }
	Modify();
	TInlineComponentArray<UInstancedStaticMeshComponent*> Parts(Source);
	for (UInstancedStaticMeshComponent* S : Parts)
	{
		if (!S || !S->GetStaticMesh() || S->GetInstanceCount() == 0) { continue; }
		TArray<FTransform> Keep;
		Keep.Reserve(S->GetInstanceCount());
		for (int32 i = 0; i < S->GetInstanceCount(); ++i)
		{
			FTransform T;
			if (!S->GetInstanceTransform(i, T, true)) { continue; }
			const FVector L = T.GetLocation();
			const bool bOut = NoGo.ContainsByPredicate([&L](const FVector4& B) { return L.X > B.X && L.Y > B.Y && L.X < B.Z && L.Y < B.W; });
			if (bOut) { ++Count.Y; } else { Keep.Add(T); }
		}
		if (Keep.Num() == 0) { continue; }
		UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(this, MakeUniqueObjectName(this, UHierarchicalInstancedStaticMeshComponent::StaticClass(), S->GetStaticMesh()->GetFName()), RF_Transactional);
		C->CreationMethod = EComponentCreationMethod::Instance;
		C->SetMobility(EComponentMobility::Static);
		C->SetStaticMesh(S->GetStaticMesh());
		C->InstanceStartCullDistance = S->InstanceStartCullDistance;
		C->InstanceEndCullDistance = S->InstanceEndCullDistance;
		C->WorldPositionOffsetDisableDistance = S->WorldPositionOffsetDisableDistance;
		C->CastShadow = S->CastShadow;
		C->bCastDynamicShadow = S->bCastDynamicShadow;
		C->bReceivesDecals = false;
		C->SetCanEverAffectNavigation(false);
		C->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
		C->SetupAttachment(RootComponent);
		AddInstanceComponent(C);
		C->RegisterComponent();
		C->AddInstances(Keep, false, true);
		Count.X += Keep.Num();
	}
	MarkPackageDirty();
	return Count;
}

int32 AA9PlantField::Lay(UStaticMesh* Mesh, const TArray<UMaterialInterface*>& Mats, const TArray<FTransform>& At, bool bSolid, bool bShadow, int32 Cull)
{
	if (!Mesh || At.Num() == 0) { return 0; }
	Modify();
	// Eski dünyanın malzemelerinin çoğu "dizi" kullanımına açık değildir: oyunda yerlerine motorun boş malzemesi gelir, bina simsiyah görünür (28 Aralık, es1).
	// Asıl malzeme değiştirilmez; böyle modeller tek tek konur.
	bool bArray = true;
	for (int32 i = 0; i < Mesh->GetStaticMaterials().Num(); ++i)
	{
		UMaterialInterface* I = Mats.IsValidIndex(i) && Mats[i] ? Mats[i] : Mesh->GetMaterial(i);
		const UMaterial* Base = I ? I->GetMaterial() : nullptr;
		if (Base && !Base->GetUsageByFlag(MATUSAGE_InstancedStaticMeshes)) { bArray = false; break; }
	}
	if (!bArray)
	{
		for (const FTransform& T : At)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, MakeUniqueObjectName(this, UStaticMeshComponent::StaticClass(), Mesh->GetFName()), RF_Transactional);
			C->CreationMethod = EComponentCreationMethod::Instance;
			C->SetMobility(EComponentMobility::Static);
			C->SetStaticMesh(Mesh);
			for (int32 i = 0; i < Mats.Num(); ++i) { if (Mats[i]) { C->SetMaterial(i, Mats[i]); } }
			if (Cull > 0) { C->LDMaxDrawDistance = Cull; C->SetCachedMaxDrawDistance(Cull); }
			C->SetCastShadow(bShadow);
			C->bReceivesDecals = false;
			C->SetCanEverAffectNavigation(false);
			C->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
			C->SetupAttachment(RootComponent);
			C->SetRelativeTransform(T);
			AddInstanceComponent(C);
			C->RegisterComponent();
		}
		MarkPackageDirty();
		return At.Num();
	}
	UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(this, MakeUniqueObjectName(this, UHierarchicalInstancedStaticMeshComponent::StaticClass(), Mesh->GetFName()), RF_Transactional);
	C->CreationMethod = EComponentCreationMethod::Instance;
	C->SetMobility(EComponentMobility::Static);
	C->SetStaticMesh(Mesh);
	for (int32 i = 0; i < Mats.Num(); ++i) { if (Mats[i]) { C->SetMaterial(i, Mats[i]); } }
	C->InstanceStartCullDistance = Cull * 9 / 10;
	C->InstanceEndCullDistance = Cull;
	C->CastShadow = bShadow;
	C->bCastDynamicShadow = bShadow;
	C->bReceivesDecals = false;
	C->SetCanEverAffectNavigation(false);
	C->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
	C->SetupAttachment(RootComponent);
	AddInstanceComponent(C);
	C->RegisterComponent();
	C->AddInstances(At, false, true);
	MarkPackageDirty();
	return At.Num();
}

float AA9PlantField::FitTrunk(UStaticMesh* Mesh, float Height)
{
#if WITH_EDITOR
	if (!Mesh || !Mesh->GetRenderData() || Mesh->GetRenderData()->LODResources.Num() == 0) { return 0.f; }
	const FPositionVertexBuffer& P = Mesh->GetRenderData()->LODResources[0].VertexBuffers.PositionVertexBuffer;
	// gövde: yerden 5-260 cm arasındaki köşelerden kök eksenine en yakın olanlar
	TArray<float> D;
	for (uint32 i = 0; i < P.GetNumVertices(); ++i)
	{
		const FVector3f V = P.VertexPosition(i);
		if (V.Z > 5.f && V.Z < 260.f) { D.Add(FVector2f(V.X, V.Y).Size()); }
	}
	D.Sort();
	const float Radius = D.Num() < 6 ? 16.f : FMath::Clamp(D[D.Num() / 3], 8.f, 45.f);
	Mesh->Modify();
	Mesh->CreateBodySetup();
	UBodySetup* B = Mesh->GetBodySetup();
	B->Modify();
	B->RemoveSimpleCollision();
	FKSphylElem E;
	E.Center = FVector(0.f, 0.f, Height * .5f);
	E.Radius = Radius;
	E.Length = FMath::Max(1.f, Height - 2.f * Radius);
	B->AggGeom.SphylElems.Add(E);
	B->CollisionTraceFlag = CTF_UseSimpleAsComplex;
	B->InvalidatePhysicsData();
	B->CreatePhysicsMeshes();
	Mesh->MarkPackageDirty();
	return Radius;
#else
	return 0.f;
#endif
}

static FAutoConsoleCommandWithWorldAndArgs GA9FlBitki(TEXT("a9.FlBitki"), TEXT("Florida bitki katmanı: 0 gizle, 1 göster"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World) { return; }
		const bool bOn = Args.Num() == 0 || FCString::Atoi(*Args[0]) != 0;
		int32 N = 0;
		for (TActorIterator<AA9PlantField> It(World); It; ++It) { It->SetActorHiddenInGame(!bOn); It->SetActorEnableCollision(bOn); ++N; }
		UE_LOG(LogTemp, Display, TEXT("[A9] FL BITKI %d katman %s"), N, bOn ? TEXT("acik") : TEXT("kapali"));
	}));
