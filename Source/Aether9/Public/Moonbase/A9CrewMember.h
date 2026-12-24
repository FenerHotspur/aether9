// A9CrewMember.h
// Üs mürettebatı: Mira (mühendis), Tomas (doktor), Ines (jeolog). Kurgu kişiler. Seviye, puan ve diyalog ağacı yoktur.
// Yürüyüş anahtar kare değildir: basan ayak yerde sabit kalır, havadaki ayak bir sonraki basış noktasına gider, bacaklar ters
// kinematikle çözülür. Bu yüzden ayak kaymaz; Ay'da uzun yolda sekerek koşar.
//
// Konsol: a9.Ekip durum | getir | yuru <ileri m> <sağ m> | el | is
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9CrewMember.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9CrewMember : public AActor
{
	GENERATED_BODY()

public:
	enum class EPose : uint8 { Stand, Work, Wave, Point, Tablet };

	AA9CrewMember();
	virtual void Tick(float DeltaSeconds) override;

	/** 0 Mira, 1 Tomas, 2 Ines. */
	void Begin(int32 InWho, const FVector& At, double InYaw);
	/** Test: başka yere koyar. */
	void Begin2(const FVector& At, double InYaw);
	int32 Who() const { return Index; }
	static const TCHAR* NameOf(int32 I);
	static const TCHAR* JobOf(int32 I);

	void GoTo(const FVector& Where, double FaceYaw);
	bool IsThere() const { return !bGoing; }
	void SetPose(EPose InPose) { Pose = InPose; }
	EPose GetPose() const { return Pose; }
	void WaveOnce() { WaveLeft = 2.6f; }
	/** Bu noktaya bakar (kask, sonra gövde). Sıfır vektör: önüne. */
	void LookAt(const FVector& Where) { Look = Where; }
	/** Yürürken içinden geçilmeyecek çemberler. */
	TArray<TPair<FVector, double>> KeepOut;
	/** Hava kilidinin döşemesi ve basamakları (yapının ekseninde, X = kapı yönü): görünürlük ışını bunları görmez. */
	void SetDeck(const FTransform& InDeck, double InDoor, double InFloor) { Deck = InDeck; DeckDoor = InDoor; DeckFloor = InFloor; bDeck = true; }
	FString DebugText() const;
	/** Ölçüm: basan ayağın en büyük kayması (cm). */
	double WorstSlide() const { return Slide; }

private:
	enum EPart : uint8 { Pelvis, Torso, Helmet, ArmL, ArmR, ForeL, ForeR, HandL, HandR, ThighL, ThighR, ShinL, ShinR, BootL, BootR, PartCount };
	struct FFoot { FVector Plant = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector, Now = FVector::ZeroVector, N = FVector::UpVector; double Yaw = 0.0, FromYaw = 0.0, ToYaw = 0.0, NowYaw = 0.0; float Pitch = 0.f; bool bDown = true; };

	bool GroundAt(const FVector& At, FVector& Out, FVector& N) const;
	FTransform Deck;
	double DeckDoor = 0.0, DeckFloor = 0.0;
	bool bDeck = false;
	void Steer(float Dt);
	void Feet(float Dt);
	void Body(float Dt);
	void Leg(int32 Side, const FTransform& Hips);
	void Arm(int32 Side, const FTransform& Chest, float Dt);
	FVector Rest(int32 Side, double AtYaw) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Prints;

	int32 Index = 0, PrintAt = 0;
	FVector P = FVector::ZeroVector, Goal = FVector::ZeroVector, Look = FVector::ZeroVector;
	double Yaw = 0.0, GoalYaw = 0.0, Speed = 0.0, Turn = 0.0;
	double Phase = 0.0;            // 0..1: iki adım
	double Lope = 0.0;             // 0 yürüyüş, 1 sekerek koşu
	bool bGoing = false, bStepping = false;
	float Clock = 0.f, WaveLeft = 0.f, Settle = 0.f;
	double HipZ = 0.0, Lift = 0.0, HeadYaw = 0.0, HeadPitch = 0.0, ChestYaw = 0.0, Lean = 0.0;
	double Slide = 0.0;
	FFoot F[2];
	EPose Pose = EPose::Stand;
	float ArmUp[2] = { 6.f, 6.f }, ArmOut[2] = { 13.f, 13.f }, Elbow[2] = { 34.f, 34.f };
};
