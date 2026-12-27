// A9Route.h : yerde uzanan bir yol çizgisi (ölçülmüş yollar). PCG sokak lambalarını bunun boyunca dizer; ileride araç ve yaya yolu da bunu okuyabilir.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Route.generated.h"

class USplineComponent;

UCLASS()
class AETHER9_API AA9Route : public AActor
{
	GENERATED_BODY()
public:
	AA9Route();
	/** Noktalar dünyadadır (cm); çizgi köşelidir, eğri uydurmaz. */
	UFUNCTION(BlueprintCallable, Category = "A9") void SetLine(const TArray<FVector>& Points);
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "A9") TObjectPtr<USplineComponent> Line;
};
