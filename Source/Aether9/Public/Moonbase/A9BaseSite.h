// A9BaseSite.h
// Üssün dünyadaki yüzü: basılan kabuklar, robotlar, kargo inişi, kasalar, kablolar, hava kilitleri ve pano. Kurallar A9BaseSim içindedir.
//
// Konsol: a9.Us durum | sil | saat <sa> | dinlen | pano | kamera <yapı> | kapat    a9.UsPilot 1 (test: üssü baştan sona kurar)
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Moonbase/A9BaseSim.h"
#include "A9BaseSite.generated.h"

class AA9SurfaceAstronaut;
class ACameraActor;
class UA9BaseBoardWidget;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UStaticMeshComponent;

/** Kaskla dinleme kuralları (A9BaseEar.cpp). */
namespace A9Ear
{
	constexpr float EarlyWear = 0.15f;       // kulak bundan önce bir şey duymaz (seçilmiş değer)
	AETHER9_API float Knock(float Wear);
	/** Kaynağa uzaklıkla azalma: kabuk boyunca yayılan titreşim, seçilmiş eğri. */
	AETHER9_API float Carry(double Cm);
	AETHER9_API bool SelfTest(FString& Out);
}

/** Arıza direği (A9BaseFault.cpp). */
USTRUCT()
struct FA9FaultPost
{
	GENERATED_BODY()
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Box;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Door;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lamp;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Glow;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Fuse[3];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Jet[2];
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> JetMat[2];
	FTransform Base;
	float Heat = 0.f;
	float Open = 0.f;
	uint8 Shown = 0;
};

UCLASS()
class AETHER9_API AA9BaseSite : public AActor
{
	GENERATED_BODY()

public:
	AA9BaseSite();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** İlk kez: çevrede düz bir yer seçer. Dönüş: iniş aracının yeri. */
	static FTransform FindGround(UWorld* World);
	static AA9BaseSite* Find(const UWorld* World);
	void Begin(AA9SurfaceAstronaut* InWho, const FVector& InLander);

	// ---- astronot sorar ----
	FString Prompt(const FVector& P) const;
	bool Use(const FVector& P);
	/** Basınçlı ve kapalı bir yerde mi? */
	bool IsBreathable(const FVector& P) const;
	bool IsOnFloor(const FVector& P) const;
	/** Pano, dinlenme ya da kargo uçuşu girdiyi alıyor mu? */
	bool IsReading() const;
	void BookTest(const TArray<FString>& Args);
	/** Oyuncu drone ya da iniş benzetimindedir: kaskın kendi yazıları görünmez. */
	bool IsAway() const;
	bool HasInput() const { return Panel != EPanel::Closed || IsReading() || bResting || bFlying || Mend >= 0 || IsSeated(); }
	bool HidesSuit() const { return Mend >= 0 || bResting || bFlying || bLabView || ViewHold > 0.f || IsSeated(); }
	FString GoalText(FVector& OutWhere, bool& bOutHere) const;
	void AddKeepOut(TArray<TPair<FVector, double>>& Out) const;
	FString Notice() const { return NoticeLeft > 0.f ? NoticeText : FString(); }
	/** Test pilotu: gidilecek yer ve orada E'ye basılsın mı. false = bekle. */
	bool PilotTick(float Dt, FVector& OutWhere, bool& bOutUse);

