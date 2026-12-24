// A9LandingGuideSubsystem.h
// İniş rehberi: görev kontrol telsizi + kokpitteki fiziksel mesaj ünitesi + sıradaki kontrolün parlaması.
//
//  - Mesaj ünitesi pencerenin alt çerçevesine takılı küçük bir ekrandır (3 satır). HUD değildir: Bara A'dan beslenir,
//    kabinle birlikte hareket eder, enerji kesilince söner.
//  - Telsiz satırları /Game/_Project/Audio/A9/Telsiz altındaki seslerdir; ses yoksa yalnız yazı gösterilir.
//  - Vurgulama: sıradaki kontrolün kendi mesh'ine yarı saydam parlama (overlay material) verilir. Yeni ışık yok.
//  - Sonuç (başarı / sert iniş / başarısızlık) aynı ünitede gösterilir; PRO ile yeniden denenir.
//
// CVar: a9.Rehber 0|1   a9.RehberEkran "mesafe_cm pitch yaw genislik_cm"   Komut satırı: -A9Rehber=0

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9LandingGuideSubsystem.generated.h"

class AAstronautPawn;
class ABaseCockpitSwitch;
class ASpacecraftActor;
class AStaticMeshActor;
class UAudioComponent;
class UMaterialInterface;
class UMeshComponent;
class USoundBase;
class UTextRenderComponent;
struct FSpacecraftTelemetry;

/** Rehberin gösterdiği adım. */
UENUM(BlueprintType)
enum class EA9GuideStep : uint8
{
	None,
	OrbitBurn,
	Braking,
	Alarm,
	Approach,
	Final,
	FuelOut,
	Result
};

/** Parlatılacak kontrol. */
UENUM(BlueprintType)
enum class EA9GuideTarget : uint8
{
	None,
	Throttle,
	Stick,
	DskyReset,
	DskyProceed,
	/** TargetSwitch kimliğindeki şalter (kokpit açılışı). */
	Switch
};

UCLASS()
class AETHER9_API UA9LandingGuideSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	UFUNCTION(BlueprintPure, Category = "Aether9|Guide")
	EA9GuideStep GetStep() const { return Step; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Guide")
	EA9GuideTarget GetTarget() const { return Target; }

	/** Test: ekrandaki üç satır, adım, hedef ve çalınan telsiz satırları (JSON). */
	UFUNCTION(BlueprintPure, Category = "Aether9|Guide")
	FString GetDebugState() const;

	/** İrtifaya göre istenen düşey hız (m/s, negatif). Son inişte bilgisayarın hedefi kullanılır. */
	UFUNCTION(BlueprintPure, Category = "Aether9|Guide")
	static float GetProfileSinkRate(float AltitudeM);

	/** Başka bir görev (Dünya'ya dönüş) mesaj ünitesini ve telsizi kullanır; ClearExternal ile geri verir. */
	void SetExternal(const FString& Line1, const FString& Line2, const FString& Line3, const FColor& Color, const FString& Arrow = FString());
	void ClearExternal();
	/** Satır görev başına bir kez söylenir. */
	/** Görev telsizi şu an konuşuyor. */
	bool IsRadioTalking() const { return Clock < RadioBusyUntil - 0.5f; }
	bool IsAlarmOn() const;
	/** Mesaj ünitesinde şu an yazan görev satırı. */
	FString TaskText() const { return ShownText[1].IsEmpty() ? ShownText[0] : ShownText[1]; }
	void ExternalSay(FName Line, bool bUrgent);
	/** Başka görevin ekrana yazdığı görev ve düğme satırı (kokpit dışındaki büyük kart için). */
	bool External(FString& OutTask, FString& OutHow) const { OutTask = ExternalScreen.Line2; OutHow = ExternalScreen.Line3; return bExternal; }
	float GetStepTime() const { return StepTime; }

private:
	struct FScreen
	{
		FString Line1;
		FString Line2;
		FString Line3;
		FColor Color = FColor(110, 255, 140);
		FString Mark;   // A9Semiotic: dikkat "!", kritik "!!!"; renk karartılmadan önce belirlenir
		/** Full rehber: ünitenin üstünde büyük yön oku ("> > >"). */
		FString Arrow;
	};

	bool bExternal = false;
	FScreen ExternalScreen;

	ASpacecraftActor* ResolveCraft();
	void EnsureUnit(const AAstronautPawn* Pilot);
	void SetScreen(const FScreen& S);
	void ShowUnit(bool bShow);

	void ResetRun();
	void TickSteps(float Dt, AAstronautPawn* Pilot, FScreen& Out);
	void BuildFlightAdvice(float Dt, const FSpacecraftTelemetry& T, float TargetVS, bool bAuto, FScreen& Out);
	void BuildResult(FScreen& Out);
	void TickCalls(const FSpacecraftTelemetry& T, float FuelSeconds);
	void TickEasyFinal(float AltitudeM);
	void TickKeyboard(AAstronautPawn* Pilot);
	void TickTestPilot(float Dt);
	void TickHelper(float Dt);

	void SetTarget(EA9GuideTarget NewTarget);
	void BuildPowerUp(AAstronautPawn* Pilot, FScreen& Out);
	FName TargetSwitch;
	void ApplyHighlight(EA9GuideTarget Which, bool bOn);
	void CollectMeshes(EA9GuideTarget Which, TArray<UMeshComponent*>& Out);

	/** Satırı bir tur içinde bir kez (bRepeat ise en az Cooldown sn arayla) sıraya koyar. */
	void Say(FName Line, float Cooldown = -1.f, bool bUrgent = false);
	void TickRadio();
	void StopRadio();

	UFUNCTION()
	void HandleProceed();

	TWeakObjectPtr<ASpacecraftActor> Craft;
	bool bProceedBound = false;
	bool bDialTried = false;
	bool bPilotSawResult = false;
	float PilotLogTime = 0.f;

	// Mesaj ünitesi
	TWeakObjectPtr<AStaticMeshActor> Unit;
	TArray<TWeakObjectPtr<UTextRenderComponent>> Lines;   // 3 satır + ok
	FString ShownMark;
	double LastCautionTone = -100.0;
	FString ShownText[4];
	FColor ShownColor = FColor::Black;
	bool bUnitVisible = false;
	FString UnitSetting;
	bool bLastInputPad = true;

	// Adım durumu
	EA9GuideStep Step = EA9GuideStep::None;
	float StepTime = 0.f;
	float Clock = 0.f;
	int32 Advice = 0;         // geçerli öneri
	int32 PendingAdvice = 0;
	float PendingTime = 0.f;
	float AdviceTime = 0.f;
	int32 FinalBand = -1;
	uint8 LastPhase = 0;

	// Vurgu
	EA9GuideTarget Target = EA9GuideTarget::None;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> GlowMaterial;
	TArray<TWeakObjectPtr<UMeshComponent>> GlowMeshes;

	// Telsiz
	TArray<FName> Queue;
	TMap<FName, float> SaidAt;
	TArray<FName> SpokenLog;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	/** Sıradaki telsiz sesi arka planda yüklenirken. */
	FName LineLoading;
	TSharedPtr<struct FStreamableHandle> LineLoad;
	UPROPERTY(Transient) TObjectPtr<class UA9CaptionWidget> Caption;
	float RadioBusyUntil = 0.f;

	// Klavye kısayolu (R = RSET, Enter = PRO): bırakma zamanı
	TWeakObjectPtr<ABaseCockpitSwitch> HeldKey;
	float HeldKeyTime = 0.f;
};
