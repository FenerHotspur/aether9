// A9ExpeditionController.h
// Tam sefer: fırlatma hazırlığı, geri sayım, kalkış, Dünya yörüngesi, Ay'a gidiş, Ay yörüngesine giriş; inişten sonra yüzey görevi,
// Ay'dan kalkış, kenetlenme, eve dönüş yanması ve yolculuk. Var olan iniş (hikâye döngüsü) ve Dünya'ya dönüş olduğu gibi kullanılır;
// bu aktör onların önünü ve arasını doldurur. Geçişler FA9TrajectorySimulation'ın gerçek değerlerine bağlıdır; ışınlama yoktur,
// yalnız zaman hızlandırılır (ekranda yazar).
//
// Kabin her aşamada aynı iniş aracı kabinidir (belgelenmiş sınır).
// Konsol: a9.Sefer basla | <aşama no> | devam | durum | gec | kokpit | sinema | ariza bus|sapma

#pragma once

#include "CoreMinimal.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Expedition/A9TrajectorySimulation.h"
#include "GameFramework/Actor.h"
#include "Spacecraft/A9CraftWear.h"
#include "Expedition/A9BikeSim.h"
#include "Expedition/A9MotoSim.h"
#include "Expedition/A9HeliSim.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "A9ExpeditionController.generated.h"

DECLARE_LOG_CATEGORY_EXTERN(LogA9Expedition, Log, All);

class AA9OrbitalStation;
class AA9SurfaceAstronaut;
class AAstronautPawn;
class ABaseCockpitSwitch;
class ASpacecraftActor;
class UAudioComponent;
class UCameraComponent;
class UInstancedStaticMeshComponent;
class ULightComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class UMaterialParameterCollection;
class UPoseableMeshComponent;
class UStaticMeshComponent;

float A9EarthMood(double Seconds);

/** Üsteki park etmiş arabalar (tünel ekseni, metre): ön dingilin yeri, yönü, boyası. */
namespace A9Base
{
	struct FCar { double X, Y, Yaw; int32 Paint; };
	const TArray<FCar>& Cars();
	/** Thomas'ın arabası: listede bir araçtır, iki park yerine birden durur. */
	const FCar& MarlowCar();
	bool HitsCar(const FVector& L, double Grow);
	/** Rampaya doğru yükselen arazinin yüksekliği, m (tünel ekseni). */
	double GroundUp(double X, double Y);
	constexpr double LakeZ = -0.55;          // göl yüzeyi, m
	double Shore(double X, double Y);
	bool OnDock(double X, double Y);
	bool ByLake(double X, double Y);
	constexpr double SiloFloor = -23.5;       // SILO-4'ün zemini, m: tepe kapağı yer yüzüne açılır
	/** Park yerinden kalkamayan araçlar; boşsa hepsi serbest. */
	FString StuckRides();
	/** Motor havuzu garajı: zeminin ortası, tünel ekseninde (m). Tools/a9_mh_garaj.py ile aynı. */
	constexpr double GarageX = 84.0, GarageY = -38.75;
	bool InGarage(double X, double Y);
	/** Sokak lambasının direğine değiyor mu. */
	bool AtLamp(double X, double Y, double Grow);
	/** Bu yere Reach metreden yakın depo ağzı olan araç (yoksa -1) ve ağzın yeri. */
	int32 RideBy(double X, double Y, double Reach, FVector& Cap);
	/** Deposuna Add litre koyar; içindekini döndürür. */
	double RideTank(int32 i, double Add, double* Full = nullptr);
	/** Hareketli kaynağın duyulan frekans oranı; yaklaşma hızı m/s, uzaklaşırken eksi. */
	double Doppler(double Closing);
	FVector VanSpot();                         // sürülen aracın tünel eksenindeki yeri, m
	/** Yük asansörünün kabini mi? Katın kapı düzleminde sıfır, +X dışarı (m). */
	FVector HoistLocal(int32 End, const FVector& P);
	/** Tekerleğin altındaki yolun yüksekliği (arazi, döşeme, bordür, çukur, taş, pürüz) ve cinsi (A9ExpeditionBike.cpp). */
	double BikeRoad(double X, double Y, int32& Kind);
	bool InSilo(double X, double Y);
	bool& OverSilo();
	bool OldPlants();                        // eski şehrin bitkileri (A9OldTown.cpp)
	double SiloUp(double X, double Y);
	bool SiloFree(double X, double Y, double Grow);
	/** Yürüyenin silo zemininden yüksekliği, m (0 zemin, 4,3 ve 9 balkonlar). Üst üste duran yüzeylerden hangisinde olduğunu söyler. */
	double& SiloHigh();
	/** Üssün içine girilen binaları (A9ExpeditionIndoor.cpp): oyuncu içerideyken yer ve yürüme kuralı odanınkidir. */
	bool Indoors();
	bool IndoorNear(double X, double Y);
	A9Acoustics::ERoom IndoorRoom();
	double IndoorUp(double X, double Y);
	bool IndoorFree(double X, double Y, double Grow);
	bool InTrail(double X, double Y);         // orman yolu (A9ExpeditionTrail.cpp)
	double TrailUp(double X, double Y);
	int TrailKind(double X, double Y);
	bool TrailFree(double X, double Y, double Grow);
	bool InRail(double X, double Y);          // Halcyon East Coast hattı (A9ExpeditionRail.cpp)
	double RailUp(double X, double Y);
	int RailKind(double X, double Y);
	bool RailFree(double X, double Y, double Grow);
	double RailAlong(double X, double Y);
	FVector& CarAt();                         // binilen aracın yeri ve yönü (A9ExpeditionWalk.cpp)
	double& CarYaw();
	bool InHome(double X, double Y);          // eve giden yol ve ev (A9ExpeditionHome.cpp)
	double HomeUp(double X, double Y);
	bool HomeFree(double X, double Y, double Grow);
	int HomeKind(double X, double Y);
	bool HomeRoadAt(double X, double Y);
	bool InTown(double X, double Y);          // Port Halcyon (A9ExpeditionTown.cpp); InHome bölgesinin içindedir
	double TownUp(double X, double Y);
	bool TownFree(double X, double Y, double Grow);
	int TownKind(double X, double Y);
	bool TownRoadAt(double X, double Y);
	FVector TownOut(double X, double Y, double Up = 0.0);
	FVector2D TownIn(double X, double Y);
	double TrailAlong(double X, double Y);
	/** Yürünen yüzey: arazi, döşeme ya da kaldırım (m). */
	double FloorUp(double X, double Y);
	/** Yoldaki çukurun derinliği (0 ya da eksi, m). */
	FString WalkGaps();                      // bütün yürünebilir alanlarda kopukluk
	/** Modellerin yüzeyinden çıkarılmış katı kareler (A9SolidMap.cpp): dairenin değdiği kare doluysa true. */
	constexpr double SolidStep = 0.2, SolidX = -13.0, SolidY = -76.0;
	constexpr int32 SolidW = 604, SolidH = 3480;
	bool Walled(double X, double Y, double Grow);
	bool FutureRoof(double X, double Y);
	/** MAY'ın garajı (Tools/a9_mg_may_garaj.py): ön duvarın ortası; kapısı +Y'ye, helikopter pistine bakar. */
	constexpr double MayX = 128.0, MayY = 115.5;
	bool InMayGarage(double X, double Y);
	/** MAY'ın şu anki yeri ve yönü (sürülürken de). */
	FVector MayAt();
	double MayFacing();
	bool MayHoodOpen();
	FVector RidePlace(int32 i, double* Yaw = nullptr);
	void MoveRide(int32 i, const FVector& At, double Yaw);
	double RideSolid(const FVector& L, double Grow, int32 Skip);
	const TArray<TPair<FVector2D, FVector2D>>& MayWalls();
	// MAY yakıt şirketi (A9ExpeditionCompany.cpp)
	bool DepotUp(double X, double Y, double& Up);
	bool DepotRoof(double X, double Y);
	bool DepotHits(double X, double Y, double Grow);
	bool InDepot(double X, double Y);
	bool DepotField(double A, double B, double C, double D);      // evin ekseninde bir tarla parçası garajın yerine değiyor mu
	void DepotRim(TFunctionRef<void(double, double, double)> Add);
	/** Müşterinin deposundaki litre; Add ile oyuncunun aldığı düşülür. */
	double ClientStock(int32 Client, double Add = 0.0);
	bool MayDoorOpen();
	bool WalkOpen(double X, double Y);       // tünel ekseninde yürünebilir mi
	// Üsle rampa arasındaki açık arazi (A9PadField.cpp)
	bool InField(double X, double Y);
	bool FieldFree(double X, double Y, double Grow);
	double FieldUp(double X, double Y);
	FVector ToBase(const FVector& P);
	FVector FromBase(const FVector& L);
	/** Güvertede ve kolda sıradaki duraklar (ilki en yakını). */
	void PadWay(const FVector& P, int32 Lift, TArray<FVector>& Out);
	FString RouteGap();                      // yaya yönünün sınaması
	FString ArmPathGap();                    // kuledeki kolda yol sınaması
	double PotholeDepth(double X, double Y);
}

