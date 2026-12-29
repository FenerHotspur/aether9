// A9TwoWheel.h : yeni açık dünyada motosiklet ve bisiklet (sahibin isteği, 27 Aralık 2026 22:19 ve 22:21: evin önünde dursun, kullanılsın).
// Hareket eski oyundaki hesapların aynısıdır (A9MotoSim.h, A9BikeSim.h); burası onlara gerçek zemini ve engelleri okutur, modeli, elleri, gözü ve sesi uydurur.
#pragma once

#include "CoreMinimal.h"
#include "Expedition/A9BikeSim.h"
#include "Expedition/A9MotoSim.h"
#include "GameFramework/Pawn.h"
#include "Player/A9HandSubsystem.h"
#include "A9TwoWheel.generated.h"

class AA9Walker;
class UAudioComponent;
class UBoxComponent;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
class UPoseableMeshComponent;
class USpotLightComponent;
struct FInputActionValue;

UCLASS()
class AETHER9_API AA9TwoWheel : public APawn
{
	GENERATED_BODY()
public:
	int32 Knocks = 0;      // gidona gelen vuruş sayısı: sınama yazar
	AA9TwoWheel();
	virtual void OnConstruction(const FTransform& At) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
	virtual void PawnClientRestart() override;
	virtual FVector GetVelocity() const override;
	void Enter(AA9Walker* Who);
	bool Leave();
	void Put(const FTransform& T);
	void Arrive(AA9Walker* Who, const FTransform& At, double Pace);
	FString Report() const;
	FVector Born = FVector::ZeroVector;

	/** Açık: 1968 motosikleti. Kapalı: bisiklet. */
	UPROPERTY(EditAnywhere) bool bMotor = true;
	/** 1: sürücü çocuktur (gazeteci); gözü 24 cm alçaktadır, elleri küçüktür. Yalnız bisiklet. */
	float Child = 0.f;
	/** Yerinde durdurur (sahne değişirken). */
	void Halt() { M.U = 0.0; B.V = 0.0; }
	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Body;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Eye;

private:
	void Build();
	double Road(double X, double Y, int& Kind) const;
	bool Fits(const FVector& P) const;
	mutable double LastRoad = 0.0; mutable float LostSaid = 0.f;
	FString Blocker(const FVector& P) const; float Jam = 0.f, JamSaid = 0.f;
	void StepMoto(float Dt);
	void StepBike(float Dt);
	void Pose(float Dt);
	void Sound(float Dt);
	void Hands(float Brake);
	void Play(const TCHAR* Name, float Volume, float Pitch = 1.f) const;
	UAudioComponent* Loop(const TCHAR* Name);
	UStaticMeshComponent* Part(const TCHAR* Name, USceneComponent* On, const FVector& At);
	void OnGo(const FInputActionValue& V);
	void OnGoEnd(const FInputActionValue& V);
	void OnTurn(const FInputActionValue& V);
	void OnTurnEnd(const FInputActionValue& V);
	void OnRear(const FInputActionValue& V);
	void OnRun(const FInputActionValue& V);
	void OnLook(const FInputActionValue& V);
	void OnStick(const FInputActionValue& V);
	void OnLeave();
	void OnBell();      // bisikletin zili: H / Y
	float BellAt = 0.f;

	UPROPERTY() TObjectPtr<AA9Walker> Driver;
	UPROPERTY() TObjectPtr<UInputMappingContext> Keys;
	UPROPERTY() TArray<TObjectPtr<UInputAction>> Acts;
	UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Voice;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Parts;      // motosiklet: gövde, çatal, kızak, ön, salıncak, arka, marş, ayak, ibre;  bisiklet: kadro, çatal, ön, arka, krank, pedal, pedal, ibre
	UPROPERTY() TObjectPtr<UPoseableMeshComponent> Hand[2];
	UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Glove[2];
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Sleeves[4];      // sağ üst, sağ ön, sol üst, sol ön kol
	UPROPERTY() TObjectPtr<USpotLightComponent> Beam;
	FTransform Bones[2][FA9HandRig::Bones];

	A9Moto::FState M;
	A9Bike::FState B;
	float Go = 0.f, Stop = 0.f, Rear = 0.f, Turn = 0.f, Wrist = 0.f, Gas = 0.f, Squeeze = 0.f, Since = -1.f, LookYaw = 0.f, LookPitch = -13.f, Jolt = 0.f, Quiet = 0.f, Fall = 0.f, Needle = -135.f, Fov = 88.f, Head = 0.f, Lit = 0.f, Clock = 0.f;
	double Slide = 0.0;
	float Mix[16] = {};
	FVector2D Stick = FVector2D::ZeroVector;
	bool bRun = false, bParked = false;
	uint32 Steps = 0;
};
