// A9EarthReturnController.h
// Dünya'ya dönüş görevi: Ay'dan dönüşün son saatinden kurtarmaya kadar 13 durum. Geçişleri FA9ReentrySimulation'ın gerçek
// irtifa / hız / ısı değerleri tetikler. Başarısız uçuş Failed durumuyla biter; asla başarı gösterilmez.
//
// Sahne iniş haritasının 50 km üstünde kurulur, iniş hikâyesi durdurulur ve bitince her şey geri verilir.
// Konsol: a9.EarthReturn basla|bitir|kokpit|sinema|birak|<durum adı veya no>|ariza <sek|g|yan|parasut|ana1>
// Kontroller: A/D yatış, W/S ısı kalkanını döndür, Enter / A = ayrıl, paraşüt, yeniden dene. V = sinema, B = kokpit.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameFramework/Actor.h"
#include "EarthReturn/A9ReentrySimulation.h"
#include "A9EarthReturnController.generated.h"

class ASpacecraftActor;
class AAstronautPawn;
class UAudioComponent;
class UCameraComponent;
class UMaterialParameterCollection;
class UNiagaraComponent;
class UStaticMeshComponent;
class UA9HeatShieldController;
class UA9ParachuteController;
class UA9SplashdownController;
class UA9RecoveryController;

UENUM(BlueprintType)
enum class EA9EarthReturnState : uint8
{
	ServiceModuleSep,
	AtmosphericInterface,
	ReEntry_Plasma,
	PeakHeating,
	ReEntry_Deceleration,
	Drogue,
	Main_Reefed,
	Main_Full,
	Ocean_Approach,
	Splashdown,
	FlotationCollar,
	Helicopter_Recovery,
	MissionComplete,
	/** Uçuş kaybedildi (benzetim sonucu). */
	Failed
};

/** Görev ayarları: /Game/Aether9/EarthReturn/Data/DA_EarthReturn. */
UCLASS(BlueprintType)
class AETHER9_API UA9EarthReturnConfig : public UDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission") float StartAltitudeKm = 20000.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission") float EntryAngleDeg = -6.5f;
	/** Yer-Ay yolunun son bölümünün gerçek süresi (s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission") float CoastSeconds = 26.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission") float SeparationAltitudeKm = 2500.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Look") float ExteriorExposureEV = 14.2f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Look") float ExteriorNit = 17000.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Look") float CockpitNit = 1500.f;
};

UCLASS(Blueprintable)
class AETHER9_API AA9EarthReturnController : public AActor
{
	GENERATED_BODY()

public:
	AA9EarthReturnController();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Görevi başlatır (varsa öncekini kapatır). */
	static AA9EarthReturnController* Launch(UWorld* World);
	static AA9EarthReturnController* Find(const UWorld* World);

	UFUNCTION(BlueprintPure, Category = "Aether9|Earth Return") EA9EarthReturnState GetState() const { return State; }
	UFUNCTION(BlueprintPure, Category = "Aether9|Earth Return") float GetStateTime() const { return StateTime; }
	UFUNCTION(BlueprintPure, Category = "Aether9|Earth Return") bool IsCinematicView() const { return bCinematic; }
	UFUNCTION(BlueprintImplementableEvent, Category = "Aether9|Earth Return") void OnStateChanged(EA9EarthReturnState OldState, EA9EarthReturnState NewState);

	/** Hata ayıklama: benzetimi o durumun başına getirir. */
	void JumpToState(EA9EarthReturnState Target);
	void InjectFault(const FString& Name);
	UFUNCTION(BlueprintCallable, Category = "Aether9|Earth Return") void SetCinematicView(bool bEnable);
	/** Duraklatma menüsü açıkken gökyüzü gizlenir, görüş kabine döner. */
	void SetMenuOpen(bool bOpen);
	/** Enter / A: sıradaki eylem (ayrılma, frenleme, ana paraşüt, yeniden dene). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Earth Return") void Proceed();

	// Bileşenler için
	const FA9ReentrySimulation& GetSim() const { return Sim; }
	const UA9EarthReturnConfig* GetConfig() const { return Config; }
	UStaticMeshComponent* AddMesh(const TCHAR* Asset, USceneComponent* Parent, bool bShadow = true);
	UNiagaraComponent* AddFx(const TCHAR* Asset, USceneComponent* Parent);
	UAudioComponent* AddLoop(const TCHAR* Asset);
	void PlayOne(const TCHAR* Asset, float Volume = 1.f);
	USceneComponent* GetCapsule() const { return Capsule; }
	UStaticMeshComponent* GetCapsuleBody() const { return Body; }
	/** Su yüzeyinin sahne yüksekliği (cm, dünya). */
	double GetWaterZ() const { return WaterZ; }
	FVector GetStage() const { return Stage; }
	FVector GetFlowUp() const { return FlowUp; }
	float GetClock() const { return Clock; }
	void SetParam(FName Name, float Value) const;
	void SetParam(FName Name, const FLinearColor& Value) const;
	bool IsAssisted() const;
	static UObject* LoadPack(const TCHAR* RelativePath);
	static const TCHAR* StateName(EA9EarthReturnState S);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aether9|Earth Return") TObjectPtr<UA9EarthReturnConfig> Config;