/** Üs kadrosundan görünen bir kişi (A9ExpeditionStaff.cpp). Yerler tünelin kendi ekseninde, cm. */
USTRUCT()
struct FA9StaffOne
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<class AA9CrewBody> Body;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Prop;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shade[2];
	FVector P = FVector::ZeroVector, Plant[2] = { FVector::ZeroVector, FVector::ZeroVector }, From[2] = { FVector::ZeroVector, FVector::ZeroVector }, Foot[2] = { FVector::ZeroVector, FVector::ZeroVector };
	FVector2D Aside = FVector2D::ZeroVector;
	double Yaw = 0.0, Speed = 0.0, Hip = 92.0, Up = 0.0;
	float Step[2] = { 1.f, 1.f }, Beat = 0.f, Met = 0.f, Hello = 0.f, Hold = 0.f;
	double Phase = 0.0, Gait = 0.0;                                     // insan yürüyüşünün evresi ve ağırlığı
	FVector Lock[2] = { FVector::ZeroVector, FVector::ZeroVector };
	bool bLock[2] = { false, false };
	int32 Stop = 0, Times = 0;
	bool bFirst = true, bThere = false, bMissing = false;
};

/** Göğün bir olayı: kuş sürüsü, uçak, helikopter, uzak kalkış, denize iniş (A9ExpeditionSky.cpp). Metre, dünya ekseni; sıfırı Origin'dir. */
USTRUCT()
struct FA9SkyShow
{
	GENERATED_BODY()
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Sound;
	FVector Origin = FVector::ZeroVector, A = FVector::ZeroVector, V = FVector::ZeroVector;
	double T = 0.0, Life = 0.0, Ago = 0.0;
	float Seed = 0.f, Power = 100.f, Quiet = 1.f, Say = 0.f;
	int32 Kind = 0;
	bool bCalled = false;
};

/** Port Halcyon caddesinde giden bir sedan (A9ExpeditionTownCars.cpp). */
USTRUCT()
struct FA9TownCar
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Sound[4];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lamp[4];
	double X = 0.0, Roll = 0.0, Was = -1.0;
	float V = 0.f, Rest = 0.f, Dive = 0.f, Rpm = 700.f, Load = 0.3f, Held = 0.f, Say = 0.f;
	int32 Id = INDEX_NONE, Gear = 2, Horns = 0;
	bool bHome = true;
};

/** Bisikletin hareketli parçaları. */
USTRUCT()
struct FA9BikeParts
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Frame;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Fork;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Wheel[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Crank;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Pedal[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Needle;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Stones;
};

/** Huey'nin parçaları (Tools/a9_hv_huey.py). */
USTRUCT()
struct FA9HeliParts
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<USceneComponent> Frame;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Skin;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Cabin;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Door;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Stick[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lever[2];
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Dial;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Homing;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rotor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Tail;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Loop[2];
};

/** SILO-4'ün uyanışı (A9ExpeditionWake.cpp): vana, hava, yükselteç, anons. */
USTRUCT()
struct FA9SiloWake
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Part[10];          // vana, çark, ibre, kutu, kol, direk, mikrofon, duş, üçgen kol, su
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> Beacon;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hiss;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hum;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Drops;
	float Turn = 0.f, Air = 0.f, Box = -1.f, Throw = 0.f, Wait = 0.f, Next = 0.f, Test = 0.f, Pull = 0.f, Cold = 0.f;
	bool bRain = false;
	int32 Line = -1;
	uint32 Said = 0;
};

/** Denizden kurtarma (A9ExpeditionRecovery.cpp). Yerler tünel ekseninde, metre. */
USTRUCT()
struct FA9Rescue
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Sea;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Capsule;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Bag[3];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Collar;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Raft;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ship;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Net;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rope;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Winch;
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> Smoke;
	UPROPERTY(Transient) TArray<TObjectPtr<class AA9CrewBody>> People;      // 0-1 dalgıçlar, 2-4 kapsül mürettebatı
	int32 Step = 0, Aboard = 0;
	bool bLoaded = false;
	float For = 0.f, Total = 0.f, Held = 0.f, Talk = 0.f;
	FVector At = FVector::ZeroVector, RaftAt = FVector::ZeroVector, ShipAt = FVector::ZeroVector, NetAt = FVector::ZeroVector, NetV = FVector::ZeroVector;
	FVector2D Tilt = FVector2D::ZeroVector, TiltV = FVector2D::ZeroVector, ShipTilt = FVector2D::ZeroVector;
	double Yaw = 0.0, ShipYaw = 0.0, Vz = 0.0, Cable = 0.55, CableV = 0.0;
	TArray<int32> Said;
	TArray<FVector2D> Queue;
};

/** Motosikletin hareketli parçaları (Tools/a9_motosiklet.py). */
USTRUCT()
struct FA9MotoParts
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Frame;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Fork;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Slider;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Swing;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Wheel[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Kick;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Stand;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Needle;
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> Beam;
	float Lit = 0.f;
};

/** Vincin hareketli parçaları. */
USTRUCT()
struct FA9CraneParts
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Carrier;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> House;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Boom;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Hook;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Cab;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Frame;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rope[7];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Load[3];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lever[3];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Needle[4];
};

namespace A9Cargo { struct FForkIn; }

UCLASS()
class AETHER9_API AA9ExpeditionController : public AActor
{
	GENERATED_BODY()

public:
	/** Oyuncunun üste sürebildiği araçlar: 0 minibüs, 1 yakıt tankeri. */
	static constexpr int32 RideCount = 12;

	AA9ExpeditionController();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Aşamayı programdaki kayıttan başlatır. */
	static AA9ExpeditionController* Launch(UWorld* World, EA9ExPhase Phase);
	/** Elden ele: suya inen kapsülün kurtarması, helikopterde ve havada başlar (A9ExpeditionRecovery.cpp TickRelief). */
	static void TakeOver(UWorld* World);
	static bool IsTestPilot();
	static bool bTookOver;
	static FA9ExpeditionRecord KeptRecord;
	bool bRelief = false;
	float ReliefFor = 0.f;
	void TickRelief(float Dt);
	static AA9ExpeditionController* Find(const UWorld* World);
	/** Sefer ya da Dünya'ya dönüş kendi kamerasını / göğünü kullanıyor mu? */
	static bool IsExternalMission(const UWorld* World);
	/** Harita gizli mi (uzay sahnesi)? Yüzey görevinde harita açıktır. */
	static bool IsSpaceStage(const UWorld* World);
	/** Roket hâlâ geminin altında mı (kalkış, Dünya yörüngesi, istasyon, ayrılış yanması)? */
	static bool OnRocket(EA9ExPhase P) { return P <= EA9ExPhase::TransLunarBurn || P == EA9ExPhase::Station; }

	EA9ExPhase GetPhase() const { return Phase; }
	/** Geminin Dünya'yı radyoyla görmesi, 0..1. Yalnız Ay yörüngesinde 1'den az olabilir. */
	/** a9.Connie: Ay'daki Mors'un hali ve sınaması. */
	FString MorseText(const FString& Ask, const FString& Rest);
	double GetEarthSignal() const;
	bool IsCinematicView() const { return bCinematic; }
	void SetCinematicView(bool bEnable);
	void SetMenuOpen(bool bOpen);
	void Proceed();
	void InjectFault(const FString& Name);
	/** Kalkıştan önce rampada yürüyüş (A9ExpeditionWalk.cpp). */
	void BeginWalk(bool bForce = false);
	bool IsWalking() const { return bWalk; }
	FString WalkDebug(const FString& Command, float A, float B, float C);
	void TickBody();
	double BodyAt = -1.0, BodyHigh = 0.0;
	/** Test: aşamayı hızla bitirir (gerçek benzetimi hızlandırır, atlamaz). */
	void SetHurry(bool bOn) { bHurry = bOn; }
	void ApplyWay(int32 Way);
	FString DebugText() const;
	/** Yürürken içinde bulunulan oda: yankı ona göre hesaplanır. Açık havada None. */
	A9Acoustics::ERoom WalkRoom() const;
	/** Sınama: beyaz odadaki dokunulan eşya. */
	FString RoomText() const;
	const FA9TrajectorySimulation& GetSim() const { return Sim; }
	/** Yeni Dünya haritasından gelen oyuncunun ineceği yuva (A9Crossing); yürüyüş başlayınca bir kez kullanılır. */
	static FString ArriveAt;
	/** Yerel çerçeve (dünya eksenleri) -> eylemsiz: X ilerleme, Z referans cisimden yukarı. */
	FQuat LocalFrame(bool& bMoon) const;

private:
	struct FDebris { TWeakObjectPtr<UStaticMeshComponent> Mesh; FVector Vel = FVector::ZeroVector; FRotator Spin = FRotator::ZeroRotator; float Age = 0.f; };
	struct FPuff { FVector P = FVector::ZeroVector, V = FVector::ZeroVector; float Age = 1000.f, Life = 1.f, R0 = 1.f, R1 = 1.f, Alpha = 1.f, Heat = 0.f, Seed = 0.f, Cell = 0.f; bool bSite = true; };
	struct FIce { FVector P = FVector::ZeroVector, V = FVector::ZeroVector; FRotator Spin = FRotator::ZeroRotator, R = FRotator::ZeroRotator; float Age = 1000.f, Size = 1.f; };
	struct FLines { FString L1, L2, L3, Arrow; FColor Color = FColor(110, 255, 140); };

	void SetPhase(EA9ExPhase New);
	void Checkpoint(EA9ExPhase At);
	void Fail(const TCHAR* Reason, const TCHAR* Advice);
	void HandOffToLanding();
	void HandOffToEarthReturn();

