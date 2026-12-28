#include "Florida/A9PlantField.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "LandscapeGrassType.h"
#include "Materials/MaterialExpressionLandscapeGrassOutput.h"
#endif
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

UObject* AA9PlantField::Sow(UMaterialExpression* Out, UMaterialExpression* Weight, const FString& Path, const TArray<UStaticMesh*>& Meshes, const TArray<float>& Per, float Reach, FVector2D Size)
{
#if WITH_EDITOR
	UMaterialExpressionLandscapeGrassOutput* G = Cast<UMaterialExpressionLandscapeGrassOutput>(Out);
	if (!G || !Weight || !Meshes.Num() || Per.Num() != Meshes.Num()) { return nullptr; }
	// Malzeme yeniden kurulurken eski ot düğümü kalıyordu; iki ot düğümü olan malzeme derlenmez ve zemin dama desenine döner (28 Aralık 07:57, oyunda görüldü).
	if (UMaterial* Mat = G->Material)
	{
		TArray<UMaterialExpression*> Old;
		for (UMaterialExpression* E : Mat->GetExpressions()) { if (E != G && Cast<UMaterialExpressionLandscapeGrassOutput>(E)) { Old.Add(E); } }
		for (UMaterialExpression* E : Old) { Mat->GetExpressionCollection().RemoveExpression(E); E->MarkAsGarbage(); }
	}
	const FString Name = FPackageName::GetShortName(Path);
	ULandscapeGrassType* Kind = LoadObject<ULandscapeGrassType>(nullptr, *(Path + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Kind)
	{
		UPackage* Pack = CreatePackage(*Path); Kind = NewObject<ULandscapeGrassType>(Pack, FName(*Name), RF_Public | RF_Standalone | RF_Transactional);
		FAssetRegistryModule::AssetCreated(Kind);
	}
	Kind->Modify(); Kind->GrassVarieties.Reset(); Kind->bEnableDensityScaling = false;
	for (int32 i = 0; i < Meshes.Num(); ++i)
	{
		if (!Meshes[i]) { continue; }
		FGrassVariety& V = Kind->GrassVarieties.AddDefaulted_GetRef();
		V.GrassMesh = Meshes[i]; V.GrassDensity.Default = Per[i] * 10.f;      // motorun ipucu "10 m2" der, hesabı 10 x 10 m iledir (LandscapeGrass.cpp)
		V.bUseGrid = true; V.PlacementJitter = 1.f; V.StartCullDistance.Default = FMath::RoundToInt32(Reach * 0.72f); V.EndCullDistance.Default = FMath::RoundToInt32(Reach);
		V.Scaling = EGrassScaling::Uniform; V.ScaleX = V.ScaleY = V.ScaleZ = FFloatInterval(static_cast<float>(Size.X), static_cast<float>(Size.Y));
		V.RandomRotation = true; V.AlignToSurface = true; V.bUseLandscapeLightmap = false; V.bReceivesDecals = false; V.bCastDynamicShadow = false; V.bCastContactShadow = false;
	}
	Kind->PostEditChange(); Kind->MarkPackageDirty();
	G->Modify();
	G->GrassTypes.RemoveAll([Kind](const FGrassInput& I) { return I.GrassType == Kind || I.GrassType == nullptr; });
	FGrassInput& In = G->GrassTypes.Add_GetRef(FGrassInput(FName(*Name))); In.GrassType = Kind; In.Input.Connect(0, Weight);
	return Kind;
#else
	return nullptr;
#endif
}

TArray<FVector> AA9PlantField::Points(UStaticMesh* Mesh, int32 Most)
{
	TArray<FVector> Out;
#if WITH_EDITOR
	if (!Mesh || !Mesh->GetRenderData() || Mesh->GetRenderData()->LODResources.Num() == 0) { return Out; }
	const FPositionVertexBuffer& P = Mesh->GetRenderData()->LODResources[0].VertexBuffers.PositionVertexBuffer; const uint32 Step = FMath::Max<uint32>(1, P.GetNumVertices() / FMath::Max(1, Most));
	for (uint32 i = 0; i < P.GetNumVertices(); i += Step) { Out.Add(FVector(P.VertexPosition(i))); }
#endif
	return Out;
}
