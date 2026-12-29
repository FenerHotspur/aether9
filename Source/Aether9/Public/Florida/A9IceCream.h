// A9IceCream.h : İsmænd (sahip, 29 Aralık 2026 00:28: "şehrin her yerinde 3 minibüse sahip olsun operational, dondurma satın alıp tüketebilelim").
// Üç araba ölçülmüş yollarda kendi günlük turunu sürer (Content/Data/Florida/ismaend.json, Tools/a9_is_yol.py), duraklarında bekler ve satar. Levhadaki satıra bakıp E: para bırakılır, dondurma ele gelir. E ısırır; güneşte erir.
// Eldeki dondurma başka hiçbir işi engellemez: önünde kullanılacak bir şey varsa E onu kullanır. Arabanın şoförü, insanlar onaylanınca gelir.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "GameFramework/Actor.h"
#include "A9IceCream.generated.h"

class AA9Handy;
class AA9Passer;
class UAudioComponent;
class UStaticMeshComponent;

/** Elde yenen dondurma. */
UCLASS()
class AETHER9_API AA9Treat : public AActor
{
	GENERATED_BODY()
public:
	AA9Treat();
	void Give(int32 InKind);
	void Bite();
	virtual void Tick(float Dt) override;
	static AA9Treat* InHand(const UObject* Context);
	int32 Kind = 0, Stage = 0;
	/** 0 taze, 1 eridi. */
	float Melt = 0.f;
private:
	void Show();
	void Hear(const TCHAR* Name, float Volume, float Pitch) const;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Shape; UPROPERTY() TObjectPtr<UStaticMeshComponent> Hand;
	float Up = 0.f, Mouth = -1.f, SunIn = 0.f, Sway = 0.f; bool bSun = false, bLast = false;
};

USTRUCT()
struct FA9IceVan
{
	GENERATED_BODY()
	FString Name; double From = 10.0, To = 18.0; TArray<TArray<FVector2D>> Leg; TArray<FString> Stop; int32 At = 0; float Wait = 0.f, ChimeIn = 6.f; bool bRoll = false;
	UPROPERTY() TObjectPtr<AA9Passer> Car;
	UPROPERTY() TArray<TObjectPtr<AA9Handy>> Row;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Board;
	UPROPERTY() TObjectPtr<UAudioComponent> Chime;
};

UCLASS()
class AETHER9_API UA9IceCream : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	FString Report() const;
	/** Sınama: i. arabayı durağına getirir (gözün önünden uzakta kurulur, sonra oyuncu yanına gider). */
	FVector Test(int32 i);
	int32 Sold = 0, Cents = 0;
private:
	void Load();
	void Dress(FA9IceVan& V);
	void Sell(int32 Kind, const FVector& At);
	UPROPERTY() TArray<FA9IceVan> Van;
	bool bLoaded = false; float LookIn = 3.f;
};
