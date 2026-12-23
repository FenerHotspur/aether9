// A9HelmetSubsystem.h
// Astronot kaskı: pilot kamerasının çevresinde gerçek 3B bir kask içi (çerçeve, conta, dolgu, mikrofon kolları) ve kavisli vizör camı.
// Açıklık köşeleri yuvarlatılmış dikdörtgendir, cam iki yönde kavisli bir elipsoiddir. Yansıma oyunun kendisinden gelir: pilotun başından alınan
// iki küçük sahne çekimi (kokpit, pencereler, Ay, Dünya) camın eğrisine göre bükülür. Baş kaskın içinde döner: bakış hızlanınca çerçeve bir an geride kalır. Cam; kabin yansıması, güneşe bakınca beliren ince
// çizikler, yüksek eforda nefes buğusu ve pencereden gelen plazma ışığını taşır. Uçuş benzetimini ve girdileri etkilemez.
//
// CVar: a9.Kask 0|1   a9.KaskYansima 0|1|2   a9.KaskEtki 0..1     Tuş: H / sol çubuğa basma

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9HelmetSubsystem.generated.h"

class AAstronautPawn;
class UMaterialInstanceDynamic;
class USceneCaptureComponent2D;
class UStaticMeshComponent;
class UTextureRenderTarget2D;

UCLASS()
class AETHER9_API UA9HelmetSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	static bool IsHelmetOn();
	static void SetHelmetOn(bool bOn);

	/** Kask şu an ekranda mı (açık + kokpit kamerası + menü değil)? */
	bool IsShown() const { return bShown; }
	/** Kubbe biçimli yeni kask mı kullanılıyor? */
	bool IsDome() const { return bNew; }
	int32 GetCaptureCount() const { return Captures; }
	void SetOutsideGlow(const FLinearColor& Glow) { OutsideGlow = Glow; }

private:
	void Build(AAstronautPawn* Pilot);
	void TickReflection(AAstronautPawn* Pilot, float Dt, int32 Quality);

	UPROPERTY(Transient) TObjectPtr<USceneCaptureComponent2D> Capture;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Targets[2];
	FQuat LocalAxes[2] = { FQuat::Identity, FQuat::Identity };
	int32 NextCapture = 0;
	int32 Captures = 0;
	float SmoothDt = 0.016f;
	float CaptureWait = 0.f;
	float SunOnVisor = 0.f;
	bool bNew = false;

	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shell;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Glass;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> GlassMID;
	TWeakObjectPtr<AAstronautPawn> Owner;
	FLinearColor OutsideGlow = FLinearColor::Black;
	FVector SunDir = FVector::UpVector;
	FVector2D LastHead = FVector2D::ZeroVector;
	FVector2D Lag = FVector2D::ZeroVector;
	float BreathPhase = 0.f;
	float Fog = 0.f;
	bool bShown = false;
	bool bFailed = false;
};
