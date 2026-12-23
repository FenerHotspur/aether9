// A9GymRoom.h
// Spor odası: Mars gemisinde ve Ay üssünde aynı oda. Üç alet oynanır; yapılan süre sağlık kaydına gider.
// Kurallar A9Gym'de (sınanır), oda ve kamera burada. Konsol: a9.Spor gemi | us | alet <0-2> | oto <0|1> | durum | cik
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9GymRoom.generated.h"

class ACameraActor;
class UA9BaseBoardWidget;
class UStaticMeshComponent;

namespace A9Gym
{
	enum class EGear : uint8 { Resistance, Treadmill, Bicycle };
	/** Odadaki saat gerçek zamandan bu kadar hızlı akar: bir buçuk saatlik çalışma dört buçuk dakikada. */
	constexpr float Fast = 20.f;
	constexpr float MostHours = 2.5f;

	struct FInput { bool bPush = false, bEase = false, bLeft = false, bRight = false; };
	struct FState
	{
		EGear Gear = EGear::Resistance;
		float Load = 60.f;           // direnç: barda hissedilen kg; bant: km/sa; bisiklet: watt
		float Pulse = 62.f, Minutes = 0.f, Quality = 0.f;
		float Bar = 0.f, BarV = 0.f; // 0 aşağıda .. 1 yukarıda
		int32 Reps = 0, Dropped = 0;
		float Lowering = 0.f; bool bTop = false;
		float Belt = 0.f, StepAge = 9.f; int32 Foot = 0, Steps = 0, Missed = 0;
		float Crank = 0.f, Cadence = 0.f;
	};
	/** Alete göre başlangıç yükü ve sınırları. */
	AETHER9_API void Mount(FState& S, EGear G, float Fitness);
	AETHER9_API void Change(FState& S, int32 Way);
	/** Body: taşınan ağırlık (kg). Gravity: g. Fitness: kondisyon kaybı, yüzde. */
	AETHER9_API void Advance(FState& S, const FInput& In, float Dt, float Age, float Fitness);
	AETHER9_API float MaxPulse(float Age);
	AETHER9_API const TCHAR* Hint(const FState& S);
	/** Bantta adım arası, saniye. */
	AETHER9_API float StepEvery(float KmH);
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API AA9GymRoom : public AActor
{
	GENERATED_BODY()

public:
	AA9GymRoom();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** Oda oyuncunun dünyasından uzakta kurulur; kapıdan geçiş kısa bir kararmadır. */
	static AA9GymRoom* Open(UWorld* World, bool bShip);
	void Leave();
	FString Debug(const TArray<FString>& Args);

private:
	void Keys(float Dt);
	void Pose(float Dt);
	void Credit();
	void Sound(const TCHAR* Path, float Volume, float Pitch) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Room;       // kabuk, eşya, bar, krank
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Air;
	TWeakObjectPtr<AActor> Before;
	A9Gym::FState S;
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f, Sway = 0.f, Paid = 0.f;
	int32 Spot = 1;
	bool bShip = false, bOpen = false, bOn = false, bAuto = false, bFixed = false;
};
