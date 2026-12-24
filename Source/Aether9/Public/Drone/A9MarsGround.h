// A9MarsGround.h
// Mars'ın kurgusal bir düzlüğü: arazi, kayalar, gökyüzü, toz hortumu, kendi güneşi. Haritanın 60 km üstünde kurulur; oradakiler gizlenir, kapanınca geri gelir.
// Görünüş: sahibin Mars paketleri. Kaynaklar ve sınırlar: Documentation/REALISM_REGISTER.md
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9MarsGround.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9MarsGround : public AActor
{
	GENERATED_BODY()

public:
	AA9MarsGround();
	bool Begin();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** Pistte duran iniş aracı: iniş benzetiminde gizlenir, oyuncu onu kendi uçurur. */
	void ShowLander(bool bShow);
	/** Güneş: yükseklik ve yön, derece. InDust: havadaki toz, 0-1. */
	void SetSun(double Height, double Heading, double InDust);
	const FVector& ToSun() const { return Sun; }
	double Dust() const { return Haze; }
	/** Yerel noktanın (cm) zemini, dünya eksenine göre. */
	FVector OnGround(double X, double Y) const;
	/** Aynı gökyüzü ve pus başka malzemelere (drone gövdesi). */
	void Light(UMaterialInstanceDynamic* D) const;

private:
	UStaticMeshComponent* Put(const TCHAR* Name, bool bSolid);
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Land;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dome;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Devils;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Town;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Parked;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Rocks;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
	UPROPERTY(Transient) TObjectPtr<class UDirectionalLightComponent> Lamp;
	TArray<TWeakObjectPtr<AActor>> Hidden;
	TArray<TWeakObjectPtr<class ULightComponent>> Dark;
	FVector Sun = FVector(0.5, 0.3, 0.8);
	double Haze = 0.12, Clock = 0.0;
};
