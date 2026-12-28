// A9Garage.h : Ağır Kurtarma'nın garajı. Walt'ın ofisi (telefon, masa telsizi, kaynayan demlik) ve iki gözlü garaj; kepenkler gerçek rayda döner. Sahip, 28 Aralık 2026 16:45-16:46.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9House.h"
#include "A9Garage.generated.h"

UCLASS()
class AETHER9_API AA9Garage : public AA9House
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Use(int32 Part, const APawn* Who) override;
	virtual int32 RoomAt(const FVector& World) const override;
	virtual float Openness(const FVector& World) const override;
	virtual const TCHAR* FloorAt(const FVector& World) const override { return RoomAt(World) == 0 ? TEXT("Fayans") : TEXT("Asfalt"); }
	virtual FString Report() const override;

	/** Telefon çalar; ahizeyi kaldırınca susar ve Answered olur. */
	void Ring(bool bOn);
	bool Ringing() const { return bRing; }
	bool Answered() const { return bUp; }
	void HangUp();
	/** Kepenk: 0 kapalı, 1 açık. Göz 0 Walt'ındır, 1 Dört'ündür. */
	void Roll(int32 Bay, bool bOpen);
	float Rolled(int32 Bay) const { return Door[Bay & 1]; }
	/** Demliğin kaynaması, 0-1: kesmede buhar tıslaması bununla devralınır. */
	void Boil(float To) { BoilTo = To; }
	/** Oturulan yerdeki göz ve masa telsizinin, telefonun, birinci gözdeki kamyonun yeri (dünya, cm). */
	FVector DeskEye() const { return GetActorTransform().TransformPosition(FVector(-545.0, 563.0, 121.0)); }
	FVector RadioAt() const { return GetActorTransform().TransformPosition(FVector(-445.0, 529.0, 92.0)); }
	FVector PhoneAt() const { return GetActorTransform().TransformPosition(FVector(-453.0, 615.0, 88.0)); }
	FTransform TruckAt() const { return FTransform(FRotator(0.0, 90.0, 0.0), FVector(-70.0, 530.0, 0.0)) * GetActorTransform(); }
	static AA9Garage* Get(const UWorld* World);

protected:
	virtual FString Ours() const override { return TEXT("SM_HG_"); }
	virtual FVector PorchSpot() const override { return FVector(-452.0, 838.0, 262.0); }
	virtual float PorchPower() const override { return 15000.f; }
	virtual bool Keeps(FName Kind) const override;

private:
	void Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f, float Loud = 0.f) const;
	UAudioComponent* Voice(const TCHAR* Name, USceneComponent* On, const FVector& At, float Level);
	void Panels(int32 Bay);
	int32 Leaf[2][6], PPhone = -1, PLid = -1;
	float Door[2] = { 0.f, 0.f }, DoorTo[2] = { 0.f, 0.f }, DoorV[2] = { 0.f, 0.f }, ClickIn = 0.f, RingIn = 0.f, BoilTo = 0.35f, BoilNow = 0.35f, LidT = 0.f;
	bool bRing = false, bUp = false; int32 Bells = 0;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Pot;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Roller;
};
