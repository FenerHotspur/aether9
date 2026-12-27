// A9Planting.h : bir modelin çok sayıda dikimi (çim öbeği, ot, eğrelti). Yerleri kurucu betik yazar; rastgele saçılmaz, her küme YERLESIM_DEFTERI.csv'dedir.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Planting.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;

UCLASS()
class AETHER9_API AA9Planting : public AActor
{
	GENERATED_BODY()
public:
	AA9Planting();
	virtual void BeginPlay() override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TObjectPtr<UStaticMesh> Mesh;
	/** x, y, z: dünya, cm; w: dönme (derece, tam kısım) ve boy (kesir + 0,5). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TArray<FVector4> Spots;
	/** Solmaya başladığı ve bittiği uzaklık, cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") int32 FadeFrom = 1600;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") int32 FadeTo = 2600;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") bool bShadow = false;

private:
	UPROPERTY() TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Many;
};
