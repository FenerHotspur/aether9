// BaseCockpitSwitch.h  (v2 — diegetic odak parlaması + koruma kapağı)
// Toggle Switch, Push Button ve Rotary Dial için ortak temel sınıf.
//
// Odak geri bildirimi tamamen sahne içidir: odaklanınca etiket materyalindeki
// "FocusGlow" parametresi yumuşakça yükselir. Ekrana hiçbir şey çizilmez.
//
// Koruma kapağı (Safety Guard): bHasGuard açıksa ilk basış kapağı kaldırır, ikinci
// basış şalteri hareket ettirir. Şalter 0 konumundayken odak ayrılınca kapak kapanır.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/InteractableInterface.h"
#include "BaseCockpitSwitch.generated.h"

class ABaseCockpitSwitch;
class UCurveFloat;
class USceneComponent;
class USoundAttenuation;
class USoundBase;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class ECockpitSwitchType : uint8
{
	/** Kollu şalter: MotionAxis etrafında RestValue..ActuatedValue derece döner. */
	ToggleSwitch,
	/** Basmalı buton: MotionAxis boyunca RestValue..ActuatedValue cm öteleme. */
	PushButton,
	/** Döner kadran: MotionAxis etrafında kademeli (detent) döner. */
	RotaryDial
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(
	FOnCockpitSwitchChanged,
	ABaseCockpitSwitch*, Switch,
	int32, NewPosition,
	float, NormalizedValue);

UCLASS(Blueprintable)
class AETHER9_API ABaseCockpitSwitch : public AActor, public IInteractableInterface
{
	GENERATED_BODY()

public:
	ABaseCockpitSwitch();

	virtual void Tick(float DeltaSeconds) override;

	// ---- IInteractableInterface ----
	virtual void OnFocusBegin_Implementation(APawn* Interactor) override;
	virtual void OnFocusEnd_Implementation(APawn* Interactor) override;
	virtual void OnInteractPressed_Implementation(APawn* Interactor) override;
	virtual void OnInteractReleased_Implementation(APawn* Interactor) override;
	virtual void OnInteractAxis_Implementation(APawn* Interactor, float AxisValue) override;
	virtual bool CanInteract_Implementation(const APawn* Interactor) const override;
	virtual FText GetInteractionPrompt_Implementation() const override;

	// ---- Genel API ----

	/** Konumu doğrudan ayarlar (sekans/senaryo sistemleri de bunu kullanır). */
	UFUNCTION(BlueprintCallable, Category = "Cockpit|Switch")
	void SetPosition(int32 NewPosition, bool bAnimate = true, bool bPlaySound = true);

	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	int32 GetPosition() const { return CurrentPosition; }

	/** 0..1 arası normalize konum. */
	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	float GetNormalizedValue() const;

	/** İki konumlu kontrollerde "açık mı?" kısayolu. */
	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	bool IsOn() const { return CurrentPosition > 0; }

	UFUNCTION(BlueprintCallable, Category = "Cockpit|Switch")
	void SetLocked(bool bNewLocked) { bLocked = bNewLocked; }

	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	bool IsLocked() const { return bLocked; }

	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	FName GetSwitchId() const { return SwitchId; }

	UFUNCTION(BlueprintCallable, Category = "Cockpit|Guard")
	void SetGuardOpen(bool bOpen, bool bPlaySound = true);

	/**
	 * Bakış taramasına karşı çarpışmayı açar / kapatır. Uçuş modunda şalterlere
	 * odaklanılmadığı için araç yüzlerce sorgu şeklini her kare taşımak zorunda kalmaz.
	 */
	UFUNCTION(BlueprintCallable, Category = "Cockpit|Switch")
	void SetCollisionActive(bool bActive);

	UFUNCTION(BlueprintPure, Category = "Cockpit|Guard")
	bool IsGuardOpen() const { return !bHasGuard || bGuardOpen; }

	/**
	 * Analog tetik on-izlemesi (kumanda): basmali butonda, tetik esigine kadar tus kismen iner (0..1 -> yolun en cok %45'i).
	 * Yalniz dinlenme konumunda ve animasyon yokken etkilidir; gercek basis (SetPosition) kaldigi yerden devam eder. Ses calmaz.
	 */
	UFUNCTION(BlueprintCallable, Category = "Cockpit|Switch")
	void SetPressPreview(float Alpha01);

	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	ECockpitSwitchType GetSwitchType() const { return SwitchType; }

