// A9PlantField.h : Florida'nın bitki, taş ve sokak lambası katmanı. PCG editörde dizer, bu aktör sonucu düz örnekler olarak saklar:
// oyun PCG eklentisine muhtaç değildir ve bütün katman tek parça açılır, kapanır ya da silinir (konsol: a9.FlBitki 0|1).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9PlantField.generated.h"

class UMaterialExpression;
class UMaterialInterface;
class UStaticMesh;

UCLASS()
class AETHER9_API AA9PlantField : public AActor
{
	GENERATED_BODY()
public:
	AA9PlantField();
	/** Kaynağın (PCG hacmi) örneklerini devralır; bSolid: oyuncu ve araç çarpar. NoGo: x0,y0,x1,y1 kutuları (cm), içine düşen örnek atılır. Dönen: alınan, atılan. */
	UFUNCTION(BlueprintCallable, Category = "A9") FIntPoint Absorb(AActor* Source, bool bSolid, const TArray<FVector4>& NoGo);
	/** Aynı modelin birçok yerini tek katmanda dizer (direk, çit, ray, park etmiş araba). bSolid: modelin kendi şekli çarpar. Cull: görüş uzaklığı, cm; 0 sınırsız. */
	UFUNCTION(BlueprintCallable, Category = "A9") int32 Lay(UStaticMesh* Mesh, const TArray<UMaterialInterface*>& Mats, const TArray<FTransform>& At, bool bSolid, bool bShadow, int32 Cull);
	/** Modelin gövdesine, kendi ölçüsünden kapsül çarpışma koyar (yalnız editör). Dönen: yarıçap, cm. */
	UFUNCTION(BlueprintCallable, Category = "A9") static float FitTrunk(UStaticMesh* Mesh, float Height);
	/** Arazinin kendi otu (yalnız editör): Weight düğümünün 0-1 değeri kadar sık, yalnız kameranın çevresinde büyür. Out: malzemedeki LandscapeGrassOutput. Per: 10 m2'ye düşen tutam. Dönen: ot türü (kaydedilecek varlık). */
	UFUNCTION(BlueprintCallable, Category = "A9") static UObject* Sow(UMaterialExpression* Out, UMaterialExpression* Weight, const FString& Path, const TArray<UStaticMesh*>& Meshes, const TArray<float>& Per, float Reach, FVector2D Size);
	/** Modelin köşeleri, cm (yalnız editör): ağacın dalı yola sarkıyor mu diye ölçmek için. */
	UFUNCTION(BlueprintCallable, Category = "A9") static TArray<FVector> Points(UStaticMesh* Mesh, int32 Most);
};
