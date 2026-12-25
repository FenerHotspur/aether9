// A9ItvOrbit.h
// ITV-01'in Ay yörüngesindeki sahnesi: geminin birleşmiş parçaları, bekleyen parça, serbest bakım aracı ve elle birleştirme.
// Sahne haritanın 60 km üstünde kurulur; üs gizlenir, çıkışta geri gelir. Kurallar: A9ItvYard.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Itv/A9ItvYard.h"
#include "A9ItvOrbit.generated.h"

class AA9BaseSite;
class ACameraActor;
class UA9BaseBoardWidget;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialParameterCollection;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9ItvOrbit : public AActor
{
	GENERATED_BODY()

public:
	AA9ItvOrbit();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** bJoin: bekleyen parça elle birleştirilir. */
	bool Begin(AA9BaseSite* InSite, bool bJoin);
	void Leave();
	bool IsOpen() const { return bOpen; }
	bool IsInside() const { return bOpen && bInside; }
	/** Oyuncu masadan bir sondanın kamerasına geçti. */
	bool IsAway() const;
	/** Geminin içi: uçuş güvertesi, geçit, yemek odası. Ön iki parça birleşince girilir. */
	bool CanBoard() const;
	void Board(bool bIn);
	/** Test: durum | bak <x> <y> <z> <hx> <hy> <hz> [fov] | it <x> <y> <z> | pilot | hedef 0|1 */
	FString Debug(const TArray<FString>& Args);
	/** Ekibin günü: vardiya, öğün, meslek işleri. */
	static bool LifeTest(FString& Out);

private:
	USceneComponent* Part(int32 I);
	UStaticMeshComponent* Put(const TCHAR* Name, USceneComponent* To, const FTransform& T = FTransform::Identity);
	UInstancedStaticMeshComponent* Many(const TCHAR* Name, USceneComponent* To, const TArray<FTransform>& T);
	void ShowParts();
	void Keys(float Dt);
	void Sky();
	void Cabin(float Dt);
	static bool Free(const FVector& P);
	bool Talking() const;
	void Bodies(float Dt);
	UPROPERTY(Transient) TArray<TObjectPtr<class AA9CrewBody>> People;
	// ---- ekibin günü: iş seçimi, yol, eller (A9ItvLife.cpp) ----
	struct FMind
	{
		int32 Id = -1, Deed = -1, Clips = 0, Frames = 0;
		FString Posts;
		FVector P = FVector::ZeroVector, V = FVector::ZeroVector, Goal = FVector::ZeroVector;
		FQuat Q = FQuat::Identity;
		TArray<FVector> Path;
		TMap<int32, double> Last;
		float Left = 0.f, Since = 0.f, Stuck = 0.f, Beat = 0.f, Owed = 0.f, Hush = 0.f, Met = 0.f, Miss = 0.f;
		bool bThere = true, bLeapt = true;
		// ---- atılan eşya (A9ItvToss.cpp)
		int32 Item = -1, Side = 0, Tosses = 0;      // elindeki eşya, tutan el, son zamanda kaç kez atıldığı
		float HoldFor = 0.f, Flinch = 0.f, Duck = 0.f, Calm = 0.f, Pass = 0.f;
		FVector Reach = FVector::ZeroVector, From = FVector::ZeroVector;
		bool bReach = false, bCross = false, bHead = false;
	};
	TArray<FMind> Minds;
	/** Eşya ile mürettebat: gören yakalar ve geri yollar, görmeyen irkilir, sert aletten çekilir. Sonuç zar değil, hız, yön ve bakıştır. */
	void TickToss(float Dt);
	void TossAct(int32 K, struct FA9BodyAct& Act, FVector& LookTo) const;
	void TossSay(int32 K, const TCHAR* Kind);
	FVector HeadOfMind(int32 K) const { return Minds[K].P + Minds[K].Q.RotateVector(FVector(8.0, 0.0, 62.0)); }
	float TossQuiet = 0.f;
	int32 TossCaught = 0, TossHit = 0, TossDucked = 0;
	FString TossText() const;
	void TestToss(int32 Item, int32 Who, double Speed);
public:
	enum class EToss : uint8 { Catch, Dodge, Hit };
	/** Karar: uyanık mı, geleni görüyor mu, hız (cm/s), sert alet mi. */
	static EToss Judge(bool bAwake, bool bSees, double Speed, bool bHard);
	static bool TossTest(FString& Out);
private:
	void WakeCrew();
	int32 ChooseDeed(int32 K) const;
	void GiveDeed(int32 K, int32 Deed, bool bAtOnce);
	void Route(FMind& M, const FVector& To, bool bSeat) const;
	bool Unseen(const FVector& P) const;
	double ShipHour() const;
	UStaticMeshComponent* Prop(int32 K, const TCHAR* Name);
	FString LifeText() const;
	void TestDeed(int32 K, const FString& Id, bool bAtOnce);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Props;
	TArray<FString> PropName;
	FTransform CrewBottle;
	bool CrewFights = false;
	double LifeClock = 0.0;
	int32 Gate = -1;               // yuvarlak geçidi kullanan
	float Closest = 9999.f;
	static constexpr double GymDoor = -585.0;      // yemek odasının arka duvarı: AIRLOCK / HATCH 03, cm
	/** Mürettebat bölümünün ortası; kapının arkası. Spor odası onun arka ucundadır. */
	static constexpr double QuartersX = -980.0;
	/** RING HUB 01: bölümün kıç kapısının arkası; iki yanında seyir odası (iskele) ve sera (sancak). Ölçüler Tools/a9_yan_mesh.py. */
	static constexpr double HubX = -1350.0;
	static constexpr double SideY = 430.0;
	static constexpr double BayU = -182.0;      // gözlem odasındaki mikro yerçekimi dolabı
	static constexpr double BayV = -114.0;
	/** 0 güverte ve yemek odası, 1 mürettebat bölümü, 2 halka geçit, 3 seyir odası, 4 sera. */
	static int32 Zone(const FVector& P) { return P.X > QuartersX + 230.0 ? 0 : P.X > -1200.0 ? 1 : FMath::Abs(P.Y) < 155.0 ? 2 : P.Y < 0.0 ? 3 : 4; }
	bool InQuarters() const { return Zone(HeadP) == 1; }
	bool InFront() const { return Zone(HeadP) == 0; }
	/** Halka geçitte bakılan kapı: 0 baş, 1 kıç, 2 iskele, 3 sancak. */
	int32 HubDoor() const { const double A = FRotator::NormalizeAxis(Yaw); return FMath::Abs(A) < 45.0 ? 0 : FMath::Abs(A) > 135.0 ? 1 : A < 0.0 ? 2 : 3; }
	bool AtDesk() const { return Zone(HeadP) == 3 && HeadP.X > HubX + 30.0; }
	const TCHAR* Prompt() const;
	void ShipStatus();
	bool NearBerth() const;
	bool AtBay() const;
	void FloatDrop();
	void Through(const FVector& To, float ToYaw);
	FVector PassTo = FVector::ZeroVector;
	float PassYaw = 0.f;
	void Sleep();
	void Pass(float Dt);
	int32 Passing = 0;      // 1 kapı, 2 uyku
	float PassLeft = 0.f;
	UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialInstanceDynamic>> Night;
	TWeakObjectPtr<class AA9GymRoom> Gym;
	bool bWasGym = false;
	// ---- süzülen eşya (A9ItvLoose.cpp) ----
	void TickLoose(float Dt);
	/** Masadaki teyp: gemiyi kuranların beş bandı. */
	bool NearTape() const;
	void PlayTape();
	/** Uzanınca alınabilen yiyecek ya da içecek; yoksa -1. */
	int32 NearFood() const;
	void EatFood(int32 K);
	/** Elde tutulan eşya: yayla gelir, bırakılınca elin hızıyla gider; itiş oyuncuyu da ters yöne iter. */
	void GrabLoose();
	void DropLoose();
	int32 AimLoose() const;
	void KnockLoose(int32 K, double Speed);
	int32 LooseHeld = -1, LooseHits = 0;
	double LooseFar = 40.0;
	FVector LooseHand = FVector::ZeroVector, LooseLastV = FVector::ZeroVector;
	FQuat LooseTurn = FQuat::Identity;
	float LooseShake = 0.f;
	int32 Bite = -1;
	float BiteT = 0.f;
	FVector BiteFrom = FVector::ZeroVector;
	int32 TapeNext = 0;
	float TapeLeft = 0.f;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> TapeSound;
	struct FLoose { FVector P; FVector V; FVector Spin; FQuat Q; double Size = 6.0; FVector Home; bool bStuck = false; int32 Kind = 0; float Thrown = 0.f; int32 Holder = -1, Skip = -1; float SkipFor = 0.f; };
	TArray<FLoose> Loose;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> LooseMesh;
	// ---- yaşam destek fanının arızası (A9ItvFire.cpp) ----
	void BuildFire();
	void TickFire(float Dt);
	bool FireUse();
	int32 FireJob() const;
	FString FirePrompt() const;
	void TestFire();
	void Announce(const TCHAR* Id) const;
	UStaticMeshComponent* Sheet(const TCHAR* Material, TObjectPtr<class UMaterialInstanceDynamic>& Out);
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Cloud;
	UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialInstanceDynamic>> CloudMat;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Arc;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> ArcMat;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Flame;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> FlameMat;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Bottle;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> FireLamp[2];
	bool bPowerCut = false;
	bool bCarry = false;
	bool bCarryBack = false;
	float InsideFor = 0.f;
	float StageFor = 0.f;
	float SmokeOut = 0.f;
	float FireUp = 0.f;
	float SprayLeft = 0.f;
	float FitLeft = 0.f;
	float ArcLeft = 0.f;
	float ArcGap = 0.4f;
	float ArcTurn = 0.f;
	int32 ArcCell = 0;
	void Stay(FVector& P, FVector& V) const;
	void Say(const FString& A, const FString& Second, float Seconds);
	void Sound(const TCHAR* Path, float Volume, float Pitch = 1.f) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> Parts;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Panels;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Glow;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Target;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dome;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Moon;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> MoonMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialParameterCollection> Params;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	/** Gözlem odasındaki sonda masası. */
	UPROPERTY() TObjectPtr<class UA9HeliosDesk> Helios;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Rooms;
	/** Hava kilidi kapısının çarkı; gemiye girince bir süre döner. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Wheel;
	float WheelLeft = 0.f, WheelAt = 0.f;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Air;
	TWeakObjectPtr<AA9BaseSite> Site;
	TWeakObjectPtr<AActor> Before;
	TArray<TWeakObjectPtr<AActor>> Hidden;

	bool bOpen = false, bJoining = false, bTarget = false, bFixed = false, bPilot = false;
	FVector SunL = FVector::UpVector, EarthL = FVector::ForwardVector;
	bool bInside = false;
	int32 Page = 0;
	FVector HeadP = FVector::ZeroVector, HeadV = FVector::ZeroVector;   // cm, odanın ekseninde
	FVector PodP = FVector::ZeroVector, PodV = FVector::ZeroVector;   // m, gemi ekseninde
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f, NoteLeft = 0.f, Puff = 0.f, TestLeft = 0.f;
	FVector TestGo = FVector::ZeroVector;
	bool TestUse = false;
	A9Yard::FJoin J;
	FString Head, Line;

	// ---- köprünün canlı ekranları (A9ItvDesk.cpp)
	void BuildDesk();
	void DrawDesk(float Dt);
	UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> Desk;
	FString WindowText;
	float DeskClock = 0.f, WindowDays = 0.f, WindowWait = 0.f;
	bool bWindow = false;
};
