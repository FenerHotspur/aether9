// AstronautPawn.h  (v2 — hibrit Flight / Panel modu, kalıcı gaz kolu girdileri)
// Koltukta oturan astronot: serbest kafa hareketi, bakış odaklı etkileşim,
// uçuş girdileri, kamera sarsıntısı ve kask vizörü efekti.
//
// Kontrol modu:
//  - Varsayılan FLIGHT. "Hold Panel" tuşu basılı tutulduğu sürece geçici olarak PANEL
//    moduna geçilir; bırakılınca Flight'a dönülür. "Toggle Panel Lock" (Y) modu kalıcı
//    kilitler/açar. Etkin mod = kilit VEYA basılı tutma.
//  - Panel modunda uçuş girdileri sıfırlanır; gaz kolu araçta olduğu yerde kalır.
//
// Tasarım notları:
//  - Kafa dönüşü ControlRotation ile değil, koltuğa GÖRELİ tutulur (LWC güvenli).
//  - Pawn aracı simüle etmez; ham uçuş girdilerini sunar. Kalıcı gaz değeri araçtadır.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "AstronautPawn.generated.h"

class UCameraComponent;
class UCameraShakeBase;
class UEnhancedInputLocalPlayerSubsystem;
class UForceFeedbackEffect;
class UInputAction;
class UInputMappingContext;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class USceneComponent;
class UStaticMeshComponent;
struct FInputActionValue;

UENUM(BlueprintType)
enum class EAstronautControlMode : uint8
{
	/** Eller kumandada: LS = pitch/roll, yaw tuşları, RT/LT = gaz artır/azalt. */
	Flight,
	/** Eller panelde: RT = etkileşim, LT = yakın bakış, D-pad/LS = kadran. */
	Panel
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnFocusedInteractableChanged, AActor*, NewFocus, FText, Prompt);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnControlModeChanged, EAstronautControlMode, NewMode, bool, bLocked);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnAstronautCameraRequest);

UCLASS(Blueprintable)
class AETHER9_API AAstronautPawn : public APawn
{
	GENERATED_BODY()

public:
	AAstronautPawn();

	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void PawnClientRestart() override;
	/** Girdi kesilince basılı kalan çubuk ve tetik de bırakılır; yoksa "bırakıldı" haberi hiç gelmez ve boş gemi iticilerini çalıştırır. */
	virtual void DisableInput(APlayerController* PlayerController) override;
	/** Bu etiketi taşıyan bir bakışta (insansız uçak, Mars gemisi, odalar) kokpitin tuşları kapalıdır: aynı çubuk iki aracı birden sürmez. */
	static const FName AwayTag;
	/** Oyuncu şu an başka bir sahnede mi (insansız uçak, Mars gemisi, odalar, istasyon içi, fotoğraf)? O sırada kabin, sefer, kamera ve tablet tuş dinlemez. */
	static bool IsAway(const UWorld* World);

	// ---- Kontrol modu ----
	UFUNCTION(BlueprintPure, Category = "Astronaut|Input")
	EAstronautControlMode GetControlMode() const { return ControlMode; }

	/** Panel modunu kalıcı kilitler / açar (Y tuşu ve sekanslar bunu kullanır). */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Input")
	void SetPanelLocked(bool bLocked);

	UFUNCTION(BlueprintPure, Category = "Astronaut|Input")
	bool IsPanelLocked() const { return bPanelLocked; }

	// ---- Uçuş girdileri (araç okur; Panel modunda hepsi sıfırdır) ----
	/** Sol çubuk: X = roll, Y = pitch (-1..1). */
	UFUNCTION(BlueprintPure, Category = "Astronaut|Flight")
	FVector2D GetAttitudeInput() const { return AttitudeInput + TestAttitude; }

	/** Test pilotu: çubuğa eklenir (oyuncu girdisi değildir). */
	void SetTestAttitude(const FVector2D& In) { TestAttitude = In; }
	/** Pencere ya da dış kamera açık: bakış girdisi başı çevirmez, kokpit odağı kapanır. Uçuş girdisi etkilenmez. */
	void SetOutsideLook(bool bOutside) { bOutsideLook = bOutside; }
	FVector2D GetLookInput() const { return LookInput; }

