// A9SurfaceAstronaut.h
// Yüzey görevi: iniş aracının dışında birinci şahıs yürüyüş. 1/6 yerçekimi, sınırlı oksijen, beş örnek noktası, deney istasyonu,
// sismometre, flama ve gövde denetimi. Pilot koltuktaki pawn sahip olunmaya devam eder; bu aktör yalnız görüşü alır ve
// girdiyi doğrudan okur (araç sistemleri etkilenmez).
// Klavye: WASD yürü, Shift hızlı, Boşluk zıpla, fare bak, E kullan. Kumanda: sol çubuk, sağ çubuk, LB hızlı, Y zıpla, A kullan.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Health/A9Garment.h"
#include "A9SurfaceAstronaut.generated.h"

class AA9ExpeditionController;
class ASpacecraftActor;
class UA9SurfaceWidget;
class UCameraComponent;
class AA9BaseSite;
class AA9HorizonSite;
class AA9LunarRover;
class UA9LivingMoonSubsystem;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9SurfaceAstronaut : public ACharacter
{
	GENERATED_BODY()

public:
	AA9SurfaceAstronaut();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	void Setup(ASpacecraftActor* InCraft, AA9ExpeditionController* InOwner);
	FTransform StartTransform() const { return Start; }
	void Activate();
	void PressUse() { bUse = true; }
	bool IsAboard() const { return bAboard; }
	bool IsOutOfOxygen() const { return Oxygen <= 0.f; }

	struct FSampleKind { const TCHAR* Name; const TCHAR* Note; };
	static const FSampleKind Kinds[5];
	/** Giysi oksijeni (s). */
	static constexpr float SuitSeconds = 780.f;
	/** Eski yeri ziyarette keşif süresi uzundur. */
	float SuitLife() const { return bVisit || Far ? 1500.f : SuitSeconds; }
	bool IsDriving() const { return bDriving; }
	/** Eller için: göz, taşınan yük (yoksa nullptr), son kullanma anı (dünya saati), etkin mi. */
	UCameraComponent* GetEye() const { return Eye; }
	const UStaticMeshComponent* GetLoad() const { return bCarrying ? Carried.Get() : nullptr; }
	double GetUsedAt() const { return UsedAt; }
	bool IsActive() const { return bActive; }
	/** Dışarıdan hava (doktorun yedek şişesi). %80 üstünde vermez. true = verildi. */
	bool GiveAir(float Amount) { if (!bActive || bDriving || Oxygen > 0.8f) { return false; } Oxygen = FMath::Min(1.f, Oxygen + Amount); if (Oxygen > 0.4f) { bWarned = bWarnedLow = false; } return true; }
	/** Camı çatlak ya da kaçaklı mı; yedek kaskla değiştir (A9BaseLocker). */
	bool VisorHurt() const;
	void NewHelmet();
	/** Kask bir duvara dayanırken baş öne eğilir (0-1). */
	float Lean = 0.f;
	float LookYawDeg() const { return Yaw; }
	/** Test: bakışı çevirir. */
	void FaceYaw(float InYaw) { Yaw = InYaw; Pitch = -10.f; }
	void FacePitch(float InPitch) { Pitch = InPitch; }
	/** Yalnız sınama: eline paket ver ya da kullanma hareketi yaptır. */
	void TestHands(bool bLoad);
	/** Düşme ve elbise bütünlüğü (A9Fall, FA9SuitHull). */
	class UA9Fall* GetFall() const { return Fall; }
	float GetOxygen() const { return Oxygen; }
	/** Başka bir yerde yürürken (mağara) elbisenin tükettiği. */
	void Away(float Dt, float Heat, bool bLampOn);
	float GetCooling() const { return Cooling; }
	bool IsBreathing() const { return bInAir; }
	bool IsSunny() const { return bSunny; }
	/** İniş aracının dibi ya da başın üstünde bir çatı. */
	bool IsSheltered() const;
	AA9LunarRover* GetRover() const { return Rover; }
	/** En yakın havaya yürüme süresi ve elde kalan süre, sn. */
	double SecondsHome() const { return AirAway() / 150.0 + 40.0; }
	double SecondsLeft() const;
	/** Olay yöneticisi: soğutma pompasının yükü (1 = sağlam), kask içi not. */
	float CoolingLoad = 1.f;
	/** Soğutma giysisi: bedende biriken ısı (A9Garment). */
	FA9Garment Garment;
	void Tip(const FString& T, float Seconds) { Note = T; NoteUntil = Clock + Seconds; }
	/** Olayın istediği tuş satırı; başka iş yoksa gösterilir. Basılınca bUseEvent. */
	FString EventPrompt;
	bool TakeEventUse() { const bool b = bEventUse; bEventUse = false; return b; }
	/** Yalnız sınama: elbisenin değerleri; dönüş durum satırı. */
	FString TestSuit(const TArray<FString>& Args);

private:
	enum class EGoal : uint8 { Sample, TakePackage, PlaceStation, PlaceSeismo, PlaceFlag, Inspect, Return };
	struct FGoal { EGoal Kind = EGoal::Return; FVector Where = FVector::ZeroVector; int32 Index = -1; FString Text; };

