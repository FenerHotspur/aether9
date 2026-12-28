// A9MenuSubsystem.h
// Ana menü akışı (yalnızca A9_Demo_Kokpit haritası, oyun/PIE). Oyun açılınca pilotun kendi kamerası
// LM penceresine çevrilir (gerçek kokpit, gerçek ay yüzeyi), dünya ve ön plan objeleri (kontrol listesi
// panosu, kurgusal amblemli kupa, sıcak dolgu ışığı) çalışma zamanında yerleştirilir ve UMG menü gösterilir.
//
//   CONTINUE : oyun içinde açılan menüde oturuma döner; ilk açılışta yalnızca kalıcı kayıt (Aether9_Legacy) varsa açıktır
//   NEW GAME : hikâye döngüsünü baştan başlatır (a9.Hikaye 1 ile aynı)
//   SETTINGS : grafik kalitesi / kare sınırı / ana ses
//   CREDITS  : jenerik
//   QUIT     : oyundan çık (PIE'de oturumu bitirir)
//
// Oyun sırasında Esc, M ya da gamepad Start menüyü duraklatarak açar (PIE'de Esc editörde oyunu durdurur: M kullanın).
// Konsol: a9.Menu 0|1|2 (0 = gösterme, 2 = her haritada), komut satırı -A9Menu=0 (paket ölçümleri için).
// Kadraj ayarı (çalışırken): a9.MenuBakis "yaw pitch fov", a9.MenuDunya "yaw pitch çap° mesafe_m",
// a9.MenuKupa / a9.MenuPano "ileri sağ yukarı yaw", a9.MenuIsik "kandela".

#pragma once

#include "CoreMinimal.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9MenuSubsystem.generated.h"

class AActor;
class AStaticMeshActor;
class APointLight;
class UA9MainMenuWidget;
class UMaterialInterface;
class USoundBase;
class UStaticMesh;
class UAudioComponent;

/** Menü sesleri: odak = röle tıkı, onay = mandal, geri = yumuşak bırakma. */
enum class EA9UISound : uint8 { Focus, Confirm, Back };