	UFUNCTION(BlueprintPure, Category = "Astronaut|Visor")
	float GetStressLevel() const { return StressLevel; }

	UFUNCTION(BlueprintPure, Category = "Astronaut|Camera")
	UCameraComponent* GetViewCamera() const { return Camera; }

	UFUNCTION(BlueprintPure, Category = "Astronaut|Camera")
	float GetDefaultFOV() const { return DefaultFOV; }

	/** -1 (sol) .. +1 (sağ). */
	UFUNCTION(BlueprintPure, Category = "Astronaut|Flight")
	float GetYawInput() const { return YawInput; }

	/** 0..1: gaz kolunu yukarı itme isteği (RT). */
	UFUNCTION(BlueprintPure, Category = "Astronaut|Flight")
	float GetThrottleIncreaseInput() const { return bSuppressThrottle ? 0.f : ThrottleIncreaseRaw; }

	/** 0..1: gaz kolunu aşağı çekme isteği (LT). */
	UFUNCTION(BlueprintPure, Category = "Astronaut|Flight")
	float GetThrottleDecreaseInput() const { return bSuppressThrottle ? 0.f : ThrottleDecreaseRaw; }

	/** Sınama: başı bu noktaya çevirir. */
	bool AimHeadAt(const FVector& WorldPoint);

	// ---- Etkileşim ----
	UFUNCTION(BlueprintPure, Category = "Astronaut|Interaction")
	AActor* GetFocusedInteractable() const { return FocusedActor.Get(); }

	// ---- Kamera sarsıntısı ----
	/** Sürekli motor titreşimi. 0 = kapalı, 1 = tam itki. Her karede çağrılabilir. */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Camera")
	void SetEngineVibration(float Intensity);

	/** Tek seferlik darbe (motor ateşleme, ayrılma, yere temas). */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Camera")
	void PlayImpactShake(float Scale = 1.f);

	UFUNCTION(BlueprintCallable, Category = "Astronaut|Camera")
	void RecenterHead();
	/** Başı hemen dinlenme açısına alır (sahne başında). */
	void ResetHead();

	/** Bas acilari (yaw, pitch; derece, koltuk cercevesi). Kumanda odak atlamasi icin. */
	UFUNCTION(BlueprintPure, Category = "Astronaut|Camera")
	FVector2D GetHeadAngles() const { return FVector2D(HeadYaw, HeadPitch); }

	/** Dunya noktasina bakmak icin gereken bas acilari (sinirlara kirpilir). */
	UFUNCTION(BlueprintPure, Category = "Astronaut|Camera")
	bool GetHeadAnglesTo(const FVector& WorldPoint, float& OutYaw, float& OutPitch) const { return ComputeHeadAnglesTo(WorldPoint, OutYaw, OutPitch); }

	/** Basi verilen acilara hemen cevirir (panel modunda sol cubukla komsu kontrole atlama). */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Camera")
	void SnapHeadTo(float Yaw, float Pitch);

	/** Ana menü: baş sabit bir kadraja döner (bakış girdisi yok sayılır) ve FOV ayarlanır. false = normal bakışa dön. */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Camera")
	void SetMenuLook(bool bActive, float Yaw, float Pitch, float FOV, FVector EyeOffset = FVector::ZeroVector);

	UFUNCTION(BlueprintPure, Category = "Astronaut|Camera")
	bool IsMenuLookActive() const { return bMenuLook; }

	/**
	 * Hızlı odak (DSKY): basılı tutulduğu sürece baş QuickFocusTag etiketli kokpit aygıtına döner ve
	 * FOV daralır; aygıta varınca ince bakış serbesttir. Bırakınca baş önceki bakışına geri döner.
	 */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Camera")
	void SetQuickFocusHeld(bool bHeld);

