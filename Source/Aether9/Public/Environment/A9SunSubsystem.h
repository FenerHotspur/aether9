// A9SunSubsystem.h
// Görünen güneş: sahnenin yönlü ışığının geldiği yerde, gerçek açısal boyda (0,533 derece) disk ve göz kamaşması.
// Derinlik testi açıktır: pencere çerçevesi, gövde ya da Ay önüne geçince örtülür. Kokpit camındaki toz, güneş görüş yönüne yaklaştıkça parlar.
// CVar: a9.Gunes 0|1
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9SunSubsystem.generated.h"

class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9SunSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	const FVector& GetToSun() const { return ToSun; }

private:
	bool Build();
	void Scan();

	UPROPERTY(Transient) TObjectPtr<AActor> Holder;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Disc;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Glass;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> GlassDone;
	FVector ToSun = FVector::ZeroVector;
	float Lux = 0.f, Look = 0.f, Shown = 0.f, DustNow = -1.f;
	bool bFailed = false;
};