	/** Eller için: hareketli parça, kapak, hareket ekseni (dünya uzayı, artan değer yönünde) ve değer aralığı. */
	UStaticMeshComponent* GetMovingMesh() const { return MovingMesh; }
	UStaticMeshComponent* GetGuardMesh() const { return bHasGuard ? GuardMesh.Get() : nullptr; }
	FVector GetMotionAxisWorld() const;
	bool IsGuardMoving() const { return bHasGuard && GuardAlpha > 0.01f && GuardAlpha < 0.99f; }
	float GetRestValue() const { return RestValue; }
	float GetActuatedValue() const { return ActuatedValue; }

	/** Hareketli parcanin su anki degeri (derece ya da cm) - test ve dogrulama icin. */
	UFUNCTION(BlueprintPure, Category = "Cockpit|Switch")
	float GetVisualValue() const { return CurrentValue; }

	/** Konum her değiştiğinde yayınlanır (uzay aracı sistemleri buna bağlanır). */
	UPROPERTY(BlueprintAssignable, Category = "Cockpit|Switch")
	FOnCockpitSwitchChanged OnSwitchChanged;

protected:
	virtual void BeginPlay() override;

	/** Blueprint tarafı: konum değişti (ışık yak, gösterge güncelle vb.). */
	UFUNCTION(BlueprintImplementableEvent, Category = "Cockpit|Switch", meta = (DisplayName = "On Position Changed"))
	void K2_OnPositionChanged(int32 NewPosition, float NormalizedValue);

	/** Blueprint tarafı: odak durumu değişti. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Cockpit|Switch", meta = (DisplayName = "On Focus Changed"))
	void K2_OnFocusChanged(bool bIsFocused);

	// ---- Bileşenler ----
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> SwitchRoot;

	/** Sabit gövde / çerçeve. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> HousingMesh;

	/** Hareket eden parça (kol, buton başlığı, kadran). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> MovingMesh;

	/** Etiket plakası. Odak parlaması bu mesh'in materyaline uygulanır. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> LabelMesh;

	/** Koruma kapağı (isteğe bağlı). Pivot menteşede olmalı. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> GuardMesh;

	// ---- Tanım ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch")
	ECockpitSwitchType SwitchType = ECockpitSwitchType::ToggleSwitch;

	/** Sistemlerin bu kontrolü bulması için benzersiz kimlik (ör. "DescentEngineArm"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch")
	FName SwitchId = NAME_None;

	/** Panele kazınmış etiket metni (ör. "DESCENT ENGINE ARM"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch")
	FText DisplayName;

	/** Konum sayısı. Toggle/Push için 2; kadran için kademe sayısı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch", meta = (ClampMin = "2", UIMin = "2"))
	int32 NumPositions = 2;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch", meta = (ClampMin = "0"))
	int32 InitialPosition = 0;

	/** Yaylı: basılıyken son konumda, bırakınca 0'a döner (kadranlarda yok sayılır). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch")
	bool bMomentary = false;

	/** Kilitliyken hareket etmez, yalnızca LockedSound çalar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Switch")
	bool bLocked = false;

	// ---- Hareket ----
	/** MovingMesh'in başlangıç yerel uzayında hareket ekseni. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Motion")
	FVector MotionAxis = FVector(0.0, 1.0, 0.0);

	/** Konum 0'daki değer (Toggle/Dial: derece, Push: cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Motion")
	float RestValue = -25.f;

	/** Son konumdaki değer (Toggle/Dial: derece, Push: cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Motion")
	float ActuatedValue = 25.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Motion", meta = (ClampMin = "0.0"))
	float AnimDuration = 0.09f;

	/** İsteğe bağlı 0..1 -> 0..1 eğrisi (mekanik "snap" hissi için). Boşsa ease-out kullanılır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Motion")
	TObjectPtr<UCurveFloat> AnimCurve;

	// ---- Kadran ----
	/** Analog girdi tam itiliyken saniyede kaç kademe döner. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Dial", meta = (ClampMin = "0.1"))
	float DialStepsPerSecond = 6.f;

	/** Son kademeden ilk kademeye sarar mı? */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Dial")
	bool bDialWraps = false;

	// ---- Koruma kapağı ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard")
	bool bHasGuard = false;

