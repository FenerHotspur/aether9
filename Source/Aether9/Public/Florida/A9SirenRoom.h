// A9SirenRoom.h : siren odası (sahibin isteği ve dört resmi, 28 Aralık 2026 06:03 ve 06:09). Ev sisteminin (AA9House) üstüne kendi parçalarını ekler.
// Bıçak şalter hattı verir, seçici süreyi, kapağın altındaki düğme sireni çalıştırır; kadranlar gerçek sirenin çarkını okur (AA9Siren). Hiçbir şey numara değildir: şalter açıkken düğme iş görmez.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9House.h"
#include "A9SirenRoom.generated.h"

class AA9Paper;
class AA9Siren;
class USpotLightComponent;

UCLASS()
class AETHER9_API AA9SirenRoom : public AA9House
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

protected:
	virtual FString Ours() const override { return TEXT("SM_SO_"); }
	virtual FVector PorchSpot() const override { return FVector(115.0, 212.0, 222.0); }
	virtual float PorchPower() const override { return 9000.f; }
	virtual bool Keeps(FName Kind) const override;

private:
	void Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f, float Loud = 0.f) const;
	UAudioComponent* Voice(int32 Part, const TCHAR* Name, float Level, bool bLoop);
	void Turn(int32 Part, float Degrees);
	void Glow(int32 Part, float K);
	USpotLightComponent* Beam(const FVector& At, const FVector& Way, float Cone, const FLinearColor& C);
	void Smash(int32 Part);

	TWeakObjectPtr<AA9Siren> Siren;
	TWeakObjectPtr<AA9Paper> Letter;
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> Desk;
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> Torch;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> Arc;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Pane;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hand;
	int32 PButton = -1, PCover = -1, PKnife = -1, PDial = -1, PRpm = -1, PAmp = -1, PLine = -1, PMotor = -1, PRun = -1, PHour = -1, PMin = -1, PSec = -1, PPhone = -1, PSet = -1, PTorch = -1, PDesk = -1, PCrank = -1, PGlass = -1, PHammer = -1;
	bool bPower = true, bDesk = true, bTorch = false, bSet = false, bBroken = false;
	int32 Dial = 1, Line = 0, Word = 0, LastSec = -1;
	float Knife = 0.f, Push = 0.f, DialAt = 0.f, Amps = 0.f, Rpm = 0.f, Spark = 0.f, Swing = 0.f, Torque = 0.f, CrankAt = 0.f, SecAt = 0.f;
	double HandW = 0.0;
};
