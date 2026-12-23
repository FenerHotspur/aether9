// A9Lounge.h
// Seyir odası: kargoyla katlanmış gelir, robotlar açar. İçeride oturulur, Dünya'ya bakılır, radyo dinlenir. Üs kurallarına ağırlık eklemez.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Lounge.generated.h"

class AA9BaseSite;
class ACameraActor;
class UA9BaseBoardWidget;
class UPointLightComponent;
class UStaticMeshComponent;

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

private:
	void Pose();
	bool Ready() const;

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Room;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	TWeakObjectPtr<AA9BaseSite> Site;
	TWeakObjectPtr<AActor> Before;
	bool bSeated = false;
	bool bOutside = false;
	int32 Chair = 1;
	float Yaw = 0.f, Pitch = 8.f;
	float ShownWork = -1.f;
	float NoteLeft = 0.f;
};
