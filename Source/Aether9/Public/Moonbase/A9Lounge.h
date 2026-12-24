// A9Lounge.h
// Seyir odası: kargoyla katlanmış gelir, robotlar açar. İçeride oturulur, Dünya'ya bakılır, radyo dinlenir. Üs kurallarına ağırlık eklemez.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Environment/A9Slosh.h"
#include "A9Lounge.generated.h"

class AA9BaseSite;
class ACameraActor;
class UA9BaseBoardWidget;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class UPrimitiveComponent;
class UStaticMeshComponent;
class USoundAttenuation;
class USoundBase;

UCLASS()
class AETHER9_API AA9Lounge : public AActor
{
	GENERATED_BODY()

public:
	AA9Lounge();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	void Begin(AA9BaseSite* InSite);
	/** Üs saati ilerledikçe kurulur (robot ve elektrik ister). */
	void Work(float Hours);
	FString Prompt(const FVector& P) const;
	bool Use(const FVector& P);
	void Sit(bool bDown);
	bool IsSeated() const { return bSeated; }
	void Look(float InYaw, float InPitch) { Yaw = InYaw; Pitch = InPitch; }
	void OutsideView();
	void SetBright(bool bNow) { bBright = bNow; }
	/** Bakılan küçük eşyayı alır; elde varsa bırakır (Push > 0 ise iter, cm/s). */
	bool Grab();
	void Release(float Push = 0.f);
	FString PropState() const;
	/** Zemin titreşimi: fincanlar ve taşlar kısa süre şıngırdar. */
	void Rattle(float Power);

private:
	struct FLoose { TObjectPtr<UStaticMeshComponent> C; FVector Home; uint8 Kind = 0; float Quiet = 0.f; float Still = 0.f; double Yaw = 0.0;
		float Kg = 0.1f; float ShakeWait = 0.f; FVector LastV = FVector::ZeroVector; FVector Accel = FVector::ZeroVector;
		TObjectPtr<UStaticMeshComponent> Drink; FA9Slosh Fluid; };
	void BuildProps();
	void TickProps(float Dt);
	int32 Aim() const;
	/** Sesi eşyanın yerinden çalar. */
	void Voice(const FString& Name, const FVector& At, float Volume, float Pitch = 1.f);
	void TickDrink(FLoose& L, float Dt);
	UFUNCTION() void OnPropHit(UPrimitiveComponent* Mine, AActor* OtherActor, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit);

	void Pose();
	bool Ready() const;

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Room;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Inside;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Glow;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	TWeakObjectPtr<AA9BaseSite> Site;
	TWeakObjectPtr<AActor> Before;
	bool bSeated = false;
	TArray<FLoose> Loose;
	int32 Held = INDEX_NONE;
	float HoldAt = 60.f;
	FVector HandAt = FVector::ZeroVector, HandV = FVector::ZeroVector;   // elin yeri ve hızı: atış eşyanın değil elin hızıyla yapılır
	FQuat HeldRot = FQuat::Identity;                                    // eşyanın bakışa göre yönü
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Near;
	int32 Shakes = 0;
	int32 Clinks = 0;
	float RattleLeft = 0.f, RattleNext = 0.f, RattlePower = 1.f;
	bool bOutside = false;
	bool bBright = false;
	float Lit = 0.f, ShownGlow = -1.f;
	int32 Chair = 1;
	float Yaw = 0.f, Pitch = 8.f;
	float ShownWork = -1.f;
	float NoteLeft = 0.f;
};