	void TickPreflight(float Dt, FLines& Out);
	void TickCountdown(float Dt, FLines& Out);
	void TickAscent(float Dt, FLines& Out);
	void TickEarthOrbit(float Dt, FLines& Out);
	void TickBurn(float Dt, FLines& Out);
	void TickCoast(float Dt, FLines& Out);
	void TickInsertion(float Dt, FLines& Out);
	void TickLunarOrbit(float Dt, FLines& Out);
	void TickSurface(float Dt, FLines& Out);
	void TickLunarAscent(float Dt, FLines& Out);
	void TickDocking(float Dt, FLines& Out);
	void BeginStation(bool bFresh);
	void EndStation();
	void TickStation(float Dt, FLines& Out);
	void PoseStation();
	/** Kolay Sürüş: burnu çevir, gemi oraya gider. Hızı ve frenlemeyi bilgisayar tutar; itici gücü ve kütle öteki seviyelerle aynıdır, uzakta saat hızlandırılır. true: bu kareyi o uçurdu. */
	bool SteerDock(float Dt, FLines& Out, const TCHAR* Name);
	/** Hedefi, burnun baktığı yöne göre döndürür (kabin görüntüsü). */
	void TurnTarget(const FVector& Port, const FVector& X, const FVector& Z, FVector& At, FQuat& Turn) const;
	void ResetSteer() { NoseDeg = NoseSeen = FVector2D::ZeroVector; SetSpeed = 0.75f; HandsOff = 0.f; Cruise = 1; bChase = true; bShotAuto = false; SetCinematicView(true); }
	void TickHomeBurn(float Dt, FLines& Out);
	void TickFailed(float Dt, FLines& Out);
	/** Kariyer: tek bölümlük uçuş bitti. */
	void FinishSegment();
	void TickSegmentDone(FLines& Out);
	bool TickAntenna(float Dt, FLines& Out);
	// ---- Dark Horizon (Horizon/A9ExpeditionHorizon.cpp)
	void BeginHorizonOrbit();
	void TickHorizonOrbit(float Dt, FLines& Out);
	void PoseRelay(float Dt);
	double HorizonRows(TArray<TPair<FString, FString>>& Rows) const;

	void BuildStage();
	void BuildSite();
	void BuildHalcyon();
	void BuildRocket();
	void BuildCruise(bool bLander);
	void EnterSpace();
	void HideWorld(bool bHide);
	void HoldCraft();
	void DropPart(UStaticMeshComponent* C, const FVector& Vel, const FRotator& Spin);
	void TickScene(float Dt);
	void TickSky(float Dt);
	void TickSmoke(float Dt);
	void TickCamera(float Dt);
	void TickSound(float Dt);
	void Puff(const FVector& P, const FVector& V, float Life, float R0, float R1, float Alpha, float Heat, bool bSite, float Cell = 0.f);
	/** Kalkış sabahı: gök, güneş ışığı, projektörler, alevin rampaya vuran ışığı (MPC_EarthReturn). */
	void TickDawn();
	/** Depolardan düşen buz: yerde tek tük, ateşlemede sağanak. Yer çekimi gerçektir. */
	void TickIce(float Dt);
	/** Alev, buhar konisi ve kıvılcım kartları. */
	void TickCards();
	/** Hacimli alevin değerlerini yazar, onu saran kutunun ölçüsünü (metre) döndürür. */
	FVector SetFire(UMaterialInstanceDynamic* M, double Radius, double Length, double Thin, float Hydrogen, float Power) const;
	/** Sarsıntı, göz, kabin sesleri, kalp. */
	void TickRide(float Dt);
	bool NeedSwitch(const TCHAR* Id, const TCHAR* Title, FLines& Out, float& Timer, int32 OnPosition = 1);
	FString PointAt(const ABaseCockpitSwitch* Sw) const;
	/** Yanma yönü hatası: elle uçuşta çubukla sıfırlanır; derece. */
	void TickAttitude(float Dt, bool bActive);
	double AttitudeError() const { return FMath::Sqrt(AttError.X * AttError.X + AttError.Y * AttError.Y); }
	FString AttitudeArrow() const;
	void ConsumeResources(double SimSeconds);
	void Advance(double SimSeconds);
	bool Auto() const;            // Guided ya da test pilotu
	bool TestPilot() const;
	bool ProceedPressed();
	FVector2D Stick() const;
	void Say(const TCHAR* Line, bool bUrgent = false) const;
	void Fade(float From, float To, float Seconds) const;
	/** Siyahtan açılış, istenen dokular gelince başlar (en çok 1,5 sn): yüzeyler oyuncunun gözü önünde netleşmez. */
	void TickCurtain(float Dt);
	mutable float CurtainOpen = 0.f;      // bekleyen açılışın süresi, 0 bekleyen yok
	mutable float CurtainWait = 0.f;
	mutable int32 CurtainSeen = 0;
	void AutoShot(float Seconds);
	void PlayOne(const TCHAR* Path, float Volume = 1.f, float Pitch = 1.f) const;
	UStaticMeshComponent* AddMesh(const FString& Path, USceneComponent* Parent, const FTransform& T = FTransform::Identity, bool bShadow = true);
	UAudioComponent* AddLoop(const TCHAR* Path);
	void SetParam(FName Name, float V) const;
	void SetParam(FName Name, const FLinearColor& V) const;
	FA9ExpeditionRecord& Rec() const;