	void ToggleBoard();
	void SetResting(bool bOn);
	void HealthTest(const TArray<FString>& Args);
	void DebugCamera(int32 Building);
	void DebugFault(int32 I, int32 Kind);
	bool BeginMend(int32 I);
	/** Şişme barınağın kapısında mı: basılı ev kurulana kadar elbise burada dolar. */
	bool AtShelter(const FVector& P) const { return Shelter && bShelter && FVector::Dist2D(P, ShelterDoor) < 260.0; }
	bool IsMending() const { return Mend >= 0; }
	/** Yalnız sınama: 0 yukarı, 1 aşağı, 2 ölç, 3 değiştir, 4 bırak. */
	void MendKey(int32 K);
	/** Seyir odasında oturuyor mu? */
	bool IsSeated() const;
	bool InCave() const { return Cave.IsValid(); }
	void ToCave(double Cm);
	/** Sınama: kaskı I yapısının duvarına dayar; Wear < 0 ise aşınmaya dokunmaz. */
	void EarTest(int32 I, float Wear);
	const FVector& GetCaveAt() const { return CaveAt; }
	/** Yapılardan, kargo yerinden ve araçtan uzak, düz bir yer. */
	bool LoungePlace(FVector& OutAt) const;
	class AA9Lounge* GetLounge() const { return Lounge; }
	class AA9OpsRoom* GetOps() const { return Ops; }
	class AA9ItvOrbit* GetOrbit() const { return Orbit; }
	/** Ay yörüngesindeki gemi: bak ya da bekleyen parçayı birleştir. */
	void OpenOrbit(bool bJoin);
	/** Keşif aracı: 0 Ay, 1 Mars uçuş benzetimi. */
	void OpenDrone(int32 Which);
	void OpenMarsLanding();
	void OpenAuto();
	void OpenTech();
	/** Bir olayı bildirim kartı olarak sıraya koyar. */
	void Card(const FString& T);
	void ViewDigger();
	FA9BaseRecord& Rec() const;
	void CrewTest(const TArray<FString>& Args);
	/** Jeoloji denemesi (yalnız test kaydı): durum | tara | git <yer> | lab | hedef <yer>. */
	void GeoTest(const TArray<FString>& Args);
	FString LabTest(const TArray<FString>& Args);

private:
	enum class EPanel : uint8 { Closed, Main, Build, Cargo, Manifest, Systems, Stock, Log, Horizon, Ares, Geology, Works, Yard, Health, Auto, Books, Tech };
	struct FBot
	{
		USceneComponent* Root = nullptr;
		UStaticMeshComponent* Body = nullptr;
		UStaticMeshComponent* Wheel[4] = {};
		FVector P = FVector::ZeroVector;
		double Yaw = 0.0, Speed = 0.0, Roll = 0.0;
	};
	// ---- mürettebat (A9BaseCrew.cpp) ----
	struct FCrew { class AA9CrewMember* Man = nullptr; int32 At = -1, Line = 0; float Stay = 0.f, Fix = 0.f, Shy = 0.f, Air = 0.f, NoParts = 0.f; bool bMet = false, bLanding = false, bTest = false; };
	bool CrewBelongs(int32 I) const;
	FVector CrewSpot(int32 I, double& OutYaw) const;
	void TickCrew(float Dt);
	void CrewNext(int32 I, int32 Job);
	FString CrewWords(int32 I);
	FString CrewTalk(int32 I, bool bChosen);
	/** Sertifikalı ekipte bu işi yapan kişi (soyadı); yoksa üssün kendi insanı. */
	FString CrewName(int32 I, bool* bChosen = nullptr) const;
	void EndCrew();
	FCrew Crew[3];
	// ---- evdeki hayat (A9BaseLife.cpp): vardiyası biten içeri girer, elbisesini çıkarır, yer, dinlenir, uyur.
	enum class EHome : uint8 { Out, ToDoor, ComeIn, SwapIn, WalkIn, In, ToLock, SwapOut, GoOut };
	struct FHome
	{
		class AA9CrewBody* Body = nullptr;
		int32 Id = -1, Deed = -1, Frames = 0;
		EHome Stage = EHome::Out;
		float T = 0.f, Left = 0.f, Beat = 0.f, Stuck = 0.f, Met = 0.f, Owed = 0.f, Miss = 0.f, Slide = 0.f;
		FVector P = FVector::ZeroVector;      // kalçanın altındaki nokta, modülün ekseninde; Z döşemeden yükseklik
		double Yaw = 0.0, Speed = 0.0, Hip = 92.0;
		FQuat Q = FQuat::Identity;
		TArray<FVector> Path;
		bool bThere = false, bFirst = true;
		float Ease = 0.f;                     // 0 ayakta yerinin yanında, 1 oturmuş ya da yatmış
		struct FStep { FVector Plant = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector, Now = FVector::ZeroVector; float K = 1.f; } Foot[2];
		TMap<int32, double> Last;
	};
	FHome Homes[3];
	int32 LockUser = -1;
	double HomeClock = 0.0;
	double HomeHour() const;
	bool WantsHome(int32 I) const;
	int32 PersonAt(int32 I) const;
	void TickHome(float Dt);
	void HomeDeed(int32 I, int32 Deed, bool bAtOnce);
	int32 PickHome(int32 I) const;
	void HomePath(FHome& M, const FVector& To) const;
	void HomeBody(int32 I, float Dt, const FTransform& Room, const FVector& Eyes);
	bool AtHome(int32 I) const { return Homes[I].Stage != EHome::Out; }
	void EndHome();
	UStaticMeshComponent* HomeProp(int32 I, const TCHAR* Name);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> HomeProps;
	TArray<FString> HomePropName;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Locker;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Helmets;
	/** Ayakların altındaki yumuşak gölge: kişi başına iki. */
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> HomeShade;
public:
	void HomeTest(const TArray<FString>& Args);
	/** Yaşam modülündeki donanım dolabı kurulu mu; sınama. */
	bool HasLocker() const { return Pel.Num() > 0; }
	void LockerTest(const TArray<FString>& Args);
	static bool HomeCheck(FString& Out);
private:
	float CrewQuiet = 6.f;

