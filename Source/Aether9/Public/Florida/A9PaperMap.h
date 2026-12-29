// A9PaperMap.h : katlanan kâğıt harita. Cepten çıkar, kat yerlerinden açılır, iğneleri gerçek modeldir; yazı ve kalem izi kâğıdın mürekkebidir (UA9MapTable çizer). El görünmez (sahip, 29 Aralık 2026 12:11).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9PaperMap.generated.h"

class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9PaperMap : public AActor
{
	GENERATED_BODY()
public:
	AA9PaperMap();
	static AA9PaperMap* Get(UWorld* World, bool bMake);
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
	/** Kâğıdı çizecek harita. false: modeller yok, eski düz çizim kullanılır. */
	bool Take(class UA9MapTable* InTable);
	FString Report() const;

private:
	void Foley(const TCHAR* What, float Volume, float Pitch) const;
	void Ink(float D);
	void Sharp(bool bOn);
	UPROPERTY() TObjectPtr<USceneComponent> Base;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Panel;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Needle;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Pencil;
	/** Gece kâğıdın köşesine tutulan küçük cep lambası. */
	UPROPERTY() TObjectPtr<class USpotLightComponent> Torch;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Skins;
	UPROPERTY() TObjectPtr<class UTextureRenderTarget2D> Sheet;
	UPROPERTY() TObjectPtr<class UA9MapTable> Table;
	class FWidgetRenderer* Printer = nullptr;
	TArray<float> Rise, In;
	float Spread = 0.f, Pins = 0.f, Roof = 0.f, RoofNow = 0.f, RoofIn = 0.f, Shrink = 1.f, Lift = 0.f, OldPercent = -1.f; int32 OldMode = -1, Heard = 0; bool bReady = false, bWas = false;
	FQuat Lag = FQuat::Identity; bool bFresh = true;
};
