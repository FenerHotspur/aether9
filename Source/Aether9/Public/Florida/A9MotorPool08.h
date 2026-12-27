// A9MotorPool08.h : sahibin kamyoneti. Bütün parçalar gerçek menteşesinde ayrı modeldir; her kol, düğme ve kapak işini yapar. Sürüş AA9Car'ın fiziğidir, aktarması gerçek kavrama ve dört ileri düz vitestir.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9Car.h"
#include "A9MotorPool08.generated.h"

class USpotLightComponent;
class UPointLightComponent;

UCLASS()
class AETHER9_API AA9MotorPool08 : public AA9Car
{
	GENERATED_BODY()
public:
	AA9MotorPool08();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Enter(AA9Walker* Who) override;
	virtual bool Leave() override;
	virtual bool Touch(AA9Walker* Who, const FVector& From, const FVector& Dir) override;
	virtual FString Report() const override;
	/** Deneme: parçayı adıyla kullanır (a9.Mp08). Dönen: böyle bir parça var mı. */
	bool Work(const FString& Name);

protected:
	virtual void Build() override;
	virtual bool OwnCabin() const override { return true; }
	virtual bool Grab() override;
	virtual void Cabin(float Dt) override;
	virtual void Sound(float Dt) override;
	virtual void OnHorn() override;
	virtual void OnGearUp() override;
	virtual void OnGearDown() override;
	virtual void OnClutch(const FInputActionValue& V) override;

private:
	/** Açılıp kapanan parça: At 0..1 arası gider. */
	struct FMove { float At = 0.f, To = 0.f, Rate = 2.f; bool bSpring = false; };
	void Parts();
	UStaticMeshComponent* P(const TCHAR* Name) const;
	void Turn_(const TCHAR* Name, const FQuat& Q, const FVector& Shift = FVector::ZeroVector);
	void Lit(const TCHAR* Name, float Power);
	void Say(const TCHAR* Name, float Volume, float Pitch = 1.f, const FVector& At = FVector(-100, 0, 100)) const;
	FString Nearest(const FVector& From, const FVector& Dir, bool bInside, float Reach) const;
	void Pose(float Dt);
	void Lamps(float Dt);
	UAudioComponent* Keep(const TCHAR* Name, const FVector& At);

	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Tyre;
	UPROPERTY() TArray<TObjectPtr<USpotLightComponent>> Beam;
	UPROPERTY() TObjectPtr<UPointLightComponent> Dome;
	UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
	UPROPERTY() TMap<FName, TObjectPtr<UAudioComponent>> Loops;
	TMap<FName, FVector> Pivot;
	TMap<FName, FMove> Move;
	TWeakObjectPtr<AA9Walker> Coming;
	float ComeIn = -1.f, Roll[4] = { 0.f, 0.f, 0.f, 0.f }, Ride_[4] = { 0.f, 0.f, 0.f, 0.f }, Wipe = 0.f, Blink = 0.f, Crank = 0.f, Fan = 0.f, NeedleNow[5] = { -135.f, -60.f, -60.f, -60.f, -60.f }, Warm = 0.f, Pedal[3] = { 0.f, 0.f, 0.f };
	FVector2D Stick_ = FVector2D::ZeroVector;
	int32 Head = 0, WipeSpeed = 0, Signal = 0, WasGear = 2, Ground = 0, Stalled = 0;
	double SignalFrom = 0.0;
	bool bKey = true, bDome = false, bHandPull = true, bManual = false, bFoot = false, bTick = false, bRadio = false;
	int32 WantGear = 2;
};
