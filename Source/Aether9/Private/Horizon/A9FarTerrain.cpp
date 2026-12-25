// A9FarTerrain.cpp

#include "Horizon/A9FarTerrain.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9FarTerrain, Log, All);

namespace
{
	const FName FarTag(TEXT("A9UzakYuz"));
}

bool A9FarTerrain::IsFar(const UWorld* World)
{
	if (!World) { return false; }
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It) { if (IsValid(*It) && It->ActorHasTag(FarTag)) { return true; } }
	return false;
}

void A9FarTerrain::Set(UWorld* World, bool bFar)
{
	if (!World) { return; }
	TArray<AStaticMeshActor*> Near, Far;
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		if (It->ActorHasTag(FarTag)) { Far.Add(*It); continue; }
		if (It->ActorHasTag(TEXT("A9_Ay_Etek"))) { continue; }      // etek kendi yolunu seçer (UA9StoryLoopSubsystem::ShowApron)
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetPathName().Contains(TEXT("/Meshes/Ay/"))) { Near.Add(*It); }
	}
	int32 Made = 0;
	if (bFar && Far.Num() == 0)
	{
		// Önce hepsi yüklenir: biri bile eksikse yakın yüz yerinde kalır (yarım arazi olmaz).
		TArray<UStaticMesh*> Meshes;
		for (AStaticMeshActor* A : Near)
		{
			const FString N = A->GetStaticMeshComponent()->GetStaticMesh()->GetName();
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/DarkHorizon/Arazi/%s/%s/StaticMeshes/%s.%s"), *N, *N, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!M) { UE_LOG(LogA9FarTerrain, Error, TEXT("[A9] EKSIK VARLIK: uzak yüz arazisi %s"), *N); return; }
			Meshes.Add(M);
		}
		if (Near.Num() == 0) { UE_LOG(LogA9FarTerrain, Error, TEXT("[A9] Uzak yüz: haritada arazi parçası yok")); return; }
		for (int32 i = 0; i < Near.Num(); ++i)
		{
			FActorSpawnParameters SP;
			SP.ObjectFlags |= RF_Transient;
			SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			AStaticMeshActor* A = World->SpawnActorDeferred<AStaticMeshActor>(AStaticMeshActor::StaticClass(), Near[i]->GetActorTransform(), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
			if (!A) { continue; }
			UStaticMeshComponent* C = A->GetStaticMeshComponent();
			const UStaticMeshComponent* Old = Near[i]->GetStaticMeshComponent();
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(Meshes[i]);
			C->SetCastShadow(Old->CastShadow);
			C->SetCollisionProfileName(Old->GetCollisionProfileName());
			C->LightingChannels = Old->LightingChannels;
			A->Tags.Add(FarTag);
			A->FinishSpawning(Near[i]->GetActorTransform());
			++Made;
		}
	}
	if (!bFar) { for (AStaticMeshActor* A : Far) { A->Destroy(); } }
	// Uzay sahnesi haritayı gizleyip geri açar: durum her görev başında yeniden uygulanır.
	for (AStaticMeshActor* A : Near) { if (bFar || Far.Num() > 0) { A->SetActorHiddenInGame(bFar); A->SetActorEnableCollision(!bFar); } }
	if (Made == 0 && (bFar || Far.Num() == 0)) { return; }
	UE_LOG(LogA9FarTerrain, Display, TEXT("[A9] Arazi: %s (%d parça)"), bFar ? TEXT("UZAK YÜZ, Apollo havzası kıyısı") : TEXT("yakın yüz"), bFar ? Made : Near.Num());
}
