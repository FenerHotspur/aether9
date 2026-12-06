// Inis motoru (DPS) itki tuyu: hafif, golgesiz, ek-saydam koni + sicak nokta isik.
// Itki seviyesini aracin USpacecraftFlightComponent'inden okur (hikaye acik ya da kapali, oyuncu gazi dahil).
// RX 560X butcesi: 1 cizim cagrisi + golgesiz 1 nokta isik; itki yokken ikisi de kapali.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9EnginePlume.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class USpacecraftFlightComponent;

UCLASS()
class AETHER9_API AA9EnginePlume : public AActor
{
	GENERATED_BODY()

public:
	AA9EnginePlume();
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Plume")
	TObjectPtr<UStaticMeshComponent> PlumeMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Plume")
	TObjectPtr<UPointLightComponent> GlowLight;

	/** cm: tam itkide tuy boyu (nozul cikisindan asagi). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Plume", meta = (ClampMin = "10.0"))
	float LengthCm = 380.f;

	/** cm: tuyun alt ucundaki yaricap (vakumda genis acilir). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Plume", meta = (ClampMin = "10.0"))
	float SpreadRadiusCm = 210.f;

	/** Materyal "Yogunluk" parametresinin tam itkideki degeri. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Plume", meta = (ClampMin = "0.0"))
	float MaxGlow = 3.0f;

	/** cd: tam itkide sicak isik. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Plume", meta = (ClampMin = "0.0"))
	float MaxLightCandela = 220.f;

	/** >= 0 ise gercek gaz yerine bu deger kullanilir (yalnizca test). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Plume")
	float TestThrottle = -1.f;

	UFUNCTION(BlueprintPure, Category = "Plume")
	float GetPlumeLevel() const { return Level; }

protected:
	virtual void BeginPlay() override;

private:
	TWeakObjectPtr<USpacecraftFlightComponent> Flight;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> MID;

	float Level = 0.f;
	float Clock = 0.f;
};
