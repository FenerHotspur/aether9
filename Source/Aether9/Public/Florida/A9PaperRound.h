// A9PaperRound.h : oyunun ilk sahnesi (sahip, 29 Aralık 2026 01:46: "Bisiklette başlasın, oyun, gazete dağıtalım"). Şafakta gazeteci çocuk; üç komşu ve Earl.
// Tek iş: gazeteyi fırlatmak (sol fare / RB). Kâğıt gerçek bir cisimdir: hızına bisikletin hızı eklenir, sekerek durur ve durduğu yerde kalır. Kaçırmanın cezası yoktur; çocuk bırakıp gidebilir, iş bekler.
// Son gazete Earl'ün evine çarpınca aynı ses Earl'ün yatağında duyulur ve oyuncu Earl olur (UA9Recovery::Begin).
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "GameFramework/Actor.h"
#include "A9PaperRound.generated.h"

class AA9TwoWheel;
class UA9PaperRound;
class UStaticMeshComponent;

/** Lastikle tutturulmuş rulo gazete. */
UCLASS()
class AETHER9_API AA9NewsRoll : public AActor
{
	GENERATED_BODY()
public:
	AA9NewsRoll();
	virtual void Tick(float Dt) override;
	void Send(const FVector& V, const FVector& Spin);
	bool Rests() const { return bRests; }
	/** Durduğu yüzey zeminden yüksek, düz bir döşeme mi (sundurma). */
	bool OnPorch() const { return bPorch; }
	/** Duvara ya da kapıya vurdu mu. */
	bool Banged() const { return bWall; }
	FVector WallAt = FVector::ZeroVector;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Roll;
private:
	UFUNCTION() void OnHit(UPrimitiveComponent* Mine, AActor* OtherActor, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit);
	bool bRests = false, bPorch = false, bWall = false; float Still = 0.f, Age = 0.f, Quiet = 0.f;
};

UCLASS()
class AETHER9_API UA9PaperRound : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	/** Sahneyi kurar. Kurulamazsa false: görev Earl'den başlar. */
	bool Start();
	void Stop();
	bool Running() const { return Stage > 0; }
	/** Sıradaki evin sundurması; kalmadıysa false. */
	bool Where(FVector& Out) const;
	bool Throw();
	FString State() const;
	/** Sınama: gazeteyi sıradaki eve atacak yerden, eve bakarak fırlatır. */
	void Help();
	/** Sınama: çocuk bütün yolu gerçek kumanda girdisiyle sürer, bakar ve RB ile atar; ışınlanma yok. */
	void Pedal() { bAuto = true; Leg = 1; Pause = 0.f; }
	static UA9PaperRound* Get(const UObject* Context);

private:
	void Ride(float Dt);
	bool bAuto = false, bPressed = false; int32 Leg = 1; float Pause = 0.f, Note = 0.f;
	double Floor(double X, double Y) const;
	int32 Next() const;
	UPROPERTY(Transient) TObjectPtr<AA9TwoWheel> Bike;
	UPROPERTY(Transient) TArray<TObjectPtr<AA9NewsRoll>> Thrown;
	int32 Stage = 0, Left = 0; uint32 Got = 0, Good = 0; float In = 0.f, Wait = 0.f, Rode = 0.f; bool bTold = false;
};
