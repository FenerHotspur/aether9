// LegacySaveGame.cpp

#include "Mission/LegacySaveGame.h"

#include "Components/SceneComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

const FString ULegacySubsystem::SlotName(TEXT("Aether9_Legacy"));
const int32 ULegacySubsystem::UserIndex = 0;

// ---------------------------------------------------------------------------
// ULegacySubsystem
// ---------------------------------------------------------------------------

void ULegacySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);

	if (UGameplayStatics::DoesSaveGameExist(SlotName, UserIndex))
	{
		SaveData = Cast<ULegacySaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, UserIndex));
	}

	if (!SaveData)
	{
		SaveData = Cast<ULegacySaveGame>(UGameplayStatics::CreateSaveGameObject(ULegacySaveGame::StaticClass()));
	}
}

void ULegacySubsystem::RecordLanding(const FLegacyLanderRecord& Record)
{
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
	if (SaveData)
	{
		SaveData->Landers.Reset();
		Save();
	}
}

void ULegacySubsystem::Save()
{
	if (SaveData)
	{
		// Eşzamansız: konsolda disk yazımı kareyi dondurmasın.
		UGameplayStatics::AsyncSaveGameToSlot(SaveData, SlotName, UserIndex);
	}
}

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