	bool Ground(const FVector& At, FVector& OutPoint, FVector& OutNormal) const;
	void PlaceSites();
	FGoal NextGoal() const;
	void Use();
	void TickMove(float Dt);
	void TickPilot(float Dt, FVector2D& Move, bool& bRun);
	void TickSteps(float Dt);
	UStaticMeshComponent* Put(const TCHAR* Mesh, const FTransform& T, float Scale = 1.f);
	void Say(const TCHAR* Line, bool bUrgent = false) const;
	void Sound(const TCHAR* Name, float Volume) const;
	FString SlopeText(float& OutSlope) const;

	UPROPERTY() TObjectPtr<UCameraComponent> Eye;
	/** Kask lambası: yalnız Ay gecesinde yanar. */
	UPROPERTY() TObjectPtr<class USpotLightComponent> HeadLamp;
	float LampOn = 0.f;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Helmet;
	UPROPERTY(Transient) TObjectPtr<class UA9VisorDust> Visor;
	UPROPERTY(Transient) TObjectPtr<class UA9Fall> Fall;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> HotBreath;      // giysi soğutamayınca hızlanan nefes, kaskın içinde
	int32 FallsSeen = 0;
	bool bHotTold = false;
	float TickGarment(float Dt, float Heat, bool bSeated);
	bool bInAir = false, bEventUse = false;
	float MendT = 0.f;
	void TickFall(float Dt, bool bAir);
	FVector SunTo = FVector::UpVector;
	float SunLook = 0.f;
	bool bSunny = false, bWasOnFeet = true, bWasAir = false;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Carried;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Rocks;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Package;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Prints;
	UPROPERTY(Transient) TObjectPtr<UA9SurfaceWidget> Panel;

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<AA9ExpeditionController> Boss;
	FTransform Start;
	FVector Ladder = FVector::ZeroVector;
	FVector CraftGround = FVector::ZeroVector;
	FVector RockAt[5];
	FVector PackageAt = FVector::ZeroVector;
	FVector StationAt = FVector::ZeroVector;
	FVector InspectAt = FVector::ZeroVector;
	float Yaw = 0.f, Pitch = -6.f;
	float Oxygen = 1.f;
	/** Soğutma suyu ve elbise aküsü. Biri bitince acil oksijen akışı soğutur: oksijen 2,5 kat hızlı biter (Apollo'nun acil oksijen paketi gibi). */
	float Cooling = 1.f, SuitCell = 1.f;
	bool bPurge = false, bTurnBack = false;
	/** En yakın hava, cm. */
	double AirAway() const;
	float Used = 0.f;
	float Clock = 0.f;
	float Stride = 0.f;
	int32 StepCount = 0;
	float NoteUntil = 0.f;
	FString Note;
	bool bUse = false, bAboard = false, bActive = false, bWarned = false, bWarnedLow = false;
	double UsedAt = -100.0;
	bool bCarrying = false;
	float Stuck = 0.f, UseDelay = 0.f;
	/** Test pilotu: engelin yanından geçen ara nokta. */
	FVector Around = FVector::ZeroVector;
	float PilotAway = 0.f, AroundLeft = 0.f;
	double SteerBy = 0.0, SteerNext = 0.0;
	float SteerIn = 0.f;
	int32 Blocks = 0;
	double PilotBest = 1.0e12;
	float GoalTime = 0.f;
	int32 LastGoalKey = -1;
	FVector LastPilotAt = FVector::ZeroVector;
	int32 Teleports = 0;

	// ---- Yaşayan Ay: ay aracı, alıcı, kalıcı iz ----
	enum class EReceiver : uint8 { Off, Signals, Places };
	void SyncSite();
	void SetupLiving();
	void DeployRover();
	void EnterRover();
	void LeaveRover();
	bool UseLiving();
	void TickReceiver(float Dt);
	void TickDrive(float Dt, float Throttle, float Steer);
	bool DriveTo(float Dt, const FVector& To, double StopM, FVector2D& Move);
	bool TickFarPilot(float Dt, FVector2D& Move, bool& bRun);
	bool TickExplore(float Dt, FVector2D& Move, bool& bRun);
	int32 NearestFind(bool bUnfoundOnly, double& OutM) const;
	int32 FindInReach() const;
	FString LivingPrompt() const;
	/** Yanında durulan en eski alt kademe: ayağında kazınmış bir satır vardır. */
	bool AtOldLeg() const;
	UPROPERTY(Transient) TObjectPtr<AA9LunarRover> Rover;
	UPROPERTY(Transient) TObjectPtr<AA9BaseSite> Base;
	/** Dark Horizon: uzak yüz işi. Astronot içeri girince de yüzeyde kalır. */
	UPROPERTY(Transient) TObjectPtr<AA9HorizonSite> Far;
	bool FarAir = false;
	int32 SiteId = -1;
	bool bVisit = false, bDriving = false;
	EReceiver Receiver = EReceiver::Off;
	float BeatIn = 0.f, SignalLevel = 0.f;
	FString ReceiverText;
	FVector StowAt = FVector::ZeroVector;
	float LookYaw = 0.f;
	int32 ExploreStep = 0, ExploreGot = 0, ExploreTo = -1;
	float ExploreTime = 0.f, SyncIn = 20.f;
};
