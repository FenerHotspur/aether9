// A9Flock.h : Earl'ün altı tavuğu ve horozu (sahibin resmi Ciftlik/sahip/06; 28 Aralık 2026). Kümesin telli avlusunda yaşarlar.
// Tavuk yürürken başını dünyaya çiviler, gövdesi gelir, sonra başını atar (Frost 1978; Dunlap ve Mowrer 1930). Eşelenir, gagalar, tüyünü düzeltir, ürker. Yem serpilince koşar; horoz güneş doğarken öter.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Flock.generated.h"

class UInstancedStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Flock : public AActor
{
	GENERATED_BODY()
public:
	AA9Flock();
	/** Avlu, çiftliğin yerel ekseninde cm. */
	FBox2D Run = FBox2D(FVector2D(-1425.0, -355.0), FVector2D(-1000.0, 25.0));
	/** Yem: yerel nokta, avuç başına yenecek süre artar. */
	void Grain(const FVector2D& Local);
	FString Report() const;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

private:
	enum class EDo : uint8 { Stand, Peck, Walk, Rush, Preen, Crow };
	struct FBird
	{
		FVector2D At = FVector2D::ZeroVector, To = FVector2D::ZeroVector; double Yaw = 0.0, Z = 0.0, Step = 0.0, Pace = 0.0, Tall = 1.0; float Left = 0.f, T = 0.f, Neck = 0.f, NeckYaw = 0.f, Pitch = 0.f, Thrust = 0.f, Say = 5.f, Look = 0.f, LookIn = 0.f; EDo Do = EDo::Stand; bool bCock = false; float ZIn = 0.f;
	};
	void Choose(FBird& B, int32 k);
	void Move(FBird& B, int32 k, float Dt);
	void Draw();
	void Cluck(const TCHAR* Kind, int32 Takes, const FBird& B, float Level) const;
	FVector World(const FVector2D& L, double Z) const { return GetActorTransform().TransformPosition(FVector(L.X, L.Y, Z)); }
	TArray<FBird> Birds;
	FVector2D Seed = FVector2D::ZeroVector; float Food = 0.f, CrowIn = 14.f; int32 Pecks = 0; bool bSeen = false;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Mesh[6];      // tavuk gövde, boyun, bacak; horoz gövde, boyun, bacak
};
