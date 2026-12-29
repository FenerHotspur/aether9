// A9Recovery.h : Ağır Kurtarma, oyunun açılış görevi (sahip, 28 Aralık 2026 00:59, 01:03, 13:23). Kural: ELDEN_ELE.md; tasarım: AGIR_KURTARMA.md.
// Görev hiçbir şeyi "tamamlandı" saymaz: zincir gergin mi, yük beşikte mi, takoz kondu mu, su ne kadar sıcak, hepsini dünyadaki cisimlerden okur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Florida/A9FloridaSystem.h"
#include "A9Recovery.generated.h"

class AA9Car;
class AA9Cargo;
class AA9Crane;
class AA9Deer;
class AA9HeavyTruck;
class AA9Lowboy;
class AA9Walker;
class UAudioComponent;
class UBoxComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

/** Elle tutulan yer: bakınca E ile kullanılır. Zincir gergisi, takoz, kelepçe, çekme zinciri. */
UCLASS()
class AETHER9_API AA9Handy : public AActor
{
	GENERATED_BODY()
public:
	AA9Handy();
	virtual void Take(AA9Walker* Who) { if (Do) { Do(this); } }
	TFunction<void(AA9Handy*)> Do;
	UPROPERTY() TObjectPtr<UBoxComponent> Box;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Shape;
	UStaticMeshComponent* Wear(const TCHAR* Mesh);
	int32 Count = 0;
};

/** Yükü dorseye bağlayan zincir ve kollu gergisi. Her çekiş bir diş; gerginlik zincirin sarkmasından ve sesinden anlaşılır. */
UCLASS()
class AETHER9_API AA9TieDown : public AA9Handy
{
	GENERATED_BODY()
public:
	AA9TieDown();
	virtual void Tick(float Dt) override;
	virtual void Take(AA9Walker* Who) override;
	void Lay(AA9Lowboy* Bed, const FVector& From, const FVector& To);
	/** 0 takılı değil, 1-5 diş. Yolda sarsıntı gevşetir. */
	float Pull = 0.f;
	bool bOn = false, bRust = false;
	/** Çekme zinciri: iki araç arasında, dünyada iki nokta. Boşluk (cm) sarkmayı verir. */
	void Between(const FVector& From, const FVector& To, double Slack);
	void Slacken(float By) { Pull = FMath::Max(Pull - By, 0.f); Shown = -1.f; }
private:
	void Draw();
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Link;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Lever;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Arm;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Tip[2];
	FVector A = FVector::ZeroVector, B = FVector::ZeroVector;
	float Shown = -1.f, Swing = 0.f;
	double Loop = -1.0, Low = 0.0;
};

UENUM()
enum class EA9Haul : uint8 { Off, Lift, Tie, Road, Steam, Call, Second, Clear, Hitch, Home, Wind, Sky, Cone, Bay, Done, Dawn, Next };      // Dawn sona eklendi: eski kayıtların sayıları değişmez

UCLASS()
class AETHER9_API UA9Recovery : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	/** Görevi baştan kurar: gazeteci çocukla açılır (A9PaperRound), o bitince Earl uyanır. */
	void Begin(bool bFromBoy = false);
	/** Vinçten başlatır (Earl'ün sabahı olmadan): sınama ve eski kayıtlar. */
	void BeginCrane();
	void End();
	/** Sınama: görevi doğrudan bir bölümden başlatır (5 telsiz öncesi, 6 ikinci şoför, 7 yolu aç, 8 aktarma). */
	void Jump(int32 To);
	/** Oyuncu Walt iken Eddie'nin yeri: bozulan kamyonun ön sol tekerinin yanı; kamyon çekilirken kendi direksiyonu. */
	mutable double Rolled = -100.0;      // arızalı kamyonun son kıpırdadığı an, sn
	bool EddieAt(FVector& At, double& Yaw, bool& bSit) const;
	bool Running() const { return Step != EA9Haul::Off && Step != EA9Haul::Done; }
	EA9Haul Now() const { return Step; } int32 Part() const { return Sub; }
	/** İş bitti mi, dört numara zamanında durdu mu: Eddie bunu sonra anlatır (A9People). */
	bool Over() const { return Step == EA9Haul::Done; }
	bool Saved() const { return bSaved; }
	/** Görevin sözlerinden birinin sesi ve üç dilde yazısı; başka sistemler de aynı defterden konuşur. */
	static class USoundBase* Clip(const FString& Id);
	static void Caption(const UObject* Context, const FString& Id, float Long);
	FString State() const;
	/** Sınama: o adımda oyuncunun yapacağı işi, oyuncunun kullandığı aynı işlevlerle yapar. */
	void Help();
	static UA9Recovery* Get(const UObject* Context);
	/** Kayda yazar ve kayıttan sürdürür (GOREV_KITABI.md, 8): görev, son el değişiminin başından devam eder. */
	void Remember(class UA9FloridaSave& Book) const;
	bool Resume(const UA9FloridaSave& Book);
	/** Sınama oyuncusu: görevi baştan sona gerçek kumanda girdisiyle oynar (a9.Agir oyna <km/sa>). 0 bırakır. */
	double AutoKmh = 0.0;
