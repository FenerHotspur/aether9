// A9RoadLink.h : iki şehri bağlayan yol (sahip, 28 Aralık 2026 03:30 ve 03:32).
// Yeni haritanın güney yolu (A1A) meşelerin altına girer, eski şehrin kuzeyden gelen toprak yolundan çıkar; dönüş de öyle. Aynı araç, aynı hız, aynı saat.
// Öteki harita oyuncu yoldayken arkada belleğe alınır; siyah ekran ve yazı yoktur. Haritalar birleştirilmez: ikisi birden ekran kartına sığmaz, 2 x 2 km sınırı da sahibin onayına bağlıdır.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9RoadLink.generated.h"

class APawn;

UCLASS()
class AETHER9_API UA9RoadLink : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& W) override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	FString State() const;

private:
	void Trees();
	bool Land(float Dt);
	void Go(APawn* P);
	FVector OnRoad(double Back, double Side) const;
	bool bOld = false, bAsked = false, bLoaded = false, bGone = false;
	double Asked = 0.0, Born = 0.0;
	int32 Oaks = 0;
};
