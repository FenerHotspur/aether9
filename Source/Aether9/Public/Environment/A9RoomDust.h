// A9RoomDust.h
// İstasyon, gezegenler arası gemi ve harekât odasında havada asılı ince toz. Malzeme ışıksızdır (oda lambaları 2. kanalda, saydam ışık hacmine girmez);
// Vakumda ve dış kamerada hiç çizilmez. Kokpitin kendi tozu ayrıdır (A9CabinSubsystem).
//
// CVar: a9.OdaToz 0..2

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9RoomDust.generated.h"

class UInstancedStaticMeshComponent;

UCLASS()
class AETHER9_API UA9RoomDust : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }

private:
	struct FGrain { FVector Pos; float Size; float Phase; };
	bool Build();
	/** 0 dışarıda, 1 yerçekimi hissedilmeyen oda, 2 Ay'daki oda. */
	int32 Room();

	UPROPERTY(Transient) TObjectPtr<AActor> Holder;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Cloud;
	TArray<FGrain> Grains;
	TArray<FTransform> Pose;
	TArray<TWeakObjectPtr<AActor>> Rooms;
	TWeakObjectPtr<AActor> Inside;
	float Look = 0.f, Clock = 0.f;
	bool bFailed = false;
};