	UFUNCTION(BlueprintPure, Category = "Astronaut|Camera")
	bool IsQuickFocusActive() const { return bQuickFocusHeld; }

	// ---- Vizör ----
	/** 0..1: nefes hızı ve buğu miktarını ölçekler (stres / efor). */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Visor")
	void SetStressLevel(float NewStress);

	/** 0..1: G yükü kaynaklı kenar kararması. */
	UFUNCTION(BlueprintCallable, Category = "Astronaut|Visor")
	void SetGForceVignette(float NewAmount);

	// ---- Olaylar ----
	UPROPERTY(BlueprintAssignable, Category = "Astronaut|Events")
	FOnFocusedInteractableChanged OnFocusedInteractableChanged;

	/** Mod değişti. bLocked: Y ile kilitli mi (yoksa geçici basılı tutma mı). */
	UPROPERTY(BlueprintAssignable, Category = "Astronaut|Events")
	FOnControlModeChanged OnControlModeChanged;

	/** Sıradaki gövde kamerasına geç (araç dinler). */
	UPROPERTY(BlueprintAssignable, Category = "Astronaut|Events")
	FOnAstronautCameraRequest OnCycleExternalCameraRequested;

	/** Kokpit (kask) görüşüne dön. */
	UPROPERTY(BlueprintAssignable, Category = "Astronaut|Events")
	FOnAstronautCameraRequest OnCockpitViewRequested;

protected:
	virtual void BeginPlay() override;

	// ---- Bileşenler ----
	/** Koltuk referans noktası. Pawn, araçtaki koltuk soketine buradan bağlanır. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> SeatRoot;

	/** Boyun ekseni; kafa dönüşü buraya uygulanır. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> HeadPivot;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UCameraComponent> Camera;

	/** Kameraya bağlı kask camı / çerçevesi (isteğe bağlı mesh). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> VisorMesh;

	// ---- Enhanced Input: bağlamlar ----
	/** Her zaman açık: bakış, A ile etkileşim, mod tuşları. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Contexts")
	TObjectPtr<UInputMappingContext> BaseMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Contexts")
	TObjectPtr<UInputMappingContext> FlightMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Contexts")
	TObjectPtr<UInputMappingContext> PanelMappingContext;

	// ---- Enhanced Input: taban eylemleri ----
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> InteractAction;

	/** Basılı tutulduğu sürece geçici Panel modu. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> HoldPanelAction;

	/** Panel modunu kalıcı kilitle / aç. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> TogglePanelLockAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> RecenterHeadAction;

	/** Gövdeye sabit dış kameralar arasında dolaş. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> CycleExternalCameraAction;

	/** Kokpit görüşüne dön. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> CockpitViewAction;

	/** Basılı tut: DSKY'ye hızlı odak (uçuş ve panel modunda). */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Base")
	TObjectPtr<UInputAction> QuickFocusAction;

	// ---- Enhanced Input: panel eylemleri ----
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Panel")
	TObjectPtr<UInputAction> DialAdjustAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Panel")
	TObjectPtr<UInputAction> FocusZoomAction;

	// ---- Enhanced Input: uçuş eylemleri ----
	/** Axis2D: X = roll, Y = pitch. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Flight")
	TObjectPtr<UInputAction> AttitudeAction;

	/** Axis1D: -1 sol, +1 sağ. */
	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Flight")
	TObjectPtr<UInputAction> YawAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Flight")
	TObjectPtr<UInputAction> ThrottleIncreaseAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Actions|Flight")
	TObjectPtr<UInputAction> ThrottleDecreaseAction;

	/** Oyun Panel modu kilitli başlasın mı? (Varsayılan: hayır, Flight.) */
	UPROPERTY(EditDefaultsOnly, Category = "Input")
	bool bStartWithPanelLocked = false;

