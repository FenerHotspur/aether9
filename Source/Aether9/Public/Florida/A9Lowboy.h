// A9Lowboy.h : Ağır Kurtarma'nın alçak dorsesi. Kendi ağırlığı olan ayrı fizik cismidir; çekiciye kral pimiyle, gerçek menteşeyle bağlanır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9Car.h"
#include "A9Lowboy.generated.h"

class AA9HeavyTruck;
class UPhysicsConstraintComponent;

UCLASS()
class AETHER9_API AA9Lowboy : public AA9Car
{
	GENERATED_BODY()
public:
	AA9Lowboy();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float Sim) override;
	virtual void Enter(AA9Walker* Who) override {}
	virtual bool Touch(AA9Walker* Who, const FVector& From, const FVector& Dir) override;
	virtual FString Report() const override;
	/** Deneme ve görev: ayak, hortum, pim, yuk. */
	bool Work(const FString& Name);
	/** Yük: kütle (kg) ve dorse ekseninde ağırlık merkezi (cm). Kütle 0: boş. */
	void Carry(double Kg, const FVector& At);
	bool Coupled() const { return Truck.IsValid(); }
	bool Hosed() const { return bHose; }
	bool LegsDown() const { return LegTo > 0.5f; }
	AA9HeavyTruck* Tractor() const { return Truck.Get(); }
	/** Zincirlerin gevşekliği 0..1 (görev bildirir): gevşek zincir her sarsıntıda şakırdar, sıkı zincir susar. */
	float Loose = 0.f;
	/** Görev kurulurken: dorse çekicinin tablasına oturmuş ve kilitli başlar. */
	void Couple(AA9HeavyTruck* T);

protected:
	virtual void Build() override;
	virtual FVector FootAt(int32 i) const override;
	virtual bool OwnCabin() const override { return true; }

private:
	void Join(AA9HeavyTruck* T);
	void Part_();
	void Weigh();
	void Say(const TCHAR* Name, float Volume, float Pitch, const FVector& At) const;
public:
	/** Pimin yeri (dünya, cm): geri yanaşan sürücü ve sınama oyuncusu buna bakar. */
	FVector Pin() const;
private:

	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Wheel;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Cargo;
	UPROPERTY() TObjectPtr<UBoxComponent> Neck;
	UPROPERTY() TObjectPtr<UPhysicsConstraintComponent> Hinge;
	TWeakObjectPtr<AA9HeavyTruck> Truck, Freed;
	TMap<FName, FVector> Pivot;
	double LoadKg = 0.0; FVector LoadAt = FVector::ZeroVector, Gap = FVector::ZeroVector;
	float TrailB = 0.f, TugKn = 0.f; double TugV = 0.0;
	float Leg = 1.f, LegTo = 1.f, Turned = 0.f, Rise[4] = { 0.f, 0.f, 0.f, 0.f }, Settle = -1.f, Click = 0.f, Away = 0.f;
	TMap<TWeakObjectPtr<AActor>, double> WasOff;
	/** Sarsıntı sesi: dorsenin dingil üstündeki hızının değişimi. */
	void Rattle(float Dt);
	FVector WasGo_ = FVector::ZeroVector, WasPush_ = FVector::ZeroVector; float Shake_ = 0.f, BoomIn = 0.f, LinkIn = 0.f, HeldBrake = 0.f;
	bool bHose = false, bHeld = false, bLoaded = false;
	/** Fizik iş parçacığına: fren 0..1, ayak yerde mi, toplam kütle. */
	std::atomic<double> WantBrake{ 1.0 }, WantLeg{ 1.0 }, WantMass{ 7600.0 };
};
