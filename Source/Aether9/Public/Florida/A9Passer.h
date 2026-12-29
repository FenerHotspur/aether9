// A9Passer.h : yoldan geçen araç (28 Aralık 2026; sahip 18:48: "period vehicles"). Sürüşü çizgiseldir: şeridinin noktalarını izler, dönüşte yavaşlar, önünde biri varsa durur ve kısa korna çalar.
// Rastgele trafik değildir: her geçişin sahibi, nereden gelip nereye gittiği çağıran yerde yazılıdır. MAY hiçbir zaman burada kullanılmaz.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Passer.generated.h"

class UAudioComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Passer : public AActor
{
	GENERATED_BODY()
public:
	AA9Passer();
	/** Ride: araç tablosu (A9Base::RideData). Noktalar metre, şeridin kendisi. Kmh: düz yoldaki hız. */
	void Go(int32 Ride, const TArray<FVector2D>& Metres, double Kmh);
	virtual void Tick(float Dt) override;
	bool Done() const { return bDone; }

private:
	double Floor(const FVector2D& P, double From) const;
	TArray<FVector2D> Way; int32 At = 1; double V = 0.0, Top = 14.0, Base = 2.7, Yaw = 0.0, Z = 0.0, Lean = 0.0, Nod = 0.0, Tilt = 0.0; float HornIn = 0.f, Age = 0.f; bool bDone = false, bSet = false;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Skin;
	UPROPERTY(VisibleAnywhere) TObjectPtr<class UBoxComponent> Hull; double Front = 2.0, Half = 0.9;
	UPROPERTY() TObjectPtr<UAudioComponent> Hum;
	UPROPERTY() TObjectPtr<UAudioComponent> Tyre;
	int32 Motor = 0;
	/** Karanlıkta herkes farını yakar; fren yapınca arkadaki kırmızı parlar (sahip, 28 Aralık: far, stop). */
	void Lights(double Acc); UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> Head; UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Rear; double Back = -3.0;
};
