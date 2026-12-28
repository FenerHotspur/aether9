// A9TownLamps.h : sokak lambalarının ışığı. Direk çoktur, ekran kartı küçüktür: ışık hep dinleyene en yakın birkaç direkte yanar, uzaktakinin yalnız camı parlar.
// Lamba saate değil karanlığa bakar (A9Sky::Night): fotoselli gerçek lamba gibi akşam birer birer yanar, sabah söner.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9TownLamps.generated.h"

class USpotLightComponent;

UCLASS()
class AETHER9_API AA9TownLamps : public AActor
{
	GENERATED_BODY()
public:
	AA9TownLamps();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	FString Report() const;

	/** Lamba camının yeri, cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TArray<FVector> Heads;
	/** Kandela; gece pozlamasına göre ayarlanır. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") float Power = 3600000.f;

	/** Sıfır değilse sokak lambası değil projektördür: her baş bu noktaya bakar, uzağa erişir, gölge vermez (fırlatma rampası). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FVector Aim = FVector::ZeroVector;

private:
	static constexpr int32 Pool = 8;
	UPROPERTY(Transient) TArray<TObjectPtr<USpotLightComponent>> Lights;
	int32 Held[Pool];
	float Now[Pool];
	float Look = 0.f;
};
