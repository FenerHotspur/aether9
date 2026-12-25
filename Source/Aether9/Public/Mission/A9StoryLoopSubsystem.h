// A9StoryLoopSubsystem.h
// Aether-9 oynanabilir hikâye döngüsü (1969 iniş + 1957 Zarya-1 geri dönüşü), dünya alt sistemi.
//
//  Aşama 1  Uyanış      : karartmadan açılış, vakum tüpü/CRT ısınması, telsiz quindar + parazit, P63 alçalma başlar.
//  Aşama 2  Gerilim     : irtifa düştükçe stres; ~P64 bölgesinde 1202 yürütücü aşırı yükü + MASTER ALARM (kırılma).
//  Aşama 3  Geri dönüş  : zaman yavaşlar (0.06x), görüş daralır, kabin kırmızıya döner, 1957 anı kalp atışıyla araya girer; oyuncu nefesiyle çıkar, Zarya-1
//                         "bip-bip" sinyali parazitin içinden gelir; ~9 sn sonra sert kesmeyle kokpite dönüş.
//                         1202 hâlâ aktiftir: pilot RSET ile susturup inişi sürdürür (oynanış korunur).
//  Aşama 4  Sonuç       : temas düşey hızına göre YUMUŞAK / SERT / KAYIP; P68 özeti DSKY'de. Ardından
//                         karartma ve döngü baştan başlar (yeniden başlatma, kesintisiz).
//
//  O1 (Yörünge yaklaşması): NEW GAME artık Ay yörüngesinde başlar (P62). Pencerede siyah uzayda Ay küresi
//  görünür; araç döndürülerek / bakılarak kraterler izlenir. Ana motor (ve RCS) yörünge hızını düşürür,
//  irtifa 15 km'den yumuşakça alçalır, Ay büyür; fren bitince kısa karartmayla yüzey sahnesine (P63) geçilir.
//  Yüzey zaten aynı haritada yüklü olduğu için akış (streaming) sıçraması yoktur. a9.Yorunge 0|1|atla|durum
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
class AStaticMeshActor;
class UMaterialInstanceDynamic;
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
	Restarting,
	/** O1: Ay yörüngesi, motor kapalı (gözlem). */
	Orbit,
	/** O1: yörüngeden çıkış / fren yanması sürüyor. */
	Deorbit,
	/** O1: küreden yüzey sahnesine geçiş (kısa karartma). */
	Handoff
};

/** Temas / iniş kararı (Sonuç aşamasında geçerli). */
UENUM(BlueprintType)
enum class EA9LandingVerdict : uint8
{
	None,
	Soft,
	Hard,
	Failed
};

/** Kararın sebebi (sert iniş ve başarısızlıkta gösterilir). */
UENUM(BlueprintType)
enum class EA9LandingReason : uint8
{
	None,
	SinkRate,
	Drift,
	Tilt,
	FuelOut,
	TipOver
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

	/** Sefer yüzeydeyken döngü bekler: ufuk küresi, arazi ve sonuç olduğu gibi kalır. */
	void SetHeld(bool bHold) { bHeld = bHold; }
	/** Kayıttan: aracı inmiş olarak verilen yere koyar (ufuk küresi kurulur). */
	void PrepareLanded(const FTransform& Where);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Story")
	void RestartLoop();

	/** Yörüngeyi atlayıp doğrudan motorlu alçalmadan (900 m) başlatır. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Story")
	void RestartFromDescent();

	/** Test: geri dönüşü hemen başlatır. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Story")
	void ForceFlashback();
	/** Panik doruğu geçti: oyuncu nefesini toplayabilir (A basılı). */
	bool WantsBreath() const { return Phase == EA9StoryPhase::Flashback && !bMemory && PhaseTime > PanicMemoryEnd && Calm < 1.f; }
	float GetCalm() const { return Calm; }
	static constexpr float PanicMemoryEnd = 8.9f;

	UFUNCTION(BlueprintPure, Category = "Aether9|Story")
	EA9StoryPhase GetPhase() const { return Phase; }

