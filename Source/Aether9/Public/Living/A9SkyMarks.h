// A9SkyMarks.h
// Ay göğündeki iki iz: kurgusal kuyruklu yıldız (kuyruğu hep güneşten kaçar, günden güne yer değiştirir, haftalar içinde söner) ve oyunun ithaf edildiği
// insanların yıldızları (Content/Data/Sky/dedication.txt; liste boşsa gökte hiçbir şey yoktur). Yalnız oyuncu yüzeydeyken çizilir. a9.Gok durum | kuyruklu <gün> | yildiz <n>
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9SkyMarks.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9SkyMarks : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9SkyMarks, STATGROUP_Tickables); }

	/** Günberiden uzaklık (gün) -> parlaklık 0..1 ve kuyruk uzunluğu (derece). Gün ışığında değil, siyah gökte. */
	static void Comet(double DaysFromPerihelion, float& Bright, float& TailDeg, double& SunDeg);
	/** Bu kurguda görünen gün: 1969 seferinde günberiden 9 gün sonra; üste takvimle ilerler, 460 günde bir yeni bir tane. */
	double CometDay() const;
	FString DebugText() const;
	double TestDay = -9999.0;
	int32 TestStars = 0;

private:
	bool Build();
	void Clear();

	UPROPERTY(Transient) TObjectPtr<AActor> Actor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Tail;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> TailMID;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Stars;
	struct FStar { FString Name; FVector Dir; };
	TArray<FStar> Kept;
	FVector Sun = FVector::ZeroVector;
	float Look = 0.f;
	bool bFailed = false, bOn = false;
	int32 Drawn = 0, TestBuilt = 0;
};
