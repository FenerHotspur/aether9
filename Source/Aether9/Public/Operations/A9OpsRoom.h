// A9OpsRoom.h
// OPS-01: Ay'daki ilk görev merkezi. Oyuncu içeri girer, yürür, bilgisayarın başına geçer ya da panoya bakar. Oda gerçek ilerlemeyle fiziksel olarak büyür.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Operations/A9OpsTerminal.h"
#include "A9OpsRoom.generated.h"

class AA9BaseSite;
class ACameraActor;
class UA9BaseBoardWidget;
class UAudioComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UTexture2D;
class UTextureRenderTarget2D;

UCLASS()
class AETHER9_API AA9OpsRoom : public AActor
{
	GENERATED_BODY()

public:
	AA9OpsRoom();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	void Begin(AA9BaseSite* InSite);
	FString Prompt(const FVector& P) const;
	bool Use(const FVector& P);
	bool IsInside() const { return bInside; }
	void Enter(bool bIn);
	/** Test: gir | cik | ekran | pano | bak <yaw> <pitch> | yer <x> <y> | tus <ad> | yaz <metin> | plan <no> <a> <b> [c] | dis | asama <n> | durum */
	FString Debug(const TArray<FString>& Args);
	/** TRAVEL sayfasından yola çıkış; true: oyuncu odadan ayrıldı. */
	bool Travel(const A9Transit::FAsk& Ask, const A9Transit::FQuote& Fare, int32 Way);

private:
	enum class EView : uint8 { Walk, Screen, Board };
	enum class ELook : uint8 { None, Computer, Board, Hatch };
	ELook LookingAt() const;
	void SetView(EView V);
	void Keys(float Dt);
	void DrawScreen(float Dt);
	void DrawBoard();
	void Sound(const TCHAR* Name, float Volume, float Pitch = 1.f) const;
	void CheckStage(bool bTell);
	FVector ToWorld(const FVector& L) const { return GetActorTransform().TransformPositionNoScale(L); }

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Hull;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Room;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Things;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Second;
	UPROPERTY() TObjectPtr<UAudioComponent> Hum;
	UPROPERTY() TObjectPtr<class UPointLightComponent> Porch;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Glow;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> TubeMat;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> BoardMat;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> TubeRT;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> BoardRT;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> BoardTex;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	TWeakObjectPtr<AA9BaseSite> Site;
	TWeakObjectPtr<AActor> Before;

	FA9OpsTerminal Term;
	EView View = EView::Walk;
	bool bInside = false, bOutside = false;
	FVector2D Stand = FVector2D(-140.0, 10.0);
	float Yaw = 0.f, Pitch = -4.f, Blend = 0.f, Warm = 0.f, Clock = 0.f, DrawIn = 0.f, NoteLeft = 0.f, StepLeft = 0.f, PrintLeft = 0.f, Repeat = 0.f;
	int32 LeanWas = 0;
	bool bTestPress = false;
	FVector EyeAt = FVector::ZeroVector;
	FRotator EyeTo = FRotator::ZeroRotator;
	float EyeFov = 74.f;
	uint32 Drawn = 0;
	int32 Redraws = 0;
	double DrawMs = 0.0;
};
