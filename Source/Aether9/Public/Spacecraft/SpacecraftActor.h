// SpacecraftActor.h
// Uzay aracının kendisi: fizik gövdesi + uçuş, alt sistem ve telemetri bileşenleri.
// Part 1 ile bağlantı burada kurulur:
//   - Araca bağlı BaseCockpitSwitch aktörleri alt sistemlere kaydedilir.
//   - Koltuktaki AstronautPawn'ın itici girdileri uçuş bileşenine aktarılır.
//   - Motor gazı pilotun kamera titreşimine, oksijen seviyesi nefes/vizöre gider.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Player/AstronautPawn.h" // EAstronautControlMode (UFUNCTION parametresi)
#include "SpacecraftActor.generated.h"

class ABaseCockpitSwitch;
class UCautionWarningComponent;
class UFailureDirectorComponent;
class URegolithDustComponent;
class UCockpitLightDriverComponent;
class UGuidanceComputerComponent;
class UHullCameraDirectorComponent;
class UMissionDataAsset;
class URadioComponent;
class URenderBudgetDirectorComponent;
class USpacecraftAudioComponent;
class USceneComponent;
class UShipSystemsComponent;
class USpacecraftFlightComponent;
class USpacecraftTelemetryComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class ESpacecraftControlScheme : uint8
{
	/**
	 * İniş: Sol çubuk = pitch/roll, yaw tuşları = yaw.
	 * RT gaz kolunu yukarı iter, LT aşağı çeker; bırakınca kol yerinde kalır.
	 */
	Landing,
	/**
	 * Kenetlenme: Sol çubuk = sağ/sol ve yukarı/aşağı öteleme, RT = ileri, LT = geri,
	 * yaw tuşları = yaw. Ana motor kullanılmaz (gaz kolu sıfırlanır).
	 */
	Docking
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnSpacecraftTouchdown, float, VerticalSpeed, float, HorizontalSpeed);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnSpacecraftAbortRequested);

UCLASS(Blueprintable)
class AETHER9_API ASpacecraftActor : public AActor
{
	GENERATED_BODY()

public:
	ASpacecraftActor();

	virtual void Tick(float DeltaSeconds) override;

	/**
	 * Bir kokpit aktörünün (gösterge, panel, şalter) bağlı olduğu aracı bulur.
	 * Bağlanma zincirini yukarı doğru izler; Child Actor bileşenleriyle de çalışır.
	 */
	static ASpacecraftActor* FindOwningSpacecraft(const AActor* CockpitActor);

	/** Pilotu koltuğa bağlar ve girdilerini araca yönlendirir. */
	UFUNCTION(BlueprintCallable, Category = "Spacecraft")
	void SeatPilot(AAstronautPawn* Pilot);

