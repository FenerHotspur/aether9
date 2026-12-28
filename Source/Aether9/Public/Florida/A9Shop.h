// A9Shop.h : kasabanın dükkânları. Ev sisteminin (AA9House) alt sınıfı; yeni parça türleri: terazi, değirmen, vantilatör, kavanoz, saat, kapı çanı. İlk dükkân Ortega's Grocery (sahibin on resmi).
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9House.h"
#include "A9Shop.generated.h"

UCLASS()
class AETHER9_API AA9Shop : public AA9House
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Use(int32 Part, const APawn* Who) override;
	virtual int32 RoomAt(const FVector& World) const override;
	virtual float Openness(const FVector& World) const override;
	virtual const TCHAR* FloorAt(const FVector& World) const override { return TEXT("Tahta"); }
	virtual FString Report() const override;

	/** Modellerin ve seslerin öneki: SM_<Kod>_..., SW_<Kod>_... */
	UPROPERTY(EditAnywhere, Category = "A9") FString Code = TEXT("BK");
	/** Odanın yarı eni, yarı boyu ve yüksekliği, m. */
	UPROPERTY(EditAnywhere, Category = "A9") FVector Half = FVector(5.6, 6.0, 3.4);
	/** Kapı lambasının yeri, evin ekseninde (Unreal), cm. */
	UPROPERTY(EditAnywhere, Category = "A9") FVector Lantern = FVector(0.0, 700.0, 250.0);

protected:
	virtual FString Ours() const override { return FString::Printf(TEXT("SM_%s_"), *Code); }
	virtual FVector PorchSpot() const override { return Lantern; }
	virtual float PorchPower() const override { return 14000.f; }
	virtual bool Keeps(FName Kind) const override;

private:
	void Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f, float Loud = 0.f) const;
	void Turn(int32 Part, float Degrees);
	int32 PFan = -1, PHour = -1, PMin = -1, PSec = -1, PNeedle = -1, PPan = -1, PMill = -1, PDoor = -1, PCold = -1;
	float FanW = 0.f, FanAt = 0.f, Load = 0.f, Needle = 0.f, NeedleV = 0.f, Pressed = 0.f, Torque = 0.f, MillW = 0.f, MillAt = 0.f, SecAt = 0.f, DoorWas = 0.f, Grind = 0.f;
	bool bFan = true;
	int32 LastSec = -1, Ground = 0;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Mill;
};
