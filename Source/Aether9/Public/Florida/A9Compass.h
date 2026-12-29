// A9Compass.h : cep pusulası (G / D-pad yukarı). Cepten çıkar, kapağı açılır, iğne serbest kalıp salınır; pusula N iğnenin altına gelene kadar elde döner, bileziğin kırmızı işareti gidilecek yerin kerterizine çevrilir. El görünmez (sahip, 29 Aralık 2026 12:11, 15:05).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Compass.generated.h"

class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Compass : public AActor
{
	GENERATED_BODY()
public:
	AA9Compass();
	static AA9Compass* Get(UWorld* World, bool bMake);
	virtual void Tick(float Dt) override;
	bool Ready();
	void Toggle();
	void Close() { bUp = false; }
	bool IsOpen() const { return bUp; }
	FString Report() const;

private:
	void Foley(const TCHAR* What, float Volume, float Pitch) const;
	/** Gidilecek yer; iş yoksa false, işaret olduğu yerde kalır. */
	bool Goal(FVector& Out) const;
	UPROPERTY() TObjectPtr<USceneComponent> Base;
	/** Elde dönen her şey: gövde, kadran, cam; iğne, bilezik ve kapak onun çocuğudur. */
	UPROPERTY() TObjectPtr<USceneComponent> Turn;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Skins;
	UPROPERTY() TObjectPtr<class USpotLightComponent> Torch;
	// açılar derece; yönler kuzeyden saat yönünde
	double CaseAz = 0.0, CaseRate = 0.0, NeedleAz = 40.0, NeedleRate = 0.0, Bezel = 0.0, Want = 0.0, Ticked = 0.0, Heading = 0.0;
	float Lift = 0.f, Lid = 0.f, LidRate = 0.f, Roof = 0.f, RoofNow = 0.f, RoofIn = 0.f, Shrink = 1.f, Steady = 0.f; int32 Heard = 0;
	bool bUp = false, bReady = false, bFresh = true, bSet = false, bGoal = false; FQuat Lag = FQuat::Identity;
};