	UFUNCTION(BlueprintCallable, Category = "Spacecraft")
	void SetControlScheme(ESpacecraftControlScheme NewScheme) { ControlScheme = NewScheme; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	bool HasLanded() const { return bHasLanded; }

	/** Kalıcı gaz kolunun konumu (0..1). Fiziksel kol mesh'i ve gösterge bunu okur. */
	UFUNCTION(BlueprintPure, Category = "Spacecraft|Throttle")
	float GetThrottleLever() const { return ThrottleLever; }

	/** Kolu doğrudan ayarlar (ENGINE STOP butonu, sekanslar, temas sonrası kesme). */
	UFUNCTION(BlueprintCallable, Category = "Spacecraft|Throttle")
	void SetThrottleLever(float NewValue);

	/** İniş durumunu (temas, motor kesme mandalı) sıfırlar: yeniden deneme ve test için. */
	UFUNCTION(BlueprintCallable, Category = "Spacecraft")
	void ResetLandingState();

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	USpacecraftFlightComponent* GetFlightComponent() const { return FlightComponent; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	UShipSystemsComponent* GetSystemsComponent() const { return SystemsComponent; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	USpacecraftTelemetryComponent* GetTelemetryComponent() const { return TelemetryComponent; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	UCautionWarningComponent* GetCautionWarningComponent() const { return CautionWarningComponent; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	UGuidanceComputerComponent* GetGuidanceComputer() const { return GuidanceComputer; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	UFailureDirectorComponent* GetFailureDirector() const { return FailureDirector; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	UHullCameraDirectorComponent* GetCameraDirector() const { return CameraDirector; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	URadioComponent* GetRadio() const { return Radio; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	USpacecraftAudioComponent* GetAudio() const { return Audio; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	AAstronautPawn* GetSeatedPilot() const { return SeatedPilot; }

	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	URenderBudgetDirectorComponent* GetRenderBudget() const { return RenderBudget; }

	/** Kokpit ekranda mı? (Gövde kamerasındayken yanlış; kokpit içi güncellemeler kısılır.) */
	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	bool IsCockpitViewActive() const;

	/** Kimliğiyle kokpit şalteri bulur (senaryo tetikleyicileri ve kilitleme için). */
	UFUNCTION(BlueprintPure, Category = "Spacecraft")
	ABaseCockpitSwitch* FindSwitchById(FName SwitchId) const;

	/**
	 * Dönemin değerlerini araca uygular: yerçekimi, kontrol şeması, kamera sayısı,
	 * başlangıç kaynakları, hız ve gaz kolu. Görev yöneticisi çağırır.
	 */
	UFUNCTION(BlueprintCallable, Category = "Spacecraft")
	void ApplyMissionProfile(const UMissionDataAsset* Mission);

	/** Yüzeye ilk temas. Hızlar m/s; düşey hız negatifse alçalıyordu. */
	UPROPERTY(BlueprintAssignable, Category = "Spacecraft")
	FOnSpacecraftTouchdown OnTouchdown;

	/** ABORT / STAGE SEP butonuna basıldı. Kademe ayırma mantığı buna bağlanır. */
	UPROPERTY(BlueprintAssignable, Category = "Spacecraft")
	FOnSpacecraftAbortRequested OnAbortRequested;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Görev profili uygulandı: teknoloji seviyesine göre panelleri göster / gizle. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Spacecraft", meta = (DisplayName = "On Mission Profile Applied"))
	void K2_OnMissionProfileApplied(const UMissionDataAsset* Mission);

	/** Fizik gövdesi (kök). Basit çarpışmalı gövde mesh'i. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> HullMesh;

	/** Pilot koltuğu referansı. AstronautPawn buraya bağlanır. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> SeatSocket;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USpacecraftFlightComponent> FlightComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UShipSystemsComponent> SystemsComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USpacecraftTelemetryComponent> TelemetryComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UCautionWarningComponent> CautionWarningComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UGuidanceComputerComponent> GuidanceComputer;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<class UFailureDirectorComponent> FailureDirector;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<URegolithDustComponent> RegolithDust;

	/** Gövdeye sabit kameralar arasında geçiş. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UHullCameraDirectorComponent> CameraDirector;

	/** Etiketli ışık bileşenlerini bara durumuna bağlar. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UCockpitLightDriverComponent> LightDriver;

	/** Kask içi fizyoloji, gövde titreşimi, kabin sesi. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USpacecraftAudioComponent> Audio;

	/** Telsiz ve görev kontrol diyalogları. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<URadioComponent> Radio;

	/** Görüşe göre render bütçesi (bloom yöntemi, kokpit maliyetleri). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<URenderBudgetDirectorComponent> RenderBudget;

	/**
	 * Uçuş modunda şalterlerin bakış çarpışmasını kapat. Odak yalnızca Panel modunda
	 * arandığı için oynanış değişmez; her kare taşınan sorgu şekli sayısı düşer.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Performance")
	bool bDisableSwitchCollisionInFlight = true;

	/** Basılınca gaz kolunu sıfırlayan buton (ENGINE STOP). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Switches")
	FName EngineStopSwitchId = TEXT("EngineStop");

	/** ABORT / STAGE SEP butonu. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Switches")
	FName AbortSwitchId = TEXT("AbortStage");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft")
	ESpacecraftControlScheme ControlScheme = ESpacecraftControlScheme::Landing;

	/** Tetik tam basılıyken gaz kolunun saniyedeki hareketi (0.4 = tam yol ~2.5 sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Throttle", meta = (ClampMin = "0.05", ClampMax = "5.0"))
	float ThrottleLeverRate = 0.4f;

	/** P66'da tetik tam basılıyken hedef alçalma hızının değişimi (m/s / sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Throttle", meta = (ClampMin = "0.0"))
	float RateOfDescentNudge = 0.6f;

	/** Sahne başlangıcında gaz kolunun konumu. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Throttle", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float InitialThrottleLever = 0.f;

	/** Oyun başında 0 numaralı oyuncunun AstronautPawn'ını kendiliğinden koltuğa al. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft")
	bool bAutoSeatPlayer = true;

	/** Araca bağlı olmayan ama bu aracı kontrol eden ek şalterler (isteğe bağlı). */
	UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category = "Spacecraft")
	TArray<TObjectPtr<ABaseCockpitSwitch>> ExtraSwitches;

	/** İniş sarsıntısı: bu düşey hızda (m/s) ölçek 1 olur. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Pilot Feedback", meta = (ClampMin = "0.1"))
	float TouchdownShakeReferenceSpeed = 2.f;

	/** Süzülmüş gövde titreşimi: RCS darbeleri kamerayı kare kare sarsmasın. */
	float SmoothVibration = 0.f;

	/** Bu radar irtifasının (m) üstüne çıkınca "yerde" durumu ve CONTACT lambası silinir. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Pilot Feedback", meta = (ClampMin = "0.5"))
	float LiftoffResetAltitudeM = 3.f;

	/** Derece: yerdeyken bu eğimin üstü devrilme sayılır (krater kenarı, kaya). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Spacecraft|Pilot Feedback", meta = (ClampMin = "5.0"))
	float TipOverTiltDeg = 30.f;

	bool bTipOverReported = false;

private:
	void RegisterCockpitSwitches();
	void UpdatePilotInput(float DeltaSeconds);
	void UpdatePilotFeedback();

	void RegisterSwitchWithSystems(ABaseCockpitSwitch* Switch);

	UFUNCTION()
	void HandleCockpitSwitch(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue);

	UFUNCTION()
	void HandlePilotModeChanged(EAstronautControlMode NewMode, bool bLocked);

	void SetSwitchCollision(bool bActive);
	bool ShouldSwitchesCollide() const;

	UFUNCTION()
	void HandleHullHit(UPrimitiveComponent* HitComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		FVector NormalImpulse, const FHitResult& Hit);

	UPROPERTY(Transient)
	TObjectPtr<AAstronautPawn> SeatedPilot;

	/** Kimlik -> şalter (kayıt sırasında doldurulur). */
	TMap<FName, TWeakObjectPtr<ABaseCockpitSwitch>> SwitchesById;

	/** Kalıcı gaz: tetikler bırakılınca ve Panel modunda değerini korur. */
	float ThrottleLever = 0.f;

	bool bHasLanded = false;
};
