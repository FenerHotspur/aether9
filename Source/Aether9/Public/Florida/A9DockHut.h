// A9DockHut.h : rıhtımın işbaşı kulübesi (sahibin resmi Ciftlik/sahip/09; 28 Aralık 2026). İşbaşı saati, kart rafı, Earl'ün dolabı, eldiven, yük kâğıdı.
// Kart basılır, eldiven alınır, kâğıt okunur. Hiçbiri ekranda yazmaz; bıraktığın gibi kalır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9House.h"
#include "A9DockHut.generated.h"

UCLASS()
class AETHER9_API AA9DockHut : public AA9House
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Use(int32 Part, const APawn* Who) override;
	virtual int32 RoomAt(const FVector& World) const override;
	virtual float Openness(const FVector& World) const override;
	virtual const TCHAR* FloorAt(const FVector& World) const override { return TEXT("Tahta"); }
	enum : uint32 { Punched = 1, Gloved = 2, Sheet = 4, Hat = 8 };
	uint32 Did() const { return Done; }
	/** Bisiklet askılığının önü (dünya, cm). */
	FVector Rack() const { return GetActorTransform().TransformPosition(FVector(335.0, 330.0, -40.0)); }
	static AA9DockHut* Get(const UWorld* World);

protected:
	virtual FString Ours() const override { return TEXT("SM_LH_"); }
	virtual FVector PorchSpot() const override { return FVector(-5.0, 205.0, 200.0); }
	virtual float PorchPower() const override { return 7000.f; }
	virtual bool Keeps(FName Kind) const override;

private:
	void Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f) const;
	uint32 Done = 0; float PunchT = -1.f, ReadT = -1.f; int32 PCard = -1, PLever = -1, PSheet = -1; FTransform CardAt, SheetAt;
};
