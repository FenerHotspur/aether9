// A9HeavyTruck.h : Ağır Kurtarma'nın çekicisi. Motor Pool 08'in takımı üstüne giyer (sahibin izni, 28 Aralık 2026 01:11); kendi motoru, on vitesi, havası ve suyu vardır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9MotorPool08.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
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
	float FanV = 0.f, FanA = 0.f;
	double WaterC() const { return Water; }
	double AirPsi() const { return Air; }
	/** Motor çalışma sıcaklığında başlar. */
	void Warmed(double C) { Water = C; Oil = static_cast<float>(C * 0.9); Air = 112.0; }
	/** Isınıp duran motor: su soğumadan anahtar iş görmez. */
	void Seize(bool b);
	/** Telsizin mikrofonu elde mi. */
	bool OnRadio() const { const FMove* M = Move.Find(TEXT("Telsiz_El")); return M && M->To > 0.5f; }
	/** Beşinci tekerin tablası, dünya ölçüsünde cm; aracın gövdesi ve frene basılan miktar. */
	FVector Plate() const { return Skin->GetComponentTransform().TransformPosition(FVector(-420.0, 0.0, 128.5)); }
	UPrimitiveComponent* Frame() const { return Body; }
	float Brake() const { return Pedal[1]; }
	bool Parked() const { return bHandPull; }
	double Pace() const { return SeenV.load(); }
	/** Son kornadan bu yana geçen süre, sn: hayvanlar ve insanlar duyar. */
	float HornAgo() const { return Horned; }
	FQuat Heading() const { return Skin->GetComponentQuat(); }
	bool BeamsOn() const { return Head > 0; }
	int32 Turning() const { return Signal != 0 && Blink < 0.5f ? Signal : 0; }
	void Hitch(AActor* Trailer) { Mate = Trailer; TugNow = 0.f; }
	/** Beşinci tekerde pimin çektiği ya da ittiği kuvvet, kN: dorse her karede söyler. */
	void Tugged(float Kn) { TugNow = Kn; }
	void TakeAir(double Psi) { Air = FMath::Max(Air - Psi, 0.0); }

protected:
	virtual void Fit() override;
	virtual FVector2D SlotOf(int32 G) const override;
	virtual void Pose(float Dt) override;
	virtual void Cabin(float Dt) override;
	virtual void Sound(float Dt) override;
	virtual bool OwnRattle() const override { return true; }
	virtual A9Haptic::EMachine Machine_() const override { return A9Haptic::Truck; }
	virtual void Feels(A9Haptic::FTelemetry& T) override;
	virtual void OnHorn() override;

private:
	float TugNow = 0.f;
	/** Hava (psi), su (C), motor suyu miktarı (0..1). */
	double Air = 82.0, Water = 32.0, Coolant = 1.0, Outside = 29.0;
	bool bSeized = false, bPump = true, bHeater = false, bPanel = false, bWasHand = true, bFastIdle = false;
	float Aux = 1.f, Own[4] = { -135.f, -60.f, -60.f, -60.f }, Held = 0.f, Oil = 32.f;
	int32 AuxWas = 0;
	/** Mekanik sesler (sahip, 28 Aralık 16:10): her biri kendi parçasının işinden doğar. */
	void Machine(float Dt);
	void Run_(const TCHAR* Name, const FVector& At, float Volume, float Pitch);
	TMap<FName, bool> Hushed;
	float Horned = 99.f, Squash = 0.f, Lean = 0.f, FootWas = 0.f, ClutchWas = 0.f, SteerWas = 0.f, Cooling = 0.f, SlipIn = 0.f, BlowIn = 0.f, Crept = 0.f; int32 Torque = 0, Thrust = 0; bool bSqueal = false; double Surge = 0.0;
	/** Kabinin sarsıntısı: koltuğun yerindeki hız ve ivme (m/s, m/s2). */
	FVector WasV = FVector::ZeroVector, WasA = FVector::ZeroVector; float Shake = 0.f, Quiet = 0.f;
	UPROPERTY() TObjectPtr<UBoxComponent> CabBox;
};
