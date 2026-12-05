// RenderBudgetDirectorComponent.h
// Görüşe göre render bütçesi. İki görüş aynı anda ekranda olmadığı için pahalı
// özellikler aralarında takas edilir:
//
//   Kokpit görüşü  : hacimsel sis, CRT'ler, göstergeler açık; bloom STANDART;
//                    anamorfik çizgi ucuz güneş sprite'ından gelir.
//   Gövde kamerası : kokpit içi maliyetler kapanır (sis, CRT yenileme, gösterge hızı);
//                    kazanılan bütçe CONVOLUTION bloom'a harcanır (platform izin veriyorsa).
//
// Geçiş, D-pad kamera kesmeleriyle (HullCameraDirector::OnViewChanged) aynı karede olur.
// Zaman sıçramasındaki siyah beklemede çöp toplama zorlanır: yeni dönem takılmadan açılır.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Mission/MissionDirectorSubsystem.h" // ETimeJumpStage (UFUNCTION parametresi)
#include "RenderBudgetDirectorComponent.generated.h"

class UHullCameraDirectorComponent;
class UTexture2D;

/** Gövde kamerası görüşünde geçici olarak değiştirilen konsol değişkeni. */
USTRUCT(BlueprintType)
struct FRenderCVarOverride
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Render Budget")
	FString Name;

	/** Gövde kamerasındayken değer. Kokpite dönünce önceki değer geri yüklenir. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Render Budget")
	FString ExternalViewValue;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnRenderProfileChanged, bool, bExternalView, bool, bConvolutionBloom);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API URenderBudgetDirectorComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	URenderBudgetDirectorComponent();

	/** Şu an convolution bloom ile mi çiziliyor? (Gövde kamerası + platform izni.) */
	UFUNCTION(BlueprintPure, Category = "Render Budget")
	bool IsConvolutionBloomActive() const { return bExternalView && bConvolutionAllowed; }

	/**
	 * Ucuz güneş çizgisi sprite'ı gösterilsin mi? Convolution bloom çizgiyi kendisi
	 * ürettiği için ikisi aynı anda açık olmamalı.
	 */
	UFUNCTION(BlueprintPure, Category = "Render Budget")
	bool ShouldShowSunStreakSprite() const { return !IsConvolutionBloomActive(); }

	/** Görüş ya da bloom yöntemi değişti: BP_SunFlare buna bağlanır. */
	UPROPERTY(BlueprintAssignable, Category = "Render Budget")
	FOnRenderProfileChanged OnRenderProfileChanged;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Gövde kamerasındayken kapatılan / kısılan kokpit maliyetleri. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Render Budget")
	TArray<FRenderCVarOverride> ExternalViewCVars;

	/** Anamorfik yatay çizgili bloom çekirdeği (convolution kernel). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Render Budget")
	TObjectPtr<UTexture2D> ConvolutionKernel;

	/** Zaman sıçramasının siyah beklemesinde çöp toplamayı zorla. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Render Budget")
	bool bCollectGarbageDuringBlackHold = true;

private:
	UFUNCTION()
	void HandleViewChanged(bool bNewExternalView, FName CameraId);

	UFUNCTION()
	void HandleTimeJumpStage(ETimeJumpStage Stage);

	void ConfigureHullCameras();
	void ApplyExternalCVars();
	void RestoreCVars();

	/** Değiştirdiğimiz değişkenlerin önceki değerleri (ad -> değer). */
	TMap<FString, FString> SavedCVarValues;

	bool bExternalView = false;
	bool bConvolutionAllowed = false;
};
