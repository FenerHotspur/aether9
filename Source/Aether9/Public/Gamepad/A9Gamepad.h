// A9Gamepad.h
// Kumanda katmanı: çubuk ve tetik işleme (tek yerde), düğme adları, titreşim, Sony kumanda okuyucu.
// Çubuk değerleri Slate'e girmeden önce burada düzeltilir; bu yüzden menü, uçuş, yürüyüş ve istasyon aynı değeri görür.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "A9Gamepad.generated.h"

class ASpacecraftActor;

/** Bir çubuğun ayarı. */
struct FA9StickTune
{
	float Inner = 0.12f, Outer = 0.05f, Power = 1.5f;
	/** Eksene yakın itişte öbür eksene kaçan pay (0-1): yana bakarken görüş yukarı aşağı kaymaz. Çapraz yön değişmez. */
	float Cross = 0.f;
	FVector2f Speed = FVector2f(1.f, 1.f);
	FVector2f Center = FVector2f::ZeroVector;
	bool bInvertX = false, bInvertY = false;
};

/** Sony raporundan çıkarılan durum; düğmeler Unreal'ın kumanda tuşu sırasıyla. */
struct FA9SonyState
{
	float Axis[6] = { 0.f, 0.f, 0.f, 0.f, 0.f, 0.f };   // sol X, sol Y, sağ X, sağ Y, sol tetik, sağ tetik
	uint32 Buttons = 0;
};

namespace A9Gamepad
{
	enum EButton : uint8 { FaceDown, FaceRight, FaceLeft, FaceUp, L1, R1, L2, R2, Share, Options, L3, R3, DUp, DDown, DLeft, DRight, ButtonCount };

	/** Dairesel ölü bölge, dış sınır, tepki eğrisi. */
	AETHER9_API FVector2f Shape(const FVector2f& Raw, const FA9StickTune& T);
	AETHER9_API float ShapeTrigger(float Raw, float Start, float End);
	/** Sınama: sol çubuğun oyuna bu değeri (-1..1) vermesi için itilmesi gereken yer. */
	AETHER9_API float Unshape(float Want);
	/** Titreşimi kumandaya yollar (0-1). Ayar kapalıysa hiçbir şey yapmaz. */
	AETHER9_API void Kick(const UObject* Context, float Strength, float Seconds, bool bHeavy = true);

	AETHER9_API void SetHum(const UObject* Context, float Level);

	/** Yatay bakış tersken -1. Sağ çubuğu bakış için değil araç döndürmek için okuyan yer bununla çarpar: ayar yalnız kamerayı çevirir. */
	AETHER9_API float LookSignX();

	AETHER9_API bool IsPadActive();
	AETHER9_API bool IsPlayStation();
	/** Klavye yazısını kumanda kullanılıyorsa kumanda düğmesine çevirir, sonra düğmeyi doğru markayla adlandırır. */
	AETHER9_API FString Prompt(const FString& Text);
	/** Kumanda için yazılmış metindeki Xbox düğme adlarını gerekiyorsa PlayStation adına çevirir. */
	AETHER9_API FString Names(const FString& Text);
	AETHER9_API FString PromptAs(const FString& Text, bool bPad, bool bPlayStation);

	/** 0 uçuş modeline göre, 1 yardımlı, 2 gerçekçi, 3 hassas. */
	AETHER9_API int32 FlightControl();
	AETHER9_API bool IsTiltCommand();       // çubuk eğim açısı ister, bırakınca doğrulur
	AETHER9_API float RotationScale();      // dönüş hızı çarpanı (uçuş kipi x itici tepkisi)
	AETHER9_API float ThrottleScale();
	AETHER9_API float TranslationScale();   // kenetlenme

	AETHER9_API bool ParseSony(const uint8* Report, int32 Bytes, uint16 Product, FA9SonyState& Out);

	// Ayar ekranı
	struct FSetting { const TCHAR* CVar; const TCHAR* Key; int32 Low, High, Step; const TCHAR* Names[4]; };
	AETHER9_API TConstArrayView<FSetting> Settings();
	AETHER9_API FString Label(int32 Which);
	AETHER9_API void Cycle(int32 Which, int32 Direction);
	AETHER9_API void LoadSettings();
	AETHER9_API void SaveSettings();
}

UCLASS()
class AETHER9_API UA9GamepadSubsystem : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickable() const override { return !IsTemplate(); }
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual UWorld* GetTickableGameObjectWorld() const override { return GetWorld(); }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9GamepadSubsystem, STATGROUP_Tickables); }

	/** Çubukları bırakınca bir saniye ölçer, orta noktayı kaydeder. */
	void Calibrate();
	float CalibrationLeft() const;
	/** Kumanda koptu: oyunu durdurur, menüyü açar. */
	void PadLost();
	/** Bir vuruşu karıştırıcıya ekler. */
	void Knock(float Strength, float Seconds, bool bHeavy);
	FString Report() const;
	/** Test: Sony raporunu gerçek aygıttan gelmiş gibi aynı yoldan verir. */
	bool TestSony(const uint8* Report, int32 Bytes, uint16 Product);

	/** Başka bir motorun sürekli titreşimi (fırlatma, yörünge ateşlemesi); her kare yenilenir. */
	float RcsQuiet = 10.f;
	bool bWasRcs = false;
	void SetHum(float Level) { HumWant = HumFor > 0.09f ? FMath::Max(HumWant, Level) : Level; HumFor = 0.1f; }
	int32 NumKicks = 0, NumLost = 0;
	float LastKick = 0.f;

private:
	void Feel(float Dt);
	/** Bütün vuruşlar ve sürekli titreşim tek yerde toplanır; kumandaya yalnız sonuç gider. */
	void Mix(float Dt);
	struct FKnock { float Strength, Left, Long; bool bHeavy; };
	TArray<FKnock> Knocks;
	float HumWant = 0.f, SentHeavy = 0.f, SentLight = 0.f, SentFor = 0.f, TraceIn = 0.f;
	TSharedPtr<class FA9PadProcessor> Processor;
	TWeakObjectPtr<ASpacecraftActor> Craft;
	float Hum = 0.f, HumFor = 0.f;
	float Rescan = 0.f, WasThrust = 0.f, WasSink = 0.f;
	bool bWasLanded = true, bWasAlarm = false;
	FDelegateHandle LostHandle, FrameHandle;
};