	UFUNCTION() void HandleCinematicRequest() { bShotAuto = false; SetCinematicView(true); }
	UFUNCTION() void HandleCockpitRequest() { bShotAuto = false; SetCinematicView(false); }

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TObjectPtr<USceneComponent> Site;
	UPROPERTY() TObjectPtr<USceneComponent> Stack;
	UPROPERTY() TObjectPtr<USceneComponent> TargetShip;
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dome;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Moon;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> MoonMID;
	/** Yörüngeden görünen gerçek Dünya: 40 030 km'lik uydu şeridinin iki çeyreği bellekte durur, altından geçilen ve sıradaki. */
	void TickVista(double RangeKm, double AltKm);
	/** Yeryüzünün yakın resimleri (iki dokuda 43 MB) uzakta görünmez: bellekten bırakılır, dönüşte yeniden gelir. */
	void DropVista();
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> DomeMID;
	int32 VistaIn[2] = { -9, -9 };
	int32 VistaAsked[2] = { -9, -9 };
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> RocketParts;   // 0-2 kademeler, 3 adaptör, 4 gemi, 5 kaçış kulesi
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> CruiseParts;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> LanderParts;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> LeftBehind;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Arm;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Umbilicals;
	bool bLampTest = false;                    // geri sayımdaki lamba denemesi
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Flame;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Plume;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FlameMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PlumeMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> SmokeMID;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Smoke;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RocketLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> CabinRocketLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> EngineLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> ShoreLoop;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> WalkParts[3];
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> WalkLights;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> LiftLoop;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rain;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RainMID;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RainLoop;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Pane;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PaneMID;
	float PaneSlide = 0.f;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RattleLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> AirLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PogoLoop;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> VentLoop;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Ice;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Cards;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> CardMIDs;
	UPROPERTY(Transient) TObjectPtr<UMaterialParameterCollection> Params;
	UPROPERTY(Transient) TObjectPtr<AA9SurfaceAstronaut> Astronaut;
	UPROPERTY(Transient) TObjectPtr<AA9OrbitalStation> Meridian;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Relay;

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<AAstronautPawn> Pilot;
	FTransform CraftHome;
	FVector Stage = FVector::ZeroVector;
	TArray<TWeakObjectPtr<AActor>> HiddenActors;
	TArray<TWeakObjectPtr<AActor>> HiddenHull;
	TArray<FDebris> Debris;
	TArray<FPuff> Puffs;
	TArray<FIce> Ices;
	int32 NextIce = 0;
	float IceWait = 0.f, CreakWait = 5.f, BeatWait = 0.f, BoomWait = -1.f, Dawn = 0.f, DawnSet = -1.f, SunFull = 0.f;
	FLinearColor SunTint = FLinearColor::White;
	TWeakObjectPtr<ULightComponent> SunLight;
	/** Itkinin başladığı an (Clock): dış kamerada gürültü uzaklığı kadar geç gelir. */
	float LitAt = -1.f;
	/** Her kalkışta yağış: 0 yağmur, 1 kar; güç 0-1. */
	bool bSnow = false;
	/** Yağmurda buluta giren roket yıldırım çekebilir (Apollo 12, 14 Kasım 1969). bCharged: bu fırlatmada bulut yüklü. */
	bool bCharged = false, bStruck = false, bStruckOk = false;
	int32 Morning = -1;                    // 0 şafaktan önce ve yağışlı, 1 gündüz ve açık; ilk kalkış hep şafak
	double MeteorAt = 0.0;                 // kalkışta göktaşının görüleceği yükseklik, m; < 0 = bu kalkışta yok ya da geçti
	float StruckTime = 0.f;
	bool TickLightning(float Dt, FLines& Out);
	float Wet = 0.f;
	/** Beyaz odanın içi: yağış girmez. */
	bool UnderRoof() const;
	/** Tünelin içi: 1 dipte, koridorda 1,4, ağızda sıfır. */
	float InTunnel() const;
	void TickWalk(float Dt);
	void EndWalk();
	bool bWalk = false;
	FVector WalkAt = FVector::ZeroVector, WalkSpeed = FVector::ZeroVector;
	float WalkYaw = 0.f, WalkPitch = 0.f, WalkTime = 0.f, WalkStep = 0.f, WalkStill = 0.f, WalkEnd = -1.f;
	/** Son Hat: altıncı kalkış sabahı kuru ve açıktır; oyuncu güvertedeyken 35 m'lik bir taş 19 km yukarıda patlar. Kariyerde bir kez. */
	bool bClearDawn = false;
	float BurstIn = -1.f;
	double LiftAt = 0.0, LiftV = 0.0;
	/** -2 çıkış tünelinde (yerde), -1 güvertede, 0 asansör yolda, 1 yukarıda. */
	int32 LiftSide = -1;
	/** Yürüyüş tünelde başlar: yalnız oyuncu içindeyken vardır, güverteye geçince silinir. */
	void EnterTunnel();
	void LeaveTunnel();
	void TickRoute(float Dt);                // Kolay: sıradaki yerin yönü (A9ExpeditionRoute.cpp)
	void ClearRoute();
	void TickTunnel(float Dt);
	/** Koridordaki yangın dolabı: 0 gövde ve tüp, 1 kapak. */
	void UseCabinet();
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Cabinet[2];
	/** Brifing odası ve kapısı. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Room[2];
	float RoomDoor = 0.f;
	bool bCabinet = false;
	float CabinetTurn = 0.f;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Tunnel;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> TunnelHum;
	float TunnelOut = -1.f;
	/** Yeraltı koridoru: odası, tünele açılan kanadı ve saatin üç ibresi (0 oda, 1 kanat, 2 akrep, 3 yelkovan, 4 saniye). */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Hall[5];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Van;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RideMesh[RideCount];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> TugCart;             // çekicinin azot arabası
	bool HitchAsked = false;
	void PoseCart();
	/** Sandıklar ve forklift (A9ExpeditionCargo.cpp). */
	void BuildCargo(USceneComponent* Base, UStaticMeshComponent* Lifter);
	void TickCargo(float Dt);
	void TickFork(float Dt, float Lift);
	void WorkFork(const A9Cargo::FForkIn& In, float Dt);
	int32 NearCrate() const;
	void UseCrate();
	FString CargoText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> CargoPart;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ForkPart;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> ForkHum;
	float ForkTest = 0.f, ForkTestFor = 0.f;
	/** Pist kenarındaki jeneratör, el pompası ve variller (A9ExpeditionYard.cpp). 0 pano, 1 pompa, 2 kırmızı varil, 3-4 yeşil variller. */
	void BuildYard(USceneComponent* Base);
	/** Sandık sahasındaki zincirli vinç (A9ExpeditionChain.cpp). */
	void BuildChain(USceneComponent* Base);
	void TickChain(float Dt, bool bPull);
	bool NearChain() const;
	const TCHAR* ChainHint() const;
	FString ChainText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> ChainPart;
	float ChainTest = 0.f;
	bool bChainDown = false;
	/** Oksi-asetilen kaynak arabası (A9ExpeditionWeld.cpp). NearWeld: 0 vana yanı ya da eldeyken, 1 sap, -1 uzak. */
	void BuildWeld(USceneComponent* Base);
	void TickWeld(float Dt);
	void CloseGas(bool bPop);
	int32 NearWeld() const;
	void UseWeld();
	const TCHAR* WeldHint() const;
	FString WeldText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> WeldPart;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WeldSoft;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WeldHard;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WeldSpit;
	/** MAY'ın garajında boya (A9ExpeditionPaint.cpp). */
	int32 PaintAim() const;
	FString PaintUse() const;
	bool UsePaint();
	FString PaintText() const;
	void PaintTest(int32 Tool, float Seconds);
	void DressMay();
	void TickPaint(float Dt);
	void ClosePaint();
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> PaintPart;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> PaintSkin;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> PaintMap;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PaintHiss;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PaintRub;
	float PaintHold = 0.f, PaintLook = 0.f, PaintRun = 0.f;
	bool bPaintHeld = false;
	/** Thomas'ın odasındaki daktilo (A9ExpeditionTypewriter.cpp). */
	bool NearTypewriter() const;
	void SitToType();
	void StandFromType();
	void TickTypewriter(float Dt);
	void StrikeKey(TCHAR C);
	void InkPaper();
	void TearLetter();
	FString TypeTest(int32 K);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> TypePart;
	UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> TypeInk;
	UPROPERTY(Transient) TObjectPtr<class UTexture2D> TypeGlyph;
	UPROPERTY(Transient) TObjectPtr<class UA9TypeKeys> TypeInput;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> TypeHum;
	bool bTyping = false;
	/** Nora'nın cevabı: kapının altından atılan zarf; okununca yatağın köşesinde durur. */
	bool NearReply() const;
	void ReadReply(bool bOpen);
	bool IsReplyOpen() const;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ReplyPart;
	UPROPERTY(Transient) TObjectPtr<class UA9LetterWidget> ReplySheet;
	/** Görev kontrol merkezi: projeksiyon, istasyon sesleri, koltuk (A9ExpeditionMocr.cpp). */
	bool NearChair() const;
	void SitInChair(bool bSit);
	void StandFromChair();
	void TickMission(float Dt);
	void DrawMission();
	FString MissionTest(int32 K);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> MocrPart;
	UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> MocrBoard;
	UPROPERTY(Transient) TObjectPtr<class UTexture2D> MocrMap;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> MocrVoice;
	double MocrYaw = 0.0;
	bool bChair = false;
	void TickYard(float Dt, bool bCrank);
	int32 NearYard() const;
	void UseYard();
	const TCHAR* YardHint() const;
	FString YardText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> YardPart;
	UPROPERTY(Transient) TArray<TObjectPtr<USpotLightComponent>> YardBeam;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> YardHum;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> YardFlow;
	float YardTest = 0.f;
	bool bCrateSaid = false;
	bool CanHitch() const;
	void Hitch();
	const TCHAR* HitchHint() const;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> TractorWheel[2];      // traktörün ön tekerleri: 0 sol, 1 sağ
	double TractorRoll = 0.0;
	void PoseTractor(double Steer);
	int32 RideNow = 0;
	float DriveAir = 95.f;
	// ---- üssün kadrosu (A9ExpeditionStaff.cpp)
	void TickStaff(float Dt);
	void TickMusic();                         // A9ExpeditionMusic.cpp
	void TickTom(float Dt);                   // A9ExpeditionTom.cpp
	void GuideTips(const FString& Ask);       // A9ExpeditionGuide.cpp
	// ---- Ay'da Connie'nin Mors'u (A9ExpeditionConnie.cpp)
	enum class EMorse : uint8 { Idle, Hers, Listen, Answer, Closing, Done };
	struct FMorse
	{
		EMorse Step = EMorse::Idle;
		float Out = 0.f, Wait = 0.f, Since = 0.f;
		bool bDown = false, bNow = false;
		int32 Answer = 0;
		FName Key;
		FString Heard;
		TArray<float> Tapped;                 // artı basılı, eksi ara, sn
		TWeakObjectPtr<UAudioComponent> Tone;
	} Morse;
	void TickConnie(float Dt);
	void MorseSend(const TCHAR* Text, const TCHAR* Key);
	void MorseTone(bool bOn);
	void MorseRead();
	float TomNext = 3.f, TomStill = 0.f, TomSeen = 0.f, TomMoon = 0.f, TomDrive = 0.f;
	int32 TomFalls = 0;
	FVector TomWas = FVector::ZeroVector;
	void StaffBody(int32 I, float Dt, const FTransform& RoomNow, const FVector2D& You);
	void ClearStaff();
	FString StaffText() const;
	/** Ölçüm için: kişiyi önceki durağına koyar ve yolu boyunca yanından izler (metre; 0 bırakır). */
	FString StaffBeside(int32 Person, double Metres);
	int32 BesideWho = -1;
	double BesideFar = 0.0;
	UPROPERTY(Transient) TArray<FA9StaffOne> Staff;
	FVector2D StaffYou = FVector2D::ZeroVector, StaffGo = FVector2D::ZeroVector;
	float StaffPick = 0.f, StaffBell = 0.f;
	// ---- orman yolu ve Ulumay Lagünü (A9ExpeditionTrail.cpp)
	/** Demiryolu ve tren (A9ExpeditionRail.cpp). */
	void BuildRail();
	void ClearRail();
	void LayRail(double S);
	void PoseTrain();
	void TickRail(float Dt);
	/** Trenin yolcusu: duran yolcu vagonunun yanında E ile binilir, istasyonda E ile inilir. */
	bool NearCoach() const;
	void BoardTrain(bool bOn);
	void TickCoachRide(float Dt);
	bool bAboard = false;
	/** Serbest dolaşma: görev, oyuncu isteyince başlar (sahibin isteği, 27 Aralık). bOnDuty yön okunu açar; bMorning: evde sabah, oyuncu evden ayrılınca biter. */
	bool bOnDuty = false, bMorning = false;
	float SunHigh = -1.f; int32 SunHighSet = 0;
	void StartAtHome();
	// ---- SON YAYIN: 8 Kasım 1968, oyunun açılışı (A9ExpeditionOpening.cpp, Documentation/SON_YAYIN.md)
	enum class EOpen : uint8 { None, Wake, Kitchen, Phone, Road, Lobby, Archive, Dish, Evening, Rise, Done };
	struct FOpening
	{
		EOpen Step = EOpen::None;
		float For = 0.f, Wait = 0.f, Hush = 0.f, Hour = 0.f, Signal = 0.f, Good = 0.f, Ring = 0.f, Near = 0.f, Turn = 0.f;
		int32 Beat = 0;
		bool bFence = false, bCoffee = false, bTruck = false, bMoonSaid = false, bHold = false;
		double MoonAz = 283.7, MoonAlt = 40.6, MoonRoll = 75.0;
		FVector HoldAt = FVector::ZeroVector;
		float HoldYaw = 0.f, HoldPitch = 0.f;
	} Op;
	void OpenStep(EOpen Step);
	void TickCooling(float Dt);
	float MetalHeat[RideCount] = {};      // egzozun havadan fazlası, derece
	int32 CoolTicks = 0;
	float OpenFocus = 0.f;
	bool bMayPump = false;
	/** MAY'ın tankındaki sıvı: serbest yüzeyin ilk kipi, sönümlü salınım (m/s²). Fren yapınca dalga öne vurur, araç durduktan sonra da bir süre iter. */
	void TickMay(float Dt);
	double MaySlosh = 0.0, MaySloshV = 0.0, MayAcc = 0.0;
	UPROPERTY() TObjectPtr<UAudioComponent> MayLoop[2];
	void TickOpening(float Dt);
	FString OpenUse() const;
	bool UseOpen();
	void PlaceMoon();
	void PlaceHolm(float Dt, const FVector& At, double Yaw);
	void EndOpening();
	bool TryOpening();
	int32 WhichRoom() const;                  // içinde olunan oda, yoksa -1 (A9ExpeditionIndoor.cpp)
	FString OpenText() const;
	bool InOpening() const { return Op.Step != EOpen::None && Op.Step != EOpen::Done; }
	void ParkRide(int32 Which, const FVector& At, double Yaw);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> OpenMoon;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> OpenRadio;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> OpenCup;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> OpenHum;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> OpenNoise;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> OpenCrank;
	UPROPERTY(Transient) TObjectPtr<class AA9CrewBody> Holm;
	void BackToBase();
	/** Beyaz maket harita (A9ExpeditionMap.cpp): yeri ve görevi oyuncu seçer. */
	bool IsMapOpen() const;
	void OpenMap(bool bOpen);
	bool TickMap(float Dt);
	void GoToPin(int32 Pin);
	FString MapTest(int32 K);
	UPROPERTY(Transient) TObjectPtr<class UA9MapTable> MapTable;
	int32 MapGo = -1;
	float MapFor = 0.f, MapFirst = -1.f;
	bool bMapPad = false;
	void PutOnRail(double S, double W, bool bBack);
	FString RailText(float K);
	UPROPERTY(Transient) TArray<TObjectPtr<class UInstancedStaticMeshComponent>> RailSet;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> RailCars;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> RailHouse;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> RailFan;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RideShell;           // yolcu vagonunun içi
	// bekleme salonunun iki vantilatörü
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> RailLoop;
	float RailNotch = 0.3f;
	void BuildTrail();
	void ClearTrail();
	void LayTrail(double S);
	// ---- Thomas'ın evi (A9ExpeditionHome.cpp)
	void BuildHome();
	void ClearHome();
	void LayHome(double X);
	void LayHomeRoad();
	void PassHome(int32 To);
	void TickHome(float Dt);
	void TickEveningSky(float Dt);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> EveningSky;
	int32 EveningTrips = 0;
	bool bEvening = false, bEveningTrip = false;
	float StormNow = 0.f, BoltIn = 9.f, BoltFor = 9.f, BoltAt = 0.f, BoltKm = 2.f, ThunderIn = -1.f;
	void PutAtHome(double X, double Y);
	bool AtHome() const;
	float HomeHour() const;
	/** Dünyanın tek saati ve havası: üs, kasaba, ev aynı göğün altındadır (sahibin bulduğu hata, 27 Aralık 2026 13:47). Bir oyun günü bir saattir. */
	float NoonNow() const;
	double DayTime() const;                  // yerel saat, 0-24
	bool WorldSky() const;                   // oyuncu yerde: gök dünyanın saatinden gelir; kulede ve uçuşta kalkış sabahından
	void TickDay(float Dt);
	double DaySec = 900.0;                   // günün saniyesi: 0 şafak, 900 öğle, 2100 ikindi, 3120 gece, 3600 yeni gün
	int32 DayN = 0;
	FString HomeText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<class UInstancedStaticMeshComponent>> HomeRow;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> HomePart;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> FutLeaf;      // Future City örnek evinin kapısı
	FTransform FutLeafAt;
	// ---- Port Halcyon (A9ExpeditionTown.cpp)
	void BuildTown();
	void ClearTown();
	void TickTown(float Dt);
	void TickBell(float Dt);
	UPROPERTY(Transient) TObjectPtr<class USoundAttenuation> BellFar;
	float BellIn = 45.f;
	int32 BellLeft = 0;
	void PutInTown(double X, double Y);
	FString MeetPatrol(float Ahead, float Aside);
	bool AtTown() const;
	// ---- Yaşayan gök (A9ExpeditionSky.cpp)
	void TickSkyShow(float Dt);
	void StartSky(int32 Kind, const FVector& Toward);
	void EndSky(FA9SkyShow& S);
	void ClearSky();
	FString SkyTest(int32 Kind);
	UStaticMeshComponent* SkyMesh(const TCHAR* Name);
	UPROPERTY(Transient) TArray<FA9SkyShow> SkyShows;
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> SkySmoke;
	TArray<float> SkyWait;
	FVector SkyWas = FVector(1.0e9);
	int32 SmokeWas = 0;
	void BuildTownCars();
	void ClearTownCars();
	void TickTownCars(float Dt);
	// Oyuncunun çevresindeki canlı çimen (A9ExpeditionLawn.cpp)
	void BuildLawn();
	void ClearLawn();
	void TickLawn();
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Lawn;
	TArray<FIntPoint> LawnHas;
	bool bLawnFailed = false, bLawnSaid = false;
	int32 LawnFull = 0;
	void QuietTownCar(FA9TownCar& C);
	int32 AddSedan(double X, double Y, double Turn, int32 Paint);
	UPROPERTY(Transient) TArray<FA9TownCar> TownMove;
	int32 TrafficAt(const FVector& L, double Grow) const;
	int32 TrafficHit(const FVector& At, double Yaw, double Nose, double Tail, double Half) const;
	void BumpTraffic(int32 Which, double Speed);
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> SedanBody;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> CopTop;      // devriye arabasının tepe lambası ve kapı yazıları
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> SedanWheel;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> TownNose;
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> TownBeam;
	FString TownText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> TownPart;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> DinerShell;
	UPROPERTY(Transient) TArray<TObjectPtr<class UPointLightComponent>> TownLamp;
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> TownCars;
	UPROPERTY(Transient) TArray<TObjectPtr<class UInstancedStaticMeshComponent>> ParkGreen;
	UPROPERTY(Transient) TArray<TObjectPtr<class UPointLightComponent>> HomeLamp;
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> HomeLoop;
	int32 HomeTo = 0;                 // 0 üs, 1 kasaba, 2 ev
	float HomeMove = 0.f, HomeFor = 0.f;
	double HomeSide = 0.0; int32 HomeLine = 0;
	int32 HomeTile = -1000;
	void PassTrail(bool bOut);
	void TickTrail(float Dt);
	void PutOnTrail(double S, double W);
	FString TrailText() const;
	void TickSquirrel(float Dt, double S, const FVector2D& Me);
	void TickTrailDust(float Dt, double S);
	struct FTrailPuff { FVector At = FVector::ZeroVector, V = FVector::ZeroVector; float Age = 9.f, Life = 1.f, Thick = 0.f; };
	FTrailPuff TrailPuff[14];
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> TrailDust;
	float TrailPuffWait = 0.f;
	int32 TrailPuffNext = 0;
	double SquirrelAt = 70.0;                 // yolun kaçıncı metresinde
	int32 SquirrelDo = 0;
	float SquirrelFor = 0.f;
	FVector2D SquirrelTree = FVector2D::ZeroVector;
	FVector SquirrelNow = FVector::ZeroVector;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Squirrel[5];
	bool bTrailOut = false;
	float TrailMove = 0.f, TrailBird = 3.f;
	int32 TrailTile = -1000;
	UPROPERTY(Transient) TArray<TObjectPtr<class UInstancedStaticMeshComponent>> Trail;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> TrailSigns;
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> TrailLoop;
	UPROPERTY(Transient) TObjectPtr<class USoundAttenuation> TrailFar;
	// ---- yük asansörü, Hangar B <-> SILO-4 (A9ExpeditionHoist.cpp)
	void BuildHoistEnd(int32 End);            // 0 hangar, 1 silo: kat kapısı
	void ClearHoist();
	void TickHoist(float Dt);
	bool PressHoist();                        // E: içerideyken gönderir, dışarıdayken çağırır
	bool HoistBlocks(const FVector& To) const;
	const TCHAR* HoistHint() const;
	FString HoistText() const;
	int32 HoistEnd = 0, HoistGo = 0;          // kabinin katı; 0 durur, 1 kapı kapanır, 2 yolda, 3 kapı açılır
	float HoistFor = 0.f, HoistOpen = 1.f;
	bool bHoistRider = false;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HoistLeaf[4];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HoistCar;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> HoistParts;      // hangar ucu ve kabin
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HoistShaft;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HoistNeedle;
	// ---- Beyaz oda (A9ExpeditionRoom.cpp): dokunulan eşya
	void TickRoom(float Dt);
	void ClearRoom();
	void LayHangar();
	int32 RoomPlace = 0;
	UPROPERTY(Transient) TObjectPtr<class UA9Touch> RoomTouch;
	UPROPERTY(Transient) TObjectPtr<class ACameraActor> RoomEye;