private:
	void Go(EA9Haul To);
	/** 0. sahne: Earl'ün sabahı. Evinde uyanır, isterse işlerine bakar, bisikletle limana gider, bisikleti kilitler, eldivenini alır, vince çıkar. */
	void Dawn_(float Dt); bool Site(); void Start(EA9Haul First, double Hour);
	bool Ride(float Dt);      // sınama oyuncusu bisiklette
	UPROPERTY() TObjectPtr<class AA9TwoWheel> Bike; bool bLocked = false, bGloves = false; float Rode = 0.f; int32 RideAt = 0; float RideLog = 0.f;
	/** 5. sahne: helikopter önce duyulur, bakış ona gider, oyuncu pilot olur. 6. sahne: arkaya bakan yük sorumlusu koniyi beşiğe indirir. */
	/** 4b: meteorolog Dot balonla rüzgârı ölçer. */ void Wind_(float Dt); void Sky_(float Dt);
	UPROPERTY() TObjectPtr<class AA9WindStation> Post; UPROPERTY() TArray<TObjectPtr<AA9Handy>> Knob; void Cone_(float Dt); void Lift_();
	/** 7. sahne: BAY 3. Oyuncu ölçü teknisyeni Evi Alia'dır; yolun izini kaydediciden ve fişlerden okur, iki fişten birini damgalar. */ void Bay_(float Dt); void Finish(); void Count(double Value); int32 Told = 0; double Mute = 0.0;
	UPROPERTY() TObjectPtr<class AA9SkyCrane> Bird; UPROPERTY() TObjectPtr<AA9Cargo> Shell; UPROPERTY() TObjectPtr<class ACameraActor> Gaze; FVector2D Trim = FVector2D::ZeroVector; float Still = 0.f, SwayMost = 0.f, ConeOff = 0.f, ConeHit = 0.f;
	void Office(float Dt, class AA9Garage* Bay); float OutFor = 0.f, Quiet3 = 0.f;
	void Say(const TCHAR* Id, const FVector* From = nullptr);
	bool Talking() const;
	void Hint(float Dt, float After, const TCHAR* Id);
	/** İşin oyuncuyu beklediği yer (cm). Oyuncu gittiyse iş burada durur; kimse peşinden konuşmaz. */
public:
	FVector Waits() const;