	/** GuardMesh'in başlangıç yerel uzayında menteşe ekseni. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard", meta = (EditCondition = "bHasGuard"))
	FVector GuardAxis = FVector(0.0, 1.0, 0.0);

	/** Kapağın açık konumdaki açısı (derece). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard", meta = (EditCondition = "bHasGuard"))
	float GuardOpenAngle = 110.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard", meta = (EditCondition = "bHasGuard", ClampMin = "0.01"))
	float GuardAnimDuration = 0.16f;

	/** Şalter 0 konumundayken odak ayrılınca kapak kendiliğinden kapansın mı? */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard", meta = (EditCondition = "bHasGuard"))
	bool bAutoCloseGuard = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard", meta = (EditCondition = "bHasGuard"))
	TObjectPtr<USoundBase> GuardOpenSound;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Guard", meta = (EditCondition = "bHasGuard"))
	TObjectPtr<USoundBase> GuardCloseSound;

	// ---- Ses ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	TObjectPtr<USoundBase> ActuateSound;

	/** Boşsa ActuateSound kullanılır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	TObjectPtr<USoundBase> ReleaseSound;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	TObjectPtr<USoundBase> LockedSound;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	TObjectPtr<USoundAttenuation> SoundAttenuation;

	/** Her tetiklemede perde ±bu kadar rastgele oynar (tekrar hissini kırar). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio", meta = (ClampMin = "0.0", ClampMax = "0.5"))
	float PitchVariance = 0.04f;

	/** BATCH 4: ses atanmamış kontrollere /Game/_Project/Audio/A9 varsayılanlarını yükle. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	bool bUseDefaultA9Sounds = true;

	/** Kollu şalterlerde panel arkasındaki rölenin gecikmeli, boğuk "tık"ı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	bool bRelayClick = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	TObjectPtr<USoundBase> RelaySound;

	/** DSKY ENTR/PRO/RSET/KEY REL: bilgisayarın kabul bip'i (boşsa yok). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Audio")
	TObjectPtr<USoundBase> ConfirmBeepSound;

	/** Test: PIE boyunca çalınan şalter / röle / bip ses sayısı (X, Y, Z). */
	UFUNCTION(BlueprintPure, Category = "Cockpit|Audio")
	static FVector GetDebugSoundCounts();

	UFUNCTION(BlueprintCallable, Category = "Cockpit|Audio")
	static void ResetDebugSoundCounts();

	// ---- Diegetic odak ----
	/** Etiket materyalindeki skaler parametre. 0 = normal, 1 = odakta. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Focus")
	FName FocusGlowParameter = TEXT("FocusGlow");

	/** Odaktayken parametreye yazılan en yüksek değer. Hafif tutun. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Focus", meta = (ClampMin = "0.0"))
	float FocusGlowIntensity = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Focus", meta = (ClampMin = "0.1"))
	float FocusGlowInterpSpeed = 12.f;

	/**
	 * Doğru (önerilen): parlama Custom Primitive Data ile yazılır. Materyal örneği
	 * oluşturulmaz, aynı materyali kullanan şalterler tek çizimde birleşmeye devam eder.
	 * Etiket materyali bu veriyi FocusGlowDataIndex dizininden okumalıdır.
	 * Yanlış: FocusGlowParameter adlı skaler parametreye yazılır (her şalter için ayrı materyal örneği).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Focus")
	bool bFocusGlowViaCustomPrimitiveData = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Focus", meta = (ClampMin = "0", ClampMax = "35"))
	int32 FocusGlowDataIndex = 0;

	/** Etiket mesh'i yoksa parlamayı gövde mesh'ine de uygula. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Focus")
	bool bGlowHousingToo = false;

private:
	float ValueForPosition(int32 Position) const;
	void ApplyVisual(float Value);
	void ApplyGuardVisual();
	void ApplyFocusGlow();
	void StepDial(int32 Direction);
	void PlaySwitchSound(USoundBase* Sound, float Volume = 1.f, float PitchScale = 1.f) const;
	void LoadDefaultSounds();
	void PlayDelayed(USoundBase* Sound, float Delay, float Volume, float Pitch, int32 CounterSlot);

	int32 CurrentPosition = 0;

	// Ana hareket animasyonu
	bool bAnimating = false;
	float CurrentValue = 0.f;
	float AnimStartValue = 0.f;
	float AnimTargetValue = 0.f;
	float AnimElapsed = 0.f;

	// MovingMesh'in başlangıç yerel dönüşümü
	FVector InitialRelativeLocation = FVector::ZeroVector;
	FQuat InitialRelativeQuat = FQuat::Identity;

	// Koruma kapağı
	bool bGuardOpen = false;
	float GuardAlpha = 0.f; // 0 kapalı, 1 açık
	FQuat GuardInitialQuat = FQuat::Identity;

	// Odak parlaması
	bool bFocused = false;
	float GlowAlpha = 0.f;

	float DialAccumulator = 0.f;
};
