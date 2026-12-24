// A9Grains.h
// Kazılan toprağın taneleri: havasız yerde tam parabol, Mars'ta ince havanın küçük direnci. Yere değen tane durur ve kaybolur.
#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "A9Grains.generated.h"

UCLASS()
class AETHER9_API UA9Grains : public UInstancedStaticMeshComponent
{
	GENERATED_BODY()
public:
	/** Gravity: m/s2. Drag: 1/s. Skin: tane malzemesi. */
	static UA9Grains* Make(AActor* Owner, USceneComponent* Parent, UMaterialInterface* Skin, double Gravity, double Drag);
	/** At (cm), Vel (cm/s); Spread saçılma (cm/s). */
	void Emit(const FVector& At, const FVector& Vel, double Spread, int32 Count, double FloorZ);
	void Advance(float Dt);

private:
	struct FGrain { FVector P, V; double Floor = 0.0; float Size = 0.02f, Rest = 0.f; bool bOn = false; };
	TArray<FGrain> G;
	double Pull = 1.62, Slow = 0.0;
	int32 Next = 0, Alive = 0;
};
