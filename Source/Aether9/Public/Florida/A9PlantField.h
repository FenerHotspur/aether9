// A9PlantField.h : Florida'nın bitki, taş ve sokak lambası katmanı. PCG editörde dizer, bu aktör sonucu düz örnekler olarak saklar:
// oyun PCG eklentisine muhtaç değildir ve bütün katman tek parça açılır, kapanır ya da silinir (konsol: a9.FlBitki 0|1).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9PlantField.generated.h"

class UStaticMesh;

UCLASS()
class AETHER9_API AA9PlantField : public AActor
{
	GENERATED_BODY()
public:
	AA9PlantField();
	/** Kaynağın (PCG hacmi) örneklerini devralır; bSolid: oyuncu ve araç çarpar. NoGo: x0,y0,x1,y1 kutuları (cm), içine düşen örnek atılır. Dönen: alınan, atılan. */
	UFUNCTION(BlueprintCallable, Category = "A9") FIntPoint Absorb(AActor* Source, bool bSolid, const TArray<FVector4>& NoGo);
	/** Modelin gövdesine, kendi ölçüsünden kapsül çarpışma koyar (yalnız editör). Dönen: yarıçap, cm. */
	UFUNCTION(BlueprintCallable, Category = "A9") static float FitTrunk(UStaticMesh* Mesh, float Height);
};
