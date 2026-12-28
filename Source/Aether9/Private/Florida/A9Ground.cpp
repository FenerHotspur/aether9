// A9Ground.cpp : bkz. A9Ground.h
#include "Florida/A9Ground.h"

#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "LandscapeComponent.h"
#include "LandscapeProxy.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ground, Log, All);

bool UA9Ground::ShouldCreateSubsystem(UObject* Outer) const { const UWorld* W = Cast<UWorld>(Outer); return W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("/Game/Florida/")) && Super::ShouldCreateSubsystem(Outer); }
TStatId UA9Ground::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Ground, STATGROUP_Tickables); }
void UA9Ground::Bare(AActor* Owner, const FBox& Box) { ALandscapeProxy::AddExclusionBox(FWeakObjectPtr(Owner), Box); }

void UA9Ground::Tick(float Dt)
{
	Super::Tick(Dt); if ((Wait -= Dt) > 0.f) { return; } Wait = 0.5f;
	const APlayerCameraManager* Eye = UGameplayStatics::GetPlayerCameraManager(this, 0); if (!Eye) { return; }
	const FVector E = Eye->GetCameraLocation(); TSet<UTexture2D*> Seen; Coarse = Worst = 0;
	for (TActorIterator<ALandscapeProxy> It(GetWorld()); It; ++It)
	{
		for (const ULandscapeComponent* C : It->LandscapeComponents)
		{
			if (!C) { continue; } const FBox B = C->Bounds.GetBox(); if (FVector2D(B.GetClosestPointTo(E) - E).Size() > 40000.0) { continue; }
			UTexture2D* T = C->GetHeightmap(); if (!T || Seen.Contains(T)) { continue; } Seen.Add(T);
			const int32 Gone = T->GetNumMips() - T->GetNumResidentMips(); if (Gone > 0) { ++Coarse; Worst = FMath::Max(Worst, Gone); }
			if (bHold) { T->SetForceMipLevelsToBeResident(5.f); }
		}
	}
	Maps = Seen.Num(); if (Worst > Ever) { Ever = Worst; UE_LOG(LogA9Ground, Display, TEXT("[A9] %s"), *State()); }
}

FString UA9Ground::State() const { return FString::Printf(TEXT("ZEMIN %d yukseklik dokusu, %d kaba, en cok %d kademe eksik (bugune dek %d), tutma %d"), Maps, Coarse, Worst, Ever, bHold ? 1 : 0); }

static FAutoConsoleCommandWithWorldAndArgs GGround(TEXT("a9.Zemin"), TEXT("Arazinin yukseklik dokulari: a9.Zemin durum | 0 | 1"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9Ground* G = W ? W->GetSubsystem<UA9Ground>() : nullptr; if (!G) { return; } if (A.Num() && A[0] != TEXT("durum")) { G->bHold = A[0] != TEXT("0"); } UE_LOG(LogA9Ground, Display, TEXT("[A9] %s"), *G->State());
}));