	// ---- İniş sonucu ----
	UFUNCTION(BlueprintPure, Category = "Aether9|Landing")
	EA9LandingVerdict GetVerdict() const { return Verdict; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Landing")
	EA9LandingReason GetVerdictReason() const { return VerdictReason; }

	/** [0 düşey hız m/s, 1 yatay hız m/s, 2 eğim derece, 3 kalan yakıt 0..1]. */
	UFUNCTION(BlueprintPure, Category = "Aether9|Landing")
	TArray<float> GetTouchdownReport() const { return { LastTouchdownVS, LastTouchdownHS, LastTouchdownTilt, LastTouchdownFuel }; }

	/** Ana tank uçuşta bitti mi? */
	UFUNCTION(BlueprintPure, Category = "Aether9|Landing")
	bool IsFuelExhausted() const { return bFuelOut; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Orbit")
	float GetOrbitProgress() const { return OrbitProgress; }

	/** Sonuç aşamasındaysa beklemeden yeni denemeye geçer. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Landing")
	void RequestRetry();

	/** Temas değerlerinden karar üretir (saf fonksiyon; test edilebilir). */
	UFUNCTION(BlueprintPure, Category = "Aether9|Landing")
	static EA9LandingVerdict JudgeLanding(float VerticalSpeed, float HorizontalSpeed, float TiltDeg, EA9LandingReason& OutReason);

	/** BATCH 4 test: [motor ses, gumbur, RCS, kabin ses, motor kesim Hz, kabin kesim Hz, itki 0..1, dis gorunum 0/1]. */
	UFUNCTION(BlueprintPure, Category = "Aether9|Audio")
	TArray<float> GetAudioDebug() const { return AudioDebug; }

	/** Test: dış (gövde kamerası) akustiğini zorla (-1 = kameraya göre, 0 = kokpit, 1 = dış). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Audio")
	void SetExternalOverride(int32 Mode) { ExternalOverride = Mode; }

	static const TCHAR* PhaseName(EA9StoryPhase P);

	// ---- O1: yörünge yaklaşması ----
	/** NEW GAME yörüngede mi başlasın (true) yoksa eski gibi doğrudan alçalmada mı (false). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Orbit")
	void SetOrbitStartEnabled(bool bEnable) { bOrbitStart = bEnable; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Orbit")
	bool IsOrbitStartEnabled() const { return bOrbitStart; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Orbit")
	bool IsOrbitActive() const { return bOrbitActive; }
	/** Yörüngede görünen Ay küresi (yoksa null). */
	AStaticMeshActor* GetMoonActor() const { return MoonActor; }

	/** Test / sabırsız oyuncu: freni tamamlanmış say, yüzey sahnesine geç. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Orbit")
	void SkipOrbit();

	/** Uzak ufuk: alçalmada Ay küresi arazinin altında dev zemin olarak kalsın mı (a9.Yorunge zemin0|zemin1). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Orbit")
	void SetMoonBackdropEnabled(bool bEnable);

	/** Yörüngeyi iptal eder, aracı gerçek fiziğe bırakır (a9.Inis ve hikâye kapatma için). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Orbit")
	void AbortOrbit();

	/**
	 * Test: [0 irtifa m, 1 yatay hız m/s, 2 düşey hız m/s, 3 ilerleme 0..1, 4 Ay açısal yarıçapı derece,
	 *        5 gizlenen yüzey aktörü, 6 ana yakıt kg, 7 iniş bölgesi (-1 kapalı / 0 güvensiz / 1 güvenli),
	 *        8 zemin eğimi derece, 9 yörünge aktif 0/1, 10 Ay küresi var 0/1, 11 iniş bölgesi ses sayacı,
	 *        12 güneş lux, 13 evre cos (1 = dolunay), 14 Ay malzemesi yüklendi 0/1, 15 uzağa itilen gök cismi sayısı].
	 */
	UFUNCTION(BlueprintPure, Category = "Aether9|Orbit")
	TArray<float> GetOrbitDebug() const { return OrbitDebug; }

	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitStartAltitudeM = 15000.f;
	/** m/s: 15 km'de dairesel Ay yörüngesi hızı. */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitSpeedMs = 1673.f;
	/** m: frenin bittiği ve yüzey sahnesinin (P63) devraldığı irtifa. */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitHandoffAltitudeM = 2500.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitHandoffVerticalSpeed = -25.f;
	/** m/s²: tam gazda yörünge hızının düşüşü (zaman sıkıştırmalı: tam gazda fren ~76 sn). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitBrakeAccel = 22.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitRCSBrakeAccel = 3.f;
	/** kg: yörünge freni için ek yakıt; fren bitince tank eski iniş başlangıç değerine iner. */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float OrbitFuelBudgetKg = 1200.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float MoonRadiusCm = 1000000.f;
	/** Ay'ın görünen yarıçapı irtifadan hesaplanır: asin(R / (R + h)). 15 km'de 82,5 derece: ufuk pencereyi boydan boya keser. */
	static constexpr double MoonTrueRadiusM = 1737400.0;
	/** cm: yüzeye inildiğinde kürenin vardığı yarıçap (arazinin altında dev zemin = uzak ufuk). 300 km. */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float MoonBackdropRadiusCm = 30000000.f;
	/** cm: dev zeminin tepesi, aracın altındaki arazi noktasının bu kadar altında durur (araziyi delmesin). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float MoonBackdropDepthCm = 15000.f;
	/** Derece/sn: 15 km'de 1673 m/s, Ay'ın çevresinde 0,055 derece eder. Hızlısı zemini bulanık akıtıyordu. */
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float MoonSpinDegPerSec = 0.055f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float MoonBrightness = 0.08f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Orbit") float MoonAmbient = 0.0004f;
	// ---- O1: iniş bölgesi ipuçları ----
	UPROPERTY(EditAnywhere, Category = "Aether9|LandingZone") float LZCueAltitudeM = 150.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|LandingZone") float LZMaxSlopeDeg = 8.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|LandingZone") float LZMaxHorizontalSpeed = 2.f;

	/** Başlangıç irtifası ve düşey hız (gerçek iniş profili: P63 ~-20 m/s). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float StartAltitudeM = 900.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float StartVerticalSpeed = -20.f;
	/** 1202 kırılmasının tetiklendiği gerçek irtifa (m). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float CrisisAltitudeM = 380.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float FlashbackTimeDilation = 0.06f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Story") float OutcomeHoldSeconds = 25.f;
	/** Yakıt bittikten sonra hâlâ yüksekteyse sonucun ilan edilmesine kadar geçen süre (sn). */
	UPROPERTY(EditAnywhere, Category = "Aether9|Landing") float FuelOutVerdictDelay = 9.f;
	UPROPERTY(EditAnywhere, Category = "Aether9|Landing") float TipOverVerdictTiltDeg = 35.f;

private:
	void SetPhase(EA9StoryPhase NewPhase);
	ASpacecraftActor* ResolveCraft();
	UCameraComponent* ResolveViewCamera() const;
	void StartDescent();
	void TickAudio(float RealDt);
	void TickPanic(float RealDt);
	void ShowMemory(bool bShow, int32 View, float Seconds);
	void EndFlashback();
	void PlayOneShot(USoundBase* Sound, float Volume = 1.f, float Pitch = 1.f);
	UAudioComponent* MakeLoop(USoundBase* Sound, float Volume);
	void Fade(float From, float To, float Seconds, bool bHold);
	void LoadSounds();

	// O1
	void StartOrbit();
	void TickOrbit(float GameDt, bool bAllowBraking);
	void FinishHandoff();
	void EndOrbit(bool bKeepBackdrop);
	void SpawnMoon();
	void UpdateMoon(float GameDt, float E);
	void HideSurface(bool bHide);
	void TickLandingZone(float RealDt);
	void UpdateOrbitDebug();
	void PushSkyBodies();
	void RestoreSkyBodies();

	UFUNCTION()
	void HandleTouchdown(float VerticalSpeed, float HorizontalSpeed);

	EA9StoryPhase Phase = EA9StoryPhase::Off;
	bool bEnabled = true;
	bool bHeld = false;
	float PhaseTime = 0.f;   // gerçek (genişletilmemiş) saniye
	float LastTouchdownVS = 0.f;
	float LastTouchdownHS = 0.f;
	float LastTouchdownTilt = 0.f;
	float LastTouchdownFuel = 0.f;
	EA9LandingVerdict Verdict = EA9LandingVerdict::None;
	EA9LandingReason VerdictReason = EA9LandingReason::None;
	bool bFuelOut = false;
	float FuelOutTime = 0.f;
	void ResetVerdict();
	void ApplyEasyDifficulty();
	void LeaveOutcome();
	/** Yeni tur hep aynı bölgede başlar: önceki turda uzağa sürüklenen araç başlangıç noktasının üstüne alınır. */
	FVector HomeAbove(ASpacecraftActor* C, float AltitudeM, float CurrentAltM);
	FVector HomeLocation = FVector::ZeroVector;
	FVector HomeBase = FVector::ZeroVector;   // haritadaki ilk yer
	bool bHomeKnown = false;
	bool bEasyDifficultyApplied = false;
	void RecordTouchdown(float VerticalSpeed, float HorizontalSpeed);
	void ApplyFailureEffects();
	bool TickFuelExhaustion(float RealDt);
	int32 LoopCount = 0;
	bool bTouchdownBound = false;
	bool bFlashbackDone = false;
	bool bAlarmLoopOn = false;
	/** İlk turun başlangıç yakıtı (kg); her yeniden başlatmada buna dönülür. < 0 = henüz alınmadı. */
	float LoopStartMainFuelKg = -1.f;
	float LoopStartRCSFuelKg = -1.f;

	// O1 durum
	bool bOrbitStart = true;
	bool bOrbitNextBoot = true;
	bool bOrbitActive = false;
	bool bMoonDirCaptured = false;
	FVector OrbitParkLocation = FVector::ZeroVector;
	FVector MoonDirStart = FVector::ForwardVector;
	FVector MoonSpinAxis = FVector::RightVector;
	FQuat MoonBaseRotation = FQuat::Identity;
	float OrbitAltM = 0.f;
	float OrbitVh = 0.f;
	float OrbitVv = 0.f;
	float OrbitProgress = 0.f;
	float MoonSpinDeg = 0.f;
	float MoonSpinAtDescent = 0.f;
	float MoonAngularRadiusDeg = 0.f;
	float MoonSunLux = 10.f;
	float MoonMeshRadius = 100.f;
	bool bMoonBackdrop = true;
	FVector MoonGround = FVector::ZeroVector;
	FVector MoonToSunReal = FVector::UpVector;
	float MoonPhaseCos = 0.f;
	FVector MoonToSun = FVector::UpVector;
	int32 LZState = -1;
	float LZTimer = 0.f;
	int32 LZCueCount = 0;
	TArray<float> OrbitDebug;
	TArray<TWeakObjectPtr<AActor>> HiddenSurface;
	/** Uzak ufuk açıkken sonsuza itilen gök cisimleri (ör. Dünya) ve özgün dönüşümleri. */
	TArray<TPair<TWeakObjectPtr<AActor>, FTransform>> SkyBodies;
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> MoonActor;
	/** Arazinin eteği (6-20 km): ayrıntılı arazi ile ufuk küresi arasında yuvarlak, noktalanarak sönen geçiş. */
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> MoonApron;
	void ShowApron(bool bShow);
	bool bApronShown = false;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> MoonMID;

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<UCameraComponent> FlashCamera;
	TWeakObjectPtr<APostProcessVolume> FlashVolume;
	/** Panik (1202): 0..1 şiddet, oyuncunun nefesiyle iner; kalp fazı atımda bir kez 1'i geçer. */
	float Panic = 0.f;
	float Calm = 0.f;
	float HeartPhase = 0.f;
	float HeartKick = 0.f;
	float BreathHeld = 0.f;
	bool bMemory = false;
	TMap<TWeakObjectPtr<class USkyLightComponent>, float> SkySaved;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PanicMID;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndHeart;
	TWeakObjectPtr<AActor> MemoryCamera;
	TWeakObjectPtr<AActor> PanicSavedView;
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
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> BreathLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> AlarmLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> ZaryaLoop;

	UPROPERTY(Transient) TObjectPtr<USoundBase> SndCabin;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndEngine;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndStatic;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndBreath;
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
