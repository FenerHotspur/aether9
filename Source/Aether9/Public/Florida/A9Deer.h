// A9Deer.h : ak kuyruklu geyik (sahip, 28 Aralık 2026 16:07: "birden bir geyiğin geçmesi yoldan"). Bir anne ve arkasından gelen genci: "hiçbir zaman tek değildir".
// Rastgele fırlamaz: otlar, aracı duyar, başını kaldırır, kararsız kalır, sonra yolun karşısındaki örtüye kaçar. Korna ya da yavaş gelen araç onu erken geçirir. Araca hiçbir zaman çarpmaz.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Deer.generated.h"

class UStaticMeshComponent;

UENUM()
enum class EA9Deer : uint8 { Graze, Listen, Cross, Freeze, Away, Gone };

UCLASS()
class AETHER9_API AA9Deer : public AActor
{
	GENERATED_BODY()
public:
	AA9Deer();
	virtual void Tick(float Dt) override;
	/** From: otladığı yer; To: yolun öbür yanındaki örtü; Road: yolu kestiği nokta (cm). Size: 1 yetişkin. Wait: geçmeye başlamadan önce beklediği süre. */
	void Place(const FVector& From, const FVector& Road, const FVector& To, float Size, float Late);
	/** Aracın burnunun yeri ve hızı (cm, m/sn), son kornadan bu yana sn. */
	void Hear(const FVector& Nose, double Pace, float Horn);
	/** Öndeki geçince arkadaki peşinden gelir. */
	void Follow(AA9Deer* Mother) { Lead = Mother; }
	bool InWay() const { return What == EA9Deer::Cross || What == EA9Deer::Freeze; }
	bool Over() const { return What == EA9Deer::Away || What == EA9Deer::Gone; }
	bool Moved() const { return What != EA9Deer::Graze && What != EA9Deer::Listen; }
	bool ByHorn() const { return bHorn; }
	FString State() const;
private:
	void Go(EA9Deer To);
	double Floor(const FVector& P) const;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Skin;
	TWeakObjectPtr<AA9Deer> Lead;
	EA9Deer What = EA9Deer::Graze;
	FVector A = FVector::ZeroVector, M = FVector::ZeroVector, B = FVector::ZeroVector, Car = FVector(1e9);
	double CarV = 0.0, Speed = 0.0, High = 0.0, Hop = 0.0;
	float In = 0.f, Wait = 0.f, Phase = 0.f, Power = 0.f, Neck = -1.35f, Tail = 0.f, NeckTo = -1.35f, StepIn = 0.f, Look = 0.f, Tall = 1.f;
	bool bHorn = false, bFroze = false;
};
