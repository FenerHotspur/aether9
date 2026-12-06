// A9StoryLoopSubsystem.h
// Aether-9 oynanabilir hikâye döngüsü (1969 iniş + 1957 Zarya-1 geri dönüşü), dünya alt sistemi.
//
//  Aşama 1  Uyanış      : karartmadan açılış, vakum tüpü/CRT ısınması, telsiz quindar + parazit, P63 alçalma başlar.
//  Aşama 2  Gerilim     : irtifa düştükçe stres; ~P64 bölgesinde 1202 yürütücü aşırı yükü + MASTER ALARM (kırılma).
//  Aşama 3  Geri dönüş  : zaman yavaşlar (0.06x), görüntü sepya/grenli/vinyetli 1957 filmine döner, Zarya-1
//                         "bip-bip" sinyali parazitin içinden gelir; ~9 sn sonra sert kesmeyle kokpite dönüş.
//                         1202 hâlâ aktiftir: pilot RSET ile susturup inişi sürdürür (oynanış korunur).
//  Aşama 4  Sonuç       : temas düşey hızına göre YUMUŞAK / SERT / KAYIP; P68 özeti DSKY'de. Ardından
//                         karartma ve döngü baştan başlar (yeniden başlatma, kesintisiz).
//
// Sıfır HUD kuralı korunur: durum yalnız ışık, ses, DSKY ve kamera ile anlatılır.
// Konsol: a9.Hikaye 0|1|yeniden|geridonus   CVar: a9.Hikaye.Otomatik (0 = döngü kapalı)   Komut satırı: -A9Hikaye=0

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Engine/Scene.h"
#include "A9StoryLoopSubsystem.generated.h"

class ASpacecraftActor;
class APostProcessVolume;
class UAudioComponent;
class UCameraComponent;
class USoundBase;

UENUM(BlueprintType)
enum class EA9StoryPhase : uint8
{
	Off,
	Boot,
	Descent,
	Crisis,
	Flashback,
	Recovery,
	Outcome,
	Restarting
};

UCLASS()
class AETHER9_API UA9StoryLoopSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }

	UFUNCTION(BlueprintCallable, Category = "Aether9|Story")
	void SetEnabled(bool bEnable);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Story")
	void RestartLoop();

	/** Test: geri dönüşü hemen başlatır. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Story")
	void ForceFlashback();

	UFUNCTION(BlueprintPure, Category = "Aether9|Story")
	EA9StoryPhase GetPhase() const { return Phase; }

	/** BATCH 4 test: [motor ses, gumbur, RCS, kabin ses, motor kesim Hz, kabin kesim Hz, itki 0..1, dis gorunum 0/1]. */
	UFUNCTION(BlueprintPure, Category = "Aether9|Audio")
	TArray<float> GetAudioDebug() const { return AudioDebug; }

	/** Test: dış (gövde kamerası) akustiğini zorla (-1 = kameraya göre, 0 = kokpit, 1 = dış). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Audio")
	void SetExternalOverride(int32 Mode) { ExternalOverride = Mode; }

	static const TCHAR* PhaseName(EA9StoryPhase P);

	/** Başlangıç irtifası ve düşey hız (gerçek iniş profili: P63 ~-20 m/s). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float StartAltitudeM = 900.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float StartVerticalSpeed = -20.f;
	/** 1202 kırılmasının tetiklendiği gerçek irtifa (m). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float CrisisAltitudeM = 380.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float FlashbackSeconds = 9.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float FlashbackTimeDilation = 0.06f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float OutcomeHoldSeconds = 11.f;

private:
	void SetPhase(EA9StoryPhase NewPhase);
	ASpacecraftActor* ResolveCraft();
	UCameraComponent* ResolveViewCamera() const;
	void StartDescent();
	void TickAudio(float RealDt);
	void TickFlashbackVisual(float Alpha);
	void EndFlashback();
	void PlayOneShot(USoundBase* Sound, float Volume = 1.f, float Pitch = 1.f);
	UAudioComponent* MakeLoop(USoundBase* Sound, float Volume);
	void Fade(float From, float To, float Seconds, bool bHold);
	void LoadSounds();

	UFUNCTION()
	void HandleTouchdown(float VerticalSpeed, float HorizontalSpeed);

	EA9StoryPhase Phase = EA9StoryPhase::Off;
	bool bEnabled = true;
	float PhaseTime = 0.f;   // gerçek (genişletilmemiş) saniye
	float LastTouchdownVS = 0.f;
	int32 LoopCount = 0;
	bool bTouchdownBound = false;
	bool bFlashbackDone = false;
	bool bAlarmLoopOn = false;
	/** İlk turun başlangıç yakıtı (kg); her yeniden başlatmada buna dönülür. < 0 = henüz alınmadı. */
	float LoopStartMainFuelKg = -1.f;
	float LoopStartRCSFuelKg = -1.f;

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<UCameraComponent> FlashCamera;
	TWeakObjectPtr<APostProcessVolume> FlashVolume;
	double DescentStartTime = 0.0;
	FPostProcessSettings SavedPP;
	float SavedPPWeight = 1.f;
	float SavedFOV = 90.f;
	bool bPPSaved = false;

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> CabinLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> EngineLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RumbleLoop;   // BATCH 4: gövdeden iletilen alçak gümbürtü
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RCSLoop;      // BATCH 4: RCS itici tıslaması
	TArray<float> AudioDebug;
	int32 ExternalOverride = -1;
	float SmoothedThrust = 0.f;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> StaticLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> AlarmLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> ZaryaLoop;

	UPROPERTY(Transient) TObjectPtr<USoundBase> SndCabin;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndEngine;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndStatic;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndAlarm;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndQuindarOpen;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndQuindarClose;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndZarya;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndFlashIn;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndFlashOut;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndTubeWarm;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndContact;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndSuccess;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndCrash;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndCaution;
};