	struct FCarry { int32 Crate = -1; int32 Step = 0; float T = 0.f; FVector To = FVector::ZeroVector; };

	UStaticMeshComponent* Part(const TCHAR* Mesh, USceneComponent* Parent = nullptr, bool bSolid = false);
	bool Ground(const FVector& At, FVector& P, FVector& N) const;
	double GroundZ(const FVector& At) const;
	friend class AA9GeoField;
	FTransform Place(int32 I) const;
	FVector Local(int32 I, const FVector& P) const;
	/** Servis paneli: yapı yerelinde durulacak nokta. */
	FVector Service(int32 I) const;
	/** Hizmet noktasında iş bekleyen en yakın yapı; yoksa -1. */
	int32 ServiceJob(const FVector& P) const;
	FString CheckPlan(int32 I, const FVector& At, float Yaw, FVector& OutAt) const;
	bool Suggest(int32 I, FVector& OutAt, float& OutYaw) const;
	/** I = A9Base::N: kargo iniş yeri. */
	void BeginPlan(int32 I);
	static double PlanRadius(int32 I);
	void DrawPlan();
	void BuildVisual(int32 I);
	void RefreshVisual(int32 I, float Dt);
	void BuildBots(const FVector& Near);
	bool MoveBot(FBot& B, const FVector& To, float Dt, double Stop, double Max);
	void PoseBot(FBot& B, float Dt);
	void TickPrinter(float Dt);
	void TickDigger(float Dt);
	void PoseDrum(float Dt, float Turn);
	void BeginAuto(bool bPilot);
	void TickAuto(float Dt);
	void FillAuto();
	void FillTech();
	void UseTech(int32 P);
	FString CanWaitWeek() const;
	void UseAuto(int32 P, bool bCancel);
	void TickCarrier(float Dt);
	void SpawnCrate(const FA9Crate& C);
	FVector DropFor(const FA9Crate& C) const;
	void TickLocks(float Dt);
	void DrawCable(int32 I);

	void BeginDescent();
	void TickDescent(float Dt);
	void EndDescent(double Vs, double Hs);
	void PoseShip();
	void Dust(float Dt);
	FVector LandingMark(bool& bOutPad);

