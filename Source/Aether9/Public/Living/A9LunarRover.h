// A9LunarRover.h
// Sürülebilir ay aracı: dört tekerlek kendi zeminini ölçer, gövde Ay yerçekiminde yaylanır, iz ve toz bırakır. Fizik motoruna
// gövde eklemez (iniş aracıyla etkileşmez, maliyeti dört ışın). Hız sınırı gerçek araca yakındır: 13 km/sa.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9LunarRover.generated.h"

class UAudioComponent;
class UInstancedStaticMeshComponent;
class USpotLightComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9LunarRover : public AActor
{
	GENERATED_BODY()

public:
	AA9LunarRover();
	virtual void Tick(float DeltaSeconds) override;

	/** Zemine koyar. bUnfold: katlanmış durumdan açılma canlandırması. */
	void Place(const FVector& Where, double Yaw, bool bUnfold);
	bool IsReady() const { return Unfold >= 1.f; }
	/** Gaz ve direksiyon -1..1. Sürücü yoksa çağrılmaz; araç yavaşlayıp durur. */
	void Drive(float Throttle, float Wheels) { InThrottle = Throttle; InSteer = Wheels; bDriven = true; }
	/** Sürücünün gözü (dünya) ve bakış tabanı. */
	FVector SeatEye() const;
	/** İnilecek yer: sol yan. */
	FVector ExitPoint() const;
	/** Olay: sürücü şalteri attıysa gücün kalan payı. */
	float PowerLimit = 1.f;
	double GetSpeed() const { return Speed; }        // cm/s
	double GetHeading() const { return Yaw; }
	float GetDroveM() const { return DroveM; }
	/** Akü, 0..1. Apollo aracının menzili 92 km idi; elbise süresi kısaltıldığı için burada 9 km. Yokuş çok yer. */
	float GetCharge() const { return Cell; }
	void Charge(float Part) { Cell = FMath::Min(1.f, Cell + Part); }
	bool WasBlocked() const { return bBlocked; }
	/** Bu yönde (derece) engelsiz yol, cm; en çok Far. */
	double ClearAhead(double Heading, double Far) const;
	/** Yaklaşılmayacak yerler: iniş aracı, eski kademeler (merkez, yarıçap cm). */
	TArray<TPair<FVector, double>> KeepOut;
	/** Son durduran şey (test günlüğü). */
	FString BlockText;
	/** İz noktaları buraya da yazılır (kalıcı kayıt). */
	TFunction<void(const FVector&, bool)> OnTrack;

private:
	void Pose(float Dt, bool bSnap);
	void Dust(float Dt);

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Wheel[4];
	/** Farlar: yalnız sürülürken yanar; krater gölgesinde yolu gösterir. */
	UPROPERTY() TObjectPtr<USpotLightComponent> Lamp;
	float LampOn = 0.f;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Tracks;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Puffs;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Motor;

	struct FPuff { FVector P, V; float Age = 9.f, Life = 1.f, Size = 1.f; };
	TArray<FPuff> Pool;
	int32 PuffAt = 0;
	double Yaw = 0.0, Speed = 0.0, Steer = 0.0, Height = 0.0, Rise = 0.0, Roll = 0.0, TrackLeft = 0.0, SaveLeft = 0.0, PuffLeft = 0.0;
	double WheelZ[4] = { 0, 0, 0, 0 };
	FQuat Tilt = FQuat::Identity;
	float InThrottle = 0.f, InSteer = 0.f, Unfold = 1.f, DroveM = 0.f, Cell = 1.f;
	bool bDriven = false, bBlocked = false, bPlaced = false;
};
