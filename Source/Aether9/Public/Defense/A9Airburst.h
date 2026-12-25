// A9Airburst.h
// Gezegen savunması, son hat: küçük bir parça havada patlar. Işık hemen gelir, ses dakikalar sonra; arada oyuncunun çökmek ya da içeri girmek için zamanı vardır.
// Bütün sayılar A9Defense'ten gelir. Kendiliğinden başlamaz: görevi ya da a9.Bolit çağırır. Sınama: a9.Bolit basla [yerden uzaklık km] [çap m] | durum | sok
#pragma once

#include "CoreMinimal.h"
#include "Defense/A9Defense.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9Airburst.generated.h"

class UDirectionalLightComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

DECLARE_MULTICAST_DELEGATE_TwoParams(FA9ShockArrives, const FVector& /*yön*/, double /*kPa*/);

UCLASS()
class AETHER9_API UA9AirburstSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9AirburstSubsystem, STATGROUP_Tickables); }

	/** Yaw: patlamanın göründüğü yön. */
	bool Begin(double Yaw, double GroundKm, double DiameterM);
	/** Patlamadan sonra dalgaya kalan süre, s; dalga yoksa -1. */
	double ShockIn() const { return bOn && !bHit && Age >= FallTime ? FallTime + Delay - Age : -1.0; }
	void SkipToShock() { if (bOn && !bHit) { Age = FMath::Max(Age, FallTime + Delay - 12.0); } }
	/** Işık görüldü, dalga daha gelmedi. */
	bool IsWaiting() const { return ShockIn() >= 0.0; }
	/** Dalga geçince söylenecek cümle (kalıcı metin). */
	void SetEnd(const TCHAR* Line) { EndLine = Line; }
	FString DebugText() const;
	FA9ShockArrives OnShock;

private:
	bool Build();
	void Clear();
	void Say(const TCHAR* Line) const;

	UPROPERTY(Transient) TObjectPtr<AActor> Actor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Streak;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ball;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> StreakMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> BallMID;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> Light;
	A9Defense::FBurst Burst;
	FVector From = FVector::ZeroVector, To = FVector::ZeroVector;      // km, gözden
	const TCHAR* EndLine = TEXT("PS_Clear");
	double Age = 0.0, FallTime = 0.0, Delay = 0.0, Press = 0.0;
	bool bOn = false, bHit = false, bSaid = false, bTen = false, bClear = false;
};