	/**
	 * Mod değişiminde aynı tetik iki anlama gelmesin diye koruma süresi (sn).
	 * Ör. RT ile şaltere basarken panel tuşu bırakılırsa, RT bırakılana kadar gaz artmaz.
	 */
	UPROPERTY(EditDefaultsOnly, Category = "Input", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float ModeSwitchGuardTime = 0.2f;

	// ---- Kafa hareketi ----
	/** Çubuk tam itiliyken derece/saniye. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "1.0"))
	float HeadTurnSpeed = 110.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "0.0", ClampMax = "180.0"))
	float MaxHeadYaw = 110.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "-90.0", ClampMax = "0.0"))
	float MinHeadPitch = -60.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "0.0", ClampMax = "90.0"))
	float MaxHeadPitch = 35.f;

	/**
	 * Kafanın oturduğu ve geri döndüğü eğim (derece). Negatif = aşağı: koltuktan hem
	 * pencere hem gösterge paneli kadraja girer.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "-60.0", ClampMax = "30.0"))
	float RestHeadPitch = -14.f;

	/** Girdi yumuşatma hızı (yüksek = daha keskin). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "1.0"))
	float LookSmoothing = 14.f;

	/** Panel modunda bir kontrole odaklıyken bakış hızı çarpanı (gamepad nişan yardımı). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "0.1", ClampMax = "1.0"))
	float FocusLookSlowdown = 0.55f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Head Look", meta = (ClampMin = "1.0"))
	float RecenterSpeed = 6.f;

	// ---- Yakın bakış ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Zoom", meta = (ClampMin = "10.0", ClampMax = "120.0"))
	float DefaultFOV = 85.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Zoom", meta = (ClampMin = "10.0", ClampMax = "120.0"))
	float ZoomedFOV = 45.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Zoom", meta = (ClampMin = "0.1", ClampMax = "1.0"))
	float ZoomLookSlowdown = 0.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Zoom", meta = (ClampMin = "1.0"))
	float ZoomInterpSpeed = 9.f;

	// ---- Hızlı odak (DSKY) ----
	/** Aracın bağlı aktörlerinde bu etiketi taşıyan aygıt hedeflenir. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Quick Focus")
	FName QuickFocusTag = TEXT("QuickFocus");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Quick Focus", meta = (ClampMin = "10.0", ClampMax = "120.0"))
	float QuickFocusFOV = 30.f;

	/** Başın hedefe dönüş / geri dönüş hızı (interp). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Quick Focus", meta = (ClampMin = "1.0"))
	float QuickFocusTurnSpeed = 9.f;

	/** Odaktayken ince bakış hız çarpanı (tuş seçmek için). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Quick Focus", meta = (ClampMin = "0.05", ClampMax = "1.0"))
	float QuickFocusLookSlowdown = 0.3f;

	// ---- Etkileşim taraması ----
	/** cm. Kol mesafesi. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = "10.0"))
	float InteractionRange = 140.f;

	/** cm. Küre taraması; küçük şalterleri gamepad ile yakalamayı kolaylaştırır. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = "0.0"))
	float InteractionTraceRadius = 2.5f;

	/** K2: hızlı odak (DSKY) ya da yakın bakışta nişan yardımı yarıçapı çarpanı (sık tuşlarda komşuya kaymasın). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = "0.1", ClampMax = "1.0"))
	float PrecisionTraceRadiusScale = 0.4f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	TEnumAsByte<ECollisionChannel> InteractionTraceChannel = ECC_Visibility;

	/** Bir kontrole basıldığında kısa titreşim. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	TObjectPtr<UForceFeedbackEffect> InteractForceFeedback;

	/** Bakış bir kontrole oturduğunda çok kısa, keskin dokunsal darbe (diegetic odak). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	TObjectPtr<UForceFeedbackEffect> FocusForceFeedback;

	/**
	 * Odak yalnızca Panel modunda aranır. Uçuş sırasında göstergelere bakmak
	 * etiketleri parlatmaz, kumandayı titretmez.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	bool bFocusOnlyInPanelMode = true;

	// ---- Kamera sarsıntısı ----
	/** Sürekli motor titreşimi. Shake varlığında Duration = 0 (sonsuz) olmalı. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera Shake")
	TSubclassOf<UCameraShakeBase> EngineVibrationShake;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera Shake", meta = (ClampMin = "0.0"))
	float EngineVibrationMaxScale = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera Shake")
	TSubclassOf<UCameraShakeBase> ImpactShake;

	// ---- Vizör ----
	/** Post-process materyali (buğu, çizik, kenar kararması). İsteğe bağlı. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor")
	TObjectPtr<UMaterialInterface> VisorPostProcessMaterial;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor")
	FName FogParameterName = TEXT("FogAmount");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor")
	FName VignetteParameterName = TEXT("GForceVignette");

	/** Vizör camına kazınmış nişan noktasının opaklığı (post-process parametresi). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor|Reticle")
	FName ReticleParameterName = TEXT("ReticleOpacity");

	/** Panel modunda nişanın opaklığı. Çok soluk tutun. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor|Reticle", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float ReticleOpacity = 0.16f;

	/** Bir kontrole odaklıyken opaklık çarpanı. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor|Reticle", meta = (ClampMin = "1.0", ClampMax = "4.0"))
	float ReticleFocusBoost = 1.7f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor|Reticle", meta = (ClampMin = "0.1"))
	float ReticleInterpSpeed = 10.f;

	/** Stres 0 iken sabit buğu tabanı. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float BaseFog = 0.02f;

	/** Stres 1 iken nefesle eklenen en yüksek buğu. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float MaxBreathFog = 0.35f;

	/** Nefes/saniye: X = sakin, Y = tam stres. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Visor")
	FVector2D BreathRateRange = FVector2D(0.22, 0.6);

private:
	// Girdi işleyicileri
	void HandleLook(const FInputActionValue& Value);
	void HandleInteractStarted(const FInputActionValue& Value);
	void HandleInteractCompleted(const FInputActionValue& Value);
	void HandleDialAdjust(const FInputActionValue& Value);
	void HandleZoomStarted(const FInputActionValue& Value);
	void HandleZoomCompleted(const FInputActionValue& Value);
	void HandleQuickFocusStarted(const FInputActionValue& Value);
	void HandleQuickFocusCompleted(const FInputActionValue& Value);
	AActor* FindQuickFocusTarget() const;
	bool ComputeHeadAnglesTo(const FVector& WorldPoint, float& OutYaw, float& OutPitch) const;
	void HandleHoldPanelStarted(const FInputActionValue& Value);
	void HandleHoldPanelCompleted(const FInputActionValue& Value);
	void HandleTogglePanelLock(const FInputActionValue& Value);
	void HandleRecenterHead(const FInputActionValue& Value);
	void HandleCycleExternalCamera(const FInputActionValue& Value);
	void HandleCockpitView(const FInputActionValue& Value);
	void HandleAttitude(const FInputActionValue& Value);
	void HandleYaw(const FInputActionValue& Value);
	void HandleThrottleIncrease(const FInputActionValue& Value);
	void HandleThrottleDecrease(const FInputActionValue& Value);

	// Kare başı güncellemeler
	void UpdateHeadLook(float DeltaSeconds);
	/** Kemerin içinde ağırlıksız süzülme (a9.KokpitSuzulme). */
	void UpdateFloating(float DeltaSeconds);
	void UpdateFocusTrace();
	void UpdateZoom(float DeltaSeconds);
	void UpdateVisor(float DeltaSeconds);
	void UpdateModeSwitchGuards(float DeltaSeconds);

	/**
	 * Panel modunda klavyeden doğrudan DSKY girişi: 0-9 / NumPad, V = VERB, N = NOUN, Enter = ENTR,
	 * Backspace/Delete = CLR, R = RSET, P = PRO, K = KEY REL, + / - (NumPad ya da = / -).
	 * Fiziksel tuşa basılmış gibi işler (tuş iner, ses çalar, OnSwitchChanged bilgisayara gider).
	 */
	void UpdateDskyKeyboard();
	void ReleaseDskyKeyboardKeys();

	/** Kilit ve basılı tutma durumundan etkin modu hesaplar; değiştiyse uygular. */
	void RefreshControlMode();
	void GuideTips();                        // tuş rehberi: etkin eşlemeden
	/** Yalnızca mod bağlamını (Flight/Panel) değiştirir; taban bağlamına dokunmaz. */
	void ApplyModeContext();
	void SetFocusedActor(AActor* NewFocus);
	void ReleasePressedInteractable();
	void ResetFlightInputs();
	void WatchAway();
	bool bAwayOff = false;
	UEnhancedInputLocalPlayerSubsystem* GetInputSubsystem() const;
	APlayerCameraManager* GetCameraManager() const;

	EAstronautControlMode ControlMode = EAstronautControlMode::Flight;
	bool bPanelLocked = false;
	bool bPanelHeld = false;

	// Kafa durumu (koltuğa göreli, derece)
	FVector2D LookInput = FVector2D::ZeroVector;
	bool bOutsideLook = false;
	FVector2D SmoothedLook = FVector2D::ZeroVector;
	float HeadYaw = 0.f;
	float HeadPitch = 0.f;
	bool bRecentering = false;
	bool bMenuLook = false;
	float MenuYaw = 0.f;
	float MenuPitch = 0.f;
	float MenuFOV = 70.f;
	FVector MenuPivotSaved = FVector::ZeroVector;
	float FloatLevel = 0.f, FloatClock = 0.f;
	bool bZoomHeld = false;

	// Hızlı odak
	bool bQuickFocusHeld = false;
	bool bQuickFocusAiming = false;
	bool bQuickFocusReturning = false;
	float SavedHeadYaw = 0.f;
	float SavedHeadPitch = 0.f;

	// Test yardimi (komut satiri): -A9BakisOdak [-A9BakisYaw=.. -A9BakisPitch=..]
	bool bTestBakisBekliyor = false;
	FVector2D TestBakisEk = FVector2D::ZeroVector;
	float TestBakisZaman = 0.f;
	// -A9BakisSira=DSKY_VERB+DSKY_1+...: her tik birakilinca bakis siradaki salter/tusa doner (yalnizca test).
	TArray<FString> TestSira;
	int32 TestSiraIdx = -1;
	float TestSiraBekle = -1.f;
	void TestSiraHedefeBak();
	TWeakObjectPtr<AActor> TestHedef;
	int32 TestNisanKare = 0;
	FVector TestHedefNokta = FVector::ZeroVector;
	TWeakObjectPtr<AActor> QuickFocusTarget;

	// Uçuş girdileri
	FVector2D AttitudeInput = FVector2D::ZeroVector;
	FVector2D TestAttitude = FVector2D::ZeroVector;
	float YawInput = 0.f;
	float ThrottleIncreaseRaw = 0.f;
	float ThrottleDecreaseRaw = 0.f;

	// Mod değişimi korumaları
	bool bSuppressThrottle = false;
	bool bSuppressInteract = false;
	float ThrottleGuardRemaining = 0.f;
	float InteractGuardRemaining = 0.f;
	bool bInteractHeld = false;
	/** Panel modunda RT yaridan az cekilmisken gelen basis ertelenir; tetik %50'yi gecince uygulanir (yavas cekiste cift basis olmasin). */
	bool bInteractDeferred = false;

	// Etkileşim
	TWeakObjectPtr<AActor> FocusedActor;
	/** Basılı tutulan nesne; bakış kaysa bile "released" aynı nesneye gider. */
	TWeakObjectPtr<AActor> PressedActor;

	/** Klavyeden basılı tutulan DSKY tuşları (tablo dizini -> fiziksel tuş). */
	TMap<int32, TWeakObjectPtr<AActor>> DskyKeyboardHeld;

	// Kamera sarsıntısı
	UPROPERTY(Transient)
	TObjectPtr<UCameraShakeBase> EngineShakeInstance;

	// Vizör
	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> VisorPostProcessMID;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> VisorMeshMID;

	float StressLevel = 0.f;
	float GForceVignette = 0.f;
	float BreathPhase = 0.f;
	float CurrentReticleOpacity = 0.f;
};
