#pragma once
#include "CoreMinimal.h"
#include "BehaviorTree/BTTaskNode.h"
#include "Aether9CrewReadingAI.generated.h"

/**
 * Autonomous Crew Reading Behavior Task:
 * - Picks an unborrowed book matching crew interest / compartment (Observation Deck, Lab, Quarters)
 * - Moves to reading seat, plays pickup + seated reading montage with natural idle micro-movements
 * - Persists interrupted session page index into UAether9LibrarySubsystem when summoned away
 */
UCLASS()
class AETHER9_API UBTTask_Aether9ReadBook : public UBTTaskNode
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, Category="Reading") float MinSessionSeconds = 120.0f;
    UPROPERTY(EditAnywhere, Category="Reading") float MaxSessionSeconds = 480.0f;
    UPROPERTY(EditAnywhere, Category="Reading") float PageTurnIntervalSeconds = 28.0f;
};
