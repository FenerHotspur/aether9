// A9Mirror.h : aracın aynası (sahibin sorusu, 28 Aralık 2026 13:50). Dünya aynanın gözünden küçük bir resme bir kez daha çizilir; yalnız bakılan ayna, sırayla ve saniyede 15-20 kez yenilenir.
#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "A9Mirror.generated.h"

class UCameraComponent;
class USceneCaptureComponent2D;
class UStaticMeshComponent;
class UTextureRenderTarget2D;

UCLASS()
class AETHER9_API UA9Mirror : public USceneComponent
{
	GENERATED_BODY()
public:
	UA9Mirror();
	/** On: aracın gövdesi; At: camın ortası (cm, araç ekseni); Half: yarı en ve yarı boy; Eyes: sürücünün gözü. Curve: dışbükeylik, 1 düz cam. */
	static UA9Mirror* Fix(AActor* Car, USceneComponent* On, const FVector& At, const FVector2D& Half, bool bRound, UCameraComponent* Eyes, float Curve);
	virtual void TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Fn) override;
	int32 Shots = 0;
private:
	void Ready();
	UPROPERTY() TObjectPtr<UCameraComponent> Eye;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Glass;
	UPROPERTY() TObjectPtr<USceneCaptureComponent2D> Cam;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Film;
	FVector2D Size = FVector2D(10, 10);
	float Bend = 1.f, Wait = 0.f;
	bool bRound = false, bMade = false;
};
