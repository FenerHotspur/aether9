#pragma once
#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Aether9ReadingSaveGame.generated.h"

USTRUCT(BlueprintType)
struct FBookProgressRecord
{
    GENERATED_BODY()
    UPROPERTY(SaveGame, BlueprintReadWrite) int32 LastPage = 1;
    UPROPERTY(SaveGame, BlueprintReadWrite) TArray<int32> BookmarkedPages;
    UPROPERTY(SaveGame, BlueprintReadWrite) FTransform LastWorldTransform;
    UPROPERTY(SaveGame, BlueprintReadWrite) FString LastReaderActorId;
};

UCLASS()
class AETHER9_API UAether9ReadingSaveGame : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame, BlueprintReadWrite) TMap<FString, FBookProgressRecord> ProgressByArchiveCode;
    UPROPERTY(SaveGame, BlueprintReadWrite) float AccessibleFontSize = 18.0f;
    UPROPERTY(SaveGame, BlueprintReadWrite) float ReadingBrightness = 0.85f;
};
