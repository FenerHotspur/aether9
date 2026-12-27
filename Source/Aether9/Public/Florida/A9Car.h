// A9Car.h : yeni açık dünyanın aracı. Gövde gerçek fizik cismidir; dört teker yaylıdır ve zemini ışınla arar. Motor, vites ve lastik sayıları eski araç tablosundan gelir (A9Base::RideData).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include <atomic>
#include "A9Car.generated.h"

class AA9Walker;
class UAudioComponent;
class UBoxComponent;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
struct FInputActionValue;

struct FA9RideData
{
	FString Mesh;
	double Base = 2.7, Mass = 1800.0, Power = 75000.0, Pull[4] = { 5200.0, 5600.0, 3600.0, 2200.0 }, Drag = 0.9, Grip = 4.5, Lock = 32.0, Nose = 0.6, Tail = 3.5, Half = 0.9, Shift = 1.0, Gearing = 1.0, Low = 600.0, High = 3800.0;
	FVector Eye = FVector(-0.6, 0.42, 1.66);
	int32 Motor = 0;
	bool bAir = false;
	double Door = 1.0;
	// Kabin: eski tablonun parçaları ve yerleri (sağ elli, metre).
	FString Cab[3];
	FVector CabAt[3] = { FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector }, DialAt[5];
	int32 Dial[5] = {};
	float DialSize[5] = {}, Sweep[5] = { 1.f, 1.f, 1.f, 1.f, 1.f };
	double Rake = 0.0, Dash = 0.0, Top = 80.0;
};
namespace A9Base { bool RideData(int32 Which, FA9RideData& Out); }

UCLASS()
class AETHER9_API AA9Car : public APawn
{
	GENERATED_BODY()
public:
	AA9Car();
	virtual void OnConstruction(const FTransform& At) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float Sim) override;
	virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
	virtual void PawnClientRestart() override;
	void Enter(AA9Walker* Who);
	bool Leave();
	FString Report() const;
	/** Haritadaki ilk yeri: kaydın anahtarı. */
	FVector Born = FVector::ZeroVector;

	/** Eski araç tablosundaki sıra: 0 minibüs, 3 kamyonet, 8 MAY. */
	UPROPERTY(EditAnywhere) int32 Ride = 3;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Body;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Skin;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Eye;

private:
	void Build();
	void OnDrive(const FInputActionValue& V);
	void OnDriveEnd(const FInputActionValue& V);
	void OnTurn(const FInputActionValue& V);
	void OnTurnEnd(const FInputActionValue& V);
	void OnHand(const FInputActionValue& V);
	void OnLook(const FInputActionValue& V);
	void OnStick(const FInputActionValue& V);
	void OnLeave();
	void Sound(float Dt);
	void Cabin(float Dt);
	void Leaves(float Dt);
	void OnHorn();
	void Play(const TCHAR* Name, float Volume, float Pitch = 1.f) const;
	UAudioComponent* Loop(const FString& Name);

	FA9RideData R;
	bool bReady = false;
	UPROPERTY() TObjectPtr<AA9Walker> Driver;
	UPROPERTY() TObjectPtr<UInputMappingContext> Keys;
	UPROPERTY() TArray<TObjectPtr<UInputAction>> Acts;
	UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Motor;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Cab;      // kabin, direksiyon, vites, beş ibre: yalnız içerideyken
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Leaf;     // MAY: iki kapı, iki kaput kapağı
	float DoorNow = 0.f, DoorWant = 0.f, DoorSpeed = 0.f, EnterIn = -1.f, ShutIn = -1.f, Needle[5] = { -135.f, -60.f, -60.f, -60.f, -60.f }, Heat = 0.f;
	FVector2D Lever = FVector2D::ZeroVector;
	TWeakObjectPtr<AA9Walker> Waiting;
	bool bBraked = false;
	bool bWasIn = false, bAnchor = false; FVector Anchor = FVector::ZeroVector;      // el freni ve park yeri
	float Gas = 0.f, Turn = 0.f, Since = -1.f, Load = 0.f, LookYaw = 0.f, LookPitch = -4.f;
	FVector2D Stick = FVector2D::ZeroVector;

	// Oyun iş parçacığı zemini arar, fizik iş parçacığı kuvveti hesaplar.
	struct FGround { FVector P = FVector::ZeroVector, N = FVector::UpVector; bool bHit = false; };
	struct FOrder { FGround G[4]; float Gas = 0.f, Turn = 0.f; bool bHand = true, bOn = false; };
	FCriticalSection Gate;
	FOrder Order;
	double Steer = 0.0;
	std::atomic<double> SeenV{ 0.0 }, SeenRpm{ 0.0 }, SeenSteer{ 0.0 };
	std::atomic<int32> SeenGear{ 1 }, SeenDown{ 0 };
	int32 Gear = 1;
	double Cut = 0.0;
};
