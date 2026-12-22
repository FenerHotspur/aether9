// CockpitLightDriverComponent.h
// Kokpitteki GERÇEK ışık bileşenlerini (Point / Spot / Rect) bara durumuna bağlar.
// Materyaller MPC_Cockpit'i okur; ışık bileşenleri okuyamaz. Bu bileşen ikisini eşler,
// böylece Lumen'in sektirdiği ışık da bara kesilince söner.
//
// DÜŞÜK DONANIM (Lumen kapalı, a9.Cockpit.RealLights < 2):
//   Panelden seken ışık gerçek ışıkla değil, panel materyalindeki PİŞİRİLMİŞ LAMBA MASKESİ
//   ile verilir (Emissive, MPC_Cockpit ile söner). Bu bileşen o zaman:
//     0 -> etiketli tüm gerçek ışıkları kapatır,
//     1 -> yalnızca ayrıca "Light.Essential" etiketi taşıyanları bırakır, gölgelerini kapatır,
//   ve MPC_Cockpit.BakedLamps değerini 1 yapar (materyal maskeyi devreye alır).
//   Lumen platformlarında (2) BakedLamps = 0 kalır; sekmeyi Lumen üretir.
//
// Kullanım: araç Blueprint'indeki ışık bileşenlerine Component Tag verin:
//   Light.BusA       -> CRT / gösterge / uyarı lambası dolgu ışıkları (Bara A ile)
//   Light.Backlight  -> panel arka aydınlatması (Bara A × INSTRUMENT BACKLIGHT kadranı)
//   Light.Emergency  -> kırmızı acil durum zemin ışıkları (Bara A YOKKEN)
// Editördeki Intensity değeri "tam açık" değer olarak alınır.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "CockpitLightDriverComponent.generated.h"

class ULightComponent;
class UMaterialParameterCollection;
class UShipSystemsComponent;

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UCockpitLightDriverComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UCockpitLightDriverComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** 0 = gerçek ışık yok, 1 = yalnızca Essential (gölgesiz), 2 = hepsi. BeginPlay'de a9.Cockpit.RealLights'tan okunur. */
	UFUNCTION(BlueprintPure, Category = "Cockpit Lights")
	int32 GetRealLightLevel() const { return RealLightLevel; }

	/** Panel materyalleri pişirilmiş lamba maskesini mi kullanıyor? (RealLightLevel < 2) */
	UFUNCTION(BlueprintPure, Category = "Cockpit Lights")
	bool UsesBakedLampMask() const { return RealLightLevel < 2; }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights")
	FName BusATag = TEXT("Light.BusA");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights")
	FName BacklightTag = TEXT("Light.Backlight");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights")
	FName EmergencyTag = TEXT("Light.Emergency");

	/** Düşük donanımda (RealLights = 1) açık kalacak ışıkların ek etiketi. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights|Low Spec")
	FName EssentialTag = TEXT("Light.Essential");

	/** MPC_Cockpit. Verilirse BakedLamps parametresi platforma göre yazılır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights|Low Spec")
	TObjectPtr<UMaterialParameterCollection> CockpitParameterCollection;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights|Low Spec")
	FName BakedLampsParameter = TEXT("BakedLamps");

	/** Acil durum ışıklarının devreye girme / çıkma hızı (1/sn). Röle gecikmesi hissi. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights", meta = (ClampMin = "0.1"))
	float EmergencyFadeSpeed = 2.5f;

	/** Tüp ısınırken hafif titreme genliği (0 = kapalı). Yalnızca Bara A ışıklarında. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit Lights", meta = (ClampMin = "0.0", ClampMax = "0.5"))
	float WarmupFlicker = 0.12f;

private:
	enum class ELightGroup : uint8 { BusA, Backlight, Emergency, Fill };

	struct FDrivenLight
	{
		TWeakObjectPtr<ULightComponent> Light;
		float BaseIntensity = 0.f;
		ELightGroup Group = ELightGroup::BusA;
		float FlickerSeed = 0.f;
		float LastFactor = -1.f;
		bool bLit = true;
	};

	UPROPERTY(Transient)
	TObjectPtr<UShipSystemsComponent> Systems;

	TArray<FDrivenLight> DrivenLights;
	float EmergencyLevel = 0.f;
	float FlickerTime = 0.f;
	int32 RealLightLevel = 2;
};
