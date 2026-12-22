// A9SurfaceWidget.h
// Yüzey görevinin kol çizelgesi: hedef, oksijen, yön. Yalnız araç dışındayken görünür (dışarıda kokpit aygıtı yoktur).

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9SurfaceWidget.generated.h"

class UTextBlock;

UCLASS()
class AETHER9_API UA9SurfaceWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void Set(const FString& InStatus, const FString& InGoal, const FString& InArrow, const FString& InPrompt, const FString& InNote, bool bWarn);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Status;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Goal;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Arrow;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Prompt;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Note;
};
