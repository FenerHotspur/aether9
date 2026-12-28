// A9Crane.h : Ağır Kurtarma'nın kafes bomlu vinci ve taşıdığı yük. Askıdaki yük gerçek sarkaçtır: halat yalnız çeker, boyu değişir, bomun ucu hızlanınca yük geride kalır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9Car.h"
#include "A9Crane.generated.h"

class AA9Lowboy;

/** Vinçle taşınan parça: F-1 motoru, taşıma arabasıyla. Yerde, askıda ya da dorsenin üstünde durur. */
UCLASS()
class AETHER9_API AA9Cargo : public AActor
{
	GENERATED_BODY()
public:
	AA9Cargo();
	virtual void BeginPlay() override;
	/** Kütle (kg): motor 18.500 lb, araba 5.500 lb (yayımlanmış). Halka: askı halatlarının birleştiği yer, tabandan cm. */
	double Kg = 10900.0, Ring = 565.0, MassUp = 196.0;
	/** 0 F-1 motoru, 1 uçuş bağdaştırıcısı konisi. Mid: kutunun ortası tabandan kaç cm; WindM2: havanın gördüğü sürükleme alanı. */
	int32 Kind = 0; double Mid = 200.0, WindM2 = 9.0;
	/** Koni olur: yalnız doğarken, BeginPlay'den önce çağrılır. */
	void Cone();
	/** Dört kulak, yükün ekseninde cm. */
	FVector Lug[4] = { FVector(-183, -166, 74), FVector(-183, 166, 74), FVector(115, -166, 74), FVector(115, 166, 74) };
	/** Yarı boy ve yarı en: zemin araması için. */
	FVector2D Half = FVector2D(200, 150);
	/** En sert değiş: muayenede okunur (m/s). */
	double Knock = 0.0;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Box;
	UPROPERTY() TWeakObjectPtr<AA9Lowboy> Bed;
};

UCLASS()
class AETHER9_API AA9Crane : public AA9Car
{
	GENERATED_BODY()
public:
	AA9Crane();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void Enter(AA9Walker* Who) override;
	virtual bool Touch(AA9Walker* Who, const FVector& From, const FVector& Dir) override;
	virtual FString Report() const override;
	/** Deneme ve görev: ayak, bagla, birak, hedef <donus> <bom> <halat m>. */
	bool Work(const FString& Name);
	void Aim(double SlewDeg, double BoomDeg, double RopeM) { AutoAt = FVector(SlewDeg, BoomDeg, RopeM); bAuto = true; }
	FVector Hook() const { return P * 100.0; }
	AA9Cargo* Load_() const { return Held.Get(); }
	bool Busy() const { return bAuto; }
	FVector Axis() const;      // dönme ekseninin dünyadaki yeri
	/** Salınım, m. */
	double Sway() const { return V.Size2D(); }

protected:
	virtual void Build() override;
	virtual FVector FootAt(int32 i) const override;
	virtual bool OwnCabin() const override { return true; }
	virtual bool Grab() override;
	virtual void Cabin(float Dt) override;
	virtual void Sound(float Dt) override;
	virtual void OnHorn() override;
	virtual void OnGearUp() override { TagTo = 1.f; TagT = 0.35f; }
	virtual void OnGearDown() override { TagTo = -1.f; TagT = 0.35f; }
	virtual void OnClutch(const FInputActionValue& V) override;

private:
	void Say(const TCHAR* Name, float Volume, float Pitch, const FVector& World) const;
	UAudioComponent* Keep(const TCHAR* Name, USceneComponent* On, const FVector& At);
	void Swing(double Dt);
	bool Bump(AA9Cargo* L, const FVector& From, const FQuat& Yaw, double Below);
	void Span(UStaticMeshComponent* C, const FVector& A, const FVector& B) const;
	FVector Tip() const;
	double SurfaceUnder(const FVector& At, const AActor* Skip, AActor** Who) const;

	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Wheel;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Rope;
	UPROPERTY() TMap<FName, TObjectPtr<UAudioComponent>> Loops;
	UPROPERTY() TObjectPtr<UBoxComponent> CabBox;
	TMap<FName, FVector> Pivot;
	TWeakObjectPtr<AA9Cargo> Held; TWeakObjectPtr<AA9Cargo> Loose;
	/** Dönüş ve bom (derece), halat (m); hızları. */
	virtual A9Haptic::EMachine Machine_() const override { return A9Haptic::Crane; }
	virtual void Feels(A9Haptic::FTelemetry& T) override;
	double FeltPull = 0.0;
	double Slew = 0.0, Boom = 62.0, Cable = 6.5, SlewV = 0.0, BoomV = 0.0, CableV = 0.0, Tension = 0.0, LoadYaw = 0.0, LoadYawV = 0.0, Drum = 0.0;
	/** Kanca bloğunun yeri ve hızı, dünyada m. */
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector, TipWas = FVector::ZeroVector, AutoAt = FVector::ZeroVector;
	float Legs = 0.f, LegsTo = 0.f, TagTo = 0.f, TagT = 0.f, Bell = 0.f, Kol[3] = { 0.f, 0.f, 0.f }, Engine = 0.f;
	float Strain = 0.f; double Over = 0.0, LastBump = -9.0; float ScareIn = 0.f;
	bool bBoom = false, bSet = false, bAuto = false, bRested = false, bHeld = false;
};
