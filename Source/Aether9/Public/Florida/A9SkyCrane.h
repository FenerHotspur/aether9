// A9SkyCrane.h : ağır yük helikopteri (S-64 sınıfı, kurgusal işaretlerle). Uçuş A9SkySim.h; kancadaki yük gerçek halatla sarkar ve helikopteri çeker. İki koltuk: pilot ve arkaya bakan yük sorumlusu.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9Car.h"
#include "Florida/A9SkySim.h"
#include "A9SkyCrane.generated.h"

class AA9Cargo;

UCLASS()
class AETHER9_API AA9SkyCrane : public AA9Car
{
	GENERATED_BODY()
public:
	AA9SkyCrane();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float Sim) override {}
	virtual void Enter(AA9Walker* Who) override;
	virtual FString Report() const override;

	/** Havada başlat: yer (m, tekerlerin altı), yön (derece), ileri hız (m/sn). */
	void Launch(const FVector& Metres, double YawDeg, double Speed, double Cable);
	/** Kendiliğinden uçuş: hedefin üstüne gider, orada asılı kalır. Yaw < -900: gittiği yöne bakar. */
	void Fly(const FVector& Metres, double Fast, double YawDeg = -999.0) { Goal = Metres; GoalFast = Fast; GoalYaw = YawDeg; bAuto = true; }
	void Free() { bAuto = false; }
	bool Flying() const { return bAuto; }
	/** 0 pilot, 1 arkaya bakan yük sorumlusu. */
	void Chair(int32 To);
	/** Görev el değiştirirken: oyuncu havadaki helikopteri bırakır, uçuş kendi kendine sürer. */
	AA9Walker* HandOver();
	int32 Chair() const { return Place; }
	bool Hold(AA9Cargo* Load, double Cable);
	bool Drop();
	void Reel(double To) { ReelTo = To; }
	AA9Cargo* Load_() const { return Held.Get(); }
	bool Rested() const { return bRested; }
	/** Yere yakın kılavuz: yükün yatay hızını istenene yaklaştırır, en çok 2,5 m/s2. */
	void Guide(const FVector2D& Want, float Dt) { const FVector2D D = (Want - FVector2D(V)) * FMath::Min(5.0 * Dt, 1.0); const FVector2D C = D.GetClampedToMaxSize(2.5 * Dt); V.X += C.X; V.Y += C.Y; }
	FVector Where() const { return FVector(S.X, -S.Y, S.Z); }
	FVector Speed() const { return FVector(S.U, -S.V, S.W); }
	/** Kancanın yatay salınımı, m. */
	double Sway() const;
	double RopeTons() const { return Tension / 9810.0; }
	const A9Sky64::FState& State() const { return S; }

protected:
	virtual void Build() override;
	virtual bool OwnCabin() const override { return true; }
	virtual bool OwnRattle() const override { return true; }
	virtual bool Grab() override;
	virtual void Sound(float Dt) override;
	virtual void Cabin(float Dt) override {}
	virtual void OnHorn() override { Chair(1 - Place); }
	virtual void OnClutch(const FInputActionValue& V) override;
	virtual float OpenCab() override { return 0.45f; }

private:
	float LeanNow = 0.f;      // yük sorumlusu cama ne kadar uzandı, 0-1
	struct FHands { double Lift = 0.0, Fore = 0.0, Side = 0.0, Turn = 0.0, Winch = 0.0; };
	FHands Read() const;
	void Pilot(FHands& H) const;
	void Move(double Dt, const FHands& H);
	void Show(float Dt);
	void Dials(float Dt);
	FTransform Pose() const;
	double Floor(const FVector& At, double From, AActor** Who = nullptr) const;
	UAudioComponent* Keep(const TCHAR* Name, const FVector& At, float Near, float Far);
	void Say(const TCHAR* Name, float Volume, float Pitch, const FVector& World) const;

	A9Sky64::FState S;
	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY() TMap<FName, TObjectPtr<UAudioComponent>> Loops;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Sling;
	TMap<FName, FVector> Pivot, Face; TMap<FName, float> Now;
	TWeakObjectPtr<AA9Cargo> Held;
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector, Goal = FVector::ZeroVector, Was = FVector::ZeroVector;      // kanca bloğu ve hedef, dünya, m
	double Cable = 4.0, CableV = 0.0, ReelTo = -1.0, Tension = 0.0, LoadYaw = 0.0, LoadYawV = 0.0, GoalFast = 20.0, GoalYaw = -999.0, Fan = 0.0, Tail = 0.0, Drum = 0.0, WheelsAt = 0.0;
	TMap<FName, FVector> CardAt;
	int32 Place = 0; bool bAuto = false, bRested = false, bPosed = false, bReel = false; float TellIn = 0.f, Gust = 0.f, Flick = 0.f, Idle = 9.f;
	FHands Last;
	double FeltRope = 0.0;
};