	void OpenPanel(EPanel P);
	void FillPanel();
	void PanelInput(float Dt);
	void PanelUse();
	void ShowView(bool bOn, const FVector& Eye, const FVector& At, float Fov = 60.f);
	void Tell(const FString& T, float Seconds = 6.f);
	bool AtLeastState(int32 I, EA9BuildState S) const;
	void Say(const TCHAR* Line) const;
	void Sound(const TCHAR* Name, float Volume) const;
	void Save(bool bNow);

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Shell;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Fit;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> HatchOut;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> HatchIn;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Wheel;      // iç kapının elle dönen çarkı
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> ShellMat;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Arrays;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dish;
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> Lights;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Stakes;
	UPROPERTY(Transient) TMap<int32, TObjectPtr<UStaticMeshComponent>> CrateMesh;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Arm1;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Arm2;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Nozzle;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Drum;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Heap;
	/** Zemine oturan toprak setleri ve kazı tepeleri (A9BaseSoil.cpp), çevreye saçılan kaya ve malzeme. */
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Banks;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Scatter;
	TArray<TPair<FVector, double>> Hills;
	int32 Banked = 0;
	void BankSoil(int32 I);
	void SetOut(int32 I);
	UPROPERTY(Transient) TArray<FA9FaultPost> Posts;
	UStaticMeshComponent* FaultPart(const TCHAR* Path);
	/** Güneşte duran eşya: eskimiş boya ve Ay tozu (M_AL_*: Dis, Taban). */
	void Weather(UStaticMeshComponent* C, double Floor);
	void TickFaults(float Dt);
	/** Kask duvara değince içeriyi dinlemek (A9BaseEar.cpp). */
	void TickEar(float Dt);
	UPROPERTY(Transient) TArray<TObjectPtr<class UAudioComponent>> Ear;
	float EarVol[3] = {};
	float EarHold = 0.f;
	int32 EarAt = -1;
	/** Bozulmaya başladığı kulakla anlaşılan yapılar: erken bakım açılır. */
	uint32 Heard = 0;
	/** Yaşam modülünün gösterge panosu: ibreler benzetimin gerçek değerine gider (A9BaseFault.cpp). */
	void TickGauges(float Dt);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Hands;
	TArray<float> HandAt;
	/** Ay gecesinde yanan sehpalı çalışma lambaları. */
	void TickWorkLamps(float Dt);
	UPROPERTY(Transient) TArray<TObjectPtr<class USpotLightComponent>> WorkLamps;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> WorkGlow;
	float WorkHeat = 0.f;
	void TickShelter(float Dt);
	/** Canlı monitörler (A9BaseScreens.cpp). */
	void TickScreens(float Dt);
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Glass;
	UPROPERTY(Transient) TObjectPtr<class USceneCaptureComponent2D> DoorEye;
	UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> DoorView;
	float DoorWait = 0.f;
	float TubeHeat = 0.f;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shelter;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> ShelterStock;
	FVector ShelterDoor = FVector::ZeroVector;
	bool bShelter = false;
	uint8 WorkSet = 0;
	/** Sigorta tamiri: hangi direk, seçili göz, yanmış göz. Mend < 0: tamir yok. */
	void TickMend(float Dt);
	void EndMend();
	int32 Mend = -1;
	int32 MendPick = 0;
	int32 MendBad = 0;
	/** 0 seçim, 1 ölçüm, 2 değişim, 3 kapak kapanıyor. */
	int32 MendStep = 0;
	float MendT = 0.f;
	float MendNeedle = -48.f;
	float MendSpin = 0.f;
	float MendMove = 0.f;
	FVector MendTip[2];
	bool bMendWire = false;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Tools;
	void RaiseHills();
	bool BareGround(const FVector& At, FVector& P) const;
	double Clearance(const FVector& W, int32 Own) const;
	void SetSoil(const TArray<FVector3f>& V, int32 Around, int32 Out, const FVector& Origin);
	void Drop(int32 Kind, const FVector& At, double Yaw, double Size, double Sink);
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> Glow;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ship;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Flame;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Puffs;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Cable;
	UPROPERTY(Transient) TArray<TObjectPtr<UObject>> Keep;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Board;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	/** Mürettebatın bedeni ve dozu, Güneş fırtınası uyarıları. */
	void TickHealth(float Hours);
	/** Sahnenin güneşi ve gök ışığı üssün saatini izler; kapanışta eski hâline döner. */
	void TickSun(float Dt);
	void RestoreSun();
	UPROPERTY(Transient) TObjectPtr<class UDirectionalLightComponent> SunLight;
	UPROPERTY(Transient) TObjectPtr<class USkyLightComponent> SkyFill;
	FRotator SunRot0 = FRotator::ZeroRotator;
	float SunPower0 = 0.f, SkyPower0 = 0.f;
	FLinearColor SunColor0 = FLinearColor::White;
	bool bSunFound = false;
	UPROPERTY(Transient) TObjectPtr<class AA9Lounge> Lounge;
	UPROPERTY(Transient) TObjectPtr<class AA9OpsRoom> Ops;
	UPROPERTY(Transient) TObjectPtr<class AA9ItvOrbit> Orbit;
	TWeakObjectPtr<class AA9DroneFlight> Drone;
	TWeakObjectPtr<class AA9MarsLander> MarsShip;
	UPROPERTY(Transient) TObjectPtr<class AA9GeoField> Geo;
	/** Elde karot var ve SCI-02 panelinin önünde mi? */
	bool AtLab(const FVector& P) const;
	// Kitaplık (A9BaseBooks.cpp)
	void TickBooks();
	bool AtBooks(const FVector& P) const;
	void FillBooks();
	void OpenBook(int32 I);
	/** 1 sonraki sayfa, -1 önceki, 0 kapat. */
	void BookKey(int32 Way);
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shelf;
	UPROPERTY(Transient) TObjectPtr<class UA9BookWidget> Reader;
	// Donanım dolabı (A9BaseLocker.cpp)
	void TickLocker(float Dt);
	bool AtLocker(const FVector& P) const;
	bool SpareHelmet() const;
	FString LockerPrompt() const;
	void UseLocker();
	bool AtGarment(const FVector& P) const;
	void UseGarment();
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Pel;      // gövde, giysi, kask, sağ ve sol kapı
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Ice;      // iç giysi, sağlam hortum, ezik hortum
	FTransform PelAt, IceAt;
	float PelOpen = -1.f;
	bool bPelOpen = false;
	// Bilim birimleri (A9BaseLab.cpp)
	void TickLab(float Dt);
	int32 LabNear(const FVector& P) const;
	FString LabPrompt(const FVector& P) const;
	bool LabUse(const FVector& P);
	FVector LabEarth() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> LabParts;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> LabGlow;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> LabTube;
	float LabHeat = 0.f;
	bool bLabView = false;
	bool AtGym(const FVector& P) const;
	/** Deponun kapıdan uzak ucu: üretim katının kapağı. */
	bool AtWorks(const FVector& P) const;
	TWeakObjectPtr<class AA9WorksRoom> Works;
	void PlaceCave();
	bool AtCave(const FVector& P) const;
	TWeakObjectPtr<class AA9Cave> Cave;
	/** SHADOWLINE-14: garajın kapısından yola çıkılır. */
	bool AtDark(const FVector& P) const;
	TWeakObjectPtr<class AA9ShadowRun> DarkRun;
	FVector CaveAt = FVector::ZeroVector;
	bool bCaveSought = false;
	TWeakObjectPtr<class AA9GymRoom> Gym;
	TWeakObjectPtr<AA9SurfaceAstronaut> Who;
	TWeakObjectPtr<AActor> ViewBefore;

