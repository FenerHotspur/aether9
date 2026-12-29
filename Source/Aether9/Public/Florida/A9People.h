// A9People.h : yeni haritanın insanları (sahip, 29 Aralık 2026 01:57: "Oyunda hiç normal bir insan göstermedin"). İlk kişi Eddie (A9_64); beden AA9CrewBody'dir, burada yalnız nerede durduğu ve ne yaptığı yazılır.
//  Eddie, oyuncunun ilk oynadığı şofördür: oyuncu Walt olunca Eddie bozulan kamyonunun yanında durur, çekilirken direksiyonundadır. Görev yokken Walt'ın garajındadır.
//  Elleri yağlıdır: bezle siler; biri yaklaşınca durur, başını kaldırıp ona bakar.
#pragma once

#include "CoreMinimal.h"
#include "Crew/A9CrewBody.h"
#include "Florida/A9FloridaSystem.h"
#include "Florida/A9Stepper.h"
#include "A9People.generated.h"

class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9People : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	FString State() const;
	/** Sınama: Eddie'yi verilen yere (cm, zemin aranır) ve yöne koyar. */
	void Pin(const FVector& Spot, double Turn) { bPinned = true; Pinned = Spot; PinYaw = Turn; }
	void Unpin() { bPinned = false; }
	/** Sınama: beklemeden öteki yerine yürür. */
	void Hurry() { StayIn = 0.f; }
	FVector Where() const { return Feet; }
	double Facing() const { return Yaw; }
	/** Eddie konuşur: söz saate, havaya ve görevde olana göre seçilir; ağzı o sözün kendi sesinden oynar (Tools/a9_agiz.py). */
	void Talk(const FString& Id = FString());

private:
	/** At: asıl yeri. Path: oradan ikinci yerine giden noktalar (boşsa yerinden ayrılmaz), Face2: orada baktığı yön. */
	bool Wanted(FVector& At, double& Face, bool& bSit, TArray<FVector, TInlineAllocator<4>>& Path, double& Face2) const;
	double Floor(const FVector& P) const;
	UPROPERTY(Transient) TObjectPtr<AA9CrewBody> Eddie;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rag;
	FVector Feet = FVector::ZeroVector, Pinned = FVector::ZeroVector;
	double Yaw = 0.0, PinYaw = 0.0;
	float TryIn = 2.f, Clock = 0.f, Notice = 0.f, Seen = 0.f, JumpIn = 0.f;
	FVector Jitter = FVector::ZeroVector, Home = FVector::ZeroVector; FA9Stepper Steps; int32 PathAt = 0; bool bAway = false; float StayIn = 14.f, HoldUp = 1.f;
	FString Pick() const; void Read(); TMap<FString, TArray<uint8>> Mouths; TArray<FString> Told; FString Now; float NowT = 0.f, NowLong = 0.f, QuietIn = 0.f; bool bRead = false;
	UPROPERTY(Transient) TObjectPtr<class AA9Handy> Ask; UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Voice;
	bool bPinned = false, bThere = false, bSat = false, bNone = false;
};