private:
	void SetState(EA9EarthReturnState NewState);
	void TickSim(float Dt);
	void TickStates(float Dt);
	void TickCapsule(float Dt);
	void TickEnvironment(float Dt);
	void TickCamera(float Dt);
	void TickCockpit(float Dt);
	void TickAudio(float Dt);
	void TickInput(float Dt);
	void HoldCraft();
	void HideWorld(bool bHide);
	void Separate();
	void FireRCS(float Seconds);
	void Finish(bool bSuccess);
	void HandOver();                         // elden ele: görüş kurtarma helikopterine geçer
	float RelayAt = -1.f, RelayLong = 6.f;
	bool bRelay = false;
	double Warp() const;
	void Fade(float From, float To, float Seconds) const;
	void Say(const TCHAR* Line, bool bUrgent = false) const;
	void ShowPhoto(int32 Index);
	FString FailureText() const;

	UFUNCTION() void HandleCinematicRequest() { SetCinematicView(true); }
	UFUNCTION() void HandleCockpitRequest() { SetCinematicView(false); }

	UPROPERTY(VisibleAnywhere, Category = "Aether9|Earth Return") TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere, Category = "Aether9|Earth Return") TObjectPtr<USceneComponent> Capsule;
	UPROPERTY(VisibleAnywhere, Category = "Aether9|Earth Return") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ServiceModule;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dome;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ocean;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Photo;
	UPROPERTY(Transient) TArray<TObjectPtr<UNiagaraComponent>> RcsFx;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> AirFx;
	UPROPERTY(Transient) TObjectPtr<UA9HeatShieldController> HeatShield;
	UPROPERTY(Transient) TObjectPtr<UA9ParachuteController> Parachutes;
	UPROPERTY(Transient) TObjectPtr<UA9SplashdownController> Splashdown;
	UPROPERTY(Transient) TObjectPtr<UA9RecoveryController> Recovery;
	UPROPERTY(Transient) TObjectPtr<class UPointLightComponent> PlasmaLight;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PlasmaLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WindLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> SeaLoop;
	UPROPERTY(Transient) TObjectPtr<UMaterialParameterCollection> Params;

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<AAstronautPawn> Pilot;
	FTransform CraftHome;
	TArray<TWeakObjectPtr<AActor>> HiddenActors;

	FA9ReentrySimulation Sim;
	EA9EarthReturnState State = EA9EarthReturnState::ServiceModuleSep;
	float StateTime = 0.f;
	float Clock = 0.f;
	bool bCinematic = false;
	bool bCinematicBeforeMenu = false;
	bool bSeparated = false;
	float SeparationTime = -1.f;
	float RcsTime = 0.f;
	float FailTime = -1.f;
	bool bForcedAttitudeFault = false;
	double AttitudeDeg = 180.0;     // 180 = burun önde, 0 = ısı kalkanı önde
	double StagePitchRate = 0.0;
	FVector Stage = FVector::ZeroVector;
	FVector FlowUp = FVector::UpVector;   // -hız yönü
	double WaterZ = 0.0;
	int32 Shot = -1;
	float ShotTime = 0.f;
	FVector CamPos = FVector::ZeroVector;
	FVector CamLook = FVector::ZeroVector;
	int32 PhotoIndex = -1;
	int32 PlannedJump = -1;
	FQuat CockpitBasis = FQuat::Identity;
	bool bCockpitBasisValid = false;
	bool bHighGSaid = false;
	bool bLowSaid = false;
	double LastG = 0.0;
};
