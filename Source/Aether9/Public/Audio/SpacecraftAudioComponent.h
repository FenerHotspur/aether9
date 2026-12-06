// SpacecraftAudioComponent.h
// Kask içi fizyoloji ve vakum ses rejimi. Üç MetaSound kaynağını çalıştırır ve her karede
// parametrelerini araç durumundan besler:
//
//   Helmet  (MS_Helmet_Physiology): nefes + kalp atışı. Kask içi, her zaman duyulur.
//   Hull    (MS_Hull_Resonance)   : gövdeden iletilen titreşim. Vakumda duyulan TEK "dış" ses.
//   Cabin   (MS_Cabin_Ambience)   : havalandırma, pompa, röle uğultusu. Stres/hipoksi ile boğuklaşır.
//
// Dışarıda hava olmadığı için havadan gelen hiçbir ses yoktur. Gövde kamerasına
// geçildiğinde kabin sesi tamamen kesilir; geriye yalnızca gövde titreşimi ve nefes kalır.
//
// Stres tek kaynaktan hesaplanır (bu bileşen) ve pilotun nefes/vizör efektine de gider.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SpacecraftAudioComponent.generated.h"

class UAudioComponent;
class UCautionWarningComponent;
class UShipSystemsComponent;
class USoundBase;
class USpacecraftFlightComponent;
class USpacecraftTelemetryComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FOnSpacecraftAudioState, float, Stress, float, Muffle, bool, bExternalView);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API USpacecraftAudioComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	USpacecraftAudioComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** 0..1. Oksijen, alçalma tehlikesi ve alarmlardan türeyen fizyolojik stres. */
	UFUNCTION(BlueprintPure, Category = "Spacecraft Audio")
	float GetStress() const { return Stress; }

	/** 0..1. Tünel işitme: 1'de kokpit sesleri tamamen boğuk. */
	UFUNCTION(BlueprintPure, Category = "Spacecraft Audio")
	float GetMuffle() const { return Muffle; }

	/** 0..1. Oksijen yetersizliği (görme kararması için de kullanılır). */
	UFUNCTION(BlueprintPure, Category = "Spacecraft Audio")
	float GetHypoxia() const { return Hypoxia; }

	/** Gövde kamerası (dış görünüm) aktif mi? Dışarıda hava yok: yalnızca gövdeden iletilen ses. */
	UFUNCTION(BlueprintPure, Category = "Spacecraft Audio")
	bool IsExternalView() const { return bExternal; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft Audio")
	float GetHeartRateBPM() const { return HeartRateBPM; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft Audio")
	float GetBreathsPerMinute() const { return BreathsPerMinute; }

	/** Sekanslar için: strese geçici ek (ör. alarm anında +0.3). Zamanla söner. */
	UFUNCTION(BlueprintCallable, Category = "Spacecraft Audio")
	void AddStressImpulse(float Amount);

	/** Tüm sesleri anında keser (zaman sıçramasındaki sert kesme). */
	UFUNCTION(BlueprintCallable, Category = "Spacecraft Audio")
	void HardCutToSilence();

	/**
	 * 10 Hz. Tek seferlik kokpit seslerinin (şalter, alarm) boğuklaşması için:
	 * Muffle değerini kokpit Submix'indeki alçak geçiren filtreye yazın.
	 */
	UPROPERTY(BlueprintAssignable, Category = "Spacecraft Audio")
	FOnSpacecraftAudioState OnAudioStateUpdated;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	// ---- Kaynaklar (MetaSound Source) ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Sources")
	TObjectPtr<USoundBase> HelmetPhysiologySound;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Sources")
	TObjectPtr<USoundBase> HullResonanceSound;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Sources")
	TObjectPtr<USoundBase> CabinAmbienceSound;

	// ---- Fizyoloji ----
	/** Atım/dk: X = sakin, Y = tam stres. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Physiology")
	FVector2D HeartRateRange = FVector2D(62.0, 150.0);

	/** Nefes/dk: X = sakin, Y = tam stres. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Physiology")
	FVector2D BreathRateRange = FVector2D(13.0, 34.0);

	/** Stresin yükselme hızı (1/sn). Hızlı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Physiology", meta = (ClampMin = "0.01"))
	float StressRiseSpeed = 0.45f;

	/** Stresin düşme hızı (1/sn). Yavaş: tehlike geçse de nabız hemen inmez. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Physiology", meta = (ClampMin = "0.01"))
	float StressFallSpeed = 0.07f;

	/** Kabin O2 seviyesi: X'in altında stres başlar, Y'de tam stres. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Physiology")
	FVector2D O2StressRange = FVector2D(0.85, 0.25);

	/** Kabin O2 seviyesi: X'in altında hipoksi (boğuklaşma, kararma) başlar, Y'de tam. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Physiology")
	FVector2D HypoxiaRange = FVector2D(0.5, 0.15);

	// ---- Alçalma tehlikesi ----
	/** İzin verilen alçalma hızı (m/s) = Base + PerMeter × irtifa, Max ile sınırlı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Descent", meta = (ClampMin = "0.1"))
	float SafeDescentBase = 2.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Descent", meta = (ClampMin = "0.0"))
	float SafeDescentPerMeter = 0.1f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Descent", meta = (ClampMin = "1.0"))
	float SafeDescentMax = 30.f;

	// ---- Boğuklaşma ----
	/** Stres bu değeri geçince kokpit sesleri boğuklaşmaya başlar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Muffle", meta = (ClampMin = "0.0", ClampMax = "0.99"))
	float MuffleStressStart = 0.55f;

	/** Alçak geçiren filtre kesim frekansı (Hz): X = açık, Y = tam boğuk. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft Audio|Muffle")
	FVector2D CutoffRangeHz = FVector2D(18000.0, 700.0);

private:
	UFUNCTION()
	void HandleViewChanged(bool bExternalView, FName CameraId);

	UAudioComponent* SpawnLoop(USoundBase* Sound, FName Name);
	float ComputeStressTarget() const;

	UPROPERTY(Transient) TObjectPtr<UShipSystemsComponent> Systems;
	UPROPERTY(Transient) TObjectPtr<USpacecraftFlightComponent> Flight;
	UPROPERTY(Transient) TObjectPtr<USpacecraftTelemetryComponent> Telemetry;
	UPROPERTY(Transient) TObjectPtr<UCautionWarningComponent> Warnings;

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> HelmetAudio;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> HullAudio;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> CabinAudio;

	float Stress = 0.f;
	float StressImpulse = 0.f;
	float Muffle = 0.f;
	float Hypoxia = 0.f;
	float HeartRateBPM = 62.f;
	float BreathsPerMinute = 13.f;
	bool bExternal = false;
	bool bSilenced = false;
	float BroadcastAccumulator = 0.f;
};
