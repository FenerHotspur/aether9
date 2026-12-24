// A9CabinSubsystem.h
// Kabin ayrıntıları: mevcut kokpitin üstüne konan ek model (etiketler, bağlantılar, kablolar, LPD ölçeği), rafta duran kask ve
// yalnız güneş ışığında görünen toz tanecikleri. Kokpit modelleri, ölçüler, uçuş ve girdiler değişmez.
//
// CVar: a9.Kabin 0|1   a9.KabinToz 0..2     Konsol: a9.KabinDurum

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9CabinSubsystem.generated.h"

class AStaticMeshActor;
class UAudioComponent;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UStaticMeshComponent;
class USoundBase;

UCLASS()
class AETHER9_API UA9CabinSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }

	/** Kokpit v3 çerçevesi (cm, +X ileri, +Y sağ, +Z yukarı) -> dünya. */
	FTransform GetFrame() const;
	bool IsBuilt() const { return Holder != nullptr && Anchor.IsValid(); }
	FVector GetSunDirection() const { return SunDir; }
	float GetSunLux() const { return SunLux * SunScale; }
	/** Dünya'da şafak: güneşin kendisi kısılınca kabindeki hesap da kısılır. */
	void SetSunScale(float K) { SunScale = K; }
	/** Bu noktadan güneşe giden ışın pencerelerden birinden geçiyor mu? */
	bool SunReaches(const FVector& World) const;
	static bool RayThroughWindow(const FVector& Local, const FVector& LocalDir);
	/** Vizörün çekimlerini raftaki kaskın altın camına da verir. */
	void SetReflection(const UMaterialInstanceDynamic* Source);
	FString DebugState() const;

private:
	struct FMote { FVector Pos; FVector Vel; float Size; float Phase; float Lit; };

	bool Build();
	void TickMotes(float Dt, bool bShow);
	void TickSound(float Dt, bool bPlay, bool bInside);
	void FindSun();
	/** Pencereden giren güneşin düştüğü yerden kabine seken ışık (gölgesiz, tek sekme; Lumen kullanılmaz). */
	void TickBounce(float Dt, bool bOn);

	TWeakObjectPtr<USceneComponent> Anchor;
	UPROPERTY(Transient) TObjectPtr<AActor> Holder;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Extra;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shelf;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HelmetShell;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HelmetVisor;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Motes;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> VisorMID;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> SuitAir;
	UPROPERTY(Transient) TObjectPtr<USoundBase> RcsSounds[3];
	UPROPERTY(Transient) TObjectPtr<USoundBase> CreakSounds[3];
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> Bounce[3];
	float BounceLm[3] = {};
	float SunLux = 0.f, SunScale = 1.f;
	float AirLevel = 0.f;
	float LastRcs = 0.f, RcsTired = 0.f;
	float RcsWait = 0.f;
	float CreakWait = 20.f;
	int32 RcsCount = 0;
	TArray<FMote> Dust;
	TArray<FTransform> Scratch;
	FVector SunDir = FVector::UpVector;
	FVector LastVelocity = FVector::ZeroVector;
	FVector Drift = FVector::ZeroVector;
	FRandomStream Rng = FRandomStream(1969);
	float SunAge = 100.f;
	float Clock = 0.f;
	int32 LitCount = 0;
	int32 TraceSlot = 0;
	bool bFailed = false;
};