private:
	AA9Walker* Person(bool bOut);
	void Stand(const FVector& M, double Yaw, double Pitch = -6.0);
	void Sit(AA9Car* Car);
	double Ground(double X, double Y, const AActor* Skip = nullptr) const;
	double Along(const FVector& P, double* Off = nullptr) const;
	FVector Point(double S, double* Yaw = nullptr) const;
	void Steam_(float Dt);
	void Chains();
	void Wake();
	/** Ertesi sabah: o ana kadar hep başkalarıydı, şimdi kendisidir. Kendi yatağında uyanır, telefon çalar; Ruth onu BAY 3'teki panoya çağırır. Gitmek zorunda değildir (sahip, 28 Aralık 17:48). */
	void Next_(float Dt); class AA9House* Own() const; bool bSlept = true; int32 Calls = 0;
	/** Kayıttan okunan: hangi adım, cisimlerin yeri, sayılar. */
	EA9Haul Waking = EA9Haul::Off; TMap<FString, FTransform> WasAt; TMap<FString, int32> WasIs;
	int32 Fails = 0; void Play(float Dt);
	/** Yolu Side metre sağdan izler; To: varılacak yol metresi, Rev: geri sürer. Durunca true. */
	bool Drive(AA9HeavyTruck* Car, double To, double Side, double Kmh);
	double Back(double& Far, double& Off, double& Lean) const;
	float LaneAt = 0.f; TSet<uint32> LaneSaid;
	void Hands(double Wheel, double Pedal, double Brake, bool bTrue = false);
	float AutoIn = 0.f; int32 AutoSub = 0; EA9Haul AutoStep = EA9Haul::Off; bool bAutoHand = false;
	void Chock(AA9HeavyTruck* T, bool bPlace);
	AA9Handy* Spot(AActor* On, const FVector& At, const FVector& Half, TFunction<void(AA9Handy*)> Fn);

	EA9Haul Step = EA9Haul::Off;
	float In = 0.f, Quiet = 0.f, HintIn = 0.f;
	int32 Sub = 0;
	bool bSet = false;
	/** Elden ele geçenler. */
	double Knock = 0.0, Push = 0.0, Farthest = 0.0, Tight = 0.0, Began = 0.0, Shaken = 0.0, Bump = 0.0;
	bool bClamp = false, bPuddle = false, bSaved = false; float Cool = 0.f;
	UPROPERTY() TObjectPtr<AA9Crane> Crane;
	UPROPERTY() TObjectPtr<AA9Cargo> Load;
	UPROPERTY() TObjectPtr<AA9Lowboy> Bed;
	UPROPERTY() TObjectPtr<AA9HeavyTruck> One;
	UPROPERTY() TObjectPtr<AA9HeavyTruck> Two;
	UPROPERTY() TArray<TObjectPtr<AA9TieDown>> Chain;
	UPROPERTY() TArray<TObjectPtr<AA9Handy>> Wedge;
	UPROPERTY() TObjectPtr<AA9Handy> Hose;
	UPROPERTY() TObjectPtr<AA9Handy> TowEye;
	UPROPERTY() TObjectPtr<AA9TieDown> TowLine;
	/** Çekme zinciri kuvvettir, mafsal değil: mafsal bağlandığı anda ikinci çekiciyi havaya fırlatıyordu (28 Aralık 15:28, sahip gördü). */
	void Haul_(float Dt);
	/** Belirti: radyatörden sızan su. Dururken altında birikir, giderken yolda aralıklı iz bırakır; aralık gerçek sızıntı hızından gelir. */
	void Drip(float Dt);
	/** Ana tema: ikinci çekici yükle yola çıkınca girer, teslimde kapanışına geçer, "Listen" sözünden önce susar. Konuşmada 9 dB geri çekilir. */
	void Score(float Dt);
	void Tune(int32 Song, double At, float Fade);
	/** Yaşayan yol: telsizle yol tarifi, kendi kendine konuşma, geyikler (sahip, 28 Aralık 16:07). Her söz yolun bir yerine ya da olana bağlıdır, bir kez söylenir. */
	void Alive(float Dt);
	bool Once(int32 Bit) { const bool b = !(Heard & (1u << Bit)); Heard |= 1u << Bit; return b; }
	/** Görev yazısı: oyunun kendi stili (A9Moment, "Started"). Yeni insanın adı ve işi. */
	void Card(const TCHAR* Who, const TCHAR* Where, const TCHAR* Job) const;
	/** Yolda hayvan var ve burnun önünde mi (sınama oyuncusu da görür). */
	bool Beast(double Within) const;
	uint32 Heard = 0; float Hush = 1.f, SinceDeer = 0.f; int32 Song = 0;
	UPROPERTY() TObjectPtr<AA9Deer> Doe;
	UPROPERTY() TObjectPtr<AA9Deer> Fawn;
	UPROPERTY() TObjectPtr<UAudioComponent> Tune_[2]; int32 TuneOn = 0; double TuneAt = -1.0; float TuneGain[2] = { 0.f, 0.f }, TuneTo[2] = { 0.f, 0.f }, TuneRate = 1.f, Duck = 1.f; bool bEnding = false;
	UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Drops;
	TArray<FVector4> Spot4; TArray<FVector> SpotN; float DropIn = 0.f, DropDraw = 0.f; int32 DropAt = 0;
	FVector TowA = FVector::ZeroVector, TowB = FVector::ZeroVector; double TowLong = 0.0, TowWas = 0.0, TowN = 0.0; bool bTow = false;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Puff;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hiss;
	TArray<float> PuffAge;
	TArray<FString> Line;
	TWeakObjectPtr<AActor> LineAt;
	float KeepIn = -1.f; bool bCut = false; EA9Haul CutTo = EA9Haul::Off; float CutIn = -1.f;
	FVector WasV = FVector::ZeroVector;
};