UCLASS()
class AETHER9_API UA9MenuSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	/** Karakterin en son bulunduğu dünya: 0 Dünya, 1 Ay, 2 Mars. Ana ekran bunu gösterir. */
	static int32 PlayerWorld();
	/** Şu anki dünyayı sayaçlara yazar (yalnız değişince). */
	void NoteWorld() const;
	virtual bool IsTickableWhenPaused() const override { return true; }

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ShowMenu(bool bPauseGame);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void HideMenu();

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	bool IsMenuOpen() const;

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	bool IsSessionActive() const { return bSessionActive; }
	/** Kumanda koptuğunda menü açılabilir mi? */
	bool CanPause() const { return bSessionActive; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	bool CanContinue() const;

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	UA9MainMenuWidget* GetMenuWidget() const { return Widget; }

	/** Test: 0 devam, 1 yeni oyun, 2 çıkış eylemi kaç kez çalıştı. */
	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	int32 GetActionCount(int32 Which) const { return ActionCounts.IsValidIndex(Which) ? ActionCounts[Which] : 0; }

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ActionContinue();

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ActionNewGame();

	/** Yörüngeyi atlar: 900 m'den motorlu alçalma. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ActionFinalApproach();

	/** Dünya'ya dönüş görevi. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ActionEarthReturn();

	/** Görev programından bir görev (UA9MissionProgram::All sırası). */
	void ActionMission(int32 Index);
	/** Tam sefere kayıtlı aşamadan devam. */
	void ActionContinueExpedition();
	/** Eski iniş yerinin yanına iner (LUNAR LOG). */
	void ActionVisitSite(int32 SiteId);
	/** Ay üssüne gider (ilk kez: düz bir ova seçilir). */
	void ActionMoonbase();
	void StartExpeditionAt(EA9ExPhase Phase);
	/** Yeni Dünya haritasından eski üssün bir yerine (beyaz haritanın yuvası): rampa, hangar, SILO-4... */
	void ActionPlace(const FString& Pin);
	void StartSession(bool bFromOrbit);

	/** Dünya'ya dönüş bitti: ana menüye dön. */
	void ActionHistoric(const FString& Id);
	void ReturnFromEarthReturn();

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ActionQuit();

	/** Açılış filmini yeniden oynatır (yalnız ana menüden; süren görevin üstüne açılmaz). */
	void ActionWatchIntro();
	/** Anlatımlı film (Film Archive). Menü altta açık kalır. */
	void ActionFilm(int32 No);
	/** Fotoğraf modu: süren uçuş durur, kamera serbest kalır. */
	void ActionPhoto();
	bool CanWatchIntro() const { return !bSessionActive; }

	// ---- Ayarlar ----
	FString GetQualityLabel() const;
	FString GetFrameLimitLabel() const;
	FString GetVolumeLabel() const;
	void CycleQuality(int32 Direction);
	void CycleFrameLimit(int32 Direction);
	/** Kolay mod (a9.Kolay): ASSISTED / FULL SIMULATION. */
	FString GetAssistLabel() const;
	/** Görev rehberi (a9.Rehber): ON / OFF. */
	FString GetGuideLabel() const;
	void CycleGuide(int32 Direction);
	/** Guided / Standard / Advanced. */
	int32 GetRealism() const;
	/** 0 Easy Drive, 1 Guided, 2 Standard, 3 Advanced. */
	int32 GetFlightLevel() const;
	void CycleRealism(int32 Direction);
	/** Kamera ve cam nişangâhı: 0 tuş, 1 kumanda, 2 hız, 3 uzaklık, 4 geçiş, 5 nişangâh. */
	FString GetCameraLabel(int32 Which) const;
	void CycleCamera(int32 Which, int32 Direction);
	/** Kask ve vizör. */
	FString GetHelmetLabel(int32 Which) const;
	void CycleHelmet(int32 Which, int32 Direction);
	/** Ayrıntılı görüntü ayarları: 0 kenar yumuşatma, 1 doku, 2 gölge, 3 efekt, 4 son işlem, 5 VSync, 6 ölçekleyici. */
	FString GetDetailLabel(int32 Which) const;
	void CycleDetail(int32 Which, int32 Direction);
	/** Ses, kolay mod ve rehber seçimini GameUserSettings.ini'den okur / yazar. */
	void LoadGameplaySettings();
	void SaveGameplaySettings() const;
	void CycleVolume(int32 Direction);

	FString GetCaptionsLabel() const;
	void ToggleCaptions();
	FString GetInvertPitchLabel() const;
	void ToggleInvertPitch();
	FString GetLookSpeedLabel() const;
	void CycleLookSpeed(int32 Direction);
	float GetVolume01() const { return VolumeStep / 10.f; }
	void SetVolume01(float Value);
	bool IsAssistOn() const;
	/** Çözünürlük ve pencere kipi: önce seçilir (bekleyen), onayla uygulanır, geri dönülürse atılır. */
	FString GetResolutionLabel() const;
	FString GetWindowModeLabel() const;
	void CycleResolution(int32 Direction);
	void CycleWindowMode(int32 Direction);
	/** Bekleyen değişiklik varsa uygular ve kaydeder; yoksa false. */
	bool ApplyDisplay();
	void DiscardDisplay();

	void PlayUISound(EA9UISound Which);

private:
	/** Yeni Dünya haritasındayken uzay görevleri ana haritada açılır. true: geçiş başladı, çağıran döner. */
	bool Cross(TFunction<void(UA9MenuSubsystem&)> Then);
	bool ShouldShowForWorld(const UWorld& World) const;
	void ApplyLook();
	void SpawnScene();
	void DestroyProps();
	void UpdateScene();
	AStaticMeshActor* SpawnMeshActor(UStaticMesh* Mesh, UMaterialInterface* Mat, bool bShadow);

	UPROPERTY(Transient) TObjectPtr<UA9MainMenuWidget> Widget;
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> Earth;
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> Mug;
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> Board;
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> Paper;
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> Clip;
	UPROPERTY(Transient) TObjectPtr<APointLight> WarmLight;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndMove;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndConfirm;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndBack;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndHum;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndStatic;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hum;

	void SetWorldRendering(bool bEnable);
	void KeepFocus();
	void CapMenuFrameRate(bool bMenu);
	void ApplyQuality();
	int32 QualityStep = 1;
	/** Hazır düzeyin üstüne yazılan ayrıntılar; -1 = düzeyin kendi değeri. */
	int32 Detail[5] = { -1, -1, -1, -1, -1 };
	int32 VSync = 0;
	int32 DetailValue(int32 Which) const;
	void TickMenuAudio(float RealDt);
	bool bFocusLogged = false;
	void ApplyVolume();
	float NextStatic = 9.f;
	FIntPoint PendingRes = FIntPoint::ZeroValue;
	int32 PendingWindow = -1;

	TWeakObjectPtr<AActor> Craft;
	FVector EyeLocal = FVector::ZeroVector;
	bool bEyeCaptured = false;
	bool bPendingShow = false;
	float PendingTime = 0.f;
	bool bSessionActive = false;
	int32 PauseIn = 0;
	bool bPausedMenu = false;
	TArray<int32> ActionCounts = { 0, 0, 0 };

	static int32 VolumeStep;      // 0..10
	static int32 FrameLimitIndex; // 0 = 60, 1 = 30, 2 = sınırsız
};
