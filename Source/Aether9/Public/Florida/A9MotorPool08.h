// A9MotorPool08.h : sahibin kamyoneti. Bütün parçalar gerçek menteşesinde ayrı modeldir; her kol, düğme ve kapak işini yapar. Sürüş AA9Car'ın fiziğidir, aktarması gerçek kavrama ve dört ileri düz vitestir.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9Car.h"
#include "A9MotorPool08.generated.h"

class USpotLightComponent;
class UPointLightComponent;

/** Elin uzandığı yer: parça, aracın ekseninde nokta (cm), içeriden mi, yarıçap. */
struct FA9Grip { FString Name; FVector At = FVector::ZeroVector; bool bIn = true; float Size = 4.f; };
/** Bir teker: model, yer (cm), hangi dayanma noktasıyla iner kalkar (0-3), döner mi, ters mi. */
struct FA9Tyre { FString Mesh; double X = 0.0, Y = 0.0; int32 Foot = 0; bool bSteer = false, bFlip = false; };
/** Bir aracın takımı: aynı kod başka araca giydirilir (sahibin izni, 28 Aralık 2026 01:11). Varsayılan: Motor Pool 08. */
struct FA9Kit
{
	FString Root = TEXT("/Game/Florida/Kamyonet/"), Tag = TEXT("MP"), Json = TEXT("A9_MP08.json");
	TArray<FA9Grip> Grips;
	TArray<FA9Tyre> Tyres;
	double TyreR = 34.6, Wheel = 13.0, DialTop = 100.0, DoorOpen = 64.0, Tall = 1.70, Low = 0.36, ComBack = 0.43, ComUp = 0.60;
	FVector Column = FVector(-0.788, 0.0, 0.616), Glass = FVector(1.0, 0.0, 0.565), Drop = FVector(0.0, 6.5, -36.5), Seat = FVector(-110, -30, 100), Engine = FVector(-10, 0, 70), Door = FVector(-150, -98, 109);
	FVector Beam = FVector(70, 73, 69), Dome = FVector(-125, 0, 156), Glow = FVector(-98, -42, 105);
	float LoopAt[4] = { 580.f, 1200.f, 2100.f, 3300.f }, Reach = 130.f, Power = 180000.f;
};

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
	virtual bool Work(const FString& Name);
	/** Deneme konsolu (a9.Mp08, a9.Cekici). */
	static void TryOut(const TArray<FString>& A, UWorld* W, const TCHAR* Tag);
	const FString& KitTag() const { return Kit.Tag; }

protected:
	virtual void Build() override;
	virtual bool OwnCabin() const override { return true; }
	virtual bool Grab() override;
	virtual void Cabin(float Dt) override;
	virtual void Sound(float Dt) override;
	virtual float OpenCab() override { return CabOpen; }
	virtual void Rolling() override;
	float CabOpen = 0.25f;
	virtual void OnHorn() override;
	virtual void OnGearUp() override;
	virtual void OnGearDown() override;
	virtual void OnClutch(const FInputActionValue& V) override;

protected:
	FA9Kit Kit;
	virtual void Fit();
	/** Vites kolunun o vitesteki duruşu, derece. */
	virtual FVector2D SlotOf(int32 G) const;
	/** Açılıp kapanan parça: At 0..1 arası gider. */
	struct FMove { float At = 0.f, To = 0.f, Rate = 2.f; bool bSpring = false; };
	void Parts();
	UStaticMeshComponent* P(const TCHAR* Name) const;
	void Turn_(const TCHAR* Name, const FQuat& Q, const FVector& Shift = FVector::ZeroVector);
	void Lit(const TCHAR* Name, float Power);
	void Say(const TCHAR* Name, float Volume, float Pitch = 1.f, const FVector& At = FVector(-100, 0, 100)) const;
	FString Nearest(const FVector& From, const FVector& Dir, bool bInside, float Reach) const;
	virtual void Pose(float Dt);
	void Lamps(float Dt);
	UAudioComponent* Keep(const TCHAR* Name, const FVector& At);
	void Tune(int32 Way);
public:
	bool RadioOn() const { return bRadio && bKey; }
protected:
	void RadioTick(float Dt);
	UPROPERTY() TObjectPtr<class UA9MediaSet> Radio;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> DialNeedle;
	UPROPERTY() TObjectPtr<UPointLightComponent> DialLamp;
	int32 RadioStep = 0; float Cranking = 0.f;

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
