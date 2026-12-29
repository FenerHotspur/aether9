// A9Bay.h : BAY 3, yük kabul ve muayene (Ağır Kurtarma 7. sahne). Kaydedici, ibreli direnç ölçer, üç fiş, iki kabul fişi, damga ve defter; köprü vinç ve döner halka.
// Ölçülen her şey yolda olandan gelir: kaydedicinin ibresi görevin gördüğü en sert değişi, gevşek fiş o değişin sonucunu gösterir. Uydurulan sayı yoktur.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9House.h"
#include "A9Bay.generated.h"

UCLASS()
class AETHER9_API AA9Bay : public AA9House
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Use(int32 Part, const APawn* Who) override;
	virtual int32 RoomAt(const FVector& World) const override;
	virtual float Openness(const FVector& World) const override;
	virtual const TCHAR* FloorAt(const FVector& World) const override { return TEXT("Asfalt"); }
	virtual FString Report() const override;

	/** Motoru içeri alır ve yolun izini yazar: vincin indirişi ve yoldaki en sert fren (m/sn). Kâğıtta ikisi ayrı izdir, ibre büyüğünde durur. */
	void Receive(double Crane, double Road);
	/** Teknisyenin durduğu yer ve masanın önü (dünya, cm), bakış yönü. */
	FVector Stand() const { return GetActorTransform().TransformPosition(FVector(385.0, -60.0, 0.0)); }
	double Facing() const { return GetActorRotation().Yaw + 180.0; }
	FVector Desk() const { return GetActorTransform().TransformPosition(FVector(-893.0, 985.0, 0.0)); }
	bool Opened() const { return bRead; }
	/** Bir fiş ölçülünce sayılır: sağlam 1, kopuk 2; ölçülmedi 0. */
	int32 Reading(int32 k) const { return Seen[k]; }
	int32 Sound() const { return (Seen[0] == 1) + (Seen[1] == 1) + (Seen[2] == 1); }
	bool Broken() const { return Seen[0] == 2 || Seen[1] == 2 || Seen[2] == 2; }
	bool Mended() const { return bMended; }
	/** 0 karar yok, 1 beyaz, 2 pembe. */
	int32 Verdict() const { return Slip; }
	double Worst() const { return Peak; }
	/** Hattın ucundaki basınç, psi; sert yolculuktan gelen motorun dördüncü hattı kaçırır. */
	double Psi(int32 k) const { return k >= 0 && k < 5 ? Duct[k].P2 : Header; }
	void Door(bool bOpen);
	static AA9Bay* Get(const UWorld* World);

protected:
	virtual FString Ours() const override { return TEXT("SM_BA_"); }
	virtual FVector PorchSpot() const override { return FVector(-1010.0, 1350.0, 236.0); }
	virtual float PorchPower() const override { return 15000.f; }
	virtual bool Keeps(FName Kind) const override;

private:
	void Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f, float Loud = 0.f) const;
	UAudioComponent* Voice(const TCHAR* Name, USceneComponent* On, float Level);
	void Turn(int32 Part, double Degrees);      // ibre: saat yönü artı
	double Ohms(int32 k) const;
	void Write();
	// Basınç panosu ve kâğıtlı kaydedici (sahibin resimleri, 29 Aralık 2026 10:27)
	void Hang();
	void Gas(float Dt);
	void Chart(float Dt);
	/** Beş hat: üst çark doldurur, alt çark boşaltır. P1 hattın başı, P2 ucu (psi); Open 0-1. */
	struct FLine { double P1 = 0.0, P2 = 0.0, Open[2] = { 0.0, 0.0 }, Want[2] = { 0.0, 0.0 }; };
	FLine Duct[5];
	struct FNeedle { int32 Part = -1; double At = 0.0, V = 0.0, Aim = 0.0; };
	FNeedle Hand[15];
	int32 PWheel[10], PPen[2] = { -1, -1 }, PPaper = -1, PStroke[2] = { -1, -1 }, PScope[2] = { -1, -1 }, Busy = 0;
	double Bottle = 2200.0, Header = 400.0, Flow = 0.0, Paper = 0.0, Pen[2] = { 0.0, 0.0 }, Drawn[2] = { 0.0, 0.0 };
	struct FInk { TArray<TObjectPtr<UStaticMeshComponent>> Seg; TArray<FVector2D> A, B; int32 Next = 0; };      // bileşenler Strokes'ta tutulur
	FInk Ink2[2]; float ScopeT = 0.f, TickT = 0.f;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Strokes;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hiss;
	int32 Leaf[2] = { -1, -1 }, Plug[3] = { -1, -1, -1 }, PLid = -1, PRec = -1, POhm = -1, PLead = -1, PBridge = -1, PTrolley = -1, PPend = -1, PRing = -1, PStamp = -1, PSlip[2] = { -1, -1 };
	int32 Seen[3] = { 0, 0, 0 }, On = -1, Slip = 0, Wrote = 0, BridgeGo = 0, BridgeWas = 1;
	float DoorAt = 0.f, DoorTo = 0.f, DoorV = 0.f, StampT = -1.f, WriteIn = -1.f, HoldT = 0.f;
	double Peak = 0.0, Loose[3] = { 0.0, 0.0, 0.0 }, Rec = 0.0, RecV = 0.0, Ohm = 0.0, OhmV = 0.0, Lead = 0.0, Bridge = 0.0, BridgeV = 0.0, Spin = 0.0, SpinV = 0.0;
	bool bRead = false, bMended = false; float HallWas = -1.f;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Engine;
	UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> High;      // motoru aydınlatan iki tavan lambası; salonun kendi ışığı pişmiştir, motor ise sonradan girer
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Ink;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Trace;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Rail;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Motor;
};
