// LegacySaveGame.cpp

#include "Mission/LegacySaveGame.h"

#include "Components/SceneComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Save/A9SaveStore.h"

// ---------------------------------------------------------------------------
// ULegacySubsystem
// ---------------------------------------------------------------------------

void ULegacySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
}

ULegacySaveGame* ULegacySubsystem::Data() { return Cast<ULegacySaveGame>(A9Save::Get(EA9SaveCat::History)); }

void ULegacySubsystem::RecordLanding(const FLegacyLanderRecord& Record)
{
	ULegacySaveGame* SaveData = Data();
	if (!SaveData || Record.MissionId.IsNone())
	{
		return;
	}

	// Aynı görev yeniden oynandıysa tarih yeniden yazılır.
	SaveData->Landers.RemoveAll([&Record](const FLegacyLanderRecord& Existing)
	{
		return Existing.MissionId == Record.MissionId;
	});
	SaveData->Landers.Add(Record);

	Save();
}

bool ULegacySubsystem::FindRecord(FName MissionId, FLegacyLanderRecord& OutRecord) const
{
	ULegacySaveGame* SaveData = Data();
	if (SaveData)
	{
		for (const FLegacyLanderRecord& Record : SaveData->Landers)
		{
			if (Record.MissionId == MissionId)
			{
				OutRecord = Record;
				return true;
			}
		}
	}
	return false;
}

TArray<FLegacyLanderRecord> ULegacySubsystem::GetRecordsForSite(FName SiteId) const
{
	ULegacySaveGame* SaveData = Data();
	TArray<FLegacyLanderRecord> Result;
	if (SaveData)
	{
		for (const FLegacyLanderRecord& Record : SaveData->Landers)
		{
			if (Record.SiteId == SiteId)
			{
				Result.Add(Record);
			}
		}
	}
	return Result;
}

void ULegacySubsystem::ClearAll()
{
	ULegacySaveGame* SaveData = Data();
	if (SaveData)
	{
		SaveData->Landers.Reset();
		Save();
	}
}

void ULegacySubsystem::Save() { A9Save::Touch(EA9SaveCat::History); }

ELegacyHullState ULegacySubsystem::ClassifyHullState(float VerticalSpeed, float HorizontalSpeed, float TiltDeg)
{
	const float Sink = FMath::Abs(VerticalSpeed);
	const float Slide = FMath::Abs(HorizontalSpeed);

	if (Sink > 6.f || Slide > 5.f || TiltDeg > 45.f)
	{
		return ELegacyHullState::Wrecked;
	}
	if (Sink > 3.f || Slide > 2.f || TiltDeg > 12.f)
	{
		return ELegacyHullState::Damaged;
	}
	return ELegacyHullState::Intact;
}

// ---------------------------------------------------------------------------
// ALegacySiteAnchor
// ---------------------------------------------------------------------------

ALegacySiteAnchor::ALegacySiteAnchor()
{
	PrimaryActorTick.bCanEverTick = false;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("AnchorRoot")));
}

void ALegacySiteAnchor::BeginPlay()
{
	Super::BeginPlay();

	if (bSpawnRelicsOnBeginPlay)
	{
		SpawnRelics();
	}
}

void ALegacySiteAnchor::SpawnRelics()
{
	UWorld* World = GetWorld();
	UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	ULegacySubsystem* Legacy = GameInstance ? GameInstance->GetSubsystem<ULegacySubsystem>() : nullptr;
	if (!Legacy)
	{
		return;
	}

	const FTransform AnchorTransform = GetActorTransform();

	for (const FLegacyLanderRecord& Record : Legacy->GetRecordsForSite(SiteId))
	{
		const TSubclassOf<AActor>* RelicClass = RelicClasses.Find(Record.MissionId);
		if (!RelicClass || !*RelicClass)
		{
			continue;
		}

		// Bölgeye göreli kayıt -> bu seviyedeki dünya konumu.
		const FTransform WorldTransform = Record.SiteRelativeTransform * AnchorTransform;

		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

		if (AActor* Relic = World->SpawnActor<AActor>(*RelicClass, WorldTransform, Params))
		{
			K2_OnRelicSpawned(Relic, Record);
		}
	}
}
