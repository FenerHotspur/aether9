// A9CoreTypes.h - sahibin Aether9_UE5_Asset_Pack paketindeki Aether9_UE5_CoreTypes.h; alanlar ve adlar aynıdır.
// Core data-driven structures and interaction interface for Unreal Engine 5.
// Target platforms: AMD RX 560X 4GB / Xbox Series S

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "UObject/Interface.h"
#include "A9CoreTypes.generated.h"

UENUM(BlueprintType)
enum class EA9EraTier : uint8
{
    T1_1960s   UMETA(DisplayName = "1960s - Analog Foundation"),
    T2_1970s80s UMETA(DisplayName = "1970s-80s - Early Automation"),
    T3_1990s00s UMETA(DisplayName = "1990s-2000s - Digital Control"),
    T4_Modern  UMETA(DisplayName = "Modern - Additive & Robotics"),
    T5_Future  UMETA(DisplayName = "Future - Closed-Loop Ecological")
};

UENUM(BlueprintType)
enum class EA9MachineState : uint8
{
    Idle     UMETA(DisplayName = "Idle"),
    Running  UMETA(DisplayName = "Running"),
    Starved  UMETA(DisplayName = "Missing Resource / Power"),
    Faulted  UMETA(DisplayName = "Faulted - Needs Repair"),
    Offline  UMETA(DisplayName = "Manually Offline")
};

USTRUCT(BlueprintType)
struct AETHER9_API FA9CropData : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FText DisplayName;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    EA9EraTier UnlockEra = EA9EraTier::T1_1960s;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float GrowthHours = 48.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float WaterL_PerHour = 0.35f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float NutrientUnits_PerHour = 0.12f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float PowerKW = 0.10f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float IdealTempC = 20.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float IdealHumidityPct = 65.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float IdealCO2_PPM = 900.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float HarvestYieldKg = 2.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float CaloriesPerKg = 250.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float O2Bonus_PerHour = 0.015f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    int32 ShelfLifeDays = 14;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName StagesMeshPrefix;
};

USTRUCT(BlueprintType)
struct AETHER9_API FA9RecipeData : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName StationTag;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    EA9EraTier UnlockEra = EA9EraTier::T1_1960s;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FText DisplayName;

    // Parsed format: "ResourceA:1.0;ResourceB:0.5"
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString Inputs;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString Outputs;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float PowerKW = 0.5f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float DurationMinutes = 30.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float WearAdded = 1.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName RequiredToolTag;
};

USTRUCT(BlueprintType)
struct AETHER9_API FA9MachineData : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName SystemCategory;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    EA9EraTier UnlockEra = EA9EraTier::T1_1960s;

    // 1 = Highest priority (Life Support), 5 = Lowest (Grow Lights / Bots)
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    int32 PowerPriority = 3;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float BasePowerKW = 1.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float WearPerHour = 0.5f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float FailureThresholdPct = 20.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName RepairPartTag;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FText FailureConsequence;
};

UINTERFACE(MinimalAPI, BlueprintType)
class UA9Interactable : public UInterface
{
    GENERATED_BODY()
};

class AETHER9_API IA9Interactable
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Aether9|Interaction")
    TArray<FText> GetInteractionOptions(AActor* Interactor) const;

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Aether9|Interaction")
    void OnInteract(AActor* Interactor, FName OptionID);

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Aether9|Interaction")
    float GetProgressPercent() const;

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Aether9|Interaction")
    EA9MachineState GetStatusState() const;
};
