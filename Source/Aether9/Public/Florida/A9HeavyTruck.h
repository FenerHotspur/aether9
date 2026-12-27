// A9HeavyTruck.h : Ağır Kurtarma'nın çekicisi. Motor Pool 08'in takımı üstüne giyer (sahibin izni, 28 Aralık 2026 01:11); kendi motoru, on vitesi, havası ve suyu vardır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9MotorPool08.h"
#include "A9HeavyTruck.generated.h"

UCLASS()
class AETHER9_API AA9HeavyTruck : public AA9MotorPool08
{
	GENERATED_BODY()
public:
	AA9HeavyTruck() { Ride = 3; }
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual bool Work(const FString& Name) override;
	virtual FString Report() const override;
	/** Suyun kaçağı, 0 sağlam 1 boş: arıza sahnesi ve deneme. */
	double Leak = 0.0;
	double WaterC() const { return Water; }
	double AirPsi() const { return Air; }

protected:
	virtual void Fit() override;
	virtual FVector2D SlotOf(int32 G) const override;
	virtual void Pose(float Dt) override;
	virtual void Cabin(float Dt) override;
	virtual void Sound(float Dt) override;
	virtual void OnHorn() override;

private:
	/** Hava (psi), su (C), motor suyu miktarı (0..1). */
	double Air = 82.0, Water = 32.0, Coolant = 1.0, Outside = 29.0;
	bool bPump = true, bHeater = false, bPanel = false, bWasHand = true, bFastIdle = false;
	float Aux = 1.f, Own[4] = { -135.f, -60.f, -60.f, -60.f }, Held = 0.f, Oil = 32.f;
	int32 AuxWas = 0;
	UPROPERTY() TObjectPtr<UBoxComponent> CabBox;
};
