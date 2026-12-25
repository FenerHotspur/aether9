// A9ShadowRun.h
// SHADOWLINE-14, "Ebedî Gölge": karanlık kraterde kurtarma görevi. Kurallar A9Shadowline'da; burada yer, araç, direkler, sonda ve seçimler var.
// Kendi yerinde kurulur (harita değişmez). Saat üssün saatidir: gerçek 1 dakika = 1 saat. Belge: Documentation/SHADOWLINE_14.md
// Konsol: a9.Golge ac | git <x m> <y m> <yön> | bak <yaw> <pitch> | sur <gaz> <direksiyon> | direk | al <1 kayıt 2 karot> | far <0|1> | isit <0|1> | pil <0-1> | durum | cik
#pragma once

#include "CoreMinimal.h"
#include "Defense/A9Shadowline.h"
#include "GameFramework/Actor.h"
#include "A9ShadowRun.generated.h"

class ACameraActor;
class UA9BaseBoardWidget;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class USpotLightComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9ShadowRun : public AActor
{
	GENERATED_BODY()

public:
	AA9ShadowRun();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	static AA9ShadowRun* Open(UWorld* World);
	static bool Ready();
	void Leave();
	FString Debug(const TArray<FString>& Args);

private:
	void Keys(float Dt);
	void Drive(float Dt);
	void Signal();
	void Show(float Dt);
	void Words();
	void Finish(bool bWalked);
	void Say(const TCHAR* Line, bool bUrgent = true) const;
	void Tell(const FString& Text, float Seconds) { Said = Text; SaidFor = Seconds; }
	void Sound(const TCHAR* File, float Volume, float InPitch) const;
	bool Floor(double X, double Y, double& Z, FVector* N = nullptr) const;
	bool Clear(const FVector& A, const FVector& B) const;
	FVector Mast(int32 I) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Land;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Sky;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Probe;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Wheel;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Masts;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Blink;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Rocks;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Tracks;
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> Lamp;
	UPROPERTY(Transient) TObjectPtr<class UPointLightComponent> Dash;
	UPROPERTY(Transient) TObjectPtr<class UDirectionalLightComponent> Rim;
	float SunNow = 1.f;
	TArray<TWeakObjectPtr<class ULightComponentBase>> Skies;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Motor;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	TWeakObjectPtr<AActor> Before;

	A9Shadow::FHeat Heat;
	FVector At = FVector::ZeroVector, Up = FVector::UpVector;            // cm, yerel
	FQuat Tilt = FQuat::Identity;
	double Heading = 0.0, Speed = 0.0, Steer = 0.0, Rolled = 0.0, Dug = 0.0, Path = 0.0, TrackLeft = 0.0, Dark = 0.0, Flat = 0.0, Spun = 0.0;
	FString Said;
	float LookYaw = 0.f, LookPitch = -6.f, Clock = 0.f, SaidFor = 0.f, Beat = 0.f, Check = 0.f, Gas = 0.f, Wheels = 0.f, TestGas = 0.f, TestWheels = 0.f, Closing = -1.f;
	int32 Left = 3, Load = 0;             // Load: 1 kayıt, 2 buz karotu
	bool bOpen = false, bLamp = true, bWarm = false, bLink = true, bWasLink = true, bSun = true, bKey = false, bSunSaid = false, bThin = false, bTest = false;
};
