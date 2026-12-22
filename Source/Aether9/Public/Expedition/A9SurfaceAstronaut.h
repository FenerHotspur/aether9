// A9SurfaceAstronaut.h
// Yüzey görevi: iniş aracının dışında birinci şahıs yürüyüş. 1/6 yerçekimi, sınırlı oksijen, beş örnek noktası, deney istasyonu,
// sismometre, flama ve gövde denetimi. Pilot koltuktaki pawn sahip olunmaya devam eder; bu aktör yalnız görüşü alır ve
// girdiyi doğrudan okur (araç sistemleri etkilenmez).
// Klavye: WASD yürü, Shift hızlı, Boşluk zıpla, fare bak, E kullan. Kumanda: sol çubuk, sağ çubuk, LB hızlı, Y zıpla, A kullan.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "A9SurfaceAstronaut.generated.h"

class AA9ExpeditionController;
class ASpacecraftActor;
class UA9SurfaceWidget;
class UCameraComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9SurfaceAstronaut : public ACharacter
{
	GENERATED_BODY()

public:
	AA9SurfaceAstronaut();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	void Setup(ASpacecraftActor* InCraft, AA9ExpeditionController* InOwner);
	FTransform StartTransform() const { return Start; }
	void Activate();
	void PressUse() { bUse = true; }
	bool IsAboard() const { return bAboard; }
	bool IsOutOfOxygen() const { return Oxygen <= 0.f; }

	struct FSampleKind { const TCHAR* Name; const TCHAR* Note; };
	static const FSampleKind Kinds[5];
	/** Giysi oksijeni (s). */
	static constexpr float SuitSeconds = 780.f;

private:
	enum class EGoal : uint8 { Sample, TakePackage, PlaceStation, PlaceSeismo, PlaceFlag, Inspect, Return };
	struct FGoal { EGoal Kind = EGoal::Return; FVector Where = FVector::ZeroVector; int32 Index = -1; FString Text; };

	bool Ground(const FVector& At, FVector& OutPoint, FVector& OutNormal) const;
	void PlaceSites();
	FGoal NextGoal() const;
	void Use();
	void TickMove(float Dt);
	void TickPilot(float Dt, FVector2D& Move, bool& bRun);
	void TickSteps(float Dt);
	UStaticMeshComponent* Put(const TCHAR* Mesh, const FTransform& T, float Scale = 1.f);
	void Say(const TCHAR* Line, bool bUrgent = false) const;
	void Sound(const TCHAR* Name, float Volume) const;
	FString SlopeText(float& OutSlope) const;

	UPROPERTY() TObjectPtr<UCameraComponent> Eye;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Helmet;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Carried;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Rocks;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Package;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Prints;
	UPROPERTY(Transient) TObjectPtr<UA9SurfaceWidget> Panel;

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<AA9ExpeditionController> Boss;
	FTransform Start;
	FVector Ladder = FVector::ZeroVector;
	FVector CraftGround = FVector::ZeroVector;
	FVector RockAt[5];
	FVector PackageAt = FVector::ZeroVector;
	FVector StationAt = FVector::ZeroVector;
	FVector InspectAt = FVector::ZeroVector;
	float Yaw = 0.f, Pitch = -6.f;
	float Oxygen = 1.f;
	float Used = 0.f;
	float Clock = 0.f;
	float Stride = 0.f;
	int32 StepCount = 0;
	float NoteUntil = 0.f;
	FString Note;
	bool bUse = false, bAboard = false, bActive = false, bWarned = false, bWarnedLow = false;
	bool bCarrying = false;
	float Stuck = 0.f, UseDelay = 0.f;
	float GoalTime = 0.f;
	int32 LastGoalKey = -1;
	FVector LastPilotAt = FVector::ZeroVector;
	int32 Teleports = 0;
};
