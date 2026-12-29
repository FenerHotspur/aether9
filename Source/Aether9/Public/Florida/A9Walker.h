// A9Walker.h : yeni açık dünyanın oyuncusu (2 × 2 km Earth Base, sahibin onayı 27 Aralık 2026). Gerçek kapsül, gerçek çarpışma: nereye yürünüp nereye yürünmeyeceğini yalnız dünyadaki katılar söyler, kodda kutu yoktur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "A9Walker.generated.h"

class AA9Car;
class AA9House;
class UAudioComponent;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
struct FInputActionValue;

UCLASS()
class AETHER9_API AA9Walker : public ACharacter
{
	GENERATED_BODY()
public:
	AA9Walker();
	virtual void Tick(float Dt) override;
	virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
	virtual void PawnClientRestart() override;
	virtual void Landed(const FHitResult& Hit) override;
	/** Bakılan nesne: kapı ya da araç; yoksa null. */
	AActor* Looked() const { return Look.Get(); }
	void Use();
	FString Report() const;

	UPROPERTY() TObjectPtr<UCameraComponent> Eye;

	/** Oturur (koltuk, sandalye) ya da uzanır (yatak). Göz oraya yumuşakça gider; yürümek ya da aynı tuş kaldırır. Uzanınca göz kapanır ve saat akar: günün sıçradığı tek yer burasıdır, onu da oyuncu görmez. */
	void Rest(const FVector& EyeAt, float Yaw, bool bBed);
	void Rise();
	/** Yatakta uyanır: gözler açılır, kalkmak için E / X. */
	void Wake(const FVector& EyeAt, float Yaw, float Pitch);
	bool Resting() const { return Seat != 0; }
	/** Araçtan ya da bisikletten inince: eski hız, eski basamak ve basılı kalmış yön silinir; ayak yere basar. */
	/** Oturan ya da yatan oyuncuyu hareketsiz, anında ayağa alır (kişi değişince, ışınlanınca). */
	void Stir();
	void Settle();
	/** Elde tutulan eşya. */
	class AA9Loose* Holding() const { return InHand.Get(); }
	void Give(class AA9Loose* L);

private:
	bool Closer() const { return Press > 0.28f; }
	TWeakObjectPtr<class AA9Loose> InHand; float Press = -1.f;
	void OnMove(const FInputActionValue& V);
	void OnLook(const FInputActionValue& V);
	void OnStick(const FInputActionValue& V);
	void OnJump();
	void OnRun(const FInputActionValue& V);
	void OnRunStop(const FInputActionValue& V);
	void OnRunToggle();
	void OnDuck();
	void OnUse(); void OnUseEnd();
	void Step(float Dt);
	void Swim(float Dt);
	UInputAction* Make(const TCHAR* Name, bool bAxis);

	UPROPERTY() TObjectPtr<UInputMappingContext> Keys;
	UPROPERTY() TArray<TObjectPtr<UInputAction>> Acts;
	TWeakObjectPtr<AActor> Look;
	TWeakObjectPtr<AA9House> Home;      // bakılan ev ve parçası
	int32 HomePart = -1;
	FVector2D Stick = FVector2D::ZeroVector;
	float Walked = 0.f, Dip = 0.f, DipV = 0.f, Bob = 0.f;
	int32 LastFoot = 0;
	bool bRun = false, bRunHeld = false;
	int32 Seat = 0;                 // 0 ayakta, 1 oturuyor, 2 uzandı, 3 uyuyor, 4 uyanıyor
	FVector SeatEye = FVector::ZeroVector, SeatFrom = FVector::ZeroVector;
	FVector RiseFrom = FVector::ZeroVector; float RiseT = 1.f, RiseLong = 1.15f, Tread = 1.f, SettleT = 9.f; FVector SettleAt = FVector::ZeroVector; int32 SettleN = 0;
	float SeatAt = 0.f, SeatYaw = 0.f, Asleep = 0.f;
	double SleepLeft = 0.0;
};

/** Menteşeli gerçek kapı: gövdesi katıdır, E ile açılır ve kapanır, önüne bir şey gelirse durur. */
UCLASS()
class AETHER9_API AA9Door : public AActor
{
	GENERATED_BODY()
public:
	AA9Door();
	virtual void Tick(float Dt) override;
	void Use(const AActor* Who);
	bool IsOpen() const { return FMath::Abs(Want) > 1.f; }
	/** Açılma açısı, derece; işareti yönü verir. bPush: iki yana da açılabilen kapı, itene göre döner. */
	UPROPERTY(EditAnywhere) float Swing = 95.f;
	UPROPERTY(EditAnywhere) bool bPush = false;
	UPROPERTY(EditAnywhere) FString OpenSound = TEXT("/Game/Aether9/Expedition/Audio/SW_DV_KapiAc_0");
	UPROPERTY(EditAnywhere) FString ShutSound = TEXT("/Game/Aether9/Expedition/Audio/SW_DV_KapiKapa_0");
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Hinge;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Leaf;
private:
	float Want = 0.f, At = 0.f, Speed = 0.f;
	bool bRest = true;
};

UCLASS()
class AETHER9_API AA9FloridaMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AA9FloridaMode();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Yeni harita mı: eski dünyanın kendi kendine çalışan bölümleri orada susar. */
	static bool Is(const UWorld* World);
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
	bool Keep(bool bWait);
	void Recall();
	/** Kayıt yerine kondu, oyuncu ayakta. */
	bool Settled() const { return Phase == 0; }
private:
	void Settle(float Dt);
	/** Beyaz harita: M ya da yön tuşunun aşağısı. true: harita açık ya da yolculuk başladı. */
	bool TickMap(float Dt);
	/** Oyuncuyu bir yere koyar: ev (kapının önü) ya da kasaba (lokantanın önü). */
	void Stand(const FString& Pin);
	UPROPERTY(Transient) TObjectPtr<class UA9MapTable> Table;
	FString GoPin, Leaving;
	float LeaveIn = -1.f, WakeIn = -1.f;
	bool bPad = false, bShown = false;
	UPROPERTY(Transient) TObjectPtr<class UA9FloridaSave> Book;
	bool bFirst = false;
	/** 0 oynanıyor, 1 dünya kuruluyor, 2 oyuncunun ayağının altı bekleniyor. */
	int32 Phase = 0;
	float PhaseFor = 0.f, KeepIn = 45.f;
	bool bWasCar = false, bTest = false;
	void Outside(float Dt);
	/** Dünya haritasının bütün sesleri siyah ekranın arkasında yüklenir ve bellekte tutulur; ilk çalışta oyun durmaz. */
	void WarmSounds();
public:
	/** İlk görevin modelleri gazeteci bölümü sürerken arkadan yüklenir; iş başlarken oyun 1,3 sn donuyordu (tam1, 29 Aralık). */
	void WarmJob();
private:
	TSharedPtr<struct FStreamableHandle> WarmHaul;
	TSharedPtr<struct FStreamableHandle> Warm;
	UPROPERTY() TObjectPtr<class AA9Sky> Sky;
	/** Açık havanın sesi: rüzgâr, böcekler, dalga. Yere göre değişir, evin içinde kısılır ve boğulur. */
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Wind;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Bugs;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Surf;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> NightBugs;
	UPROPERTY(Transient) TObjectPtr<class USoundAttenuation> Perch;
	float BirdIn = 3.f;
	FVector Shore = FVector::ZeroVector;
	float ShoreIn = 0.f, ShoreFar = 1.0e6f, Open = 1.f;
};
