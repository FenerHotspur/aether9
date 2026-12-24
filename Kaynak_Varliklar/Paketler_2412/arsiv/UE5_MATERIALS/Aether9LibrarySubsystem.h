#pragma once
#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Aether9ReadingSaveGame.h"
#include "Aether9LibrarySubsystem.generated.h"

UCLASS()
class AETHER9_API UAether9LibrarySubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Aether9|Library")
    void SaveBookProgress(const FString& ArchiveCode, int32 Page, const TArray<int32>& Bookmarks, const FTransform& WorldTransform);

    UFUNCTION(BlueprintCallable, Category="Aether9|Library")
    bool LoadBookProgress(const FString& ArchiveCode, FBookProgressRecord& OutRecord) const;

    UFUNCTION(BlueprintCallable, Category="Aether9|Crew")
    void RequestCrewCheckout(const FString& ArchiveCode, const FString& CrewId);

    UFUNCTION(BlueprintCallable, Category="Aether9|Search")
    TArray<int32> SearchTextInBook(const FString& ArchiveCode, const FString& Query) const;
};
