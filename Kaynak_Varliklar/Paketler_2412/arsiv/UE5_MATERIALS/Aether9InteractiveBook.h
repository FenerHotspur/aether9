#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Aether9BookDataAsset.h"
#include "Aether9InteractiveBook.generated.h"

UENUM(BlueprintType)
enum class EAether9ReadingMode : uint8 { Physical3D, AccessibleUI };

UCLASS()
class AETHER9_API AAether9InteractiveBook : public AActor
{
    GENERATED_BODY()
public:
    AAether9InteractiveBook();

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Aether9|Book")
    TObjectPtr<UAether9BookDataAsset> BookData;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Aether9|State")
    int32 CurrentPage = 1;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Aether9|State")
    bool bIsOpen = false;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Aether9|State")
    FTransform HomeShelfTransform;

    UFUNCTION(BlueprintCallable, Category="Aether9|Interaction")
    void PickUpBook(AActor* ReaderActor);

    UFUNCTION(BlueprintCallable, Category="Aether9|Interaction")
    void ReturnToShelf();

    UFUNCTION(BlueprintCallable, Category="Aether9|Reading")
    void TurnPage(int32 DeltaPages);

    UFUNCTION(BlueprintCallable, Category="Aether9|Reading")
    void SwitchReadingMode(EAether9ReadingMode NewMode);

    UFUNCTION(BlueprintCallable, Category="Aether9|Reading")
    void ToggleBookmarkCurrentPage();
};
