// A9CometRun.h
// Kuyruklu yıldıza konuş: insansız iniş aracı, 1 km yarıçaplı "Nivis" üstüne yavaşça düşer. Yerçekimi Dünya'nınkinin yetmiş binde biridir; sert değen araç geri zıplar.
// Uzaktan kumanda masasından açılır. Konsol: a9.Kuyruk ac | git <x> <y> <z m> | hiz <x> <y> <z m/s> | it <x> <y> <z> | zipkin | yap <1-5> | bak <yaw> <pitch> | hizli <kat> | durum | cik
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9CometRun.generated.h"

class ACameraActor;
class UA9BaseBoardWidget;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

namespace A9Comet
{
	constexpr double Radius = 1000.0, Density = 530.0, Gas = 0.35, Battery = 900.0;       // m, kg/m3, m/s, Wh
	enum class EGround : uint8 { Dust, Crust, Ice };
	/** Ayakların yutamadığı hız payı. */
	AETHER9_API double Rebound(EGround G);
	/** Zıpkın yalnız sert yüzeyde tutar. */
	AETHER9_API bool Holds(EGround G);
	AETHER9_API FVector Pull(const FVector& P);            // m/s2; cismin merkezi (0,0,-Radius)
	/** Alet: 0 resim, 1 gaz, 2 matkap, 3 radar, 4 gönder. Wh. */
	AETHER9_API double Cost(int32 Tool);
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API AA9CometRun : public AActor
{
	GENERATED_BODY()

public:
	AA9CometRun();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	static AA9CometRun* Open(UWorld* World);
	static bool Ready();
	void Leave();
	FString Debug(const TArray<FString>& Args);

private:
	void Keys(float Dt);
	void Fly(double Dt);
	void Touchdown(const FVector& N, A9Comet::EGround G);
	void Settle(bool bHeld);
	void Do(int32 Tool);
	void Show();
	void Strew();
	void Words(float Dt);
	bool Below(const FVector& P, double& High, FVector& N) const;
	A9Comet::EGround Kind(const FVector& P, const FVector& N) const;
	void Say(const TCHAR* Line) const;
	void Sound(const TCHAR* File, float Volume, float InPitch) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Land;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Sky;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Craft;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Rocks;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Jet;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	TWeakObjectPtr<AActor> Before;

	FVector P = FVector(-420.0, -120.0, 1500.0), V = FVector(0.10, 0.045, -0.30), Push = FVector::ZeroVector, TestPush = FVector::ZeroVector;   // m, m/s
	FQuat Turned = FQuat::Identity;
	TArray<FString> Told;
	FString Said;
	double GasLeft = A9Comet::Gas, Wh = A9Comet::Battery, Mission = 0.0, High = 1500.0, Rate = 60.0, TestRate = 0.0;
	float LookYaw = 20.f, LookPitch = -76.f, Clock = 0.f, SaidFor = 0.f, Beat = 0.f, Working = 0.f, Closing = -1.f, TestFor = 0.f;
	int32 Bounces = 0, Done = 0, Pick = 0;
	bool bOpen = false, bRest = false, bHeld = false, bFired = false, bLit = false, bSunUsed = false, bStrewn = false;
};
