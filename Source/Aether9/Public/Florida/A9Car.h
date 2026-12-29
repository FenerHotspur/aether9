// A9Car.h : yeni açık dünyanın aracı. Gövde gerçek fizik cismidir; dört teker yaylıdır ve zemini ışınla arar. Motor, vites ve lastik sayıları eski araç tablosundan gelir (A9Base::RideData).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include <atomic>
#include "Haptics/A9HapticCore.h"
#include "A9Car.generated.h"

class AA9Walker;
class UAudioComponent;
class UBoxComponent;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
struct FInputActionValue;

struct FA9RideData
{
	FString Mesh;
	double Base = 2.7, Mass = 1800.0, Power = 75000.0, Pull[4] = { 5200.0, 5600.0, 3600.0, 2200.0 }, Drag = 0.9, Grip = 4.5, Lock = 32.0, Nose = 0.6, Tail = 3.5, Half = 0.9, Shift = 1.0, Gearing = 1.0, Low = 600.0, High = 3800.0;
	FVector Eye = FVector(-0.6, 0.42, 1.66);
	int32 Motor = 0;
	bool bAir = false;
	double Door = 1.0;
	// Kabin: eski tablonun parçaları ve yerleri (sağ elli, metre).
	FString Cab[3];
	FVector CabAt[3] = { FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector }, DialAt[5];
	int32 Dial[5] = {};
	float DialSize[5] = {}, Sweep[5] = { 1.f, 1.f, 1.f, 1.f, 1.f };
	double Rake = 0.0, Dash = 0.0, Top = 80.0;
};
namespace A9Base { bool RideData(int32 Which, FA9RideData& Out); }

UCLASS()
class AETHER9_API AA9Car : public APawn
{
	GENERATED_BODY()
public:
	AA9Car();
	virtual void OnConstruction(const FTransform& At) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float Sim) override;
	virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
	virtual void PawnClientRestart() override;
	virtual void Enter(AA9Walker* Who);
	/** Öteki haritadan bu yola giren araç: kapı ve marş yok, zaten gidiyordu. */
	/** Ön tekerin gerçek açısı (derece). */ double Steered() const { return FMath::RadiansToDegrees(SeenSteer.load()); }
	void Arrive(AA9Walker* Who, const FVector& Ground, const FRotator& Face, double Pace);
	/** Dışarıdan bir parçaya dokunma (kaput, kapak, yolcu kapısı). Göz ve bakış yönü dünya ölçüsünde. true: iş görüldü, binilmez. */
	virtual bool Touch(AA9Walker* Who, const FVector& From, const FVector& Dir) { return false; }
	virtual bool Leave();
	virtual FString Report() const;
	/** Haritadaki ilk yeri: kaydın anahtarı. */
	FVector Born = FVector::ZeroVector;
	/** İçinde oyuncu yokken de el freni boşta: çekiliyor (Ağır Kurtarma). */
	bool bLoose = false;
	/** Çekilirken direksiyondaki kişinin çevirdiği yön (-1..1): öndeki aracı izler. */
	float Led = 0.f;
	/** Yardım: oyuncunun direksiyonuna eklenen küçük pay (geri yanaşma, kolay düzey). */
	float Nudge = 0.f;

	/** Eski araç tablosundaki sıra: 0 minibüs, 3 kamyonet, 8 MAY. */
	UPROPERTY(EditAnywhere) int32 Ride = 3;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Body;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Skin;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Eye;

	/** Yol sesinin sınavı: toprak payı, tıkırtı sayısı; bFlip lastik sesini susturur ya da açar. */
	FString RoadNote(bool bFlip) { if (bFlip) { bRollOff = !bRollOff; } return FString::Printf(TEXT("YOL SESI toprak %.2f tikirti %d susuk %d"), Dirt, Rattles, bRollOff ? 1 : 0); }