	FVector Centre = FVector::ZeroVector, Lander = FVector::ZeroVector, Heading = FVector::ForwardVector;
	FBot Printer, Digger, Carrier;
	uint8 AutoState[A9Base::N] = {};
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> DrumArm;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> DrumArm2;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Drum2;
	UPROPERTY(Transient) TObjectPtr<class UA9Grains> Grain;
	bool bIsru = false;
	double DrumDown = 0.0, DrumTurn = 0.0;
	float GrainIn = 0.f;
	float AutoIn = 0.f;
	bool bBots = false;
	int32 DigStep = 0;
	float DigT = 0.f;
	FCarry Carry;
	float Lock[A9Base::N] = {}, OutOpen[A9Base::N] = {}, InOpen[A9Base::N] = {};
	bool WantOut[A9Base::N] = {}, WantIn[A9Base::N] = {};
	int32 TestJob = -1;
	float TestT = 0.f;
	bool bReel = false;

	int32 PlanFor = -1;
	FString PlanWhy;
	FVector PlanAt = FVector::ZeroVector, HintAt = FVector::ZeroVector;
	float PlanYaw = 0.f, HintYaw = 0.f;
	bool bHint = false;

	// kargo inişi
	bool bShip = false, bShipDown = false, bLeaving = false, bFlying = false, bFinal = false, bPadMark = false;
	FVector ShipP = FVector::ZeroVector, ShipV = FVector::ZeroVector, Mark = FVector::ZeroVector, Aim = FVector::ZeroVector;
	FQuat ShipQ = FQuat::Identity;
	double ShipThrust = 0.0, FlyRate = -20.0, FlyTime = 0.0, LeaveT = 0.0, ShipYaw = 0.0, SinceDown = 0.0;
	FVector2D FlyTilt = FVector2D::ZeroVector;
	struct FPuff { FVector P, V; float Age = 9.f, Life = 1.f, Size = 1.f; };
	TArray<FPuff> Pool;
	int32 PuffAt = 0;
	float PuffLeft = 0.f;

	EPanel Panel = EPanel::Closed;
	int32 Pick = 0, PickVehicle = 1;
	TArray<int32> Load;
	TArray<int32> RowParam;
	float RepeatIn = 0.f;
	bool bResting = false;
	float SleepLeft = 0.f;
	float RestAngle = 0.f, ViewHold = 0.f;
	FString NoticeText;
	float NoticeLeft = 0.f, SaveIn = 30.f, Clock = 0.f;
	int32 PilotWait = 0;
	float PilotT = 0.f;
};
