// A9DroneFlight.h
// Uzaktan uçuş: araç, kamera, telsiz, görev noktaları. Kurallar A9DroneSim'de; ekran UA9DroneHud'da.
// Test: a9.Drone ay|mars | durum | bak <yaw> <gimbal> <zoom> | kip <0-3> | it <x> <y> <z> <sn> | kalk | ev | dis | nokta | yol | cek | gunes <yük> <yön> <toz> | git <x> <y> <agl> | kapat
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Drone/A9DroneRecord.h"
#include "Drone/A9DroneSim.h"
#include "GameFramework/Actor.h"
#include "A9DroneFlight.generated.h"

class AA9MarsGround;
class ACameraActor;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9DroneHud : public UUserWidget
{
	GENERATED_BODY()
public:
	TWeakObjectPtr<class AA9DroneFlight> Of;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }
protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API AA9DroneFlight : public AActor
{
	GENERATED_BODY()

public:
	AA9DroneFlight();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** Which: filodaki sıra. HomeCm: kalkış yeri (Ay); Mars'ta araç kendi alanını kurar. */
	static AA9DroneFlight* Open(UWorld* World, int32 Which, const FVector& HomeCm);
	void Close();
	bool IsOpen() const { return bOpen; }
	FString Debug(const TArray<FString>& Args);

	// ---- ekran okur ----
	const A9Drone::FSpec& Spec() const { return A9Drone::Fleet()[Kind]; }
	const A9Drone::FState& State() const { return S; }
	const A9Drone::FAir& Air() const { return Sky; }
	struct FGoal { const TCHAR* Name; FVector At; A9Drone::ECam Cam; double Range; };
	const TArray<FGoal>& Goals() const { return Aims; }
	bool Seen(int32 k) const;
	int32 ShotsLeft() const { return FMath::Max(0, Spec().Shots - Taken); }
	double Zoom() const { return ZoomNow; }
	double Fov() const;
	double Gimbal() const { return Look; }
	A9Drone::ECam Cam() const { return Mode; }
	double Skin() const { return AimC; }
	double Range() const { return AimM; }
	double Delay() const { return EarthS; }
	bool Outside() const { return bOutside; }
	float Flash() const { return Shutter; }
	const FString& Note() const { return Said; }
	bool Project(const FVector& World, FVector2D& Out) const;
	FVector ToCm(const FVector& M) const { return Origin + M * 100.0; }

private:
	bool Setup(int32 Which, const FVector& HomeCm);
	void Keys(float Dt, A9Drone::FInput& In);
	void Pose(float Dt);
	void Shoot();
	void Aim();
	double GroundAt(const FVector& M) const;
	void Tell(const FString& T, float Seconds) { Said = T; SaidLeft = Seconds; }
	void Sound(const TCHAR* Path, float Volume, float Pitch = 1.f) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Eyeball;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rotor[2];
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Skins;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Lens;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9DroneHud> Hud;
	UPROPERTY(Transient) TObjectPtr<AA9MarsGround> Mars;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Motor;
	TWeakObjectPtr<AActor> Before;
	TWeakObjectPtr<AActor> Suit;
	int32 Kind = 0;
	A9Drone::FState S;
	A9Drone::FAir Sky;
	TArray<FGoal> Aims;
	FVector Origin = FVector::ZeroVector, SunL = FVector::UpVector, KnobP = FVector::ZeroVector;
	A9Drone::ECam Mode = A9Drone::ECam::Optical;
	double Look = -12.0, ZoomNow = 1.0, ZoomWant = 1.0, Spin = 0.0, AimM = -1.0, AimC = 0.0, EarthS = 1.3, Gust = 0.0, Tag = 0.0;
	int32 Taken = 0;
	bool bOpen = false, bOutside = false, bWasUp = false;
	float Shutter = 0.f, SaidLeft = 0.f, Since = 0.f, TestLeft = 0.f;
	FVector TestGo = FVector::ZeroVector;
	uint8 TestKey = 0;
	FString Said;
};