protected:
	virtual void Build();
	/** Zemini arayan dört ışının başladığı yer, araç ekseninde metre: 0-1 ön, 2-3 arka; tek sayı sağ. */
	virtual FVector FootAt(int32 i) const;
	/** Teker ışınlarının görmeyeceği öteki araç (bağlı dorse ya da çekici). */
	UPROPERTY() TObjectPtr<AActor> Mate;
	/** Arka yayın sertliği, boş ağırlığa göre kat: yük taşıyan araçta büyük. */
	double RearK = 1.0, FrontK = 1.0;
	/** İçerideyken E: baktığı kolu, düğmeyi kullanır; true dönerse inilmez. */
	virtual bool Grab() { return false; }
	/** Kendi kabini olan araç: eski kabin parçaları kurulmaz, dış kabuk gizlenmez. */
	virtual bool OwnCabin() const { return false; }
	virtual void OnGearUp() {}
	virtual void OnGearDown() {}
	virtual void OnClutch(const FInputActionValue& V) {}
	void OnDrive(const FInputActionValue& V);
	void OnDriveEnd(const FInputActionValue& V);
	void OnTurn(const FInputActionValue& V);
	void OnTurnEnd(const FInputActionValue& V);
	void OnHand(const FInputActionValue& V);
	void OnLook(const FInputActionValue& V);
	void OnStick(const FInputActionValue& V);
	void OnLeave();
	virtual void Sound(float Dt);
	virtual void Cabin(float Dt);
	void Leaves(float Dt);
	virtual void OnHorn();
	/** Korna tuşu: aracın kendi kornası ve onu duyan kuşlar. */
	void Honk();
	void Play(const TCHAR* Name, float Volume, float Pitch = 1.f) const;
	UAudioComponent* Loop(const FString& Name);

	FA9RideData R;
	bool bReady = false;
	UPROPERTY() TObjectPtr<AA9Walker> Driver;
	bool bStood = false, bAnchored = false;      // zemini bellekten çıkan araç olduğu yerde bekler
	UPROPERTY() TObjectPtr<UInputMappingContext> Keys;
	UPROPERTY() TArray<TObjectPtr<UInputAction>> Acts;
	UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Motor;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Cab;      // kabin, direksiyon, vites, beş ibre: yalnız içerideyken
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Leaf;     // MAY: iki kapı, iki kaput kapağı
	float DoorNow = 0.f, DoorWant = 0.f, DoorSpeed = 0.f, EnterIn = -1.f, ShutIn = -1.f, Needle[5] = { -135.f, -60.f, -60.f, -60.f, -60.f }, Heat = 0.f;
	FVector2D Lever = FVector2D::ZeroVector;
	TWeakObjectPtr<AA9Walker> Waiting;
	bool bBraked = false;
	bool bWasIn = false, bAnchor = false; FVector Anchor = FVector::ZeroVector;      // el freni ve park yeri
	float Gas = 0.f, Turn = 0.f, Since = -1.f, Load = 0.f, LookYaw = 0.f, LookPitch = -4.f;
	FVector2D Stick = FVector2D::ZeroVector;

	// Oyun iş parçacığı zemini arar, fizik iş parçacığı kuvveti hesaplar.
	struct FGround { FVector P = FVector::ZeroVector, N = FVector::UpVector; bool bHit = false; };
	struct FOrder { FGround G[4]; float Gas = 0.f, Turn = 0.f; bool bHand = true, bOn = false; int32 Shift = 0; bool bManual = false, bFoot = false, bKey = true; float Clutch = 0.f; };
	/** Gerçek aktarma: motorun ataleti, kavrama, düz vites. Yalnız bBox olan araçta (Motor Pool 08). */
	struct FDrive
	{
		bool bBox = false; double Ratio[11] = { -7.05, 7.05, 3.58, 1.71, 1.0 }, Final = 3.73, Tyre = 0.346, J = 0.28, Clutch = 430.0;
		int32 Top = 4, Start = 2;      // en üst vites, düzde kalkış vitesi
		double CurveX[10] = { 0, 400, 600, 1000, 1600, 2200, 3000, 3800, 4400, 5000 }, CurveY[10] = { 0, 120, 190, 238, 261, 254, 232, 196, 140, 0 };      // takılı motorun torku, Nm
		double Idle = 60.0, Bite = 700.0, UpAt = 1900.0, UpGas = 1300.0, DownAt = 1050.0, DownGas = 500.0, Rub = 14.0, RubV = 0.115, Swap = 0.80;      // rölanti rad/s; devir/dk; sürtünme Nm; vites süresi sn
	} Box;
	double Spin = 0.0, Hold = 1.0, ShiftT = -1.0; int32 NextGear = 2; bool bStall = false;      // yalnız fizik iş parçacığı
	double Drive(double Dt, const FOrder& O, double Speed);
	std::atomic<double> SeenClutch{ 0.0 }; std::atomic<int32> SeenGrind{ 0 }, SeenStall{ 0 }; std::atomic<float> SeenPress[4];
	FCriticalSection Gate;
	FOrder Order;
	double Steer = 0.0;
	/** Kampana fren (1960'lar: ABS yok). Pedal bir gecikmeyle basar, kampana ısındıkça tutuşu azalır, yolun rüzgârıyla soğur (sahibin araç kitabı 2.5 ve 7.1, 28 Aralık 22:20). MAY'de kapalıdır: onun sürüşü onaylıdır. */
	struct FDrum { double Top = 6.8, Lag = 0.06, Heat = 32.0, Press = 0.0; } Shoe;      // en büyük yavaşlama m/s2; sn; C; fizik iş parçacığının o anki basıncı
	std::atomic<float> SeenDrum{ 32.f };
	std::atomic<double> SeenV{ 0.0 }, SeenRpm{ 0.0 }, SeenSteer{ 0.0 };
	std::atomic<int32> SeenGear{ 1 }, SeenDown{ 0 }, PutGear{ -1 };
	int32 Gear = 1;
	double Cut = 0.0;
	// Gövdenin altındaki koyuluk: göğün ve lambaların giremediği yer. Bu olmadan gece araç havada duruyor gibi görünüyordu (28 Aralık, mp4).
	void Under(const FGround* G);
	/** Kaynaklı yardımcı kutular ağırlığı ve merkezi kaydırır: fiziğin kendi ölçüsü okunur, fark geri verilir. Com model ekseninde, cm. */
	void TrueMass(double Kg, const FVector& Com);
	bool bRolling = false;
	virtual void Rolling() {}
	float Walls(float Dt); float NearWall = 0.f;
	void Road(float Dt, float Soil);
	/** Dokunma motoruna aracın o anki fiziğini verir (sahip, 28 Aralık 22:20). Sayılar fizikten okunur; alt sınıf kendi parçalarını ekler. */
	void Feel(float Dt, float Soil);
	virtual A9Haptic::EMachine Machine_() const { return A9Haptic::Car; }
	virtual void Feels(A9Haptic::FTelemetry& T) {}
	std::atomic<float> SeenSpin{ 0.f }, SeenSkid{ 0.f };      // lastikten tuttuğundan ne kadar fazlası istendi (çekişte, frende)
	float FeltPress[4] = { 0.f, 0.f, 0.f, 0.f }, FeltAir = 0.f, FeltShake = 0.f; FVector FeltV = FVector::ZeroVector; bool bFelt = false;
	virtual bool OwnRattle() const { return false; }
	UPROPERTY() TObjectPtr<UAudioComponent> Gravel;
	float Dirt = 0.f, StoneIn = 1.f, Shiver = 0.f, RattleIn = 0.f; int32 Rattles = 0; bool bRollOff = false;      // sayaç ve susturma: yol sesini tek başına sınamak için (a9.Mp08 yolsus)
	FVector WasGo = FVector::ZeroVector, WasPush = FVector::ZeroVector;
	/** Cam ve kapıların açıklığı: dışarının sesi ne kadar girer. */
	virtual float OpenCab() { return 0.25f; }
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Dim;
};
