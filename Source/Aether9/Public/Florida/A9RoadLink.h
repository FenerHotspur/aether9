// A9RoadLink.h : iki şehri bağlayan yol (sahip, 28 Aralık 2026 03:30 ve 03:32).
// Yeni haritanın güney yolu (A1A) meşelerin altına girer, geniş ve dolambaçlı Meşe Yolu'na (3,9 km, lagün manzarası, kendi müziği) çıkar; onun öteki ucu eski şehrin kuzey yoludur. Dönüş de öyle. Aynı araç, aynı hız, aynı saat.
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
	/** Üssün yayınının burada kalan payı: şehirlerde 1, Meşe Yolu'nun ortasında 0,4. */
	static float AirReach(const UObject* Context);
	FString State() const;
	static double& Pilot();

private:
	void Trees();
	void Chauffeur(const APawn* P);
	bool bHands = false;      // sınama şoförü direksiyonda mı
	TArray<FVector2D> Axis;
	bool Land(float Dt);
	void Go(APawn* P, int32 e);
	void Music(float Dt, const APawn* P, double Near);
	FVector OnRoad(int32 e, double Back, double Side) const;
	bool ReadAxis();
	FVector Spot(int32 e, double Back, double Side, double& Yaw);
	bool bLoaded = false, bGone = false, bSung = false;
	int32 Here = 0, Asking = -1;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Song;
	float SongFor = 0.f, Loud = 0.f;
	double Asked = 0.0, Born = 0.0, Landed_ = -1.0;
	int32 Oaks = 0;
};
