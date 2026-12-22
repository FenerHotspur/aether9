// A9CameraManager.h
// Oyuncunun kamera modları: COCKPIT, WINDOW, EXTERNAL, FREE LOOK, CINEMATIC.
//
//  - Kokpit her zaman pilotun kendi kamerasıdır; öteki kipler tek bir ACameraActor'ı paylaşır (dünya başına bir tane, birikmez).
//  - Kamera yalnızca görüşü değiştirir: araca kuvvet, dönüş ya da girdi yazmaz. Bakış girdisi okunur, uçuş girdisi pilotta kalır.
//  - CINEMATIC bir kip değil, geçerli görev anının Sequencer sekansıdır; bitince ya da atlanınca önceki kamera geri gelir.
//  - Gövdeye bağlı eski belgesel kameraları (UHullCameraDirectorComponent) F6 ile durur.
//
// CVar: a9.Kamera <ad>  a9.KameraTus 0-3  a9.KameraPad 0|1  a9.KameraHizi  a9.KameraMesafe 0-2  a9.KameraGecis 0|1

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9CameraManager.generated.h"

class AAstronautPawn;
class ACameraActor;
class APlayerController;
class ASpacecraftActor;

UENUM(BlueprintType)
enum class EA9CameraMode : uint8
{
	Cockpit,
	Window,
	External,
	FreeLook,
	Cinematic,
	/** Alt kademeye sabit: ayak tabanı, zemin ve toz. */
	Landing
};

UCLASS()
class AETHER9_API UA9CameraManager : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Kipi seçer. Kullanılamıyorsa (sekans oynuyor, Dünya'ya dönüş, menü) false. */
	bool SetMode(EA9CameraMode NewMode, bool bInstant = false);
	/** Kamera değiştirme tuşu: true ise istek burada karşılandı. */
	bool HandleCycleRequest();
	bool HandleCockpitRequest();

	UFUNCTION(BlueprintPure, Category = "Aether9|Camera")
	EA9CameraMode GetMode() const { return Mode; }
	bool IsAvailable(EA9CameraMode M) const;
	bool IsExterior() const { return Mode == EA9CameraMode::External || Mode == EA9CameraMode::FreeLook || Mode == EA9CameraMode::Landing; }
	/** Görüş hedefi bu yöneticinin kamerası mı? */
	bool OwnsView() const;
	bool IsBlending() const { return Blend < 1.f; }
	/** Son kip değişiminden bu yana geçen gerçek süre (etiket için). */
	float GetModeAge() const { return ModeAge; }
	static const TCHAR* ModeName(EA9CameraMode M);
	/** Şu anki görev anına uyan sekans; yoksa boş. */
	FString GetMissionSequence() const;

	/** Ön camın dört köşesi, araç yerelinde (cm): sol üst, sağ üst, sağ alt, sol alt. */
	static const FVector (&WindowCorners())[4];
	float GetDistanceM() const { return Distance * 0.01f; }
	static void DistanceLimits(EA9CameraMode M, float& OutMin, float& OutMax);
	FString DebugState() const;

private:
	struct FPov { FVector Loc = FVector::ZeroVector; FQuat Rot = FQuat::Identity; float Fov = 85.f; };

	bool Resolve();
	void ReadInput(float Dt);
	FPov Compute(EA9CameraMode M, float Dt);
	void KeepClear(FVector& Loc, const FVector& Focus, float Dt);
	void ResetOrbit();
	void Announce();
	void LeaveToPilot();

	TWeakObjectPtr<APlayerController> PC;
	TWeakObjectPtr<AAstronautPawn> Pilot;
	TWeakObjectPtr<ASpacecraftActor> Craft;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Rig;
	UPROPERTY(Transient) TArray<TObjectPtr<AActor>> Ignored;

	EA9CameraMode Mode = EA9CameraMode::Cockpit;
	EA9CameraMode From = EA9CameraMode::Cockpit;
	float Blend = 1.f;
	float ModeAge = 100.f;
	bool bCineCycled = false;
	bool bKeysFreed = false;

	FVector2D Look = FVector2D::ZeroVector;
	FVector2D WindowLook = FVector2D(0.0, -8.0);
	FVector2D LandingLook = FVector2D::ZeroVector;
	// Yörünge açıları: External araca göre, Free Look dünyaya göre.
	float Yaw = 28.f;
	float Pitch = -12.f;
	float Distance = 1700.f;
	float WantDistance = 1700.f;
	float FollowYaw = 0.f;
	float Swoop = 1.f;
	float Clear = 1.f;
	float Lift = 0.f;   // cm: zeminden kaçınma, süzülmüş
};
