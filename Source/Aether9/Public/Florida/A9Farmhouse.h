// A9Farmhouse.h : Earl'ün evi ve küçük çiftliği (sahip, 28 Aralık 2026 18:48-18:57). Çalar saat, gazlı ocak ve demlik, kilitli oda; dışarıda tulumba, bostan, yem, gazete.
// Hiçbir iş zorunlu değildir ve hiçbiri ekranda yazmaz. Yapılan işin izi kalır: sulanan toprak koyu kalır, içilen kupa boşalır, gazete masadadır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9House.h"
#include "A9Farmhouse.generated.h"

class AA9Handy;

UCLASS()
class AETHER9_API AA9Farmhouse : public AA9House
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
	virtual void Tick(float Dt) override;
	virtual void Use(int32 Part, const APawn* Who) override;
	virtual int32 RoomAt(const FVector& World) const override;
	virtual float Openness(const FVector& World) const override;
	virtual const TCHAR* FloorAt(const FVector& World) const override { const int32 R = RoomAt(World); return R == 1 || R == 3 ? TEXT("Fayans") : TEXT("Tahta"); }
	virtual FString Report() const override;

	/** Çalar saat: çalar, tokmağına dokununca susar. */
	void Ring(bool bOn) { bRing = bOn; RingIn = 0.f; }
	bool Ringing() const { return bRing; }
	/** Bir kez olan işler: görev bunlara bakarak Earl'e söz söyletir. */
	enum : uint32 { Woke = 1, Dressed = 2, Coffee = 4, Lunch = 8, Pumped = 16, Fed = 32, Watered = 64, Read = 128, Knocked = 256, Booted = 512 };
	uint32 Did() const { return Done; }
	/** Sınama: bahçedeki k. işe dokunur (0 tulumba, 1 yem, 2-7 bostan sıraları, 8 gazete). */
	void Poke(int32 k);
	/** Yatağın kenarı ve bakış yönü; bisikletin arka basamağın yanındaki yeri (dünya, cm). */
	FVector Bedside() const { return GetActorTransform().TransformPosition(FVector(-235.0, -205.0, 0.0)); }
	/** Yastıktaki göz (dünya, cm); ayakucuna bakar. */
	FVector Pillow() const { return GetActorTransform().TransformPosition(FVector(-345.0, -300.0, 84.0)); }
	/** Uyanış yeri ölçülür, ezberlenmez: yatağın yüzü ışınla bulunur; ayak, yatağın yanında adamın sığdığı en yakın boş döşemeye basar. */
	void Morning(FVector& Foot, FVector& Head, const AActor* Who) const;
	double BedYaw() const { return GetActorRotation().Yaw + 180.0; }
	FTransform BikeAt() const { return FTransform(FRotator(0.0, 90.0, 0.0), FVector(250.0, 760.0, -40.0)) * GetActorTransform(); }
	static AA9Farmhouse* Get(const UWorld* World);

protected:
	virtual FString Ours() const override { return TEXT("SM_CV_"); }
	virtual FVector PorchSpot() const override { return FVector(75.0, 405.0, 196.0); }
	virtual float PorchPower() const override { return 9000.f; }
	virtual bool Keeps(FName Kind) const override;

private:
	void Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f, float Loud = 0.f) const;
	UAudioComponent* Voice(const TCHAR* Name, USceneComponent* On, float Level);
	void Turn(int32 Part, double Degrees);
	AA9Handy* Yard(const FVector& Local, const FVector& Half, TFunction<void(AA9Handy*)> Fn);
	void Mark(uint32 Bit, const TCHAR* What);
	UStaticMeshComponent* Thing(const TCHAR* Mesh, const FVector& Local);
	bool bRing = false, bFull = false;
	uint32 Done = 0;
	float RingIn = 0.f, Heat = 0.f, LidT = 0.f, StrokeT = -1.f, Shiver = 0.f, PourT = -1.f; int32 Strokes = 0, Bucket = 0, Rows = 0;
	TArray<FTransform> Soak; float SoakT = 0.f; int32 Soaked = 0;      // sulanan sıranın ıslak yerleri ve kaçının toprağa düştüğü
	int32 PHammer = -1, PPot = -1, PCup = -1, PSpout = -1, Hand[4] = { -1, -1, -1, -1 }, Knob[4] = { -1, -1, -1, -1 };
	UPROPERTY(Transient) TArray<TObjectPtr<AA9Handy>> Spots;
	UPROPERTY(Transient) TObjectPtr<class AA9Flock> Flock;
	UPROPERTY(Transient) TObjectPtr<class AA9Paper> News;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lever; UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rod;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Gas;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Pot;
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> Wet;
};
