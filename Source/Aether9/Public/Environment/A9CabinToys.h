// A9CabinToys.h
// Kokpitte ipte sallanan küçük oyuncaklar: gerçek uzay uçuşlarındaki "sıfır yerçekimi göstergesi". İp ve gövde fizikle yürür:
// motor çalışınca ip gerilir, susunca oyuncak süzülür, araç dönünce savrulur, Ay'da ağır ağır salınır. Uçuşa etkisi yoktur.
//
// Kazanma (uçuş günlüğündeki sayaçlar): turna baştan, kukla ilk Ay inişi, teneke roket ilk kenetlenme, zil ilk suya iniş.
// CVar: a9.Oyuncak -1 kazanılanlar | 0 yok | 1 hepsi     a9.OyuncakYer "x y z" (kokpit çerçevesi, cm)

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9CabinToys.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class USoundBase;

UCLASS()
class AETHER9_API UA9CabinToys : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }

	static constexpr int32 Beads = 9;
	/** İpli sarkaç: ilk nokta bağlı, son nokta oyuncağın askısı. Konumlar kokpit çerçevesinde, cm. */
	struct FString9 { FVector P[Beads], Old[Beads]; double Link = 1.0; };
	/** Tek adım. G: noktaların duyduğu ivme (cm/s²). Çıktı: askıdaki ipin gergin olup olmadığı. */
	static bool Step(FString9& S, const FVector& G, const FVector& Omega, const FVector& Alpha, const FVector& Centre, double Dt);
	static bool SelfTest(FString& Out);

private:
	struct FToy
	{
		FString9 Cord;
		FQuat Rot = FQuat::Identity;
		FVector Spin = FVector::ZeroVector;
		TObjectPtr<UStaticMeshComponent> Body = nullptr;
		TArray<UStaticMeshComponent*> Limbs;
		float LimbAngle[4] = {}, LimbSpeed[4] = {};
		float Taut = 1.f;
		bool bOwned = false;
	};
	bool Build();
	void Owned();

	UPROPERTY(Transient) TObjectPtr<AActor> Holder;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Threads;
	struct FPhoto { TObjectPtr<UStaticMeshComponent> C; FVector At, Out; };
	TArray<FPhoto> Photos;
	UPROPERTY(Transient) TObjectPtr<USoundBase> Ring;
	TArray<FToy> Toys;
	TArray<FTransform> Pose;
	FQuat LastFrame = FQuat::Identity;
	FVector LastOmega = FVector::ZeroVector;
	float Clock = 0.f, Look = 0.f, RingWait = 0.f, Rest = 0.f;
	bool bFailed = false;
};
