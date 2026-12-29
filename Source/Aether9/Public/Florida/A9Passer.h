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
	/** Geçen kamyonet Motor Pool 08'in kendi parçalarından kurulur (sahip, 29 Aralık 00:38: eski model kalmasın); kapısında numara yoktur, 08 tektir. */
	void Pickup(); UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Panel; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Wheel; double Spin = 0.0;
	/** Karanlıkta herkes farını yakar; fren yapınca arkadaki kırmızı parlar (sahip, 28 Aralık: far, stop). */
	void Lights(double Acc); UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> Head; UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Rear; double Back = -3.0;
	/** Lambaların camı: 0-1 far, 2-3 arka, 4-5 ön sinyal. Kameraya dönen düzlem (M_FL_Lamba). Dönüşten önce sinyal verir: önde kehribar, arkada kırmızı (1960'ların Amerikan arabası; dakikada 85 yanış). */
	void Glass(int32 i, const FVector& Spot, const FLinearColor& Hue, float K, bool bAhead); UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Pane; int32 Signal = 0; float Blink = 0.f;
};