	// ---- SILO-4 (A9ExpeditionSilo.cpp)
	void BuildIndoor();
	void ClearIndoor();
	void PassIndoor(int32 Which);
	void TickIndoor(float Dt);
	void TickIndoorCrew(float Dt);
	void LayIndoor();
	float IndoorSay(const FString& Name, const FString& Who, const FString& Line, bool bRadio);
	bool NearFood() const;
	void AskFood();
	bool NearPhone() const;
	void CallHome();
	/** Bakılan, eriştiği radyo ya da televizyon; yoksa -1. */
	void TickTable(float Dt);
	void TickHost(float Dt);
	float HostFor = 0.f, HostRest = 0.f;
	bool NearFountain() const;
	void TickFountain(float Dt);
	bool NearBar() const;
	void AskMilk();
	/** Lokantanın müzik kutusu: her basışta sıradaki plak; çalarken basınca kol kalkar. */
	// Elektrik atölyesi (A9ExpeditionShop.cpp): osiloskop, ölçü aleti, dört uç
	bool NearScope() const;
	void MoveProbe();
	bool NearCallbox() const;
	void PushToTalk();
	int32 CallAt = -1, CallTurn = 0;
	float CallWait = 0.f;
	void TickShop(float Dt);
	int32 NearLab() const;                    // 1 terazi, 2 musluk
	void UseLab();
	void TickLab(float Dt);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> LabPart;      // kol, iki kefe, ağırlıklar, su
	float LabTilt = 0.f, LabGo = 0.f, LabPut = 0.f, LabStill = 0.f;
	int32 LabWeights = 0;
	FVector LabHome = FVector::ZeroVector;
	bool bLabTap = false, bLabSaid = false;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> LabRun;
	void TickComputer(float Dt);               // dönen bant makaraları ve duvar saati
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Reels;      // sekiz makara, akrep, yelkovan
	double ReelTurn[4] = {}, ReelGo[4] = {}, ReelYaw = 0.0;
	float ReelRest[4] = {};
	UStaticMeshComponent* AddRoomPart(const TCHAR* Name, const FVector& At, double Yaw);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ShopTrace;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ShopNeedle;
	FQuat ShopBase = FQuat::Identity;
	FVector ShopWas = FVector::ZeroVector;
	double ShopBeat = 0.0;
	int32 ShopLead = 0;
	uint32 ShopSaid = 0;
	float ShopSwap = 0.f, ShopPulse = 64.f, ShopNeedleAt = 0.f, ShopNeedleGo = 0.f;
	bool NearJuke() const;
	void AskJuke();
	void TickJuke(float Dt);
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> JukeVoice;
	int32 JukeDisc = -1;
	float JukeIn = 0.f, JukeLeft = 0.f;
	bool bMilk = false;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Fountain;          // sebilin suyu
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> FountainSound;
	float Drink = 0.f; bool DrinkTest = false, bPolled = false;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> TableVoice;      // kantin masasındaki konuşma
	int32 TableNow = -1, TableRow = 0, TableSeat = -1; float TableLeft = 0.f, TableRest = 4.f;
	int32 NearSet() const;
	/** Garajın tezgâhındaki radyo: yaklaşınca kurulur, uzaklaşınca kalkar. */
	void TickGarage();
	void TickPlaques(float Dt);
	int32 PlaqueAt = -1; float PlaqueFor = 0.f;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> PlaqueWall;
	UPROPERTY(Transient) TObjectPtr<class UA9MediaSet> GarageSet;
	bool HandSets(float Dt);
	/** Bakılan, eriştiği gazete; yoksa -1. */
	int32 NearPaper() const;
	bool IsPaperOpen() const;
	void ReadPaper(int32 Which);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Papers;
	TArray<int32> PaperIs;                    // masadaki her kâğıdın gazetesi (A9Papers sırası)
	UPROPERTY(Transient) TObjectPtr<class UA9PaperWidget> PaperReader;
	/** Yoksa ayakta duran istasyonun haberine kulak veren görevli için: odada açık ve anlaşılır bir yayın var mı. */
	bool SetTalking() const;
	void ShowPoll();
	void CallPoll();
	bool NearPoll() const;
	bool IsIndoors() const;
	FString IndoorText() const;
	FString IndoorTest(int32 What, double X, double Y);
	float IndoorMove = 0.f, PollLeft = 0.f;
	TArray<float> IndoorTurn;
	int32 IndoorWant = -1, PollAt = -1, PollDone = 0;
	UPROPERTY(Transient) TArray<TObjectPtr<class UA9MediaSet>> Sets;      // odanın radyoları ve televizyonu
	UPROPERTY(Transient) TObjectPtr<class UA9MediaSet> CarSet;           // aracın göğsündeki radyo (yalnız AM)
	bool bCarSet = false;                     // inerken açıktı: kontakla yine açılır
	int32 Tuning = -1;                        // elleri bu alıcının düğmelerinde
	float HomeLeft = 0.f;
	int32 HomeAt = -1;
	bool bCalled = false;                     // bu sabah ev arandı
	bool bFed = false;                        // bu sabah kahvaltı edildi
	UPROPERTY(Transient) TArray<TObjectPtr<class AA9CrewBody>> IndoorCrew;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> IndoorParts;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> FiringLamp;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> FiringClock;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ControlHouse;      // kontrol binasının dışı
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> ArchiveFront;      // arşiv ofisinin cadde cephesi
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> DormHouse;         // yatakhane 14-B'nin dışı
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> MessHouse;         // postane ve kantin binasının dışı
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> IndoorHum;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> FiringVoice;
	void BuildSilo();
	void ClearSilo();
	void PassSilo(bool bDown);
	void TickSilo(float Dt);
	void LightSilo();
	bool NearSiloSwitch() const;
	void PullSiloSwitch();
	bool NearSiloHatch() const;
	void TurnSiloHatch();                     // tepe kapağını açar ya da kapatır
	void TickSiloHatch(float Dt);
	// ---- SILO-4 uyanıyor (A9ExpeditionWake.cpp)
	void BuildWake();
	void ClearWake();
	void TickWake(float Dt);
	void PoseWake();
	bool UseWake();
	int32 NearWake() const;                  // 1 vana, 2 şalter kutusu, 3 mikrofon
	const TCHAR* WakeHint() const;
	float WakeLamps() const;
	FString WakeTest(int32 K);
	UPROPERTY(Transient) FA9SiloWake Wake;
	FString SiloTest(int32 K);                // sınama: 0 zemin, 1-2 balkon, 5 kapak, 6 kapak hemen açık
	bool bSiloDown = false;
	// Dokunulan aletler ve sayım panosu
	void BuildSiloTools();
	void TickSiloTools(float Dt);
	void HandSiloTools();                     // al / bırak, feneri aç / kapat
	FString SiloToolsHint() const;
	FString SiloToolsText() const;
	/** Sınama: 1-7 aleti ele verir, 11-15 yerine asar, -1 bırakır, 99 feneri açar ya da kapatır, 0 yalnız yazar. */
	FString SiloToolsTest(int32 K);
	bool bTorchOn = true;
	float SiloAll = 0.f;                      // yanan lambaların payı, 0-1
	UPROPERTY(Transient) TObjectPtr<class UA9Touch> SiloTouch;
	UPROPERTY(Transient) TObjectPtr<class ACameraActor> SiloEye;
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> Torch;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloBench;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloCrate;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloCount;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloBook;
	float SiloPower = -1.f;                   // < 0: ana şalter açık devre; sonra çekilişten bu yana saniye
	float RainNow = 0.f;                      // o anki yağış, 0-1
	float SiloCreak = 22.f, SiloOpen = 0.f;   // tepe kapağının açıklığı, 0-1
	int32 SiloTurn = 0;                       // kapak: 1 açılıyor, -1 kapanıyor
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloLeaf[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloLever;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloRay;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloSky;
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> SiloDay;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> SiloGrind;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> SiloBirds;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> SiloLit;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> SiloBeam;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SiloArm;
	float SiloMove = 0.f;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Silo;
	UPROPERTY(Transient) TArray<TObjectPtr<class USpotLightComponent>> SiloLamp;
	UPROPERTY(Transient) TArray<TObjectPtr<class UPointLightComponent>> SiloBounce;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> SiloLoop;
	// ---- göl (A9ExpeditionLake.cpp)
	void BuildLake();
	void ClearLake();
	void TickLake(float Dt);
	void SitDown();
	void StandUp();
	void TickSeat(float Dt);
	bool NearSeat() const;
	/** 0 aç ya da kapat, +1 -1 istasyon. */
	void LakeRadio(int32 Way);
	/** 0 aç ya da kapat, +1 -1 sayfa, +2 -2 başka kitap. */
	void LakeRead(int32 Way);
	bool IsLakeReading() const;
	void Splash(const FVector& At, float Size);
	FString LakeText() const;
	/** Kıpırdamadan oturanın yanına sincap gelir; ani hareket onu kaçırır. */
	void TickLakeFriend(float Dt);
	int32 FriendDo = 0;                       // 0 yok, 1 gelir, 2 yanında yer, 3 dikilip bakar, 4 kaçar
	float FriendFor = 0.f, FriendStill = 0.f, FriendWay = 0.f, FriendRest = 0.f, FriendYaw = 0.f, FriendTurn = 0.f;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Friend[5];
	FVector InTunnelFrame(const FVector& P) const;
	static FVector FromTunnelFrame(const FVector& L);
	bool bSeated = false;
	float SeatFor = 0.f, FishIn = 6.f, FishAge = -1.f;
	FVector FishFrom = FVector::ZeroVector, FishV = FVector::ZeroVector;
	int32 LakeBook = 0, FishCount = 0;
	FVector4f Rings[4] = { FVector4f(0, 0, 0, -1), FVector4f(0, 0, 0, -1), FVector4f(0, 0, 0, -1), FVector4f(0, 0, 0, -1) };      // x, y, boy, yaş (s; eksi yok)
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Fish;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RingMesh[4];
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Fry;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> LakeLoop[2];             // 0 su, 1 sazlık
	UPROPERTY(Transient) TObjectPtr<class UA9BookWidget> LakeReader;
	// ---- balık tutma (A9ExpeditionRod.cpp)
	struct FA9Rod
	{
		int32 Do = 0;                         // 0 yerinde, 1 elde, 2 geriliyor, 3 savruldu, 4 bekliyor, 5 toplanıyor, 6 balık takılı, 7 balık elde, 8 bırakıldı
		float For = 0.f, Power = 0.f, Bite = 0.f, TapFor = 0.f, Taken = 0.f, SurgeFor = 0.f, Slack = 0.f, Strain = 0.f, Leap = -1.f, Drip = 0.f, Best = 0.f;
		int32 Taps = 0, Kind = 0, Caught = 0;
		bool bFree = false, Bot = false, bBotHeld = false, bSaid = false, bMused = false;
		double Yaw = 0.0, Pitch = 60.0, Pull = 0.0, Line = 0.0, Out = 0.0, Stamina = 1.0, Surge = 0.0, Side = 1.0, Size = 1.0, Crank = 0.0;      // Pull N, Line m
		FVector Float = FVector::ZeroVector, FloatV = FVector::ZeroVector, Prey = FVector::ZeroVector, From = FVector::ZeroVector;
		FVector2D Bend = FVector2D::ZeroVector, BendV = FVector2D::ZeroVector;
	};
	FA9Rod Rod;
	void BuildRod();
	void ClearRod();
	void ShowRod(bool bShow);
	void TakeRod(bool bTake);
	bool HoldsRod() const;
	void NextBite(float Least);
	void TickRod(float Dt, bool bReel, bool bReelHit, bool bUp);
	FString RodTest(int32 What, float B);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RodKit;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RodBoat;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RodMesh;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RodCrank;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RodFloat;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RodFish[4];
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> RodLine;
	UPROPERTY(Transient) TObjectPtr<UPoseableMeshComponent> RodHand[2];       // 0 sağ, 1 sol
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RodLoop[2];              // 0 mandal, 1 kayan fren
	// ---- bisiklet (A9ExpeditionBike.cpp)
	void BuildBike(USceneComponent* Parent);
	void ClearBike();
	void EnterBike();
	void LeaveBike();
	void TickBike(float Dt, float Pedal, float Brake, float Turn, bool bSprint);
	void PoseBike(float Brake);
	bool AtBike(const FVector& L) const;
	bool NearBike() const;
	bool BikeFits(const FVector& L) const;
	FVector AtTunnel(const FVector& L) const;
	void PutWalker(const FVector& L);
	void BareTown(float Dt); float BareIn = 0.f;      // A9OldTown.cpp
	bool WalkerFits() const;
	FString BikeText() const;
	static constexpr int32 BikeSounds = 7;
	UPROPERTY(Transient) FA9BikeParts Cycle;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> BikeLoop[BikeSounds];
	UPROPERTY(Transient) TObjectPtr<UPoseableMeshComponent> BikeHand[2];      // 0 sağ, 1 sol
	FTransform BikeBones[2][16];
	A9Bike::FState BikeNow;
	bool bBike = false;
	// ---- Huey (A9ExpeditionHeli.cpp)
	void BuildHeli(USceneComponent* Parent);
	void ClearHeli();
	void EnterHeli();
	void LeaveHeli(bool bForce = false);
	void TickHeli(float Dt, float Lift, float Fore, float Side, float Turn);
	void PoseHeli();
	bool AtHeli(const FVector& L) const;
	FString HeliText() const;
	FString HeliTest_(int32 A, float B, float C);
	void WriteTops();
	void BuildCabin();
	void PoseDials();
	// ---- denizden kurtarma (A9ExpeditionRecovery.cpp)
	void StartRescue();
	void ClearRescue();
	void StepRescue(int32 To);
	void TickRescue(float Dt, float Haul, const FVector2D& Nudge);
	void TickNet(float Dt);
	void PosePeople(float Dt);
	void SayCall(int32 i, float Wait = 0.f);
	bool RescueBearing(double& Out) const;
	FVector HeliWorld(const FVector& L) const;
	FVector HoistEyeAt() const;
	double SeaUp(double X, double Y, FVector2D* Slope = nullptr) const;
	double SeaFloor(double X, double Y) const;
	FString RescueTest(int32 A, float B, float C);
	UPROPERTY(Transient) FA9Rescue Rescue;
	bool bHoist = false;
	double SeaClock = 0.0;
	float RescueHaul = 0.f, RescueHaulFor = 0.f;
	UPROPERTY(Transient) FA9HeliParts Heli;
	A9Heli::FState HeliNow;
	FVector4 HeliTestIn = FVector4(0.0, 0.0, 0.0, 0.0);
	bool bHeli = false, HeliHome = false;
	float HeliSince = 0.f, HeliTest = 0.f, HeliDark = 0.f, HeliRest = 0.f;
	bool bRunOn = false;
	double HeliFloor = 0.0;
	// ---- motosiklet (A9ExpeditionMoto.cpp); binilince bBike de doğrudur
	void BuildMoto(USceneComponent* Parent);
	void ClearMoto();
	void EnterMoto();
	void LeaveMoto();
	void TickMoto(float Dt, float Gas, float Brake, float Rear, float Turn, int32 Shift);
	void PoseMoto(float Brake);
	bool AtMoto(const FVector& L) const;
	FString MotoText() const;
	/** Sınama: 1 bin, 2 in, 3 gaz dönüş (8 sn), 4 fren dönüş, 5 ıslaklık, 6 yer x y, 7 yön hız. */
	FString MotoTest(int32 A, float B, float C);
	UPROPERTY(Transient) FA9MotoParts Moto;
	A9Moto::FState MotoNow;
	A9Bike::FState CycleKept;
	bool bMoto = false;
	float MotoGas = 0.f, MotoStop = 0.f, MotoManual = 0.f, MotoFall = 0.f, MotoHead = 0.f, RoadWet = 0.f;
	double MotoSlide = 0.0;
	int32 MotoSteps = 0;
	FVector BikeTestIn = FVector::ZeroVector;
	float BikeMix[BikeSounds] = {}, BikeSince = 0.f, BikeTurn = 0.f, BikeKick = 0.f, BikeQuiet = 0.f, BikeTest = 0.f, BikeFov = 88.f, BikeNeedle = -135.f, BikeWorst = 0.f;
	int32 BikeHits = 0;

	// ---- vinç (A9ExpeditionCrane.cpp)
	void BuildCrane(USceneComponent* Parent);
	void ClearCrane();
	void PoseCrane();
	void TickCrane(float Dt);
	void EnterCrane();
	void LeaveCrane();
	void RigCrane();
	bool AtCrane(const FVector& L) const;
	bool NearCrane() const;
	bool HitsCrane(const FVector& L, double Grow) const;
	FVector CraneTip() const;
	double CraneFloor(const FVector& L) const;
	FString CraneText() const;
	UPROPERTY(Transient) FA9CraneParts Crane;
	bool bCrane = false, bCraneDown = false;
	double CraneSlew = 200.0, CraneLuff = 52.0, CraneRope = 9.0, CraneLifted = 450.0, CraneTwist = 0.0;
	FVector CraneInput = FVector::ZeroVector, CraneRate = FVector::ZeroVector, CraneHook = FVector::ZeroVector, CraneHookV = FVector::ZeroVector;
	FVector CraneLoadAt[3]; double CraneLoadYaw[3] = {};
	int32 CraneHeld = -1, CraneDone = 0;
	float CraneDial[4] = {}, CraneLever[3] = {}, CraneTest = 0.f;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Yard;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Street;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Motes;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Bike;
	/** Sahadaki canlı parçalar: izleme çanağı roketi izler, martılar gündüz uçar, yaz bulutları açık havada görünür. */
	void TickGrounds(float Dt);
	/** Fırlatmaya kalan süre, saniye; kalkıştan önce eksi. Yolculuklar kesmeyle geçer, kabindeki kontrol listesi T-20 beklemesindedir. */
	double CountdownClock() const;
	/** Minibüs: E ile binilir ve inilir; W/S ya da tetikler, A/D ya da sol çubuk, boşluk el freni, H korna. */
	void EnterVan(int32 Which = 0);
	void LeaveVan();
	void TickDrive(float Dt, float Gas, float Turn, bool bHand);
	void TickTraffic(float Dt);
	/** Yoldan geçen araba: motoru, lastiği ve kornası arabadan gelir; uzaklık, Doppler ve duvar sesi değiştirir. */
	void TickPassing(bool bBlocked, float Dt);
	void StopPassing();
	/** Araç lambaları: sürülen araçta tek hüzme (iki farın birleşik ışığı), yoldan geçen arabada hüzme, iki far, iki stop. Karanlıkta kendiliğinden yanar. */
	void TickLamps(float Dt);
	/** Sokak lambaları (A9ExpeditionStreet.cpp). */
	void BuildStreet(class USceneComponent* Frame);
	void ClearStreet();
	void TickStreet();
	/** MAY'ın pompa dolabı: helikoptere yakıt (A9ExpeditionBowser.cpp). */
	void TickBowser(float Dt);
	void ClearBowser();
	void StopBowser(const TCHAR* Why);
	bool NearBowser() const;
	void TickMayDoors(float Dt);
	int32 MayHoodAim() const;
	bool MayHoodOpenOn(bool bLeft) const;
	FString MayHoodUse() const;
	bool UseMayHood();
	void OpenMayDoor();
	void LeaveMayDoor();
	bool WalkFree(const FVector& P) const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> MayPart;
	bool UseBowser();
	// ---- MAY yakıt şirketi
	void BuildCompany();
	void ClearCompany();
	void TickCompany(float Dt);
	void CompanyTruck(int32 i, float Dt, const FVector& Me);
	void CompanyDriver(int32 i, float Dt, bool bNear);
	void CompanySound(float Dt, const FVector& Me);
	int32 NearBook() const;
	void OpenBook();
	void WriteBook();
	void SaveCompany();
	void LoadCompany();
	FString CompanyText(int32 A, float B, float C);
	/** Dolap başındaki tanker (8 MAY, 9-11 şirket) ve hortumun gideceği yer. */
	int32 BowserAt(int32& Goal, FVector& Mouth) const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> CompanyPart;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> CompanyDoor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> CompanyBob[9];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> CompanyBook[3];
	UPROPERTY(Transient) TObjectPtr<class AA9CrewBody> CompanyMan[3];
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> CompanyVoice[3];
	float CompanyLeft[3] = {}, CompanySave = 0.f, CompanyWrite = 0.f, CompanyRpm = 550.f, CompanyLoad = 0.f; double CompanyWas = -1.0; int32 CompanyHear = -1; bool bCompany = false;
	FVector FuelMouth() const;
	FString BowserUse() const;
	FString BowserText(float Kg = 0.f);
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> BowserHose;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> BowserNozzle;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> BowserLoop[2];      // makara, pompa
	double BowserDrawn = -1.0; float BowserPump = 0.f;
	/** Benzin pompası (A9ExpeditionPump.cpp). */
	void TickPump(float Dt);
	void ClearPump();
	bool NearPump() const;
	FString PumpText() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> PumpParts;      // gövde, tabanca, ibre
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> PumpHose;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PumpSound;
	double PumpGallons = 0.0; int32 PumpTest = 0; bool bPumping = false;
	UPROPERTY(Transient) TArray<TObjectPtr<class UHierarchicalInstancedStaticMeshComponent>> StreetPoles;
	UPROPERTY(Transient) TArray<TObjectPtr<class USpotLightComponent>> StreetBeam;
	TArray<int32> StreetIs;
	class USpotLightComponent* AddBeam(USceneComponent* On, const FVector& At);
	static float BeamCandela();
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> DriveBeam;
	UPROPERTY(Transient) TObjectPtr<class UPointLightComponent> DashGlow;     // gösterge aydınlatması
	UPROPERTY(Transient) TObjectPtr<class USpotLightComponent> PassBeam;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> PassLamp[4];
	bool bHeadlights = false, bHeadlightsAsked = false; float LampHot = 0.f; int32 BeamOn = -1;
	bool bDriving = false;
	bool AtVan() const;
	bool AtTruck() const;
	bool AtBus() const;
	bool AtPickup() const;
	double DriveV = 0.0, DriveSteer = 0.0, DriveGas = 0.0, DriveAcc = 0.0, DriveRpm = 0.0, PatrolAt = 40.0;
	float DriveShift = 0.f, DriveStart = 0.f, DriveJolt = 0.f, DriveTest = 0.f, DriveTestGas = 0.f, DriveTestTurn = 0.f, EngineHeat = 0.12f, PatrolV = 0.f;
	float Needle[5] = { -135.f, -60.f, -60.f, -60.f, -60.f };
	int32 DriveGear = 1;
	FVector2D LeverAt = FVector2D::ZeroVector;
	/** Kabin, direksiyon, vites kolu, beş ibre. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Cab[8];
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMesh>> CabKept;                // kapısına yaklaşılan aracın kabini
	int32 CabWarm = -1;
	void WarmCab(int32 Which);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Patrol;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Pass[4];      // motor (gaz kesik, yük), lastik, korna
	double PassFar = -1.0; float PassRpm = 800.f, PassLoad = 0.f, PassHeld = 0.f, PassWas = 0.f, PassSay = 0.f; int32 PassGear = 1, PassHorns = 0;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Motor[9];      // dört devir x (gaz kesik, yük), yol sesi
	static constexpr int32 RoadLoops = 7;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RoadLoop[RoadLoops];      // asfalt, toprak, ıslak, fren, lastik, dişli, gevşek parçalar
	float RoadLevel[RoadLoops] = {};
	bool bWasHand = false, bWasBrake = false;
	void DoorSound();
	void TickRoadSound(float V, float Brake, float Slip, bool bHand, bool bRoad, float Rough, float Load, float Dt);
	int32 MotorKind = 0, DriveHoles = 0;
	float MotorLoad = 0.f, CraneStart = 0.f;
	void StartMotor(int32 Which);
	void StopMotor(bool bRunDown);
	double MotorIdle(float Since) const;
	void TickMotor(float Since, float Rpm, float Load, float Speed, bool bRoad, float Dt);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Press;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> CountClock;
	int32 CountShown = MAX_int32;
	/** Rüzgâr tulumu: deniz melteminin gittiği yönü gösterir, ağır ağır oynar. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> WindSock;
	/** Roketi izleyenler: [0] radyo çanağı, [1] teleskoplu film kamerası. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> TrackNeck[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> TrackHead[2];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Cumulus;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Gulls;
	float TrackYaw[2] = { 0.f, 40.f }, TrackPitch[2] = { 35.f, 12.f }, GullFear = 0.f;
	bool bFairDay = false;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Grass;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> BirdLoop;
	float HallDoor = 0.f, Adapt = 1.f;
	/** Patlama dalgası: çömelen, asansörde ya da beyaz odada olan ayakta kalır; açıkta dikilen düşer ve birkaç saniyede kalkar. */
	void WalkShock(const FVector& Way, double KPa);
	float WalkDuck = 0.f, WalkFall = 0.f;
	/** Rampadaki alarm: kutu ve kol. Göktaşı parlamasından sonra çekilirse binadakiler camdan uzaklaşır. */
	void PullAlarm();
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Alarm[2];
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Siren;
	bool AlarmDown = false;
	float AlarmTurn = 0.f, AlarmBack = -1.f;
	FDelegateHandle ShockHandle;

	FA9TrajectorySimulation Sim;
	FA9AscentSimulation Lunar;
	FA9DockingSimulation Dock;
	FA9Prediction Predict;
	float PredictTime = 0.f;

	EA9ExPhase Phase = EA9ExPhase::Preflight;
	EA9ExPhase FailedPhase = EA9ExPhase::Preflight;
	FString FailReason, FailAdvice;
	float PhaseTime = 0.f;
	float Clock = 0.f, ChimeUntil = 0.f;
	double Warp = 1.0;
	bool bSpace = false;
	bool bOnPad = false;
	bool bCinematic = false;
	bool bCinematicBeforeMenu = false;
	bool bShotAuto = false;
	float ShotUntil = -1.f;
	bool bProceed = false;
	bool bHurry = false;
	bool bHorizon = false;           // Dark Horizon
	bool bGoingHome = false;         // Dark Horizon: kenetlendi, Dünya yeniden doğacak
	bool bFilmHold = false;

	int32 Step = 0;
	float StepTime = 0.f;
	float SwitchTimer = 0.f;
	float ArmAngle = 0.f;
	float UmbilicalAngle = 0.f;
	double IgnitionIn = 0.0;        // benzetim saniyesi
	bool bBurning = false;
	bool bIgnitionSaid = false;
	double BurnDv = 0.0, BurnTarget = 0.0;
	FVector2D AttError = FVector2D::ZeroVector;
	double ManualPitch = 0.0;
	float ShipTank = 0.f;            // istasyonda dolan gemi deposu, kg
	double ClimbKg = 0.0;
	bool bAssist = false;            // kenetlenmede otomatik pilot
	FVector2D NoseDeg = FVector2D::ZeroVector, NoseSeen = FVector2D::ZeroVector;      // sağ, yukarı
	float SetSpeed = 0.75f, HandsOff = 0.f;
	/** Takip kamerası: gemiyi arkadan izler, sağ çubukla çevresinde dönülür. D-pad yukarı / V ile kokpit ve dış görünüş arasında geçilir. */
	bool bChase = false;
	FVector2D Orbit = FVector2D::ZeroVector, ChaseAim = FVector2D::ZeroVector;
	bool CanChase() const;
	bool IsMenuUp() const;
	void TickHud();
	UPROPERTY(Transient) TObjectPtr<class UA9ChaseHud> Hud;
	bool bHurryNow = false;
	/** Dış kamera etkileri: hız bulanıklığı (saat hızlanınca), dönüş bulanıklığı, itici püskürmeleri. a9.HareketBulanik 0-2. */
	void TickFx(float Dt);
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RushMID;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Jets;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> JetMID;
	FVector JetWant = FVector::ZeroVector;   // iticilerin ittiği yön: ileri, sağ, yukarı
	float RushFx = 0.f, JetFx = 0.f;
	FString HudTitle, HudNote, HudAsk;
	bool bRushTried = false;
	int32 Cruise = 1;                // yolculuk hızı: 0-3
	double RangeM = 0.0;
	double SecoTime = -1.0;
	float StageCoast = -1.f;
	bool bBusFault = false, bBusDone = false, bCorrecting = false, bCorrected = false, bVented = false;
	float BusTime = 0.f;
	/** Bu aracın aşınması ve fanın belirtisi. */
	A9Wear::FTrip Trip;
	float FanSign = 0.f, FanWait = 0.f;
	bool bFanOff = false;
	FString FanName;
	/** Telsiz kesintisi: anten Dünya'dan sapar; oyuncu çubukla geri çevirir. */
	bool bCommFault = false, bCommDone = false;
	float CommTime = 0.f, CommHold = 0.f;
	double Lead = 190.0;
	FVector SunL = FVector(0.8, 0.56, 0.2);
	FVector SunHome = FVector(0.8, 0.56, 0.2);
	float SunShadowFar = 30000.f, SunContact = 0.f;
	bool bSunNear = false;
	void AimSun();
	FQuat WindowBasis = FQuat::Identity;
	bool bWindowValid = false;
	bool bLastMoonFrame = false;
	FQuat LastFrame = FQuat::Identity;
	int32 Shot = -1;
	float ShotTime = 0.f;
	float ThrustShake = 0.f;
	double SaidFastAt = -100.0;
	bool bSaidRange = false;
	int32 NextPuff = 0;
	float PuffClock = 0.f;
	FVector HullBase = FVector::ZeroVector;
};
